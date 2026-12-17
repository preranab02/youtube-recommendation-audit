#!/usr/bin/env bash
# Build infra/terraform/build/lambda.zip (ytaudit + pandas/pg8000). pandas is large: use the
# AWS-managed pandas layer instead if the zip exceeds Lambda's size limit (see docs/aws_pipeline.md).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf infra/terraform/build && mkdir -p infra/terraform/build/pkg
pip install --quiet --target infra/terraform/build/pkg pg8000 pandas numpy --platform manylinux2014_x86_64 --only-binary=:all: --python-version 3.12
cp -r src/ytaudit infra/terraform/build/pkg/
(cd infra/terraform/build/pkg && zip -qr ../lambda.zip . -x '*/__pycache__/*')
echo "Built infra/terraform/build/lambda.zip"
