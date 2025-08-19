import boto3
import datetime
from core.models import Resource

def serialize_metadata(obj):
    """
    Convierte valores no serializables (datetime, set, etc.) a string.
    """
    if isinstance(obj, dict):
        return {k: serialize_metadata(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [serialize_metadata(i) for i in obj]
    elif isinstance(obj, (datetime.datetime, datetime.date)):
        return obj.isoformat()
    elif isinstance(obj, set):
        return list(obj)
    else:
        return obj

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
            metadata_serializable = serialize_metadata(instance)
            res, created = Resource.objects.update_or_create(
                aws_id=instance["InstanceId"],
                defaults={
                    "type": "EC2",
                    "name": instance.get("Tags", [{}])[0].get("Value", ""),
                    "region": region,
                    "metadata": metadata_serializable
                }
            )

    # ---- Escanear S3 ----
    s3 = session.client("s3")
    buckets = s3.list_buckets()
    for bucket in buckets["Buckets"]:
        metadata_serializable = serialize_metadata(bucket)
        res, created = Resource.objects.update_or_create(
            aws_id=bucket["Name"],
            defaults={
                "type": "S3",
                "name": bucket["Name"],
                "region": region,
                "metadata": metadata_serializable
            }
        )

    # TODO: relaciones (ej: EC2 -> Security Group, S3 -> IAM roles)
    return True
