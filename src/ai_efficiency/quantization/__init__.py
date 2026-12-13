"""Quantization tools for supported model formats and runtimes."""

from ai_efficiency.quantization.onnx_int8 import benchmark_pair, quantize_model

__all__ = ["benchmark_pair", "quantize_model"]
