import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

from backend.app import parse_origins
from src.housepredict.schema import NEIGHBORHOODS, input_metadata

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_release", ROOT / "deploy" / "build_release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


@pytest.fixture
def model(tmp_path):
    def make(status="approved"):
        folder = tmp_path / "model"
        folder.mkdir()
        (folder / "candidate.joblib").write_bytes(b"model")
        digest = hashlib.sha256(b"model").hexdigest()
        (folder / "manifest.json").write_text(json.dumps({
            "artifact_sha256": digest, "schema_version": "1", "approval_status": status,
        }), encoding="utf-8")
        return folder, digest
    return make


@pytest.mark.parametrize("value", ["*", "https://*.hf.space", "https://a.example/", "a.example", "null"])
def test_only_exact_origins_are_accepted(value):
    with pytest.raises(ValueError):
        parse_origins(value)


def test_origin_list_is_parsed():
    assert parse_origins("") == []
    assert parse_origins("https://a.example, http://127.0.0.1:8080") == ["https://a.example", "http://127.0.0.1:8080"]


def test_release_needs_an_approved_model(model):
    folder, digest = model("pending")
    with pytest.raises(SystemExit, match="not approved"):
        release.check_model(folder, digest, False)
    release.check_model(folder, digest, True)


def test_release_needs_the_approved_digest(model):
    folder, _ = model()
    with pytest.raises(SystemExit, match="do not all match"):
        release.check_model(folder, "0" * 64, False)


def test_release_folders_hold_only_the_expected_files(model, tmp_path):
    folder, _ = model()
    release.build_api(folder, tmp_path / "api")
    release.build_page("https://api.example", tmp_path / "page")

    def files(name):
        return {p.relative_to(tmp_path / name).as_posix() for p in (tmp_path / name).rglob("*") if p.is_file()}

    assert files("api") - {"src/housepredict/__init__.py"} == {
        "Dockerfile.vercel", "vercel.json", "requirements-serve.txt", "backend/app.py", "model/candidate.joblib",
        "model/manifest.json", "src/housepredict/inference.py", "src/housepredict/schema.py",
        "page/index.html", "page/style.css", "page/app.js", "page/config.js", "page/schema.json",
    }
    assert files("page") == {"index.html", "style.css", "app.js", "config.js", "schema.json"}
    assert json.loads((tmp_path / "page" / "schema.json").read_text(encoding="utf-8")) == input_metadata()


def test_page_names_match_the_schema():
    script = (ROOT / "space" / "app.js").read_text(encoding="utf-8")
    names = script.split("const NEIGHBORHOODS = {")[1].split("};")[0]
    assert set(re.findall(r"(\w+): \"", names)) <= set(NEIGHBORHOODS)
    labels = script.split("const LABELS = {")[1].split("};")[0]
    assert set(re.findall(r"(\w+): \"", labels)) == set(input_metadata())
    defaults = script.split("const DEFAULTS = {")[1].split("};")[0]
    assert set(re.findall(r"(\w+): ", defaults)) == set(input_metadata())
