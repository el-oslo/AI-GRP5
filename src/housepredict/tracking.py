"""Import a completed evaluation into the local MLflow SQLite store."""

import argparse
import hashlib
import json
from pathlib import Path

import mlflow
from mlflow import MlflowClient


def track(run_dir: Path, database: Path) -> None:
    manifest_path = run_dir / "manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    artifact = run_dir / "candidate.joblib"
    if hashlib.sha256(artifact.read_bytes()).hexdigest() != manifest["artifact_sha256"]:
        raise ValueError("Candidate artifact SHA-256 mismatch")

    database.parent.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{database.resolve().as_posix()}")
    client = MlflowClient()
    experiment = client.get_experiment_by_name("HousePredict")
    if experiment is None:
        location = (database.parent / "mlflow-artifacts").resolve().as_uri()
        experiment_id = client.create_experiment("HousePredict", artifact_location=location)
        experiment = client.get_experiment(experiment_id)
    evaluation = hashlib.sha256(manifest_bytes).hexdigest()
    existing = {
        run.data.tags["candidate"]
        for run in client.search_runs(
            [experiment.experiment_id],
            filter_string=f"tags.evaluation_sha256 = '{evaluation}' and attributes.status = 'FINISHED'",
        )
    }
    for name, scores in manifest["development_cv"].items():
        if name in existing:
            continue
        tags = {"candidate": name, "evaluation_sha256": evaluation}
        with mlflow.start_run(run_name=name, experiment_id=experiment.experiment_id, tags=tags):
            mlflow.log_params({
                "candidate": name, "seed": manifest["seed"], "folds": len(scores["fold_rmse"]),
                "dataset_sha256": manifest["dataset_sha256"], "git_commit": manifest["git_commit"],
            })
            if name.startswith("tree-"):
                mlflow.log_param("max_depth", int(name.split("-")[1]))
            if name.startswith("mlp-"):
                mlflow.log_param("hidden_units", int(name.split("-")[1]))
            mlflow.log_metrics({
                f"cv_{metric}": scores[metric] for metric in ("rmse", "rmse_std", "mae", "r2", "fit_seconds")
            })
            for index, rmse in enumerate(scores["fold_rmse"]):
                mlflow.log_metric("fold_rmse", rmse, step=index)
            if name in manifest["held_out_test"]:
                mlflow.log_metrics({
                    f"test_{metric}": manifest["held_out_test"][name][metric]
                    for metric in ("rmse", "mae", "r2")
                })
            if name == manifest["algorithm"]:
                mlflow.set_tag("approval_status", manifest["approval_status"])
                mlflow.log_artifact(str(artifact), artifact_path="candidate")
                plot = Path("docs/m2-cv-rmse.png")
                if plot.is_file():
                    mlflow.log_artifact(str(plot), artifact_path="evaluation")
            mlflow.log_artifact(str(manifest_path), artifact_path="evaluation")
    print(f"Tracked {len(manifest['development_cv'])} candidates in {database}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=Path("artifacts/m2"))
    parser.add_argument("--database", type=Path, default=Path("artifacts/mlflow.db"))
    args = parser.parse_args()
    track(args.run, args.database)


if __name__ == "__main__":
    main()
