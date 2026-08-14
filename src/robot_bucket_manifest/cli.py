from __future__ import annotations

import argparse
from pathlib import Path

from .manifest import build_manifest, load_manifest, validate_manifest, write_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan robot-run artifact bucket syncs.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser("demo", help="Create a tiny local robot-run artifact tree.")
    demo.add_argument("--out", type=Path, default=Path("sample-output"))
    demo.add_argument("--robot", default="so100")
    demo.add_argument("--task", default="pick-cube")
    demo.add_argument("--run-id", default="2026-08-14-demo")

    validate = subparsers.add_parser("validate", help="Validate artifact checksums from a manifest.")
    validate.add_argument("manifest", type=Path)

    sync_plan = subparsers.add_parser("sync-plan", help="Print safe Hugging Face bucket sync commands.")
    sync_plan.add_argument("local_dir", type=Path)
    sync_plan.add_argument("bucket_uri")

    args = parser.parse_args(argv)

    if args.command == "demo":
        _write_demo(args.out)
        manifest = build_manifest(args.out, robot=args.robot, task=args.task, run_id=args.run_id)
        manifest_path = args.out / "manifest.json"
        write_manifest(manifest, manifest_path)
        print(f"created {manifest_path}")
        return 0

    if args.command == "validate":
        errors = validate_manifest(args.manifest)
        if errors:
            for error in errors:
                print(error)
            return 1
        manifest = load_manifest(args.manifest)
        total_bytes = sum(artifact.bytes for artifact in manifest.artifacts)
        print(f"manifest ok: {len(manifest.artifacts)} artifacts, {total_bytes} bytes")
        return 0

    if args.command == "sync-plan":
        if not args.bucket_uri.startswith("hf://buckets/"):
            print("bucket_uri must start with hf://buckets/")
            return 2
        print(f"hf buckets sync {args.local_dir} {args.bucket_uri} --dry-run")
        print(f"hf buckets sync {args.local_dir} {args.bucket_uri} --plan sync-plan.jsonl")
        return 0

    return 2


def _write_demo(root: Path) -> None:
    (root / "episodes").mkdir(parents=True, exist_ok=True)
    (root / "checkpoints").mkdir(parents=True, exist_ok=True)
    (root / "logs").mkdir(parents=True, exist_ok=True)

    (root / "episodes" / "episode-0001.jsonl").write_text(
        '{"t":0,"state":[0.0,0.1],"action":[0.2],"reward":0.0}\n'
        '{"t":1,"state":[0.1,0.2],"action":[0.3],"reward":1.0}\n',
        encoding="utf-8",
    )
    (root / "episodes" / "episode-0002.jsonl").write_text(
        '{"t":0,"state":[0.4,0.2],"action":[0.1],"reward":0.0}\n'
        '{"t":1,"state":[0.5,0.3],"action":[0.0],"reward":1.0}\n',
        encoding="utf-8",
    )
    (root / "checkpoints" / "policy-placeholder.txt").write_text(
        "Replace this with a small policy checkpoint after training.\n",
        encoding="utf-8",
    )
    (root / "logs" / "train.log").write_text(
        "epoch=1 loss=0.42\nvalidation_success_rate=0.50\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        "# Demo robot run\n\nSynthetic artifacts for testing bucket manifests.\n",
        encoding="utf-8",
    )
