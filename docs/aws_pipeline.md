# AWS pipeline

I wrote this pipeline as infrastructure as code (Terraform), then deployed it on AWS and tested it end to end with the simulated test dataset.

## Flow

A batch of coded CSVs is uploaded to `s3://<bucket>/incoming/<batch>/{sessions,recommendations}.csv`. The upload triggers the `ytaudit-loader` Lambda, which validates the CSVs with the same rules as the local CLI and loads the rows into RDS PostgreSQL (`sql/schema_postgres.sql`). It then writes a status file to `processed/<batch>.json`. Analysis runs against Postgres or the exported CSVs.

## Deploying it

This needs an AWS account, and I check costs and IAM before applying.

```bash
scripts/build_lambda.sh
cd infra/terraform
export TF_VAR_db_password='...' TF_VAR_allowed_cidr='YOUR.IP/32'
terraform init && terraform apply

# then, from the repo root, create the schema using the db_endpoint from the apply output
psql "host=<db_endpoint> user=ytaudit dbname=ytaudit" -f sql/schema_postgres.sql
```

## Notes

- The pipeline automates ingestion and validation of manually collected, double-coded observations.
- The schema has to exist before the first upload.
- pandas can push the Lambda zip over its size limit. If that happens, I attach the AWS-managed pandas layer and drop pandas/numpy from `build_lambda.sh`.
