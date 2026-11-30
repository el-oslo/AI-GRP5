"""Verify the original Ames release and create a reproducible split."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

SOURCE = "https://jse.amstat.org/v19n3/decock/AmesHousing.txt"
SHA256 = "6cfe6cb525ba437de428653a1040e2aed7d696640bf75203786a6d7a0e67cfcc"
RAW = Path("data/raw/AmesHousing.txt")
MAPPING = {
    "Gr Liv Area": "GrLivArea",
    "Overall Qual": "OverallQual",
    "Year Built": "YearBuilt",
    "Bedroom AbvGr": "BedroomAbvGr",
    "Full Bath": "FullBath",
    "Garage Cars": "GarageCars",
    "Neighborhood": "Neighborhood",
    "Lot Area": "LotArea",
    "Total Bsmt SF": "TotalBsmtSF",
}
NUMERIC = [name for name in MAPPING.values() if name != "Neighborhood"]
TARGET = "SalePrice"
SEED = 42


def verify_digest(payload: bytes) -> None:
    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Ames archive SHA-256 mismatch")


def acquire(path: Path) -> None:
    if path.exists():
        verify_digest(path.read_bytes())
        return
    with urlopen(SOURCE, timeout=30) as response:
        payload = response.read()
    verify_digest(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".download")
    temporary.write_bytes(payload)
    temporary.replace(path)


def validate(raw: pd.DataFrame) -> pd.DataFrame:
    columns = ["Order", "PID", *MAPPING, TARGET]
    missing = set(columns) - set(raw)
    if missing:
        raise ValueError(f"Missing source columns: {sorted(missing)}")
    data = raw[columns].rename(columns=MAPPING).copy()
    if data[["Order", "PID", TARGET]].isna().any().any():
        raise ValueError("Missing row identifier, parcel identifier, or sale price")
    if data["Order"].duplicated().any() or raw.duplicated().any():
        raise ValueError("Duplicate source rows or row identifiers")
    for name in [*NUMERIC, TARGET, "Order", "PID"]:
        values = pd.to_numeric(data[name], errors="raise")
        observed = values.dropna().to_numpy(dtype=float)
        if not np.isfinite(observed).all() or (observed % 1 != 0).any():
            raise ValueError(f"{name} must contain finite integers")
        data[name] = values
    for name in ["GrLivArea", "LotArea", TARGET, "Order", "PID"]:
        if (data[name].dropna() <= 0).any():
            raise ValueError(f"{name} must be positive")
    for name in ["BedroomAbvGr", "FullBath", "GarageCars", "TotalBsmtSF"]:
        if (data[name].dropna() < 0).any():
            raise ValueError(f"{name} must be nonnegative")
    for name, lower, upper in [("OverallQual", 1, 10), ("YearBuilt", 1872, 2010)]:
        if not data[name].dropna().between(lower, upper).all():
            raise ValueError(f"{name} is outside the supported source range")
    if not data["Neighborhood"].dropna().map(
        lambda value: isinstance(value, str) and bool(value.strip())
    ).all():
        raise ValueError("Neighborhood must contain nonempty strings")
    return data.sort_values("Order").reset_index(drop=True)


def split(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    development, test = next(splitter.split(data, groups=data["PID"]))
    return data.iloc[development], data.iloc[test]


def prepare(raw_path: Path, output: Path) -> None:
    verify_digest(raw_path.read_bytes())
    data = validate(pd.read_table(raw_path))
    development, test = split(data)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"dataset_sha256": SHA256, "seed": SEED, "test_fraction": 0.2}
    for name, partition in [("development", development), ("test", test)]:
        manifest[name] = partition[["Order", "PID"]].to_dict("records")
        partition[[*MAPPING.values(), TARGET]].to_csv(output / f"{name}.csv", index=False)
    (output / "split.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["acquire", "prepare"])
    parser.add_argument("--raw", type=Path, default=RAW)
    parser.add_argument("--output", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    if args.stage == "acquire":
        acquire(args.raw)
    else:
        prepare(args.raw, args.output)


if __name__ == "__main__":
    main()
