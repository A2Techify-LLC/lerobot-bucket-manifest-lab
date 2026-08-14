from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Artifact:
    path: str
    bytes: int
    sha256: str
    kind: str


@dataclass(frozen=True)
class Manifest:
    robot: str
    task: str
    run_id: str
    artifacts: list[Artifact]


def build_manifest(root: Path, robot: str, task: str, run_id: str) -> Manifest:
    artifacts = [
        Artifact(
            path=str(path.relative_to(root)),
            bytes=path.stat().st_size,
            sha256=_sha256(path),
            kind=_kind_for(path),
        )
        for path in _artifact_files(root)
    ]
    return Manifest(robot=robot, task=task, run_id=run_id, artifacts=artifacts)


def write_manifest(manifest: Manifest, path: Path) -> None:
    path.write_text(json.dumps(_manifest_to_dict(manifest), indent=2) + "\n", encoding="utf-8")


def load_manifest(path: Path) -> Manifest:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return Manifest(
        robot=payload["robot"],
        task=payload["task"],
        run_id=payload["run_id"],
        artifacts=[Artifact(**artifact) for artifact in payload["artifacts"]],
    )


def validate_manifest(manifest_path: Path) -> list[str]:
    manifest = load_manifest(manifest_path)
    root = manifest_path.parent
    errors: list[str] = []

    for artifact in manifest.artifacts:
        path = root / artifact.path
        if not path.exists():
            errors.append(f"missing: {artifact.path}")
            continue
        if path.stat().st_size != artifact.bytes:
            errors.append(f"size mismatch: {artifact.path}")
        if _sha256(path) != artifact.sha256:
            errors.append(f"sha256 mismatch: {artifact.path}")

    return errors


def _artifact_files(root: Path) -> Iterable[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _kind_for(path: Path) -> str:
    parts = path.parts
    if "episodes" in parts:
        return "episode"
    if "checkpoints" in parts:
        return "checkpoint"
    if "logs" in parts:
        return "log"
    return "other"


def _manifest_to_dict(manifest: Manifest) -> dict:
    payload = asdict(manifest)
    payload["artifacts"] = [asdict(artifact) for artifact in manifest.artifacts]
    return payload
