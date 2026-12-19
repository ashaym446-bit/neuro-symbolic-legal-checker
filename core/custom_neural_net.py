"""
From-Scratch Neural Network Legal Clause Classifier (Pure Python + NumPy).

Implements every machine learning component explicitly without black-box
ML frameworks (no PyTorch, TensorFlow, Scikit-Learn, or external LLM APIs):
1. Custom Legal N-Gram TF-IDF Vectorizer (unigrams + bigrams with L2 normalization)
2. 3-Layer Feed-Forward Neural Network (Dense -> ReLU -> Dense -> ReLU -> Softmax)
3. Categorical Cross-Entropy Loss with L2 Weight Regularization
4. Analytical Backpropagation & Custom Adam Optimizer
5. Full Training Loop, Model Serialization (.npz), and Precision/Recall/F1 Evaluation.
"""

import json
import math
import os
import re
import time
from typing import Dict, List, Optional, Tuple

import numpy as np


class LegalTfidfVectorizer:
    """Custom Unigram + Bigram TF-IDF Vectorizer tailored for legal financial text."""

    def __init__(self, max_features: int = 2500):
        self.max_features = max_features
        self.vocab: Dict[str, int] = {}
        self.idf: Optional[np.ndarray] = None

    @staticmethod
    def preprocess_and_tokenize(text: str) -> List[str]:
        s = text.lower()
        # Normalize currency amounts, ratios, and numbers into semantic tokens
        s = re.sub(r"\$\s*\d[\d,]*(?:\.\d+)?", " __usd_amount__ ", s)
        s = re.sub(r"\b\d+\.\d+\s*(?:to\s*1\.00|times|x)\b", " __ratio_val__ ", s)
        s = re.sub(r"\b\d+\s*business\s*days\b", " __business_days__ ", s)
        s = re.sub(r"\b\d+\b", " __num__ ", s)
        tokens = re.findall(r"[a-z_]+", s)
        # Build unigrams + bigrams
        bigrams = [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
        return tokens + bigrams

    def fit(self, texts: List[str]) -> "LegalTfidfVectorizer":
        n_docs = len(texts)
        doc_freq: Dict[str, int] = {}
        term_counts: Dict[str, int] = {}

        for txt in texts:
            toks = self.preprocess_and_tokenize(txt)
            for t in toks:
                term_counts[t] = term_counts.get(t, 0) + 1
            for t in set(toks):
                doc_freq[t] = doc_freq.get(t, 0) + 1

        # Select top max_features by corpus frequency
        sorted_terms = sorted(term_counts.keys(), key=lambda k: (-term_counts[k], k))[: self.max_features]
        self.vocab = {term: idx for idx, term in enumerate(sorted_terms)}

        idf_arr = np.zeros(len(self.vocab), dtype=np.float32)
        for term, idx in self.vocab.items():
            df = doc_freq.get(term, 1)
            idf_arr[idx] = math.log((1.0 + n_docs) / (1.0 + df)) + 1.0
        self.idf = idf_arr
        return self

    def transform(self, texts: List[str]) -> np.ndarray:
        if self.idf is None:
            raise RuntimeError("Vectorizer must be fitted before transform()")
        v_size = len(self.vocab)
        mat = np.zeros((len(texts), v_size), dtype=np.float32)

        for row_idx, txt in enumerate(texts):
            toks = self.preprocess_and_tokenize(txt)
            if not toks:
                continue
            for t in toks:
                col = self.vocab.get(t)
                if col is not None:
                    mat[row_idx, col] += 1.0
            # Multiply by IDF and L2 normalize
            mat[row_idx] *= self.idf
            norm = np.linalg.norm(mat[row_idx])
            if norm > 1e-8:
                mat[row_idx] /= norm
        return mat


class FromScratchNeuralClassifier:
    """
    Multi-Layer Perceptron (MLP) Neural Network implemented from scratch in NumPy:
        Input(V) -> Linear(128) -> ReLU -> Linear(64) -> ReLU -> Linear(C) -> Softmax
    Trained with Analytical Backpropagation and Custom Adam Optimizer.
    """

    def __init__(
        self,
        input_dim: int,
        num_classes: int,
        hidden1: int = 128,
        hidden2: int = 64,
        seed: int = 42,
    ):
        rng = np.random.default_rng(seed)
        # He initialization for ReLU layers
        self.W1 = rng.normal(0.0, math.sqrt(2.0 / max(input_dim, 1)), size=(input_dim, hidden1)).astype(np.float32)
        self.b1 = np.zeros((1, hidden1), dtype=np.float32)

        self.W2 = rng.normal(0.0, math.sqrt(2.0 / hidden1), size=(hidden1, hidden2)).astype(np.float32)
        self.b2 = np.zeros((1, hidden2), dtype=np.float32)

        self.W3 = rng.normal(0.0, math.sqrt(1.0 / hidden2), size=(hidden2, num_classes)).astype(np.float32)
        self.b3 = np.zeros((1, num_classes), dtype=np.float32)

    @staticmethod
    def _relu(z: np.ndarray) -> np.ndarray:
        return np.maximum(0.0, z)

    @staticmethod
    def _softmax(logits: np.ndarray) -> np.ndarray:
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exps = np.exp(shifted)
        return exps / np.sum(exps, axis=1, keepdims=True)

    def forward(self, X: np.ndarray) -> Tuple[np.ndarray, dict]:
        z1 = X @ self.W1 + self.b1
        a1 = self._relu(z1)
        z2 = a1 @ self.W2 + self.b2
        a2 = self._relu(z2)
        z3 = a2 @ self.W3 + self.b3
        probs = self._softmax(z3)
        cache = {"X": X, "z1": z1, "a1": a1, "z2": z2, "a2": a2, "probs": probs}
        return probs, cache

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        epochs: int = 45,
        batch_size: int = 32,
        lr: float = 0.003,
        l2_reg: float = 1e-4,
        seed: int = 42,
    ) -> List[float]:
        rng = np.random.default_rng(seed)
        n_samples = X_train.shape[0]

        # Adam optimizer moments
        params = [self.W1, self.b1, self.W2, self.b2, self.W3, self.b3]
        m_states = [np.zeros_like(p) for p in params]
        v_states = [np.zeros_like(p) for p in params]
        beta1, beta2, eps = 0.9, 0.999, 1e-8
        step_t = 0
        epoch_losses: List[float] = []

        for _ in range(epochs):
            perm = rng.permutation(n_samples)
            X_shuf = X_train[perm]
            y_shuf = y_train[perm]

            batch_losses = []
            for start in range(0, n_samples, batch_size):
                xb = X_shuf[start : start + batch_size]
                yb = y_shuf[start : start + batch_size]
                bsz = xb.shape[0]

                # Forward pass
                probs, cache = self.forward(xb)

                # Cross-entropy loss + L2 penalty
                correct_logprobs = -np.log(np.clip(probs[np.arange(bsz), yb], 1e-9, 1.0))
                data_loss = float(np.mean(correct_logprobs))
                reg_loss = 0.5 * l2_reg * float(
                    np.sum(self.W1 ** 2) + np.sum(self.W2 ** 2) + np.sum(self.W3 ** 2)
                )
                batch_losses.append(data_loss + reg_loss)

                # Analytical Backpropagation
                dz3 = probs.copy()
                dz3[np.arange(bsz), yb] -= 1.0
                dz3 /= bsz

                dW3 = cache["a2"].T @ dz3 + l2_reg * self.W3
                db3 = np.sum(dz3, axis=0, keepdims=True)

                da2 = dz3 @ self.W3.T
                dz2 = da2 * (cache["z2"] > 0).astype(np.float32)
                dW2 = cache["a1"].T @ dz2 + l2_reg * self.W2
                db2 = np.sum(dz2, axis=0, keepdims=True)

                da1 = dz2 @ self.W2.T
                dz1 = da1 * (cache["z1"] > 0).astype(np.float32)
                dW1 = cache["X"].T @ dz1 + l2_reg * self.W1
                db1 = np.sum(dz1, axis=0, keepdims=True)

                grads = [dW1, db1, dW2, db2, dW3, db3]

                # Adam parameter update
                step_t += 1
                for idx, (p, g) in enumerate(zip(params, grads)):
                    m_states[idx] = beta1 * m_states[idx] + (1.0 - beta1) * g
                    v_states[idx] = beta2 * v_states[idx] + (1.0 - beta2) * (g * g)
                    m_hat = m_states[idx] / (1.0 - beta1 ** step_t)
                    v_hat = v_states[idx] / (1.0 - beta2 ** step_t)
                    p -= lr * m_hat / (np.sqrt(v_hat) + eps)

            epoch_losses.append(round(float(np.mean(batch_losses)), 5))

        return epoch_losses

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probs, _ = self.forward(X)
        return probs

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.argmax(self.predict_proba(X), axis=1)


class TrainedLegalClausePipeline:
    """End-to-end wrapper combining LegalTfidfVectorizer + FromScratchNeuralClassifier."""

    def __init__(self, model_dir: str = "data"):
        self.model_dir = model_dir
        self.weights_path = os.path.join(model_dir, "trained_legal_nn.npz")
        self.metrics_path = os.path.join(model_dir, "training_metrics.json")
        self.vectorizer = LegalTfidfVectorizer(max_features=2500)
        self.classes: List[str] = []
        self.model: Optional[FromScratchNeuralClassifier] = None

    def is_trained(self) -> bool:
        return os.path.exists(self.weights_path) and os.path.exists(self.metrics_path)

    def train_from_dataset(self, dataset_path: str = "data/legal_clauses_dataset.json") -> dict:
        t0 = time.perf_counter()
        with open(dataset_path, "r", encoding="utf-8") as f:
            corpus = json.load(f)

        self.classes = corpus["metadata"]["classes"]
        label_to_id = {c: i for i, c in enumerate(self.classes)}

        train_texts = [item["text"] for item in corpus["train"]]
        y_train = np.array([label_to_id[item["label"]] for item in corpus["train"]], dtype=np.int64)

        test_texts = [item["text"] for item in corpus["test"]]
        y_test = np.array([label_to_id[item["label"]] for item in corpus["test"]], dtype=np.int64)

        self.vectorizer.fit(train_texts)
        X_train = self.vectorizer.transform(train_texts)
        X_test = self.vectorizer.transform(test_texts)

        self.model = FromScratchNeuralClassifier(
            input_dim=X_train.shape[1],
            num_classes=len(self.classes),
            hidden1=128,
            hidden2=64,
            seed=42,
        )
        loss_history = self.model.fit(X_train, y_train, epochs=45, batch_size=32, lr=0.003)

        # Evaluate on held-out Test Set
        y_pred = self.model.predict(X_test)
        test_acc = float(np.mean(y_pred == y_test))

        per_class_metrics = []
        f1_list = []
        for cid, cname in enumerate(self.classes):
            tp = int(np.sum((y_pred == cid) & (y_test == cid)))
            fp = int(np.sum((y_pred == cid) & (y_test != cid)))
            fn = int(np.sum((y_pred != cid) & (y_test == cid)))
            prec = tp / max(tp + fp, 1)
            rec = tp / max(tp + fn, 1)
            f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
            f1_list.append(f1)
            per_class_metrics.append({
                "class": cname,
                "precision": round(prec * 100, 2),
                "recall": round(rec * 100, 2),
                "f1_score": round(f1 * 100, 2),
                "support": int(np.sum(y_test == cid)),
            })

        train_time_s = round(time.perf_counter() - t0, 3)

        # Save weights and vocab
        os.makedirs(self.model_dir, exist_ok=True)
        vocab_terms = sorted(self.vectorizer.vocab.keys(), key=lambda k: self.vectorizer.vocab[k])
        np.savez_compressed(
            self.weights_path,
            W1=self.model.W1,
            b1=self.model.b1,
            W2=self.model.W2,
            b2=self.model.b2,
            W3=self.model.W3,
            b3=self.model.b3,
            idf=self.vectorizer.idf,
            vocab_terms=np.array(vocab_terms),
            classes=np.array(self.classes),
        )

        metrics = {
            "architecture": f"TF-IDF ({X_train.shape[1]} features) -> Dense(128, ReLU) -> Dense(64, ReLU) -> Softmax({len(self.classes)})",
            "optimizer": "Custom NumPy Adam (lr=0.003, L2=1e-4, 45 epochs)",
            "train_samples": int(len(train_texts)),
            "test_samples": int(len(test_texts)),
            "training_time_sec": train_time_s,
            "test_accuracy_pct": round(test_acc * 100, 2),
            "macro_f1_pct": round(float(np.mean(f1_list)) * 100, 2),
            "loss_history": loss_history,
            "per_class": per_class_metrics,
        }
        with open(self.metrics_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)

        return metrics

    def load(self) -> None:
        if not self.is_trained():
            self.train_from_dataset()
            return

        data = np.load(self.weights_path, allow_pickle=False)
        vocab_terms = data["vocab_terms"].tolist()
        self.vectorizer.vocab = {term: idx for idx, term in enumerate(vocab_terms)}
        self.vectorizer.idf = data["idf"]
        self.classes = data["classes"].tolist()

        self.model = FromScratchNeuralClassifier(
            input_dim=len(vocab_terms),
            num_classes=len(self.classes),
        )
        self.model.W1 = data["W1"]
        self.model.b1 = data["b1"]
        self.model.W2 = data["W2"]
        self.model.b2 = data["b2"]
        self.model.W3 = data["W3"]
        self.model.b3 = data["b3"]

    def classify_clause(self, text: str) -> Tuple[str, float]:
        if self.model is None:
            self.load()
        X = self.vectorizer.transform([text])
        probs = self.model.predict_proba(X)[0]  # type: ignore
        best_idx = int(np.argmax(probs))
        return self.classes[best_idx], round(float(probs[best_idx]), 4)


if __name__ == "__main__":
    pipeline = TrainedLegalClausePipeline()
    report = pipeline.train_from_dataset()
    print(f"Trained Custom Neural Network in {report['training_time_sec']}s!")
    print(f"Test Accuracy: {report['test_accuracy_pct']}% | Macro F1: {report['macro_f1_pct']}%")
    print(f"Initial Loss: {report['loss_history'][0]} -> Final Loss: {report['loss_history'][-1]}")
