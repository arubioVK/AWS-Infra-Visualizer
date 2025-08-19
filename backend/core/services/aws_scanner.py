import boto3
from core.models import Resource, Relationship

def scan_resources(aws_access_key, aws_secret_key, region="us-east-1"):
    session = boto3.Session(
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key,
        region_name=region
    )

    # ---- Escanear EC2 ----
    ec2 = session.client("ec2")
    instances = ec2.describe_instances()
    for reservation in instances["Reservations"]:
        for instance in reservation["Instances"]:
            res, created = Resource.objects.update_or_create(
                aws_id=instance["InstanceId"],
                defaults={
                    "type": "EC2",
                    "name": instance.get("Tags", [{}])[0].get("Value", ""),
                    "region": region,
                    "metadata": instance
                }
            )

    # ---- Escanear S3 ----
    s3 = session.client("s3")
    buckets = s3.list_buckets()
    for bucket in buckets["Buckets"]:
        res, created = Resource.objects.update_or_create(
            aws_id=bucket["Name"],
            defaults={
                "type": "S3",
                "name": bucket["Name"],
                "region": region,
                "metadata": bucket
            }
        )

    # TODO: relaciones (ej: EC2 -> Security Group, S3 -> IAM roles)
    return True
