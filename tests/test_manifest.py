from pathlib import Path

from robot_bucket_manifest.cli import main
from robot_bucket_manifest.manifest import validate_manifest


def test_demo_manifest_validates(tmp_path: Path) -> None:
    out = tmp_path / "run"

    assert main(["demo", "--out", str(out)]) == 0

    manifest = out / "manifest.json"
    assert manifest.exists()
    assert validate_manifest(manifest) == []


def test_validate_fails_after_artifact_changes(tmp_path: Path) -> None:
    out = tmp_path / "run"
    main(["demo", "--out", str(out)])

    (out / "logs" / "train.log").write_text("changed\n", encoding="utf-8")

    errors = validate_manifest(out / "manifest.json")
    assert "size mismatch: logs/train.log" in errors
    assert "sha256 mismatch: logs/train.log" in errors


def test_sync_plan_requires_bucket_uri(tmp_path: Path) -> None:
    assert main(["sync-plan", str(tmp_path), "s3://wrong"]) == 2
