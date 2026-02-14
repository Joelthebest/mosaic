output "documents_bucket_name" {
  description = "Name of the documents bucket"
  value       = aws_s3_bucket.documents.bucket
}

output "app_log_group_name" {
  description = "CloudWatch log group for application logs"
  value       = aws_cloudwatch_log_group.app.name
}
