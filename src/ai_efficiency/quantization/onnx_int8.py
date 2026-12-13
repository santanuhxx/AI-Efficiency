"""Dynamic INT8 quantization and paired CPU benchmarking for ONNX models."""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import onnx
import onnxruntime as ort
import psutil
from onnxruntime.quantization import QuantType, quantize_dynamic


@dataclass(frozen=True)
class ModelMeasurement:
    model_size_bytes: int
    rss_after_warmup_bytes: int
    mean_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    throughput_inferences_per_second: float


@dataclass(frozen=True)
class OutputDrift:
    max_absolute_error: float
    mean_absolute_error: float
    cosine_similarity: float


def quantize_model(input_model: str | Path, output_model: str | Path) -> Path:
    """Write a dynamic signed-INT8 ONNX model without modifying the source."""
    source = Path(input_model)
    destination = Path(output_model)
    if not source.is_file():
        raise FileNotFoundError(f"Input ONNX model does not exist: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output model paths must be different.")
    if not destination.parent.is_dir():
        raise FileNotFoundError(
            f"Output directory does not exist: {destination.parent}"
        )
    if destination.exists():
        raise FileExistsError(f"Output model already exists: {destination}")

    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    os.close(descriptor)
    temporary = Path(temporary_name)
    try:
        quantize_dynamic(
            model_input=str(source),
            model_output=str(temporary),
            weight_type=QuantType.QInt8,
        )
        if not temporary.is_file() or temporary.stat().st_size == 0:
            raise RuntimeError("Quantization did not produce a non-empty model.")
        os.link(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


def benchmark_pair(
    baseline_model: str | Path,
    quantized_model: str | Path,
    inputs_file: str | Path,
    *,
    warmup_runs: int = 10,
    iterations: int = 100,
) -> dict[str, Any]:
    """Benchmark two ONNX models in isolated CPU processes and compare outputs.

    The NPZ file must contain one array for every model input, keyed by its ONNX
    input name. Each timed inference uses that same set of arrays.
    """
    baseline = Path(baseline_model)
    quantized = Path(quantized_model)
    inputs = Path(inputs_file)
    if not baseline.is_file():
        raise FileNotFoundError(f"Baseline model does not exist: {baseline}")
    if not quantized.is_file():
        raise FileNotFoundError(f"Quantized model does not exist: {quantized}")
    if baseline.resolve() == quantized.resolve():
        raise ValueError("Baseline and quantized model paths must be different.")
    if not inputs.is_file():
        raise FileNotFoundError(f"Input archive does not exist: {inputs}")
    if warmup_runs < 0:
        raise ValueError("warmup_runs must be non-negative.")
    if iterations <= 0:
        raise ValueError("iterations must be greater than zero.")

    baseline_result = _run_worker(
        "_measure",
        baseline,
        inputs,
        warmup_runs=warmup_runs,
        iterations=iterations,
    )
    quantized_result = _run_worker(
        "_measure",
        quantized,
        inputs,
        warmup_runs=warmup_runs,
        iterations=iterations,
    )
    output_drift = _run_worker(
        "_compare",
        baseline,
        inputs,
        other_model=quantized,
    )
    return {
        "schema_version": 1,
        "environment": _environment(),
        "execution_provider": "CPUExecutionProvider",
        "warmup_runs": warmup_runs,
        "iterations": iterations,
        "baseline": baseline_result,
        "quantized": quantized_result,
        "output_drift": output_drift,
    }


def _environment() -> dict[str, Any]:
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_model": _cpu_model(),
        "physical_cpu_count": psutil.cpu_count(logical=False),
        "logical_cpu_count": psutil.cpu_count(logical=True),
        "numpy": np.__version__,
        "onnx": onnx.__version__,
        "onnxruntime": ort.__version__,
    }


def _cpu_model() -> str | None:
    processor = platform.processor()
    if processor:
        return processor
    cpu_info = Path("/proc/cpuinfo")
    if not cpu_info.is_file():
        return None
    for line in cpu_info.read_text(errors="replace").splitlines():
        key, separator, value = line.partition(":")
        if separator and key.strip().lower() in {"model name", "hardware"}:
            return value.strip() or None
    return None


def _run_worker(
    operation: str,
    model: Path,
    inputs: Path,
    *,
    warmup_runs: int = 0,
    iterations: int = 1,
    other_model: Path | None = None,
) -> dict[str, Any]:
    source_root = str(Path(__file__).resolve().parents[2])
    environment = os.environ.copy()
    existing_pythonpath = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = os.pathsep.join(
        path for path in (source_root, existing_pythonpath) if path
    )
    command = [
        sys.executable,
        "-m",
        "ai_efficiency.quantization.onnx_int8",
        operation,
        str(model),
        str(inputs),
    ]
    if operation == "_measure":
        command.extend(
            ["--warmup-runs", str(warmup_runs), "--iterations", str(iterations)]
        )
    elif other_model is not None:
        command.append(str(other_model))

    completed = subprocess.run(
        command,
        capture_output=True,
        check=False,
        text=True,
        env=environment,
    )
    if completed.returncode != 0:
        details = completed.stderr.strip() or "Worker exited without an error message."
        raise RuntimeError(f"Benchmark worker failed for {model}:\n{details}")
    try:
        result = json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"Benchmark worker returned invalid JSON for {model}."
        ) from error
    if not isinstance(result, dict):
        raise RuntimeError(f"Benchmark worker returned an invalid result for {model}.")
    return result


def _load_inputs(
    session: ort.InferenceSession, inputs_file: Path
) -> dict[str, np.ndarray]:
    input_names = {model_input.name for model_input in session.get_inputs()}
    with np.load(inputs_file, allow_pickle=False) as archive:
        archive_names = set(archive.files)
        missing = input_names - archive_names
        extra = archive_names - input_names
        if missing or extra:
            details = []
            if missing:
                details.append(f"missing inputs: {', '.join(sorted(missing))}")
            if extra:
                details.append(f"unexpected arrays: {', '.join(sorted(extra))}")
            raise ValueError(
                "Input archive does not match model inputs ("
                + "; ".join(details)
                + ")."
            )
        return {name: np.array(archive[name], copy=True) for name in input_names}


def _measure_model(
    model_path: Path,
    inputs_file: Path,
    warmup_runs: int,
    iterations: int,
) -> dict[str, Any]:
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    feed = _load_inputs(session, inputs_file)
    for _ in range(warmup_runs):
        session.run(None, feed)

    rss_after_warmup = psutil.Process().memory_info().rss
    latencies_seconds: list[float] = []
    elapsed_start = time.perf_counter()
    for _ in range(iterations):
        inference_start = time.perf_counter()
        session.run(None, feed)
        latencies_seconds.append(time.perf_counter() - inference_start)
    elapsed = time.perf_counter() - elapsed_start

    latencies_ms = np.asarray(latencies_seconds, dtype=np.float64) * 1000
    return asdict(
        ModelMeasurement(
            model_size_bytes=model_path.stat().st_size,
            rss_after_warmup_bytes=rss_after_warmup,
            mean_latency_ms=float(np.mean(latencies_ms)),
            p50_latency_ms=float(np.percentile(latencies_ms, 50)),
            p95_latency_ms=float(np.percentile(latencies_ms, 95)),
            throughput_inferences_per_second=iterations / elapsed,
        )
    )


def _compare_outputs(
    baseline_path: Path,
    inputs_file: Path,
    quantized_path: Path,
) -> dict[str, float]:
    baseline_session = ort.InferenceSession(
        str(baseline_path), providers=["CPUExecutionProvider"]
    )
    quantized_session = ort.InferenceSession(
        str(quantized_path), providers=["CPUExecutionProvider"]
    )
    baseline_outputs = baseline_session.run(
        None, _load_inputs(baseline_session, inputs_file)
    )
    quantized_outputs = quantized_session.run(
        None, _load_inputs(quantized_session, inputs_file)
    )
    if len(baseline_outputs) != len(quantized_outputs):
        raise ValueError(
            "Baseline and quantized models return different output counts."
        )

    max_error = 0.0
    absolute_error_sum = 0.0
    element_count = 0
    dot_product = 0.0
    baseline_norm_squared = 0.0
    quantized_norm_squared = 0.0
    for index, (baseline_output, quantized_output) in enumerate(
        zip(baseline_outputs, quantized_outputs, strict=True)
    ):
        baseline_array = np.asarray(baseline_output)
        quantized_array = np.asarray(quantized_output)
        if baseline_array.shape != quantized_array.shape:
            raise ValueError(
                f"Output {index} shapes differ: {baseline_array.shape} vs "
                f"{quantized_array.shape}."
            )
        if not np.issubdtype(baseline_array.dtype, np.number) or not np.issubdtype(
            quantized_array.dtype, np.number
        ):
            raise ValueError(
                f"Output {index} is not numeric; drift cannot be measured."
            )
        baseline_flat = baseline_array.astype(np.float64, copy=False).ravel()
        quantized_flat = quantized_array.astype(np.float64, copy=False).ravel()
        if (
            not np.isfinite(baseline_flat).all()
            or not np.isfinite(quantized_flat).all()
        ):
            raise ValueError(f"Output {index} contains non-finite values.")
        errors = np.abs(baseline_flat - quantized_flat)
        if errors.size:
            max_error = max(max_error, float(np.max(errors)))
        absolute_error_sum += float(np.sum(errors))
        element_count += errors.size
        dot_product += float(np.dot(baseline_flat, quantized_flat))
        baseline_norm_squared += float(np.dot(baseline_flat, baseline_flat))
        quantized_norm_squared += float(np.dot(quantized_flat, quantized_flat))

    if element_count == 0:
        raise ValueError("Model outputs are empty; drift cannot be measured.")
    norm_product = math.sqrt(baseline_norm_squared * quantized_norm_squared)
    if norm_product == 0:
        cosine_similarity = 1.0 if max_error == 0 else 0.0
    else:
        cosine_similarity = dot_product / norm_product
    return asdict(
        OutputDrift(
            max_absolute_error=max_error,
            mean_absolute_error=absolute_error_sum / element_count,
            cosine_similarity=cosine_similarity,
        )
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-efficiency")
    commands = parser.add_subparsers(dest="command", required=True)

    quantize_parser = commands.add_parser(
        "quantize", help="Create a dynamic signed-INT8 ONNX model."
    )
    quantize_parser.add_argument("input_model", type=Path)
    quantize_parser.add_argument("output_model", type=Path)

    benchmark_parser = commands.add_parser(
        "benchmark", help="Compare original and quantized ONNX models on CPU."
    )
    benchmark_parser.add_argument("baseline_model", type=Path)
    benchmark_parser.add_argument("quantized_model", type=Path)
    benchmark_parser.add_argument(
        "inputs_file",
        type=Path,
        help="NPZ archive with one array per ONNX input, keyed by input name.",
    )
    benchmark_parser.add_argument("--warmup-runs", type=int, default=10)
    benchmark_parser.add_argument("--iterations", type=int, default=100)

    measure_parser = commands.add_parser("_measure", help=argparse.SUPPRESS)
    measure_parser.add_argument("model", type=Path)
    measure_parser.add_argument("inputs_file", type=Path)
    measure_parser.add_argument("--warmup-runs", type=int, required=True)
    measure_parser.add_argument("--iterations", type=int, required=True)

    compare_parser = commands.add_parser("_compare", help=argparse.SUPPRESS)
    compare_parser.add_argument("model", type=Path)
    compare_parser.add_argument("inputs_file", type=Path)
    compare_parser.add_argument("other_model", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "quantize":
        print(quantize_model(args.input_model, args.output_model))
    elif args.command == "benchmark":
        report = benchmark_pair(
            args.baseline_model,
            args.quantized_model,
            args.inputs_file,
            warmup_runs=args.warmup_runs,
            iterations=args.iterations,
        )
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.command == "_measure":
        if args.warmup_runs < 0 or args.iterations <= 0:
            parser.error(
                "warmup-runs must be non-negative and iterations must be positive."
            )
        print(
            json.dumps(
                _measure_model(
                    args.model,
                    args.inputs_file,
                    args.warmup_runs,
                    args.iterations,
                )
            )
        )
    elif args.command == "_compare":
        print(
            json.dumps(_compare_outputs(args.model, args.inputs_file, args.other_model))
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
