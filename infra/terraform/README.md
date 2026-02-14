# Terraform Baseline

This directory contains the cloud baseline for the initial SaaS build.

## Included

- AWS provider configuration
- S3 documents bucket
- CloudWatch log group

## Usage

```bash
cd infra/terraform
terraform init
terraform plan -var='documents_bucket_name=your-unique-bucket-name'
```

The bucket name must be globally unique.

