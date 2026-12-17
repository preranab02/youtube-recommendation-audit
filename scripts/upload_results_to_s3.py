"""Optional upload of generated analysis artifacts to a private S3 bucket.

This script uploads result files only. It does not collect YouTube recommendations,
create AWS infrastructure, or configure bucket permissions.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description="Upload a results directory to S3.")
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--directory", default="results")
    parser.add_argument("--prefix", default="youtube-audit/results")
    parser.add_argument("--region", default=None)
    args = parser.parse_args()

    try:
        import boto3
    except ImportError:
        raise SystemExit("boto3 is required. Install with: pip install -e '.[aws]'")

    directory = Path(args.directory)
    if not directory.is_dir():
        raise SystemExit(f"Results directory does not exist: {directory}")
    files = [p for p in directory.rglob("*") if p.is_file()]
    if not files:
        raise SystemExit("No files found to upload.")

    client = boto3.client("s3", region_name=args.region)
    for path in files:
        key = "/".join(part.strip("/") for part in [args.prefix, path.relative_to(directory).as_posix()] if part)
        client.upload_file(str(path), args.bucket, key)
        print(f"Uploaded {path} -> s3://{args.bucket}/{key}")


if __name__ == "__main__":
    main()
