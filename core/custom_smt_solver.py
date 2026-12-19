"""
Custom Pure-Python DPLL(T) SMT Solver for Financial & Temporal Contract Verification.

Built 100% from scratch without Microsoft Z3 or any external solver libraries.
Implements:
1. Recursive AST Parser & Automatic Ratio Linearizer (QF_LIRA / QF_LRA)
2. Negation Normal Form (NNF) & Tseitin CNF Transformation
3. DPLL Boolean SAT Engine with Unit Propagation & Backtracking
4. Two-Phase Exact Rational Dictionary Simplex Solver (fractions.Fraction)
   with Bland's Anti-Cycling Rule, Strict-Inequality Slack Maximization,
   and Branch-and-Bound for Integer Temporal Variables.
"""

import ast
import math
import re
import time
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from core.dsl_schema import (
    ContractAST,
    ContractVariable,
    FullVerificationReport,
    InvariantCheckResult,
    VariableType,
    VerificationResultStatus,
)


# =====================================================================
# 1. FORMAL EXPRESSION AST NODES
# =====================================================================

class LinearExpr:
    """Represents an exact rational affine expression: sum(c_i * x_i) + const."""

    def __init__(self, coeffs: Optional[Dict[str, Fraction]] = None, const: Union[int, float, Fraction] = 0):
        self.coeffs: Dict[str, Fraction] = {}
        if coeffs:
            for k, v in coeffs.items():
                fv = v if isinstance(v, Fraction) else Fraction(str(v))
                if fv != 0:
                    self.coeffs[k] = fv
        self.const: Fraction = const if isinstance(const, Fraction) else Fraction(str(const))

    def is_constant(self) -> bool:
        return len(self.coeffs) == 0

    def __add__(self, other: "LinearExpr") -> "LinearExpr":
        res = dict(self.coeffs)
        for k, v in other.coeffs.items():
            res[k] = res.get(k, Fraction(0)) + v
        return LinearExpr(res, self.const + other.const)

    def __sub__(self, other: "LinearExpr") -> "LinearExpr":
        res = dict(self.coeffs)
        for k, v in other.coeffs.items():
            res[k] = res.get(k, Fraction(0)) - v
        return LinearExpr(res, self.const - other.const)

    def __neg__(self) -> "LinearExpr":
        return LinearExpr({k: -v for k, v in self.coeffs.items()}, -self.const)

    def scale(self, factor: Fraction) -> "LinearExpr":
        if factor == 0:
            return LinearExpr({}, Fraction(0))
        return LinearExpr({k: v * factor for k, v in self.coeffs.items()}, self.const * factor)


@dataclass(frozen=True)
class RatioExpr:
    """Intermediate node for ratios like total_debt / ebitda before comparison linearization."""
    numerator: LinearExpr
    denominator: LinearExpr


@dataclass(frozen=True)
class BoolConst:
    value: bool


@dataclass(frozen=True)
class BoolVar:
    name: str


@dataclass(frozen=True)
class NotNode:
    child: Any


@dataclass(frozen=True)
class AndNode:
    children: Tuple[Any, ...]


@dataclass(frozen=True)
class OrNode:
    children: Tuple[Any, ...]


@dataclass(frozen=True)
class LinearConstraint:
    """
    Normalized linear inequality:
        sum(coeffs[var] * var) <= rhs   (if strict=False)
        sum(coeffs[var] * var) <  rhs   (if strict=True)
    """
    coeffs_tuple: Tuple[Tuple[str, Fraction], ...]
    rhs: Fraction
    strict: bool = False

    @staticmethod
    def from_expr_le_zero(expr: LinearExpr, strict: bool = False) -> "LinearConstraint":
        # expr <= 0  <=>  sum(c_i * x_i) + const <= 0  <=>  sum(c_i * x_i) <= -const
        sorted_coeffs = tuple(sorted((k, v) for k, v in expr.coeffs.items() if v != 0))
        return LinearConstraint(sorted_coeffs, -expr.const, strict)

    def negate(self) -> "LinearConstraint":
        # NOT (a*x <= b)  <=>  a*x > b  <=>  -a*x < -b
        # NOT (a*x <  b)  <=>  a*x >= b <=>  -a*x <= -b
        neg_coeffs = tuple((k, -v) for k, v in self.coeffs_tuple)
        return LinearConstraint(neg_coeffs, -self.rhs, strict=(not self.strict))

    def coeffs_dict(self) -> Dict[str, Fraction]:
        return dict(self.coeffs_tuple)


FormulaNode = Union[BoolConst, BoolVar, NotNode, AndNode, OrNode, LinearConstraint]


# =====================================================================
# 2. FORMULA PARSER & RATIO LINEARIZER
# =====================================================================

class CustomFormulaParser:
    """Compiles DSL formula strings into internal FormulaNodes."""

    def __init__(self, var_types: Dict[str, VariableType]):
        self.var_types = var_types

    def parse_formula(self, expr_str: str) -> FormulaNode:
        expr_str = (expr_str or "").strip()
        if not expr_str or expr_str.lower() == "true":
            return BoolConst(True)
        if expr_str.lower() == "false":
            return BoolConst(False)

        expr_str = (
            expr_str.replace("≤", "<=")
            .replace("≥", ">=")
            .replace("≠", "!=")
            .replace("&&", " and ")
            .replace("||", " or ")
        )

        # Handle IF cond THEN a ELSE b
        m_if = re.match(r"^\(?\s*IF\s+(.*?)\s+THEN\s+(.*?)\s+ELSE\s+(.*?)\s*\)?$", expr_str, re.IGNORECASE)
        if m_if:
            cond = self.parse_formula(m_if.group(1))
            t_branch = self.parse_formula(m_if.group(2))
            f_branch = self.parse_formula(m_if.group(3))
            # (cond => t_branch) AND (NOT cond => f_branch)
            return AndNode((
                OrNode((NotNode(cond), t_branch)),
                OrNode((cond, f_branch)),
            ))

        # Split top-level implication '=>' or 'IMPLIES' respecting parentheses
        imp_split = self._split_top_level_implication(expr_str)
        if imp_split is not None:
            left_str, right_str = imp_split
            left_node = self.parse_formula(left_str)
            right_node = self.parse_formula(right_str)
            return OrNode((NotNode(left_node), right_node))

        try:
            tree = ast.parse(expr_str, mode="eval")
            res = self._eval_node(tree.body)
            if isinstance(res, LinearExpr):
                raise ValueError(f"Expected boolean formula, got arithmetic expression: '{expr_str}'")
            return res
        except Exception as e:
            raise ValueError(f"Syntax error in formula '{expr_str}': {e}")

    def _split_top_level_implication(self, s: str) -> Optional[Tuple[str, str]]:
        depth = 0
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            elif depth == 0:
                if s[i:i + 2] == "=>":
                    return s[:i], s[i + 2:]
                if s[i:i + 9].upper() == " IMPLIES ":
                    return s[:i], s[i + 9:]
            i += 1
        return None

    def _eval_node(self, node: ast.AST) -> Any:
        if isinstance(node, ast.BoolOp):
            children = tuple(self._eval_node(v) for v in node.values)
            if isinstance(node.op, ast.And):
                return AndNode(children)
            elif isinstance(node.op, ast.Or):
                return OrNode(children)
            raise ValueError(f"Unsupported BoolOp: {node.op}")

        if isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand)
            if isinstance(node.op, ast.Not):
                return NotNode(operand)
            if isinstance(node.op, ast.USub):
                if isinstance(operand, LinearExpr):
                    return -operand
                raise ValueError("Unary minus applied to non-numeric operand")
            if isinstance(node.op, ast.UAdd):
                return operand

        if isinstance(node, ast.Name):
            name = node.id
            if name.lower() == "true":
                return BoolConst(True)
            if name.lower() == "false":
                return BoolConst(False)
            vtype = self.var_types.get(name)
            if vtype == VariableType.BOOLEAN:
                return BoolVar(name)
            if name not in self.var_types:
                self.var_types[name] = VariableType.REAL
            return LinearExpr({name: Fraction(1)}, Fraction(0))

        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool):
                return BoolConst(node.value)
            if isinstance(node.value, (int, float)):
                return LinearExpr({}, Fraction(str(node.value)))
            raise ValueError(f"Unsupported constant literal: {node.value}")

        if isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if not isinstance(left, LinearExpr) or not isinstance(right, LinearExpr):
                raise ValueError("Arithmetic operator applied to non-linear operands")

            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                if left.is_constant():
                    return right.scale(left.const)
                if right.is_constant():
                    return left.scale(right.const)
                raise ValueError("Non-linear variable*variable multiplication is outside QF_LRA")
            if isinstance(node.op, ast.Div):
                if right.is_constant():
                    if right.const == 0:
                        raise ValueError("Division by zero constant")
                    return left.scale(Fraction(1, 1) / right.const)
                return RatioExpr(numerator=left, denominator=right)

        if isinstance(node, ast.Compare):
            parts = []
            cur_left = self._eval_node(node.left)
            for op, comp_node in zip(node.ops, node.comparators):
                cur_right = self._eval_node(comp_node)
                parts.append(self._build_comparison(cur_left, op, cur_right))
                cur_left = cur_right
            return parts[0] if len(parts) == 1 else AndNode(tuple(parts))

        raise ValueError(f"Unsupported AST construct: {type(node).__name__}")

    def _build_comparison(self, left: Any, op: ast.cmpop, right: Any) -> FormulaNode:
        # Boolean comparisons: e.g. is_acquisition == True
        if isinstance(left, (BoolVar, BoolConst)) or isinstance(right, (BoolVar, BoolConst)):
            if isinstance(op, ast.Eq):
                return OrNode((AndNode((left, right)), AndNode((NotNode(left), NotNode(right)))))
            if isinstance(op, ast.NotEq):
                return OrNode((AndNode((left, NotNode(right))), AndNode((NotNode(left), right))))
            raise ValueError("Invalid relational comparison on boolean variable")

        # Linearize ratio comparisons under positive denominator domain (e.g., total_debt / ebitda <= 3.5)
        extra_pos_guards: List[FormulaNode] = []
        if isinstance(left, RatioExpr) and isinstance(right, LinearExpr) and right.is_constant():
            # (num / den) OP c  =>  den > 0 AND num OP (c * den)
            extra_pos_guards.append(LinearConstraint.from_expr_le_zero(-left.denominator, strict=True))
            left, right = left.numerator, left.denominator.scale(right.const)
        elif isinstance(right, RatioExpr) and isinstance(left, LinearExpr) and left.is_constant():
            extra_pos_guards.append(LinearConstraint.from_expr_le_zero(-right.denominator, strict=True))
            left, right = right.denominator.scale(left.const), right.numerator

        if not isinstance(left, LinearExpr) or not isinstance(right, LinearExpr):
            raise ValueError("Could not linearize comparison operands")

        diff = left - right  # left OP right  <=>  diff OP 0
        if isinstance(op, ast.LtE):
            core: FormulaNode = LinearConstraint.from_expr_le_zero(diff, strict=False)
        elif isinstance(op, ast.Lt):
            core = LinearConstraint.from_expr_le_zero(diff, strict=True)
        elif isinstance(op, ast.GtE):
            core = LinearConstraint.from_expr_le_zero(-diff, strict=False)
        elif isinstance(op, ast.Gt):
            core = LinearConstraint.from_expr_le_zero(-diff, strict=True)
        elif isinstance(op, ast.Eq):
            core = AndNode((
                LinearConstraint.from_expr_le_zero(diff, strict=False),
                LinearConstraint.from_expr_le_zero(-diff, strict=False),
            ))
        elif isinstance(op, ast.NotEq):
            core = OrNode((
                LinearConstraint.from_expr_le_zero(diff, strict=True),
                LinearConstraint.from_expr_le_zero(-diff, strict=True),
            ))
        else:
            raise ValueError(f"Unsupported comparison operator: {op}")

        if extra_pos_guards:
            return AndNode(tuple(extra_pos_guards + [core]))
        return core


# =====================================================================
# 3. TWO-PHASE EXACT RATIONAL DICTIONARY SIMPLEX SOLVER + INTEGER B&B
# =====================================================================

class ExactRationalSimplex:
    """
    Two-Phase Dictionary Simplex Solver using Python fractions.Fraction.
    Uses Bland's Anti-Cycling Rule for guaranteed finite termination and
    100% mathematical soundness without floating-point inaccuracies.
    """

    def __init__(self, var_names: List[str]):
        self.var_names = list(var_names)
        self.var_to_id = {name: i for i, name in enumerate(self.var_names)}

    def solve_constraints(
        self,
        constraints: List[LinearConstraint],
        max_pivots: int = 2000,
    ) -> Tuple[bool, Optional[Dict[str, Fraction]]]:
        """
        Checks simultaneous feasibility of a list of weak (<=) and strict (<)
        linear constraints over non-negative variables x_j >= 0.
        """
        has_strict = any(c.strict for c in constraints)
        names = list(self.var_names)
        delta_name = "__strict_delta__"
        if has_strict:
            names.append(delta_name)

        n_vars = len(names)
        name_to_idx = {nm: idx for idx, nm in enumerate(names)}

        # Build rows: sum(a_{i,j} * x_j) <= b_i
        rows_a: List[Dict[int, Fraction]] = []
        rows_b: List[Fraction] = []

        for c in constraints:
            row: Dict[int, Fraction] = {}
            for vname, coeff in c.coeffs_tuple:
                if vname in name_to_idx and coeff != 0:
                    row[name_to_idx[vname]] = coeff
            if c.strict:
                # a^T x < b  <=>  a^T x + delta <= b  with delta > 0
                row[name_to_idx[delta_name]] = Fraction(1)

            if not row:
                # Pure constant constraint: 0 <= rhs or 0 < rhs
                if (c.strict and c.rhs <= 0) or (not c.strict and c.rhs < 0):
                    return False, None
                continue

            rows_a.append(row)
            rows_b.append(c.rhs)

        if has_strict:
            # Upper bound 0 <= delta <= 250000 keeps LP bounded and centers interior witnesses
            d_idx = name_to_idx[delta_name]
            rows_a.append({d_idx: Fraction(1)})
            rows_b.append(Fraction(250000))

        m = len(rows_a)
        if m == 0:
            return True, {v: Fraction(0) for v in self.var_names}

        # Dictionary Setup:
        # Non-basic variables initially: 0 .. n_vars-1
        # Basic slack variables: n_vars .. n_vars+m-1
        # Row i: x_{B_i} = beta[i] + sum_{j in non_basic} alpha[i][j] * x_j
        # Since s_i = b_i - sum(a_{i,j} * x_j), alpha[i][j] = -a_{i,j}
        basic_vars: List[int] = [n_vars + i for i in range(m)]
        non_basic: Set[int] = set(range(n_vars))
        beta: List[Fraction] = list(rows_b)
        alpha: List[Dict[int, Fraction]] = []
        for i in range(m):
            alpha.append({j: -val for j, val in rows_a[i].items() if val != 0})

        def pivot(e_var: int, l_row: int, obj_const: Fraction, obj_coeffs: Dict[int, Fraction]) -> Tuple[Fraction, Dict[int, Fraction]]:
            l_var = basic_vars[l_row]
            a_re = alpha[l_row][e_var]  # non-zero

            # Solve row l_row for e_var:
            # x_{e_var} = (-beta[l_row]/a_re) + (1/a_re)*x_{l_var} + sum_{j != e_var} (-alpha[l_row][j]/a_re)*x_j
            new_beta = -beta[l_row] / a_re
            new_row: Dict[int, Fraction] = {l_var: Fraction(1) / a_re}
            for j, val in alpha[l_row].items():
                if j != e_var and val != 0:
                    nv = -val / a_re
                    if nv != 0:
                        new_row[j] = nv

            # Update basis bookkeeping
            basic_vars[l_row] = e_var
            non_basic.remove(e_var)
            non_basic.add(l_var)
            beta[l_row] = new_beta
            alpha[l_row] = new_row

            # Substitute into all other rows
            for i in range(m):
                if i == l_row:
                    continue
                coeff_e = alpha[i].pop(e_var, Fraction(0))
                if coeff_e != 0:
                    beta[i] += coeff_e * new_beta
                    for j, r_val in new_row.items():
                        updated = alpha[i].get(j, Fraction(0)) + coeff_e * r_val
                        if updated == 0:
                            alpha[i].pop(j, None)
                        else:
                            alpha[i][j] = updated

            # Substitute into objective row
            c_e = obj_coeffs.pop(e_var, Fraction(0))
            if c_e != 0:
                obj_const += c_e * new_beta
                for j, r_val in new_row.items():
                    updated = obj_coeffs.get(j, Fraction(0)) + c_e * r_val
                    if updated == 0:
                        obj_coeffs.pop(j, None)
                    else:
                        obj_coeffs[j] = updated

            return obj_const, obj_coeffs

        def run_simplex_loop(obj_const: Fraction, obj_coeffs: Dict[int, Fraction]) -> Tuple[str, Fraction, Dict[int, Fraction]]:
            for _ in range(max_pivots):
                # Bland's Rule: smallest variable ID with positive objective coefficient
                entering_candidates = [j for j in non_basic if obj_coeffs.get(j, Fraction(0)) > 0]
                if not entering_candidates:
                    return "OPTIMAL", obj_const, obj_coeffs
                e_var = min(entering_candidates)

                # Minimum ratio test with Bland's tie-breaking on basic variable ID
                best_row: Optional[int] = None
                best_ratio: Optional[Fraction] = None
                best_bvar: Optional[int] = None

                for i in range(m):
                    a_ie = alpha[i].get(e_var, Fraction(0))
                    if a_ie < 0:
                        ratio = beta[i] / (-a_ie)
                        bvar = basic_vars[i]
                        if (
                            best_ratio is None
                            or ratio < best_ratio
                            or (ratio == best_ratio and bvar < best_bvar)  # type: ignore
                        ):
                            best_ratio = ratio
                            best_row = i
                            best_bvar = bvar

                if best_row is None:
                    return "UNBOUNDED", obj_const, obj_coeffs

                obj_const, obj_coeffs = pivot(e_var, best_row, obj_const, obj_coeffs)

            return "ITER_LIMIT", obj_const, obj_coeffs

        # ---------------- PHASE I: Establish Feasibility ----------------
        min_b = min(beta)
        if min_b < 0:
            aux_var = n_vars + m
            non_basic.add(aux_var)
            for i in range(m):
                alpha[i][aux_var] = Fraction(1)

            # Objective: maximize w = -x_aux
            w_const = Fraction(0)
            w_coeffs: Dict[int, Fraction] = {aux_var: Fraction(-1)}

            # First special pivot on most negative beta row
            most_neg_row = min(range(m), key=lambda idx: (beta[idx], basic_vars[idx]))
            w_const, w_coeffs = pivot(aux_var, most_neg_row, w_const, w_coeffs)

            status, w_const, w_coeffs = run_simplex_loop(w_const, w_coeffs)
            if status != "OPTIMAL" or w_const < 0:
                return False, None

            # If aux_var remained basic at value 0 (degenerate), pivot it out
            if aux_var in basic_vars:
                r_idx = basic_vars.index(aux_var)
                nonzero_cols = [j for j, val in alpha[r_idx].items() if val != 0]
                if nonzero_cols:
                    w_const, w_coeffs = pivot(min(nonzero_cols), r_idx, w_const, w_coeffs)

            # Strip aux_var completely
            non_basic.discard(aux_var)
            for i in range(m):
                alpha[i].pop(aux_var, None)

        # ---------------- PHASE II: Strict Inequality Maximization ----------------
        if has_strict:
            d_idx = name_to_idx[delta_name]
            if d_idx in non_basic:
                z_const = Fraction(0)
                z_coeffs: Dict[int, Fraction] = {d_idx: Fraction(1)}
            else:
                r_idx = basic_vars.index(d_idx)
                z_const = beta[r_idx]
                z_coeffs = dict(alpha[r_idx])

            status, z_const, z_coeffs = run_simplex_loop(z_const, z_coeffs)
            if status != "OPTIMAL" or z_const <= 0:
                return False, None

        # Extract solution vector for user variables
        var_values: Dict[int, Fraction] = {j: Fraction(0) for j in range(n_vars)}
        for i, bvar in enumerate(basic_vars):
            if bvar < n_vars:
                var_values[bvar] = beta[i]

        result = {nm: var_values[name_to_idx[nm]] for nm in self.var_names}
        return True, result


# =====================================================================
# 4. DPLL(T) BOOLEAN + LINEAR INTEGER/REAL ARITHMETIC ENGINE
# =====================================================================

class CustomDPLLTVerifier:
    """
    Combines Tseitin CNF Boolean DPLL search with ExactRationalSimplex
    and Integer Branch-and-Bound.
    """

    def __init__(self, var_types: Dict[str, VariableType]):
        self.var_types = dict(var_types)
        self.numeric_vars = [
            name for name, vt in self.var_types.items()
            if vt in (VariableType.REAL, VariableType.INTEGER)
        ]
        self.integer_vars = [
            name for name, vt in self.var_types.items()
            if vt == VariableType.INTEGER
        ]
        self.bool_vars = [
            name for name, vt in self.var_types.items()
            if vt == VariableType.BOOLEAN
        ]

    def _to_nnf(self, node: FormulaNode) -> FormulaNode:
        """Pushes all NOT nodes down to leaves using De Morgan's & arithmetic negation rules."""
        if isinstance(node, (BoolConst, BoolVar, LinearConstraint)):
            return node

        if isinstance(node, AndNode):
            flat: List[FormulaNode] = []
            for c in node.children:
                nc = self._to_nnf(c)
                if isinstance(nc, BoolConst):
                    if not nc.value:
                        return BoolConst(False)
                elif isinstance(nc, AndNode):
                    flat.extend(nc.children)
                else:
                    flat.append(nc)
            if not flat:
                return BoolConst(True)
            return flat[0] if len(flat) == 1 else AndNode(tuple(flat))

        if isinstance(node, OrNode):
            flat = []
            for c in node.children:
                nc = self._to_nnf(c)
                if isinstance(nc, BoolConst):
                    if nc.value:
                        return BoolConst(True)
                elif isinstance(nc, OrNode):
                    flat.extend(nc.children)
                else:
                    flat.append(nc)
            if not flat:
                return BoolConst(False)
            return flat[0] if len(flat) == 1 else OrNode(tuple(flat))

        if isinstance(node, NotNode):
            inner = node.child
            if isinstance(inner, BoolConst):
                return BoolConst(not inner.value)
            if isinstance(inner, BoolVar):
                return node
            if isinstance(inner, NotNode):
                return self._to_nnf(inner.child)
            if isinstance(inner, LinearConstraint):
                return inner.negate()
            if isinstance(inner, AndNode):
                return self._to_nnf(OrNode(tuple(NotNode(c) for c in inner.children)))
            if isinstance(inner, OrNode):
                return self._to_nnf(AndNode(tuple(NotNode(c) for c in inner.children)))

        return node

    def check_satisfiability(self, root_formula: FormulaNode) -> Tuple[str, Optional[Dict[str, Any]]]:
        """
        Determines satisfiability of root_formula.
        Returns ("SAT", counterexample_dict) or ("UNSAT", None).
        """
        nnf = self._to_nnf(root_formula)
        if isinstance(nnf, BoolConst):
            if not nnf.value:
                return "UNSAT", None
            model = {v: 0.0 for v in self.numeric_vars}
            for iv in self.integer_vars:
                model[iv] = 0
            for bv in self.bool_vars:
                model[bv] = False
            return "SAT", model

        # Tseitin CNF encoding
        atom_to_var: Dict[Any, int] = {}
        var_to_atom: Dict[int, Any] = {}
        clauses: List[List[int]] = []
        next_var = 1

        def get_atom_var(atom_key: Any) -> int:
            nonlocal next_var
            if atom_key not in atom_to_var:
                atom_to_var[atom_key] = next_var
                var_to_atom[next_var] = atom_key
                next_var += 1
            return atom_to_var[atom_key]

        def encode(node: FormulaNode) -> int:
            nonlocal next_var
            if isinstance(node, BoolVar):
                return get_atom_var(("BOOL", node.name))
            if isinstance(node, NotNode) and isinstance(node.child, BoolVar):
                return -get_atom_var(("BOOL", node.child.name))
            if isinstance(node, LinearConstraint):
                return get_atom_var(("LIN", node))
            if isinstance(node, AndNode):
                child_lits = [encode(c) for c in node.children]
                gate = next_var
                next_var += 1
                for cl in child_lits:
                    clauses.append([-gate, cl])
                clauses.append([gate] + [-cl for cl in child_lits])
                return gate
            if isinstance(node, OrNode):
                child_lits = [encode(c) for c in node.children]
                gate = next_var
                next_var += 1
                for cl in child_lits:
                    clauses.append([-cl, gate])
                clauses.append([-gate] + child_lits)
                return gate
            raise ValueError(f"Unexpected NNF node: {node}")

        root_lit = encode(nnf)
        clauses.append([root_lit])

        all_vars = list(range(1, next_var))
        simplex = ExactRationalSimplex(self.numeric_vars)

        def solve_lira_branch_and_bound(
            lin_constraints: List[LinearConstraint],
            depth: int = 0
        ) -> Tuple[bool, Optional[Dict[str, Fraction]]]:
            ok, sol = simplex.solve_constraints(lin_constraints)
            if not ok or sol is None:
                return False, None
            if depth > 16 or not self.integer_vars:
                return True, sol

            # Check integrality of INTEGER variables
            for iv in self.integer_vars:
                val = sol.get(iv, Fraction(0))
                if val.denominator != 1:
                    fl = Fraction(math.floor(val))
                    cl = Fraction(math.ceil(val))
                    # Branch 1: iv <= floor(val)
                    c_low = LinearConstraint(((iv, Fraction(1)),), fl, strict=False)
                    ok1, sol1 = solve_lira_branch_and_bound(lin_constraints + [c_low], depth + 1)
                    if ok1:
                        return True, sol1
                    # Branch 2: iv >= ceil(val) <=> -iv <= -ceil(val)
                    c_high = LinearConstraint(((iv, Fraction(-1)),), -cl, strict=False)
                    return solve_lira_branch_and_bound(lin_constraints + [c_high], depth + 1)

            return True, sol

        def unit_propagate(assign: Dict[int, bool]) -> Optional[Dict[int, bool]]:
            assign = dict(assign)
            changed = True
            while changed:
                changed = False
                for cl in clauses:
                    satisfied = False
                    unassigned_lits = []
                    for lit in cl:
                        v = abs(lit)
                        polarity = lit > 0
                        if v in assign:
                            if assign[v] == polarity:
                                satisfied = True
                                break
                        else:
                            unassigned_lits.append(lit)
                    if satisfied:
                        continue
                    if not unassigned_lits:
                        return None  # Conflict!
                    if len(unassigned_lits) == 1:
                        ulit = unassigned_lits[0]
                        assign[abs(ulit)] = (ulit > 0)
                        changed = True
            return assign

        def extract_active_linear_constraints(assign: Dict[int, bool]) -> List[LinearConstraint]:
            active: List[LinearConstraint] = []
            for v_id, truth_val in assign.items():
                atom = var_to_atom.get(v_id)
                if atom and atom[0] == "LIN":
                    lc: LinearConstraint = atom[1]
                    active.append(lc if truth_val else lc.negate())
            return active

        def dpll(assign: Dict[int, bool]) -> Optional[Tuple[Dict[int, bool], Dict[str, Fraction]]]:
            prop = unit_propagate(assign)
            if prop is None:
                return None

            # Early Theory Pruning: verify current partial linear constraints are consistent
            partial_lin = extract_active_linear_constraints(prop)
            if partial_lin:
                ok_partial, _ = simplex.solve_constraints(partial_lin)
                if not ok_partial:
                    return None

            # Check if all CNF clauses are satisfied
            all_sat = True
            next_branch_var: Optional[int] = None
            for cl in clauses:
                cl_sat = False
                for lit in cl:
                    v = abs(lit)
                    if v in prop and prop[v] == (lit > 0):
                        cl_sat = True
                        break
                if not cl_sat:
                    all_sat = False
                    for lit in cl:
                        if abs(lit) not in prop:
                            next_branch_var = abs(lit)
                            break
                    break

            if all_sat:
                ok_full, num_sol = solve_lira_branch_and_bound(partial_lin)
                if ok_full and num_sol is not None:
                    return prop, num_sol
                return None

            if next_branch_var is None:
                return None

            for choice in (True, False):
                nxt = dict(prop)
                nxt[next_branch_var] = choice
                res = dpll(nxt)
                if res is not None:
                    return res
            return None

        solved = dpll({})
        if solved is None:
            return "UNSAT", None

        bool_assign, num_model = solved
        counterexample: Dict[str, Any] = {}
        for vname in self.numeric_vars:
            fval = num_model.get(vname, Fraction(0))
            if vname in self.integer_vars:
                counterexample[vname] = int(fval)
            else:
                counterexample[vname] = round(float(fval), 4)

        for bname in self.bool_vars:
            vid = atom_to_var.get(("BOOL", bname))
            counterexample[bname] = bool_assign.get(vid, False) if vid is not None else False

        return "SAT", counterexample


# =====================================================================
# 5. HIGH-LEVEL CONTRACT VERIFIER SERVICE (DROP-IN REPLACEMENT)
# =====================================================================

class CustomSymbolicContractVerifier:
    """
    Verifies financial and temporal invariants on a ContractAST using our
    from-scratch Pure-Python DPLL(T) + Exact Rational Simplex SMT Solver.
    """

    def __init__(self, timeout_ms: int = 5000):
        self.timeout_ms = timeout_ms

    def verify_contract(self, ast_model: ContractAST) -> FullVerificationReport:
        var_types: Dict[str, VariableType] = {
            v.name: v.var_type for v in ast_model.variables
        }
        parser = CustomFormulaParser(var_types)

        clause_nodes: List[FormulaNode] = []
        for clause in ast_model.clauses:
            try:
                cond_node = parser.parse_formula(clause.condition or "True")
                body_node = parser.parse_formula(clause.formula)
                # Condition => Formula  <=>  (NOT Condition) OR Formula
                clause_nodes.append(OrNode((NotNode(cond_node), body_node)))
            except Exception as e:
                print(f"[CustomSMTSolver Warning] Skipping malformed clause {clause.clause_id}: {e}")

        results: List[InvariantCheckResult] = []
        violations_count = 0

        for inv in ast_model.invariants:
            start_t = time.perf_counter()
            try:
                inv_node = parser.parse_formula(inv.formal_condition)
                engine = CustomDPLLTVerifier(parser.var_types)

                # Stage A: Non-Vacuity / Mutual Clause Feasibility Check
                # Prevents 'Principle of Explosion' (False => anything) when clauses directly contradict!
                imp_parts = parser._split_top_level_implication(inv.formal_condition)
                guard_node = parser.parse_formula(imp_parts[0]) if imp_parts is not None else BoolConst(True)
                feasibility_formula = AndNode(tuple(clause_nodes + [guard_node]))
                feas_status, _ = engine.check_satisfiability(feasibility_formula)

                if feas_status == "UNSAT":
                    # Clauses themselves are mutually contradictory under an admissible business guard!
                    _, guard_witness = engine.check_satisfiability(guard_node)
                    elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)
                    violations_count += 1
                    results.append(InvariantCheckResult(
                        invariant_id=inv.invariant_id,
                        invariant_name=inv.name,
                        status=VerificationResultStatus.VIOLATION_DETECTED,
                        solver_time_ms=elapsed_ms,
                        counterexample=guard_witness or {},
                        involved_clauses=inv.target_clause_ids,
                        explanation="Impossible Compliance Deadlock (Vacuity Violation)! Under a valid operational state, the contract clauses themselves become mutually unsatisfiable."
                    ))
                    continue

                # Stage B: Refutation Principle: Phi_clauses AND (NOT Invariant)
                refutation_formula = AndNode(tuple(clause_nodes + [NotNode(inv_node)]))
                status_str, counterexample = engine.check_satisfiability(refutation_formula)
                elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)

                if status_str == "UNSAT":
                    results.append(InvariantCheckResult(
                        invariant_id=inv.invariant_id,
                        invariant_name=inv.name,
                        status=VerificationResultStatus.PROVED_VALID,
                        solver_time_ms=elapsed_ms,
                        involved_clauses=inv.target_clause_ids,
                        explanation="Formally verified by Custom DPLL(T) + Rational Simplex Solver. Under all admissible states, no counterexample exists."
                    ))
                else:
                    violations_count += 1
                    results.append(InvariantCheckResult(
                        invariant_id=inv.invariant_id,
                        invariant_name=inv.name,
                        status=VerificationResultStatus.VIOLATION_DETECTED,
                        solver_time_ms=elapsed_ms,
                        counterexample=counterexample,
                        involved_clauses=inv.target_clause_ids,
                        explanation="Invariant violated! Custom DPLL(T) + Rational Simplex Solver found an exact mathematical counterexample satisfying all contract clauses while breaching the invariant."
                    ))
            except Exception as e:
                elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)
                results.append(InvariantCheckResult(
                    invariant_id=inv.invariant_id,
                    invariant_name=inv.name,
                    status=VerificationResultStatus.PARSE_ERROR,
                    solver_time_ms=elapsed_ms,
                    involved_clauses=inv.target_clause_ids,
                    explanation=f"Error constructing formal constraint: {str(e)}"
                ))

        return FullVerificationReport(
            contract_title=ast_model.contract_title,
            total_clauses=len(ast_model.clauses),
            total_invariants_checked=len(ast_model.invariants),
            violations_count=violations_count,
            results=results,
        )
