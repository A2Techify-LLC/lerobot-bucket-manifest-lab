# LeRobot Bucket Manifest Lab

Small, local-first companion repo for planning robot learning artifact uploads to Hugging Face Storage Buckets.

The sample does not require a Hugging Face account, robot hardware, paid APIs, or cloud storage. It creates a tiny synthetic robot-run artifact tree, writes a manifest, validates the manifest, and prints the `hf buckets sync` commands you would run after creating a bucket.

## Why this exists

LeRobot standardizes robotics datasets around synchronized media and tabular state/action data. Hugging Face Storage Buckets add S3-like mutable object storage for working artifacts such as checkpoints, logs, and intermediate data. This repo shows a simple operating pattern before you move real robot data:

- Keep versioned code and finished datasets in Git/Hub repos.
- Keep changing run artifacts in a bucket path grouped by robot, task, and run ID.
- Write a manifest so downstream agents can verify what they are about to use.
- Dry-run sync plans before uploading or deleting anything.

## Quick Start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"

python -m robot_bucket_manifest demo --out sample-output
python -m robot_bucket_manifest validate sample-output/manifest.json
python -m robot_bucket_manifest sync-plan sample-output hf://buckets/YOUR_USER/robot-runs/so100/pick-cube/2026-08-14-demo
pytest
```

## Example Output

```text
created sample-output/manifest.json
manifest ok: 5 artifacts, 835 bytes
hf buckets sync sample-output hf://buckets/YOUR_USER/robot-runs/so100/pick-cube/2026-08-14-demo --dry-run
```

## Bucket Layout

```text
hf://buckets/<owner>/<bucket>/robot-runs/<robot>/<task>/<run-id>/
  manifest.json
  episodes/
  checkpoints/
  logs/
```

Use this for mutable working artifacts. Publish curated, versioned datasets and model cards as normal Hugging Face dataset/model repositories.

## References

- Hugging Face LeRobot: https://github.com/huggingface/lerobot
- Hugging Face Storage Buckets docs: https://huggingface.co/docs/hub/en/storage-buckets
- Strands Agents SDK: https://github.com/strands-agents/harness-sdk
