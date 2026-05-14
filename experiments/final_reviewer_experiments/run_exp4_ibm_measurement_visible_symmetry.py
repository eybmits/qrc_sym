from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import platform
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any, Iterable, Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import datasets as cross
import ehor_factorial_features as ehor
import qrc_experiment_utils as rev
import run_exp4_measurement_visible_symmetry as exp4_sim
import statistics_utils as stats


ALIGNED_MODEL = "hardware_aligned_observable_assignment_qrc"
SCRAMBLED_MODEL = "hardware_scrambled_observable_assignment_qrc"
CYCLIC_MODEL = "hardware_cyclic_shifted_observable_assignment_qrc"
DEFAULT_SUBDIR = "hardware_ibm_advection_k6_train12_val6_test12_256"


@dataclass(frozen=True)
class ObservableEntry:
    name: str
    basis: str
    kind: str
    site: int
    feature_index: int
    context_index: int
    context_member: int
    group_id: int = -1


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_default(obj: Any) -> Any:
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, Path):
        return str(obj)
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return str(obj)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=json_default))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def safe_package_version(name: str) -> str:
    try:
        return importlib_metadata.version(name)
    except importlib_metadata.PackageNotFoundError:
        return "not-installed"


def package_versions() -> dict[str, Any]:
    return {
        "created_utc": utc_now(),
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": safe_package_version("numpy"),
        "pandas": safe_package_version("pandas"),
        "scipy": safe_package_version("scipy"),
        "matplotlib": safe_package_version("matplotlib"),
        "qiskit": safe_package_version("qiskit"),
        "qiskit_ibm_runtime": safe_package_version("qiskit-ibm-runtime"),
    }


def cfg_for_args(args: argparse.Namespace) -> Any:
    return rev.make_base_args(
        int(args.K),
        [int(args.train_size)],
        int(args.n_val),
        int(args.n_test),
        int(args.batch_size),
    )


def build_dataset(args: argparse.Namespace) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    display, k, maker = cross.DATASETS[str(args.dataset)]
    if int(k) != int(args.K):
        raise ValueError(f"dataset {args.dataset} has K={k}, not K={args.K}")
    total = int(args.train_size) + int(args.n_val) + int(args.n_test)
    X_raw, Y_raw, meta = maker(total)
    X, Y, norm = cross.normalize_xy(X_raw[:total], Y_raw[:total], int(args.train_size))
    payload = {
        "dataset_key": str(args.dataset),
        "dataset": display,
        "K": int(k),
        "train_size": int(args.train_size),
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "total_samples": int(total),
        "generator": str(meta.get("generator", "")),
        "normalization_mean": float(norm["mean"]),
        "normalization_std": float(norm["std"]),
    }
    return X, Y, payload


def qfm_for_args(args: argparse.Namespace) -> ehor.DecoupledEHQFM:
    cfg = cfg_for_args(args)
    return ehor.DecoupledEHQFM(
        int(args.K),
        cfg.patch_offsets,
        depth=cfg.ham_depth,
        seed=int(args.seed) + int(args.qrc_seed_offset),
        encoding_tied=True,
        hamiltonian_tied=True,
        observable_orbits=True,
    )


def build_observable_entries(K: int) -> list[ObservableEntry]:
    site_entries: list[ObservableEntry] = []
    for site in range(K):
        specs = rev.spec_for_site(K, site, "rich_context")
        for j, spec in enumerate(specs, start=1):
            site_entries.append(
                ObservableEntry(
                    name=f"site{site}_feature{j}_{spec.name}",
                    basis=spec.basis,
                    kind="site",
                    site=site,
                    feature_index=j,
                    context_index=-1,
                    context_member=-1,
                )
            )

    ctx_specs = rev.context_specs(K)
    if len(ctx_specs) % K != 0:
        raise AssertionError("context spec count is not divisible by K")
    context_entries: list[ObservableEntry] = []
    for context_index in range(len(ctx_specs) // K):
        start = context_index * K
        for member, spec in enumerate(ctx_specs[start : start + K]):
            context_entries.append(
                ObservableEntry(
                    name=f"context{context_index}_member{member}_{spec.name}",
                    basis=spec.basis,
                    kind="context",
                    site=-1,
                    feature_index=-1,
                    context_index=context_index,
                    context_member=member,
                )
            )
    return site_entries + context_entries


def assign_measurement_groups(entries: list[ObservableEntry]) -> tuple[list[ObservableEntry], list[dict[str, Any]]]:
    specs = [rev.PauliSpec(e.name, e.basis, e.kind) for e in entries]
    groups = rev.greedy_measurement_groups(specs)
    name_to_group: dict[str, int] = {}
    for group_id, group in enumerate(groups):
        for name in group["observables"]:
            name_to_group[str(name)] = int(group_id)
    assigned = [
        ObservableEntry(
            name=e.name,
            basis=e.basis,
            kind=e.kind,
            site=e.site,
            feature_index=e.feature_index,
            context_index=e.context_index,
            context_member=e.context_member,
            group_id=name_to_group[e.name],
        )
        for e in entries
    ]
    group_payload = []
    for group_id, group in enumerate(groups):
        group_payload.append(
            {
                "group_id": int(group_id),
                "basis": str(group["basis"]),
                "observable_count": int(len(group["observables"])),
                "observables": list(group["observables"]),
            }
        )
    return assigned, group_payload


def observable_table(entries: Sequence[ObservableEntry]) -> pd.DataFrame:
    return pd.DataFrame([e.__dict__ for e in entries]).sort_values(["group_id", "name"])


def build_measurement_plan(args: argparse.Namespace, out_dir: Path) -> dict[str, Any]:
    qfm = qfm_for_args(args)
    n_site = len(qfm.site_obs[0])
    n_ctx = len(qfm.ctx_groups)
    entries, groups = assign_measurement_groups(build_observable_entries(int(args.K)))
    if int(qfm.feature_dim) != 1 + n_site + n_ctx:
        raise AssertionError("feature dimension mismatch")
    if len(entries) != int(args.K) * n_site + int(args.K) * n_ctx:
        raise AssertionError("observable entry count mismatch")
    circuit_rows = []
    circuit_index = 0
    total_samples = int(args.train_size) + int(args.n_val) + int(args.n_test)
    for sample_index in range(total_samples):
        for group in groups:
            circuit_rows.append(
                {
                    "global_circuit_index": int(circuit_index),
                    "sample_index": int(sample_index),
                    "group_id": int(group["group_id"]),
                    "basis": str(group["basis"]),
                    "observable_count": int(group["observable_count"]),
                }
            )
            circuit_index += 1

    resource = rev.resource_estimate(int(args.K), "rich_context", shots_per_group=int(args.shots))
    payload = {
        "created_utc": utc_now(),
        "dataset": str(args.dataset),
        "K": int(args.K),
        "seed": int(args.seed),
        "qrc_seed_offset": int(args.qrc_seed_offset),
        "train_size": int(args.train_size),
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "total_samples": int(total_samples),
        "shots": int(args.shots),
        "n_scrambles": int(args.n_scrambles),
        "cyclic_shift": int(args.cyclic_shift),
        "feature_dim": int(qfm.feature_dim),
        "site_feature_count_without_bias": int(n_site),
        "context_feature_count": int(n_ctx),
        "observable_count_total": int(len(entries)),
        "measurement_group_count": int(len(groups)),
        "circuit_count": int(len(circuit_rows)),
        "expected_job_count_max300": int(math.ceil(len(circuit_rows) / 300)),
        "resource_estimate": resource,
        "groups": groups,
        "feature_tensor_schema": {
            "shape": ["sample", "site", "feature"],
            "feature_0": "bias",
            "site_features": "feature indices 1..site_feature_count_without_bias",
            "context_features": "remaining indices are orbit-averaged context expectations repeated across sites",
        },
    }
    write_json(out_dir / "measurement_plan.json", payload)
    observable_table(entries).to_csv(out_dir / "observable_feature_map.csv", index=False)
    pd.DataFrame(circuit_rows).to_csv(out_dir / "circuit_manifest.csv", index=False)
    return payload


def preflight_backend(args: argparse.Namespace) -> dict[str, Any]:
    from qiskit_ibm_runtime import QiskitRuntimeService

    service = QiskitRuntimeService(name=str(args.ibm_account))
    preferred = str(args.backend)
    candidates = [preferred, "ibm_marrakesh", "ibm_kingston", "ibm_fez"]
    seen: set[str] = set()
    backend = None
    checked = []
    for name in candidates:
        if name in seen:
            continue
        seen.add(name)
        try:
            b = service.backend(name)
            status = b.status()
            checked.append(
                {
                    "backend_name": name,
                    "operational": bool(getattr(status, "operational", False)),
                    "pending_jobs": int(getattr(status, "pending_jobs", -1)),
                    "status_msg": str(getattr(status, "status_msg", "")),
                    "num_qubits": int(getattr(b, "num_qubits", 0)),
                }
            )
            if backend is None and bool(getattr(status, "operational", False)) and int(getattr(b, "num_qubits", 0)) >= int(args.K):
                backend = b
        except Exception as exc:
            checked.append({"backend_name": name, "error": str(exc)})
    if backend is None:
        raise RuntimeError("no operational IBM backend with enough qubits is available")
    conf = backend.configuration()
    max_experiments = int(getattr(conf, "max_experiments", 300) or 300)
    max_shots = int(getattr(conf, "max_shots", 100000) or 100000)
    if int(args.shots) > max_shots:
        raise RuntimeError(f"requested shots={args.shots} exceeds backend max_shots={max_shots}")
    return {
        "created_utc": utc_now(),
        "account_label": str(args.ibm_account),
        "instance_note": "open-instance/free plan selected by saved Qiskit account if no explicit instance is stored",
        "selected_backend": backend.name,
        "preferred_backend": preferred,
        "checked_backends": checked,
        "backend_version": str(getattr(conf, "backend_version", "")),
        "basis_gates": list(getattr(conf, "basis_gates", []) or []),
        "coupling_map": list(getattr(conf, "coupling_map", []) or []),
        "max_experiments": max_experiments,
        "max_shots": max_shots,
        "memory": bool(getattr(conf, "memory", False)),
    }


def prepare(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    X, Y, data_meta = build_dataset(args)
    np.savez_compressed(out_dir / "input_data.npz", X=X, Y=Y)
    write_json(out_dir / "dataset_metadata.json", data_meta)
    write_json(out_dir / "package_versions.json", package_versions())
    measurement = build_measurement_plan(args, out_dir)
    plans = exp4_sim.make_scramble_plans(
        k=int(args.K),
        feature_dim=int(measurement["feature_dim"]),
        n_scrambles=int(args.n_scrambles),
        seed=int(args.scramble_seed),
    )
    write_json(out_dir / "hardware_scramble_plans.json", {str(k): v.tolist() for k, v in plans.items()})
    preflight = preflight_backend(args)
    preflight["measurement_plan_summary"] = {
        "circuit_count": int(measurement["circuit_count"]),
        "measurement_group_count": int(measurement["measurement_group_count"]),
        "shots": int(args.shots),
        "max_experiments": int(preflight["max_experiments"]),
        "expected_job_count": int(math.ceil(int(measurement["circuit_count"]) / int(preflight["max_experiments"]))),
    }
    write_json(out_dir / "hardware_preflight.json", preflight)
    write_hardware_readme(out_dir, stage="prepared")
    print(f"[exp4-hardware] prepared {out_dir}")
    print(f"[exp4-hardware] selected backend: {preflight['selected_backend']}")
    print(f"[exp4-hardware] circuits: {measurement['circuit_count']} in {preflight['measurement_plan_summary']['expected_job_count']} jobs")


def load_prepared_arrays(out_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    data = np.load(out_dir / "input_data.npz")
    return np.asarray(data["X"]), np.asarray(data["Y"])


def add_feature_map(qc: Any, x: np.ndarray, qfm: ehor.DecoupledEHQFM) -> None:
    patches = rev.base.make_local_patches(x[None, :], qfm.offsets)[0]
    for q in range(qfm.K):
        qc.ry(float(np.pi / 2), q)
    for depth_index in range(qfm.depth):
        for q in range(qfm.K):
            patch = patches[q]
            enc = 0 if qfm.encoding_tied else q
            qc.ry(float(patch @ qfm.Wy[depth_index, enc] + qfm.by[depth_index, enc]), q)
            qc.rz(float(patch @ qfm.Wz[depth_index, enc] + qfm.bz[depth_index, enc]), q)
            qc.rx(float(patch @ qfm.Wx[depth_index, enc] + qfm.bx[depth_index, enc]), q)
        for q in range(qfm.K):
            h = 0 if qfm.hamiltonian_tied else q
            qc.rx(float(qfm.hx[depth_index, h]), q)
            qc.ry(float(qfm.hy[depth_index, h]), q)
            qc.rz(float(qfm.hz[depth_index, h]), q)
        for q in range(qfm.K):
            h = 0 if qfm.hamiltonian_tied else q
            qc.rzz(float(qfm.J1[depth_index, h]), q, (q + 1) % qfm.K)
        for q in range(qfm.K):
            h = 0 if qfm.hamiltonian_tied else q
            qc.rzz(float(qfm.J2[depth_index, h]), q, (q + 2) % qfm.K)


def rotate_to_basis(qc: Any, basis: str) -> None:
    for q, char in enumerate(basis):
        if char == "X":
            qc.h(q)
        elif char == "Y":
            qc.sdg(q)
            qc.h(q)
        elif char in {"I", "Z"}:
            continue
        else:
            raise ValueError(f"invalid Pauli basis char: {char}")


def build_circuits(args: argparse.Namespace, out_dir: Path) -> list[Any]:
    from qiskit import QuantumCircuit

    X, _ = load_prepared_arrays(out_dir)
    circuit_manifest = pd.read_csv(out_dir / "circuit_manifest.csv")
    measurement = load_json(out_dir / "measurement_plan.json")
    groups = {int(g["group_id"]): str(g["basis"]) for g in measurement["groups"]}
    qfm = qfm_for_args(args)
    circuits = []
    for row in circuit_manifest.itertuples(index=False):
        sample_index = int(row.sample_index)
        group_id = int(row.group_id)
        qc = QuantumCircuit(int(args.K), int(args.K))
        add_feature_map(qc, X[sample_index], qfm)
        rotate_to_basis(qc, groups[group_id])
        qc.measure(range(int(args.K)), range(int(args.K)))
        qc.metadata = {
            "global_circuit_index": int(row.global_circuit_index),
            "sample_index": sample_index,
            "group_id": group_id,
            "basis": groups[group_id],
        }
        circuits.append(qc)
    return circuits


def op_counts(circuit: Any) -> dict[str, int]:
    try:
        return {str(k): int(v) for k, v in circuit.count_ops().items()}
    except Exception:
        return {}


def circuit_depth(circuit: Any) -> int:
    try:
        return int(circuit.depth())
    except Exception:
        return -1


def qubit_index(circuit: Any, qubit: Any) -> int:
    try:
        return int(circuit.find_bit(qubit).index)
    except Exception:
        return -1


def used_qubits_and_edges(circuits: Sequence[Any]) -> tuple[list[int], list[tuple[int, int]]]:
    qubits: set[int] = set()
    edges: set[tuple[int, int]] = set()
    for circuit in circuits[: min(30, len(circuits))]:
        for item in circuit.data:
            name = str(item.operation.name)
            qidx = [qubit_index(circuit, q) for q in item.qubits]
            qubits.update(q for q in qidx if q >= 0)
            if len(qidx) == 2 and name not in {"measure", "barrier"}:
                a, b = sorted(qidx)
                edges.add((int(a), int(b)))
    return sorted(qubits), sorted(edges)


def extract_layout(circuit: Any) -> dict[str, Any]:
    layout = getattr(circuit, "layout", None)
    payload: dict[str, Any] = {"repr": repr(layout)}
    for attr in ["initial_layout", "final_layout", "input_qubit_mapping"]:
        value = getattr(layout, attr, None)
        payload[attr] = repr(value)
    return payload


def safe_prop_value(props: Any, method: str, *args: Any) -> float | None:
    if props is None or not hasattr(props, method):
        return None
    try:
        value = getattr(props, method)(*args)
        if value is None:
            return None
        return float(value)
    except Exception:
        return None


def calibration_snapshot(backend: Any, used_qubits: Sequence[int], used_edges: Sequence[tuple[int, int]]) -> dict[str, Any]:
    props = backend.properties()
    qubits = []
    for q in used_qubits:
        qubits.append(
            {
                "qubit": int(q),
                "T1": safe_prop_value(props, "t1", int(q)),
                "T2": safe_prop_value(props, "t2", int(q)),
                "frequency": safe_prop_value(props, "frequency", int(q)),
                "readout_error": safe_prop_value(props, "readout_error", int(q)),
                "sx_error": safe_prop_value(props, "gate_error", "sx", [int(q)]),
                "x_error": safe_prop_value(props, "gate_error", "x", [int(q)]),
            }
        )
    gates = []
    for a, b in used_edges:
        gates.append(
            {
                "qubits": [int(a), int(b)],
                "cz_error": safe_prop_value(props, "gate_error", "cz", [int(a), int(b)]),
                "ecr_error": safe_prop_value(props, "gate_error", "ecr", [int(a), int(b)]),
                "cx_error": safe_prop_value(props, "gate_error", "cx", [int(a), int(b)]),
            }
        )
    return {
        "backend_name": backend.name,
        "captured_utc": utc_now(),
        "backend_last_update": getattr(props, "last_update_date", None),
        "selected_physical_qubits_in_transpiled_circuit": [int(q) for q in used_qubits],
        "used_two_qubit_edges_in_transpiled_sample": [[int(a), int(b)] for a, b in used_edges],
        "qubits": qubits,
        "two_qubit_gates": gates,
    }


def transpilation_metadata(
    backend: Any,
    original: Sequence[Any],
    transpiled: Sequence[Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    used_qubits, used_edges = used_qubits_and_edges(transpiled)
    sample = transpiled[0]
    return {
        "created_utc": utc_now(),
        "backend_name": backend.name,
        "optimization_level": int(args.optimization_level),
        "transpiler_seed": int(args.transpiler_seed),
        "n_original_circuits": int(len(original)),
        "n_transpiled_circuits": int(len(transpiled)),
        "original_depth_first_circuit": circuit_depth(original[0]),
        "transpiled_depth_first_circuit": circuit_depth(sample),
        "original_gate_counts_first_circuit": op_counts(original[0]),
        "transpiled_gate_counts_first_circuit": op_counts(sample),
        "transpiled_depth_min": int(min(circuit_depth(c) for c in transpiled)),
        "transpiled_depth_max": int(max(circuit_depth(c) for c in transpiled)),
        "transpiled_depth_mean": float(np.mean([circuit_depth(c) for c in transpiled])),
        "used_physical_qubits_in_sample": [int(q) for q in used_qubits],
        "used_two_qubit_edges_in_sample": [[int(a), int(b)] for a, b in used_edges],
        "layout_first_circuit": extract_layout(sample),
    }


def submit(args: argparse.Namespace) -> None:
    from qiskit import transpile
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

    out_dir = Path(args.out_dir)
    if not (out_dir / "measurement_plan.json").exists():
        prepare(args)
    preflight = load_json(out_dir / "hardware_preflight.json")
    service = QiskitRuntimeService(name=str(args.ibm_account))
    backend = service.backend(str(preflight["selected_backend"]))
    circuits = build_circuits(args, out_dir)
    max_experiments = int(preflight.get("max_experiments", 300) or 300)
    print(f"[exp4-hardware] transpiling {len(circuits)} circuits for {backend.name}", flush=True)
    t0 = time.time()
    transpiled = transpile(
        circuits,
        backend=backend,
        optimization_level=int(args.optimization_level),
        seed_transpiler=int(args.transpiler_seed),
    )
    write_json(out_dir / "transpilation_metadata.json", transpilation_metadata(backend, circuits, transpiled, args))
    used_qubits, used_edges = used_qubits_and_edges(transpiled)
    write_json(out_dir / "backend_calibration_snapshot.json", calibration_snapshot(backend, used_qubits, used_edges))
    conf = backend.configuration()
    write_json(
        out_dir / "backend_metadata.json",
        {
            "created_utc": utc_now(),
            "backend_name": backend.name,
            "backend_version": getattr(conf, "backend_version", ""),
            "basis_gates": list(getattr(conf, "basis_gates", []) or []),
            "coupling_map": list(getattr(conf, "coupling_map", []) or []),
            "max_experiments": int(getattr(conf, "max_experiments", 300) or 300),
            "max_shots": int(getattr(conf, "max_shots", 100000) or 100000),
            "status": repr(backend.status()),
            "transpile_elapsed_sec": time.time() - t0,
        },
    )

    sampler = SamplerV2(mode=backend)
    rows = []
    for job_index, start in enumerate(range(0, len(transpiled), max_experiments)):
        stop = min(start + max_experiments, len(transpiled))
        batch = transpiled[start:stop]
        print(f"[exp4-hardware] submitting job {job_index + 1}: circuits {start}..{stop - 1}", flush=True)
        job = sampler.run(batch, shots=int(args.shots))
        rows.append(
            {
                "job_index": int(job_index),
                "job_id": str(job.job_id()),
                "backend_name": backend.name,
                "account_label": str(args.ibm_account),
                "submitted_utc": utc_now(),
                "circuit_start": int(start),
                "circuit_stop_exclusive": int(stop),
                "n_circuits": int(stop - start),
                "shots": int(args.shots),
                "status_at_submit": str(job.status()),
            }
        )
    pd.DataFrame(rows).to_csv(out_dir / "job_manifest.csv", index=False)
    write_hardware_readme(out_dir, stage="submitted")
    print(f"[exp4-hardware] submitted {len(rows)} jobs; manifest: {out_dir / 'job_manifest.csv'}")


def get_counts_from_pub_result(pub_result: Any) -> dict[str, int]:
    data = pub_result.data
    keys = list(data.keys())
    if not keys:
        raise RuntimeError("sampler result contains no classical data")
    bitarray = getattr(data, str(keys[0]))
    counts = bitarray.get_counts()
    return {str(k): int(v) for k, v in counts.items()}


def job_done(status: Any) -> bool:
    text = str(status).lower()
    return "done" in text or "completed" in text


def job_failed(status: Any) -> bool:
    text = str(status).lower()
    return any(token in text for token in ["fail", "cancel", "error"])


def collect(args: argparse.Namespace) -> None:
    from qiskit_ibm_runtime import QiskitRuntimeService

    out_dir = Path(args.out_dir)
    manifest_path = out_dir / "job_manifest.csv"
    if not manifest_path.exists():
        raise FileNotFoundError(f"job manifest missing: {manifest_path}")
    manifest = pd.read_csv(manifest_path)
    service = QiskitRuntimeService(name=str(args.ibm_account))
    deadline = time.time() + float(args.timeout_sec)
    rows = manifest.to_dict("records")
    while True:
        all_done = True
        any_failed = False
        for row in rows:
            if str(row.get("completed_utc", "")) and str(row.get("status_final", "")):
                continue
            job = service.job(str(row["job_id"]))
            status = job.status()
            row["status_final"] = str(status)
            row["status_checked_utc"] = utc_now()
            if job_failed(status):
                any_failed = True
            if not job_done(status):
                all_done = False
        pd.DataFrame(rows).to_csv(manifest_path, index=False)
        if any_failed:
            raise RuntimeError("at least one IBM job failed or was cancelled; inspect job_manifest.csv")
        if all_done:
            break
        if not bool(args.wait):
            print("[exp4-hardware] jobs are still running; collection skipped without --wait")
            return
        if time.time() > deadline:
            print("[exp4-hardware] wait timeout reached; jobs still running")
            return
        time.sleep(float(args.poll_sec))

    circuit_manifest = pd.read_csv(out_dir / "circuit_manifest.csv")
    out_counts = out_dir / "counts.jsonl.gz"
    with gzip.open(out_counts, "wt") as f:
        for row in rows:
            job = service.job(str(row["job_id"]))
            result = job.result()
            start = int(row["circuit_start"])
            stop = int(row["circuit_stop_exclusive"])
            expected = stop - start
            if len(result) != expected:
                raise RuntimeError(f"job {row['job_id']} returned {len(result)} pubs, expected {expected}")
            for local_index, pub_result in enumerate(result):
                global_index = start + local_index
                cm = circuit_manifest.iloc[global_index]
                payload = {
                    "global_circuit_index": int(global_index),
                    "job_id": str(row["job_id"]),
                    "job_index": int(row["job_index"]),
                    "local_index": int(local_index),
                    "sample_index": int(cm["sample_index"]),
                    "group_id": int(cm["group_id"]),
                    "basis": str(cm["basis"]),
                    "counts": get_counts_from_pub_result(pub_result),
                    "metadata": getattr(pub_result, "metadata", {}),
                }
                f.write(json.dumps(payload, default=json_default) + "\n")
            row["completed_utc"] = utc_now()
            row["status_final"] = str(job.status())
    pd.DataFrame(rows).to_csv(manifest_path, index=False)
    write_json(out_dir / "collection_metadata.json", {"collected_utc": utc_now(), "counts_file": str(out_counts), "jobs": rows})
    write_hardware_readme(out_dir, stage="collected")
    print(f"[exp4-hardware] collected counts: {out_counts}")


def bit_value(bitstring: str, qubit: int, K: int) -> int:
    return 1 if bitstring[K - 1 - qubit] == "1" else 0


def expectation_from_counts(counts: dict[str, int], basis: str) -> float:
    K = len(basis)
    total = sum(int(v) for v in counts.values())
    if total <= 0:
        raise ValueError("empty counts")
    acc = 0.0
    active = [q for q, p in enumerate(basis) if p != "I"]
    for bitstring, n in counts.items():
        if len(bitstring) != K:
            bitstring = str(bitstring).zfill(K)
        parity = sum(bit_value(bitstring, q, K) for q in active) % 2
        acc += (1.0 if parity == 0 else -1.0) * int(n)
    return float(acc / total)


def build_expectation_tensor(out_dir: Path) -> tuple[np.ndarray, list[str], list[str]]:
    plan = load_json(out_dir / "measurement_plan.json")
    entries_df = pd.read_csv(out_dir / "observable_feature_map.csv")
    entries = entries_df.to_dict("records")
    names = [str(r["name"]) for r in entries]
    basis_by_name = {str(r["name"]): str(r["basis"]) for r in entries}
    group_to_names: dict[int, list[str]] = {}
    for group in plan["groups"]:
        group_to_names[int(group["group_id"])] = [str(v) for v in group["observables"]]
    total_samples = int(plan["total_samples"])
    expectations = np.full((total_samples, len(names)), np.nan, dtype=float)
    name_to_col = {name: i for i, name in enumerate(names)}
    counts_path = out_dir / "counts.jsonl.gz"
    if not counts_path.exists():
        raise FileNotFoundError(f"missing hardware counts: {counts_path}")
    with gzip.open(counts_path, "rt") as f:
        for line in f:
            row = json.loads(line)
            sample_index = int(row["sample_index"])
            group_id = int(row["group_id"])
            counts = {str(k): int(v) for k, v in row["counts"].items()}
            for name in group_to_names[group_id]:
                expectations[sample_index, name_to_col[name]] = expectation_from_counts(counts, basis_by_name[name])
    if not np.isfinite(expectations).all():
        missing = int(np.isnan(expectations).sum())
        raise RuntimeError(f"missing expectation values after collection: {missing}")
    if np.max(np.abs(expectations)) > 1.000001:
        raise RuntimeError("expectations outside [-1,1]")
    np.savez_compressed(
        out_dir / "raw_expectations.npz",
        expectations=expectations,
        observable_names=np.array(names, dtype=object),
        observable_basis=np.array([basis_by_name[n] for n in names], dtype=object),
    )
    return expectations, names, [basis_by_name[n] for n in names]


def build_feature_tensor(out_dir: Path) -> np.ndarray:
    plan = load_json(out_dir / "measurement_plan.json")
    entries_df = pd.read_csv(out_dir / "observable_feature_map.csv")
    expectations, names, _ = build_expectation_tensor(out_dir)
    name_to_col = {name: i for i, name in enumerate(names)}
    T = int(plan["total_samples"])
    K = int(plan["K"])
    feature_dim = int(plan["feature_dim"])
    F = np.ones((T, K, feature_dim), dtype=float)
    site_df = entries_df[entries_df["kind"] == "site"]
    for row in site_df.itertuples(index=False):
        F[:, int(row.site), int(row.feature_index)] = expectations[:, name_to_col[str(row.name)]]
    ctx_df = entries_df[entries_df["kind"] == "context"]
    site_feature_count = int(plan["site_feature_count_without_bias"])
    for ctx_idx, group in ctx_df.groupby("context_index"):
        cols = [name_to_col[str(v)] for v in group["name"].tolist()]
        values = expectations[:, cols].mean(axis=1)
        feature_index = 1 + site_feature_count + int(ctx_idx)
        F[:, :, feature_index] = values[:, None]
    if not np.isfinite(F).all():
        raise FloatingPointError("hardware feature tensor contains non-finite values")
    if np.max(np.abs(F)) > 1.000001:
        raise RuntimeError("hardware feature tensor outside [-1,1]")
    np.savez_compressed(out_dir / "feature_tensors.npz", aligned=F)
    return F


def cyclic_shift_features(features: np.ndarray, shift: int) -> np.ndarray:
    out = features.copy()
    out[:, :, 1:] = np.roll(out[:, :, 1:], int(shift), axis=1)
    return out


def fit_shared_nrmse(
    features: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    train_size: int,
    n_val: int,
    n_test: int,
) -> tuple[float, float]:
    tr = np.arange(int(train_size))
    val = np.arange(int(train_size), int(train_size) + int(n_val))
    test = np.arange(int(train_size) + int(n_val), int(train_size) + int(n_val) + int(n_test))
    alphas = np.logspace(-8, 4, 12)
    pred, alpha = rev.fit_shared_prediction(features, X, Y, tr, val, test, alphas)
    return float(rev.base.nrmse(pred, Y[test])), float(alpha)


def paired_scramble_stats(trials: pd.DataFrame) -> pd.DataFrame:
    aligned = trials[trials["model"] == ALIGNED_MODEL]["nrmse"].to_numpy()
    scrambled = trials[trials["model"] == SCRAMBLED_MODEL].sort_values("scramble_id")["nrmse"].to_numpy()
    if len(aligned) != 1 or len(scrambled) == 0:
        return pd.DataFrame()
    s = stats.paired_stats(scrambled, np.repeat(aligned[0], len(scrambled)), seed=20260514)
    out = pd.DataFrame(
        [
            {
                "dataset_key": trials["dataset_key"].iloc[0],
                "dataset": trials["dataset"].iloc[0],
                "K": int(trials["K"].iloc[0]),
                "seed": int(trials["seed"].iloc[0]),
                "train_size": int(trials["train_size"].iloc[0]),
                "shots": int(trials["shots"].iloc[0]),
                "baseline_model": SCRAMBLED_MODEL,
                "model": ALIGNED_MODEL,
                **s,
            }
        ]
    )
    out = stats.add_q_values(out)
    out = stats.add_robust_flag(out)
    out["gain_pct"] = out["relative_gain"].map(stats.format_pct)
    out["ci95_pct"] = out.apply(
        lambda r: f"[{stats.format_pct(r.relative_ci95_low)}, {stats.format_pct(r.relative_ci95_high)}]",
        axis=1,
    )
    return out


def plot_hardware_result(trials: pd.DataFrame, out_dir: Path) -> None:
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    order = [ALIGNED_MODEL, CYCLIC_MODEL, SCRAMBLED_MODEL]
    labels = {
        ALIGNED_MODEL: "aligned",
        CYCLIC_MODEL: "cyclic shift",
        SCRAMBLED_MODEL: "scrambled",
    }
    rows = []
    for model in order:
        sub = trials[trials["model"] == model]
        if sub.empty:
            continue
        rows.append((labels[model], float(sub["nrmse"].mean()), float(sub["nrmse"].std(ddof=1)) if len(sub) > 1 else 0.0))
    fig, ax = plt.subplots(figsize=(3.2, 2.1), dpi=300)
    colors = ["#0F6E56", "#5DCAA5", "#E24B4A"][: len(rows)]
    ax.bar([r[0] for r in rows], [r[1] for r in rows], yerr=[r[2] for r in rows], color=colors, capsize=3)
    ax.set_ylabel("test NRMSE")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout(pad=0.15)
    fig.savefig(plot_dir / "hardware_aligned_vs_scrambled.pdf", bbox_inches="tight", pad_inches=0.01)
    fig.savefig(plot_dir / "hardware_aligned_vs_scrambled.png", bbox_inches="tight", pad_inches=0.01, dpi=500)
    plt.close(fig)


def write_hardware_summary_tables(out_dir: Path, trials: pd.DataFrame) -> None:
    plan = load_json(out_dir / "measurement_plan.json")
    preflight = load_json(out_dir / "hardware_preflight.json")
    transpilation = load_json(out_dir / "transpilation_metadata.json")
    calibration = load_json(out_dir / "backend_calibration_snapshot.json")
    jobs = pd.read_csv(out_dir / "job_manifest.csv") if (out_dir / "job_manifest.csv").exists() else pd.DataFrame()
    paired = pd.read_csv(out_dir / "aligned_vs_scrambled.csv") if (out_dir / "aligned_vs_scrambled.csv").exists() else pd.DataFrame()
    cyclic = pd.read_csv(out_dir / "aligned_vs_cyclic_shifted.csv") if (out_dir / "aligned_vs_cyclic_shifted.csv").exists() else pd.DataFrame()

    aligned = float(trials[trials["model"] == ALIGNED_MODEL]["nrmse"].mean())
    cyclic_nrmse = float(trials[trials["model"] == CYCLIC_MODEL]["nrmse"].mean())
    scrambled = float(trials[trials["model"] == SCRAMBLED_MODEL]["nrmse"].mean())
    paired_row = paired.iloc[0].to_dict() if len(paired) else {}
    cyclic_row = cyclic.iloc[0].to_dict() if len(cyclic) else {}
    result = pd.DataFrame(
        [
            {
                "dataset_key": plan.get("dataset", "Advection_K6"),
                "backend_name": preflight.get("selected_backend", ""),
                "account_label": preflight.get("account_label", ""),
                "K": int(plan.get("K", 6)),
                "train_size": int(plan.get("train_size", 12)),
                "n_val": int(plan.get("n_val", 6)),
                "n_test": int(plan.get("n_test", 12)),
                "shots": int(plan.get("shots", 256)),
                "measurement_groups": int(plan.get("measurement_group_count", 13)),
                "circuit_count": int(plan.get("circuit_count", 390)),
                "job_count": int(len(jobs)),
                "aligned_nrmse": aligned,
                "cyclic_shifted_nrmse": cyclic_nrmse,
                "scrambled_mean_nrmse": scrambled,
                "aligned_gain_vs_scrambled": float(paired_row.get("relative_gain", np.nan)),
                "aligned_gain_vs_scrambled_pct": paired_row.get("gain_pct", ""),
                "aligned_vs_scrambled_ci95_pct": paired_row.get("ci95_pct", ""),
                "aligned_vs_scrambled_win_rate": float(paired_row.get("win_rate", np.nan)),
                "aligned_vs_scrambled_p_wilcoxon": float(paired_row.get("p_wilcoxon", np.nan)),
                "aligned_vs_scrambled_q_value": float(paired_row.get("q_value", np.nan)),
                "aligned_vs_scrambled_robust_positive": bool(paired_row.get("robust_positive", False)),
                "aligned_gain_vs_cyclic_shifted": float(cyclic_row.get("relative_gain", np.nan)),
                "claim_boundary": "mechanistic hardware validation, not hardware quantum advantage",
            }
        ]
    )
    result.to_csv(out_dir / "hardware_result_summary.csv", index=False)

    jobs_done = ""
    if len(jobs) and "status_final" in jobs.columns:
        jobs_done = ",".join(sorted(set(jobs["status_final"].astype(str))))
    provenance = pd.DataFrame(
        [
            {
                "backend_name": preflight.get("selected_backend", ""),
                "backend_version": preflight.get("backend_version", ""),
                "account_label": preflight.get("account_label", ""),
                "basis_gates": ";".join(map(str, preflight.get("basis_gates", []))),
                "max_experiments": int(preflight.get("max_experiments", 0)),
                "max_shots": int(preflight.get("max_shots", 0)),
                "jobs": int(len(jobs)),
                "job_statuses": jobs_done,
                "submitted_circuits": int(jobs["n_circuits"].sum()) if len(jobs) and "n_circuits" in jobs else int(plan.get("circuit_count", 0)),
                "shots": int(plan.get("shots", 0)),
                "transpiler_seed": int(transpilation.get("transpiler_seed", 0)),
                "optimization_level": int(transpilation.get("optimization_level", 0)),
                "transpiled_depth_min": int(transpilation.get("transpiled_depth_min", 0)),
                "transpiled_depth_max": int(transpilation.get("transpiled_depth_max", 0)),
                "transpiled_depth_mean": float(transpilation.get("transpiled_depth_mean", np.nan)),
                "transpiled_gate_counts_first_circuit": json.dumps(transpilation.get("transpiled_gate_counts_first_circuit", {}), sort_keys=True),
                "selected_physical_qubits": json.dumps(calibration.get("selected_physical_qubits_in_transpiled_circuit", [])),
                "used_two_qubit_edges": json.dumps(calibration.get("used_two_qubit_edges_in_transpiled_sample", [])),
                "backend_calibration_last_update": calibration.get("backend_last_update", ""),
                "calibration_qubit_count": len(calibration.get("qubits", [])),
                "calibration_two_qubit_gate_count": len(calibration.get("two_qubit_gates", [])),
                "raw_counts_file": "counts.jsonl.gz",
                "raw_expectations_file": "raw_expectations.npz",
                "feature_tensor_file": "feature_tensors.npz",
            }
        ]
    )
    provenance.to_csv(out_dir / "hardware_provenance_summary.csv", index=False)


def analyze(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    X, Y = load_prepared_arrays(out_dir)
    data_meta = load_json(out_dir / "dataset_metadata.json")
    plan = load_json(out_dir / "measurement_plan.json")
    F = build_feature_tensor(out_dir)
    scramble_payload = load_json(out_dir / "hardware_scramble_plans.json")
    scrambles = {int(k): np.asarray(v, dtype=int) for k, v in scramble_payload.items()}
    tensors: dict[str, np.ndarray] = {"aligned": F, "cyclic_shifted": cyclic_shift_features(F, int(args.cyclic_shift))}
    for scramble_id, scramble_plan in scrambles.items():
        tensors[f"scrambled_{scramble_id}"] = exp4_sim.apply_observable_scramble(F, scramble_plan)
    np.savez_compressed(out_dir / "feature_tensors.npz", **tensors)

    rows = []
    aligned_nrmse, aligned_alpha = fit_shared_nrmse(F, X, Y, int(args.train_size), int(args.n_val), int(args.n_test))
    base_row = {
        "dataset_key": str(args.dataset),
        "dataset": str(data_meta["dataset"]),
        "K": int(args.K),
        "seed": int(args.seed),
        "train_size": int(args.train_size),
        "n_val": int(args.n_val),
        "n_test": int(args.n_test),
        "shots": int(args.shots),
        "feature_dim": int(plan["feature_dim"]),
        "readout_params": int(plan["feature_dim"]),
        "measurement_groups": int(plan["measurement_group_count"]),
        "circuit_count": int(plan["circuit_count"]),
        "backend_name": str(load_json(out_dir / "hardware_preflight.json")["selected_backend"]),
    }
    rows.append({**base_row, "model": ALIGNED_MODEL, "scramble_id": -1, "cyclic_shift": 0, "nrmse": aligned_nrmse, "alpha": aligned_alpha})
    cyclic_nrmse, cyclic_alpha = fit_shared_nrmse(
        tensors["cyclic_shifted"], X, Y, int(args.train_size), int(args.n_val), int(args.n_test)
    )
    rows.append(
        {
            **base_row,
            "model": CYCLIC_MODEL,
            "scramble_id": -1,
            "cyclic_shift": int(args.cyclic_shift),
            "nrmse": cyclic_nrmse,
            "alpha": cyclic_alpha,
        }
    )
    for scramble_id in sorted(scrambles):
        nrmse, alpha = fit_shared_nrmse(
            tensors[f"scrambled_{scramble_id}"], X, Y, int(args.train_size), int(args.n_val), int(args.n_test)
        )
        rows.append(
            {
                **base_row,
                "model": SCRAMBLED_MODEL,
                "scramble_id": int(scramble_id),
                "cyclic_shift": 0,
                "nrmse": nrmse,
                "alpha": alpha,
            }
        )
    trials = pd.DataFrame(rows)
    trials.to_csv(out_dir / "hardware_trials.csv", index=False)
    paired = paired_scramble_stats(trials)
    paired.to_csv(out_dir / "aligned_vs_scrambled.csv", index=False)
    per_scramble = trials[trials["model"] == SCRAMBLED_MODEL].copy()
    per_scramble["aligned_nrmse"] = float(aligned_nrmse)
    per_scramble["relative_gain_aligned_vs_scrambled"] = (per_scramble["nrmse"] - aligned_nrmse) / per_scramble["nrmse"].abs()
    per_scramble.to_csv(out_dir / "per_scramble.csv", index=False)
    cyclic = pd.DataFrame(
        [
            {
                **base_row,
                "baseline_model": CYCLIC_MODEL,
                "model": ALIGNED_MODEL,
                "cyclic_shift": int(args.cyclic_shift),
                "baseline_nrmse": float(cyclic_nrmse),
                "model_nrmse": float(aligned_nrmse),
                "relative_gain": float((cyclic_nrmse - aligned_nrmse) / max(abs(cyclic_nrmse), 1e-12)),
            }
        ]
    )
    cyclic.to_csv(out_dir / "aligned_vs_cyclic_shifted.csv", index=False)
    plot_hardware_result(trials, out_dir)
    write_hardware_summary_tables(out_dir, trials)
    write_hardware_readme(out_dir, stage="analyzed")
    print(f"[exp4-hardware] analyzed hardware features: {out_dir / 'hardware_trials.csv'}")


def write_hardware_readme(out_dir: Path, stage: str) -> None:
    rel = out_dir.name
    plan = load_json(out_dir / "measurement_plan.json") if (out_dir / "measurement_plan.json").exists() else {}
    preflight = load_json(out_dir / "hardware_preflight.json") if (out_dir / "hardware_preflight.json").exists() else {}
    trials_path = out_dir / "hardware_trials.csv"
    paired_path = out_dir / "aligned_vs_scrambled.csv"
    cyclic_path = out_dir / "aligned_vs_cyclic_shifted.csv"
    result_lines: list[str] = []
    if trials_path.exists():
        trials = pd.read_csv(trials_path)
        aligned = trials[trials["model"] == ALIGNED_MODEL]["nrmse"].mean()
        cyclic = trials[trials["model"] == CYCLIC_MODEL]["nrmse"].mean()
        scrambled = trials[trials["model"] == SCRAMBLED_MODEL]["nrmse"].mean()
        result_lines.extend(
            [
                "## Hardware result\n\n",
                "| Assignment | Test NRMSE |\n",
                "|---|---:|\n",
                f"| aligned | {aligned:.6f} |\n",
                f"| cyclic shifted | {cyclic:.6f} |\n",
                f"| non-cyclic scrambled mean | {scrambled:.6f} |\n\n",
            ]
        )
    if paired_path.exists():
        paired = pd.read_csv(paired_path)
        if len(paired):
            row = paired.iloc[0]
            result_lines.extend(
                [
                    "Main paired comparison over the five fixed non-cyclic scrambles:\n\n",
                    "| Comparison | Relative gain | 95% CI | win rate | p | q | robust positive |\n",
                    "|---|---:|---:|---:|---:|---:|---|\n",
                    f"| aligned vs scrambled | {row['gain_pct']} | {row['ci95_pct']} | {float(row['win_rate']):.2f} | {float(row['p_wilcoxon']):.3g} | {float(row['q_value']):.3g} | {bool(row['robust_positive'])} |\n\n",
                ]
            )
    if cyclic_path.exists():
        cyclic = pd.read_csv(cyclic_path)
        if len(cyclic):
            row = cyclic.iloc[0]
            result_lines.append(
                f"Cyclic-shift sanity control: aligned vs cyclic-shifted relative gain is {100.0 * float(row['relative_gain']):+.2f}%. Cyclic shifts preserve the cyclic structure, so this is not expected to behave like the non-cyclic scrambled negative control.\n\n"
            )
    lines = [
        "# Experiment 4 IBM hardware pilot: measurement-visible symmetry\n\n",
        f"Current stage: `{stage}`.\n\n",
        "This folder is the real-hardware companion to the simulated Exp. 4 control. It executes one symmetric Full-QRC circuit family and measures the same Pauli-orbit pool once. The aligned, cyclic-shifted, and scrambled models are built offline from the same hardware counts and therefore share qubits, circuits, shots, Pauli strings, transpilation, and hardware noise.\n\n",
        "## Scope\n\n",
        f"- Dataset: `{plan.get('dataset', 'Advection_K6')}`.\n",
        f"- Qubits / sites: `K={plan.get('K', 6)}`.\n",
        f"- Split: train `{plan.get('train_size', 12)}`, validation `{plan.get('n_val', 6)}`, test `{plan.get('n_test', 12)}`.\n",
        f"- Shots per circuit: `{plan.get('shots', 256)}`.\n",
        f"- Measurement groups: `{plan.get('measurement_group_count', 13)}`.\n",
        f"- Circuits submitted: `{plan.get('circuit_count', 390)}`.\n",
        f"- IBM backend: `{preflight.get('selected_backend', 'ibm_marrakesh')}`.\n",
        f"- IBM account label: `{preflight.get('account_label', 'default-ibm-quantum-platform')}`.\n\n",
        *result_lines,
        "## Hardware provenance saved\n\n",
        "- `hardware_preflight.json`: IBM account label, backend choice, max shots/circuits, and circuit budget.\n",
        "- `backend_metadata.json`: backend configuration snapshot and coupling map at submit time.\n",
        "- `backend_calibration_snapshot.json`: selected qubits, T1/T2/frequency/readout error, and available two-qubit gate errors for used couplers.\n",
        "- `transpilation_metadata.json`: optimization level, transpiler seed, depth, gate counts, used physical qubits/edges, and layout representation.\n",
        "- `job_manifest.csv`: job ids, chunk boundaries, shots, backend, submit/check/complete timestamps.\n",
        "- `measurement_plan.json`, `observable_feature_map.csv`, `circuit_manifest.csv`: Pauli strings, groups, feature tensor mapping, and circuit-to-sample/group mapping.\n",
        "- `counts.jsonl.gz`: raw sampler counts, one JSON record per circuit.\n",
        "- `raw_expectations.npz`, `feature_tensors.npz`: expectation tensor and aligned/cyclic/scrambled feature tensors.\n\n",
        "No IBM token or credential file is written by this runner.\n\n",
        "## Commands\n\n",
        "```bash\n",
        f"python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py prepare --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/{rel} --dataset {plan.get('dataset', 'Advection_K6')} --K {plan.get('K', 6)} --seed 0 --train_size {plan.get('train_size', 12)} --n_val {plan.get('n_val', 6)} --n_test {plan.get('n_test', 12)} --batch_size 30 --shots {plan.get('shots', 256)} --n_scrambles 5 --cyclic_shift 1 --ibm_account {preflight.get('account_label', 'default-ibm-quantum-platform')} --backend {preflight.get('selected_backend', 'ibm_marrakesh')}\n",
        f"python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py submit --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/{rel} --dataset {plan.get('dataset', 'Advection_K6')} --K {plan.get('K', 6)} --seed 0 --train_size {plan.get('train_size', 12)} --n_val {plan.get('n_val', 6)} --n_test {plan.get('n_test', 12)} --batch_size 30 --shots {plan.get('shots', 256)} --n_scrambles 5 --cyclic_shift 1 --ibm_account {preflight.get('account_label', 'default-ibm-quantum-platform')} --backend {preflight.get('selected_backend', 'ibm_marrakesh')}\n",
        f"python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py collect --wait --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/{rel} --dataset {plan.get('dataset', 'Advection_K6')} --K {plan.get('K', 6)} --seed 0 --train_size {plan.get('train_size', 12)} --n_val {plan.get('n_val', 6)} --n_test {plan.get('n_test', 12)} --batch_size 30 --shots {plan.get('shots', 256)} --n_scrambles 5 --cyclic_shift 1 --ibm_account {preflight.get('account_label', 'default-ibm-quantum-platform')} --backend {preflight.get('selected_backend', 'ibm_marrakesh')}\n",
        f"python3 experiments/final_reviewer_experiments/run_exp4_ibm_measurement_visible_symmetry.py analyze --out_dir experiments/final_reviewer_experiments/exp4_measurement_visible_symmetry/{rel} --dataset {plan.get('dataset', 'Advection_K6')} --K {plan.get('K', 6)} --seed 0 --train_size {plan.get('train_size', 12)} --n_val {plan.get('n_val', 6)} --n_test {plan.get('n_test', 12)} --batch_size 30 --shots {plan.get('shots', 256)} --n_scrambles 5 --cyclic_shift 1 --ibm_account {preflight.get('account_label', 'default-ibm-quantum-platform')} --backend {preflight.get('selected_backend', 'ibm_marrakesh')}\n",
        "```\n\n",
        "## Claim boundary\n\n",
        "This is a mechanistic hardware validation of measurement-visible symmetry, not a hardware quantum-advantage claim. A performance gap between aligned and scrambled assignments cannot be attributed to feature count, measured Pauli pool, circuit depth, shot count, or hardware noise because those are identical by construction.\n",
    ]
    (out_dir / "README.md").write_text("".join(lines))


def run_all(args: argparse.Namespace) -> None:
    prepare(args)
    submit(args)
    collect(args)
    if (Path(args.out_dir) / "counts.jsonl.gz").exists():
        analyze(args)
    else:
        print("[exp4-hardware] jobs submitted but counts are not available yet; run collect --wait then analyze")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parent
    default_out = root / "exp4_measurement_visible_symmetry" / DEFAULT_SUBDIR
    parser = argparse.ArgumentParser(description="IBM hardware pilot for Exp. 4 measurement-visible symmetry.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--out_dir", default=str(default_out))
        p.add_argument("--dataset", default="Advection_K6", choices=sorted(cross.DATASETS.keys()))
        p.add_argument("--K", type=int, default=6)
        p.add_argument("--seed", type=int, default=0)
        p.add_argument("--train_size", type=int, default=12)
        p.add_argument("--n_val", type=int, default=6)
        p.add_argument("--n_test", type=int, default=12)
        p.add_argument("--batch_size", type=int, default=30)
        p.add_argument("--shots", type=int, default=256)
        p.add_argument("--n_scrambles", type=int, default=5)
        p.add_argument("--scramble_seed", type=int, default=20260514)
        p.add_argument("--qrc_seed_offset", type=int, default=11100)
        p.add_argument("--cyclic_shift", type=int, default=1)
        p.add_argument("--ibm_account", default="default-ibm-quantum-platform")
        p.add_argument("--backend", default="ibm_marrakesh")
        p.add_argument("--optimization_level", type=int, default=1)
        p.add_argument("--transpiler_seed", type=int, default=20260514)

    for name in ["prepare", "submit", "analyze", "all"]:
        add_common(sub.add_parser(name))
    collect_p = sub.add_parser("collect")
    add_common(collect_p)
    collect_p.add_argument("--wait", action="store_true")
    collect_p.add_argument("--timeout_sec", type=float, default=900.0)
    collect_p.add_argument("--poll_sec", type=float, default=30.0)

    args = parser.parse_args(argv)
    if args.command == "all":
        args.wait = True
        args.timeout_sec = 900.0
        args.poll_sec = 30.0
    return args


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    if args.command == "prepare":
        prepare(args)
    elif args.command == "submit":
        submit(args)
    elif args.command == "collect":
        collect(args)
    elif args.command == "analyze":
        analyze(args)
    elif args.command == "all":
        run_all(args)
    else:
        raise ValueError(args.command)


if __name__ == "__main__":
    main()
