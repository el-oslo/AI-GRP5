"""Compare prespecified models and write one held-out evaluation."""

import argparse
import hashlib
import importlib.metadata
import json
import subprocess
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupKFold, cross_validate
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from .data import MAPPING, SEED, SHA256, TARGET
from .preprocessing import build_preprocessor

FEATURES = list(MAPPING.values())
SCORING = {"rmse": "neg_root_mean_squared_error", "mae": "neg_mean_absolute_error", "r2": "r2"}


def candidates():
    yield "median", DummyRegressor(strategy="median")
    yield "linear", make_pipeline(build_preprocessor(scale_numeric=True), LinearRegression())
    for depth in (4, 8, 12):
        yield f"tree-{depth}", make_pipeline(
            build_preprocessor(scale_numeric=False),
            DecisionTreeRegressor(max_depth=depth, random_state=SEED),
        )
    for width in (32, 64):
        yield f"mlp-{width}", TransformedTargetRegressor(
            regressor=make_pipeline(
                build_preprocessor(scale_numeric=True),
                MLPRegressor(hidden_layer_sizes=(width,), max_iter=500, random_state=SEED),
            ),
            transformer=StandardScaler(),
        )


def warning_messages(records) -> list[str]:
    return [str(item.message) for item in records if issubclass(item.category, ConvergenceWarning)]


def evaluate(estimator, data: pd.DataFrame) -> dict:
    predictions = estimator.predict(data[FEATURES])
    if not np.isfinite(predictions).all():
        raise ValueError("Nonfinite test predictions")
    target = data[TARGET]
    return {
        "rmse": root_mean_squared_error(target, predictions),
        "mae": mean_absolute_error(target, predictions),
        "r2": r2_score(target, predictions),
        "nonnegative_predictions": bool((predictions >= 0).all()),
    }


def train(data_dir: Path, output: Path, code_revision: str | None, *, cv_only: bool = False) -> None:
    output.mkdir(parents=True, exist_ok=True)
    marker = output / "test-evaluation-started"
    if marker.exists() and not cv_only:
        raise FileExistsError(f"Held-out evaluation already started in {output}")

    split = json.loads((data_dir / "split.json").read_text(encoding="utf-8"))
    development = pd.read_csv(data_dir / "development.csv")
    groups = [row["PID"] for row in split["development"]]
    test_groups = {row["PID"] for row in split["test"]}
    if split["dataset_sha256"] != SHA256 or test_groups.intersection(groups):
        raise ValueError("Unexpected data version or overlapping parcels")
    folds = list(GroupKFold(n_splits=5, shuffle=True, random_state=SEED).split(
        development, groups=groups
    ))
    models = dict(candidates())
    results = {}
    for name, estimator in models.items():
        with warnings.catch_warnings(record=True) as recorded:
            warnings.simplefilter("always", ConvergenceWarning)
            scores = cross_validate(
                estimator, development[FEATURES], development[TARGET],
                cv=folds, scoring=SCORING, error_score="raise",
            )
        rmse = -scores["test_rmse"]
        results[name] = {
            "rmse": float(rmse.mean()),
            "rmse_std": float(rmse.std()),
            "fold_rmse": rmse.tolist(),
            "mae": float(-scores["test_mae"].mean()),
            "r2": float(scores["test_r2"].mean()),
            "fit_seconds": float(scores["fit_time"].sum()),
            "convergence_warnings": warning_messages(recorded),
        }
        if not all(np.isfinite(scores[key]).all() for key in ("test_rmse", "test_mae", "test_r2")):
            raise ValueError(f"Nonfinite cross-validation metrics for {name}")
    name = min((name for name in models if name != "median"), key=lambda name: results[name]["rmse"])
    if cv_only:
        (output / "development-cv.json").write_text(
            json.dumps({"selected": name, "candidates": results}, indent=2) + "\n",
            encoding="utf-8",
        )
        return
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always", ConvergenceWarning)
        selected = models[name].fit(development[FEATURES], development[TARGET])
    baseline = models["median"].fit(development[FEATURES], development[TARGET])
    with marker.open("x", encoding="utf-8") as handle:
        handle.write(f"Selected on development data: {name}\n")
    test = pd.read_csv(data_dir / "test.csv")
    selected_test, baseline_test = evaluate(selected, test), evaluate(baseline, test)
    artifact = output / "candidate.joblib"
    joblib.dump(selected, artifact)
    manifest = {
        "model_version": "0.2.0-candidate",
        "schema_version": "1",
        "algorithm": name,
        "dataset": "Dean De Cock Ames Housing, JSE 2011",
        "dataset_sha256": SHA256,
        "git_commit": code_revision,
        "seed": SEED,
        "dependencies": {package: importlib.metadata.version(package) for package in
                         ("pandas", "numpy", "scikit-learn", "joblib")},
        "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "development_cv": results,
        "held_out_test": {name: selected_test, "median": baseline_test},
        "refit_convergence_warnings": warning_messages(recorded),
        "beats_baseline": results[name]["rmse"] < results["median"]["rmse"]
        and selected_test["rmse"] < baseline_test["rmse"],
        "approval_status": "pending",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {name}. Test RMSE: {selected_test['rmse']:.2f} USD.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/processed"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/m2"))
    parser.add_argument("--code-revision", help="Git commit of the training implementation")
    parser.add_argument("--cv-only", action="store_true", help="Compare candidates using development data")
    args = parser.parse_args()
    if not args.cv_only and not args.code_revision:
        parser.error("--code-revision is required for held-out evaluation")
    train(args.data, args.output, args.code_revision, cv_only=args.cv_only)


if __name__ == "__main__":
    main()
