from __future__ import annotations

import numpy as np
import onnx
import pytest
from onnx import TensorProto, helper, numpy_helper

from ai_efficiency.quantization.onnx_int8 import benchmark_pair, quantize_model


@pytest.fixture
def tiny_model(tmp_path):
    model_path = tmp_path / "linear.onnx"
    input_info = helper.make_tensor_value_info("features", TensorProto.FLOAT, [None, 4])
    output_info = helper.make_tensor_value_info("scores", TensorProto.FLOAT, [None, 3])
    weights = np.array(
        [
            [0.25, -0.5, 0.75],
            [1.0, 0.125, -0.25],
            [-0.75, 0.5, 0.375],
            [0.125, 0.25, -1.0],
        ],
        dtype=np.float32,
    )
    graph = helper.make_graph(
        [
            helper.make_node(
                "MatMul",
                ["features", "weights"],
                ["scores"],
            )
        ],
        "tiny-linear",
        [input_info],
        [output_info],
        initializer=[numpy_helper.from_array(weights, name="weights")],
    )
    model = helper.make_model(
        graph,
        opset_imports=[helper.make_opsetid("", 17)],
        ir_version=9,
    )
    onnx.save(model, model_path)
    return model_path


def _write_inputs(path):
    features = np.array(
        [[1.0, -2.0, 0.5, 3.0], [0.25, 1.5, -0.75, 2.0]],
        dtype=np.float32,
    )
    np.savez(path, features=features)
    return features


@pytest.mark.integration
def test_quantize_and_benchmark_pair(tiny_model, tmp_path):
    quantized_model = tmp_path / "linear-int8.onnx"
    quantize_model(tiny_model, quantized_model)
    input_file = tmp_path / "inputs.npz"
    _write_inputs(input_file)

    report = benchmark_pair(
        tiny_model,
        quantized_model,
        input_file,
        warmup_runs=1,
        iterations=3,
    )

    assert report["schema_version"] == 1
    assert report["execution_provider"] == "CPUExecutionProvider"
    assert report["baseline"]["model_size_bytes"] == tiny_model.stat().st_size
    assert report["quantized"]["model_size_bytes"] == quantized_model.stat().st_size
    assert report["baseline"]["rss_after_warmup_bytes"] > 0
    assert report["quantized"]["rss_after_warmup_bytes"] > 0
    assert report["baseline"]["p50_latency_ms"] > 0
    assert report["quantized"]["throughput_inferences_per_second"] > 0
    assert report["output_drift"]["max_absolute_error"] < 0.02
    assert report["output_drift"]["cosine_similarity"] > 0.9999
    assert report["environment"]["onnxruntime"]
    assert report["environment"]["machine"]


def test_quantize_rejects_missing_input_and_existing_output(tiny_model, tmp_path):
    with pytest.raises(FileNotFoundError):
        quantize_model(tmp_path / "missing.onnx", tmp_path / "output.onnx")

    existing = tmp_path / "existing.onnx"
    existing.write_bytes(b"keep")
    with pytest.raises(FileExistsError):
        quantize_model(tiny_model, existing)
    assert existing.read_bytes() == b"keep"


def test_quantize_rejects_same_input_and_output(tiny_model):
    with pytest.raises(ValueError, match="different"):
        quantize_model(tiny_model, tiny_model)


def test_benchmark_rejects_invalid_run_counts(tiny_model, tmp_path):
    quantized_model = tmp_path / "linear-int8.onnx"
    quantize_model(tiny_model, quantized_model)
    input_file = tmp_path / "inputs.npz"
    _write_inputs(input_file)

    with pytest.raises(ValueError, match="iterations"):
        benchmark_pair(
            tiny_model,
            quantized_model,
            input_file,
            iterations=0,
        )


def test_benchmark_rejects_mismatched_input_archive(tiny_model, tmp_path):
    quantized_model = tmp_path / "linear-int8.onnx"
    quantize_model(tiny_model, quantized_model)
    input_file = tmp_path / "inputs.npz"
    np.savez(input_file, wrong_name=np.ones((1, 4), dtype=np.float32))

    with pytest.raises(RuntimeError, match="missing inputs"):
        benchmark_pair(
            tiny_model,
            quantized_model,
            input_file,
            warmup_runs=0,
            iterations=1,
        )
