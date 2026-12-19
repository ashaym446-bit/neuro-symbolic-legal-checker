"""
Neural Contract Extractor Entrypoint.
Routes all contract natural-language compilation to our 100% from-scratch
Trained NumPy Neural Network & Domain Grammar Compiler (core/custom_translator.py).
Zero Gemini / OpenAI / external LLM API dependencies.
"""

from core.custom_translator import CustomLegalTranslator

NeuralContractExtractor = CustomLegalTranslator

__all__ = ["NeuralContractExtractor", "CustomLegalTranslator"]
