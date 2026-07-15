#!/usr/bin/env python3
"""Prepare and verify the exact WeatherBench2 subset used by the paper.

The source is the public WeatherBench2 ERA5 64x32, six-hourly Zarr archive.
This script selects 2 m temperature and 500 hPa geopotential from
2015-01-01 00:00 through 2015-05-31 18:00 and writes the compact ``prepared.nc``
consumed by ``run_weatherbench_realdata_spin61.py``.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Sequence


SOURCE_URL = (
    "gs://weatherbench2/datasets/era5/"
    "1959-2023_01_10-6h-64x32_equiangular_conservative.zarr"
)
TIME_START = "2015-01-01T00:00:00"
TIME_END = "2015-05-31T18:00:00"
EXPECTED_SHA256 = "1885148589e452f199fc4fbc53c3e7fd9fc4d8065342f6e0c0219c65701b5e5c"
EXPECTED_SIZES = {"time": 604, "latitude": 32, "longitude": 64}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_coordinate_names(obj):
    rename: dict[str, str] = {}
    if "lat" in obj.coords and "latitude" not in obj.coords:
        rename["lat"] = "latitude"
    if "lon" in obj.coords and "longitude" not in obj.coords:
        rename["lon"] = "longitude"
    return obj.rename(rename) if rename else obj


def prepare_subset(source: str, output: Path) -> None:
    try:
        import xarray as xr
    except ImportError as exc:
        raise RuntimeError(
            "WeatherBench preparation requires xarray, zarr, gcsfs, dask, and scipy. "
            "Install the repository's WeatherBench requirements first."
        ) from exc

    source_ds = xr.open_zarr(source, storage_options={"token": "anon"})
    try:
        source_ds = normalize_coordinate_names(source_ds)
        window = source_ds.sel(time=slice(TIME_START, TIME_END))
        if "2m_temperature" not in window or "geopotential" not in window:
            raise KeyError(
                "source must contain '2m_temperature' and 'geopotential'"
            )

        t2m = normalize_coordinate_names(window["2m_temperature"])
        z500 = normalize_coordinate_names(window["geopotential"]).sel(level=500)
        prepared = xr.Dataset(
            {
                "t2m": t2m.transpose("time", "latitude", "longitude"),
                "z500": z500.transpose("time", "latitude", "longitude"),
            }
        )
        prepared = normalize_coordinate_names(prepared)

        actual_sizes = {name: int(prepared.sizes.get(name, -1)) for name in EXPECTED_SIZES}
        if actual_sizes != EXPECTED_SIZES:
            raise ValueError(
                f"unexpected prepared dimensions {actual_sizes}; expected {EXPECTED_SIZES}"
            )
        first_time = str(prepared.time.values[0])
        last_time = str(prepared.time.values[-1])
        if not first_time.startswith("2015-01-01T00:00:00"):
            raise ValueError(f"unexpected first time: {first_time}")
        if not last_time.startswith("2015-05-31T18:00:00"):
            raise ValueError(f"unexpected last time: {last_time}")

        output.parent.mkdir(parents=True, exist_ok=True)
        # The archived reference cache is NetCDF3 64-bit-offset. Selecting the
        # explicit SciPy engine avoids silently switching to HDF5 when another
        # NetCDF backend happens to be installed.
        prepared.to_netcdf(output, engine="scipy", format="NETCDF3_64BIT")
    finally:
        source_ds.close()


def verify_checksum(path: Path, expected: str) -> bool:
    actual = sha256_file(path)
    print(f"SHA256 {actual}  {path}")
    if actual == expected.lower():
        print("checksum matches the archived paper cache")
        return True
    print(f"checksum mismatch: expected {expected.lower()}", file=sys.stderr)
    return False


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=SOURCE_URL, help="WeatherBench2 Zarr source")
    parser.add_argument("--output", type=Path, default=Path("prepared.nc"))
    parser.add_argument(
        "--expected-sha256",
        default=EXPECTED_SHA256,
        help="reference checksum used by --verify-checksum and --verify-only",
    )
    parser.add_argument(
        "--verify-checksum",
        action="store_true",
        help="fail after preparation unless the output matches the reference checksum",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="verify an existing --output without opening the remote dataset",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing output during preparation",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    output = args.output.expanduser().resolve()
    expected = str(args.expected_sha256).strip().lower()

    if args.verify_only:
        if not output.is_file():
            print(f"prepared cache not found: {output}", file=sys.stderr)
            return 1
        return 0 if verify_checksum(output, expected) else 1

    if output.exists() and not args.force:
        print(f"output already exists: {output}; pass --force to replace it", file=sys.stderr)
        return 1

    print(f"source: {args.source}")
    print(f"time window: {TIME_START} through {TIME_END}, inclusive")
    print("variables: 2m_temperature -> t2m; geopotential(level=500) -> z500")
    prepare_subset(str(args.source), output)
    actual = sha256_file(output)
    print(f"wrote {output}")
    print(f"SHA256 {actual}  {output}")
    if args.verify_checksum and actual != expected:
        print(f"checksum mismatch: expected {expected}", file=sys.stderr)
        return 1
    if args.verify_checksum:
        print("checksum matches the archived paper cache")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
