"""Assemble the Vercel folder, which holds the page and the API. Publishes nothing.

Run from the repository root:
  python deploy/build_release.py --digest <approved sha256>
Add --api-url https://<project>.vercel.app to also write a separate Hugging Face page,
or add --page-only as well to write just that page, which needs no model.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.housepredict.schema import SCHEMA_VERSION, input_metadata  # noqa: E402

SERVING_CODE = ("__init__.py", "inference.py", "schema.py")
PAGE_FILES = ("index.html", "style.css", "app.js")


def check_model(model_dir: Path, digest: str, allow_pending: bool) -> None:
    actual = hashlib.sha256((model_dir / "candidate.joblib").read_bytes()).hexdigest()
    manifest = json.loads((model_dir / "manifest.json").read_text(encoding="utf-8"))
    if not actual == digest == manifest["artifact_sha256"]:
        raise SystemExit("The model file, its manifest and --digest do not all match.")
    if manifest["schema_version"] != SCHEMA_VERSION:
        raise SystemExit("The model was built for a different input schema.")
    if manifest["approval_status"] != "approved" and not allow_pending:
        raise SystemExit(
            f"The model is '{manifest['approval_status']}', not approved. "
            "Use --allow-pending for local testing only."
        )


def fresh(path: Path) -> Path:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def build_api(model_dir: Path, output: Path) -> None:
    fresh(output)
    package = output / "src" / "housepredict"
    package.mkdir(parents=True)
    for name in SERVING_CODE:
        source = ROOT / "src" / "housepredict" / name
        if source.exists():
            shutil.copyfile(source, package / name)
    (output / "backend").mkdir()
    shutil.copyfile(ROOT / "backend" / "app.py", output / "backend" / "app.py")
    (output / "model").mkdir()
    for name in ("candidate.joblib", "manifest.json"):
        shutil.copyfile(model_dir / name, output / "model" / name)
    shutil.copyfile(ROOT / "requirements-serve.txt", output / "requirements-serve.txt")
    shutil.copyfile(ROOT / "deploy" / "vercel" / "Dockerfile.vercel", output / "Dockerfile.vercel")
    # Build the Dockerfile whatever preset the Vercel project was created with.
    (output / "vercel.json").write_text(
        json.dumps({"$schema": "https://openapi.vercel.sh/vercel.json", "framework": "container"}, indent=2) + "\n",
        encoding="utf-8",
    )
    build_page("", output / "page")  # An empty address means the same site.


def build_page(api_url: str, output: Path) -> None:
    fresh(output)
    for name in PAGE_FILES:
        shutil.copyfile(ROOT / "space" / name, output / name)
    (output / "config.js").write_text(
        f"window.HOUSEPREDICT_API_URL = {json.dumps(api_url)};\n", encoding="utf-8"
    )
    (output / "schema.json").write_text(json.dumps(input_metadata(), indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--digest", help="SHA-256 from the approval record")
    parser.add_argument("--api-url", help="Vercel address, only for a separate Hugging Face page")
    parser.add_argument("--model-dir", type=Path, default=ROOT / "artifacts" / "m2")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--allow-pending", action="store_true", help="Local testing only")
    parser.add_argument("--page-only", action="store_true", help="Write only the Hugging Face page")
    args = parser.parse_args()
    if args.page_only and not args.api_url:
        parser.error("--page-only needs --api-url")
    if not args.page_only and not args.digest:
        parser.error("--digest is required")
    api_url = (args.api_url or "").rstrip("/")
    if api_url and not re.fullmatch(r"https://[A-Za-z0-9.-]+|http://(127\.0\.0\.1|localhost)(:\d+)?", api_url):
        parser.error("--api-url must be an https origin, or http on this computer")
    if not args.page_only:
        check_model(args.model_dir, args.digest, args.allow_pending)
        build_api(args.model_dir, args.output / "vercel-api")
        print(f"Wrote {args.output / 'vercel-api'}")
    if api_url:
        space = args.output / "huggingface-space"
        build_page(api_url, space)
        shutil.copyfile(ROOT / "space" / "README.md", space / "README.md")
        print(f"Wrote {space}")


if __name__ == "__main__":
    main()
