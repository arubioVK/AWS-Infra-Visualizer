import boto3
from core.models import Resource, Relationship
from core.services.utils import safe_metadata


def scan_resources(aws_access_key, aws_secret_key, region="us-east-1"):
    session = boto3.Session(
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key,
        region_name=region
    )

    ec2_client = session.client("ec2")
    rds_client = session.client("rds")
    elb_client = session.client("elbv2")
    iam_client = session.client("iam")

    # ---- VPCs ----
    vpc_map = {}
    for vpc in ec2_client.describe_vpcs()["Vpcs"]:
        res, _ = Resource.objects.update_or_create(
            aws_id=vpc["VpcId"],
            defaults={
                "type": "VPC",
                "name": next((t["Value"] for t in vpc.get("Tags", []) if t["Key"] == "Name"), vpc["VpcId"]),
                "region": region,
                "metadata": safe_metadata(vpc)
            }
        )
        vpc_map[vpc["VpcId"]] = res

    # ---- Subnets ----
    subnet_map = {}
    for subnet in ec2_client.describe_subnets()["Subnets"]:
        res, _ = Resource.objects.update_or_create(
            aws_id=subnet["SubnetId"],
            defaults={
                "type": "Subnet",
                "name": next((t["Value"] for t in subnet.get("Tags", []) if t["Key"] == "Name"), subnet["SubnetId"]),
                "region": region,
                "metadata": safe_metadata(subnet)
            }
        )
        subnet_map[subnet["SubnetId"]] = res
        # Relación Subnet → VPC
        vpc_id = subnet.get("VpcId")
        if vpc_id in vpc_map:
            Relationship.objects.update_or_create(
                source=res, target=vpc_map[vpc_id],
                relation_type="in_vpc"
            )

    # ---- Security Groups ----
    sg_map = {}
    for sg in ec2_client.describe_security_groups()["SecurityGroups"]:
        res, _ = Resource.objects.update_or_create(
            aws_id=sg["GroupId"],
            defaults={
                "type": "SecurityGroup",
                "name": sg["GroupName"],
                "region": region,
                "metadata": safe_metadata(sg)
            }
        )
        sg_map[sg["GroupId"]] = res
        # Relación SG → VPC
        vpc_id = sg.get("VpcId")
        if vpc_id and vpc_id in vpc_map:
            Relationship.objects.update_or_create(
                source=res, target=vpc_map[vpc_id],
                relation_type="in_vpc"
            )

    # ---- EC2 ----
    for reservation in ec2_client.describe_instances()["Reservations"]:
        for instance in reservation["Instances"]:
            res, _ = Resource.objects.update_or_create(
                aws_id=instance["InstanceId"],
                defaults={
                    "type": "EC2",
                    "name": next((t["Value"] for t in instance.get("Tags", []) if t["Key"] == "Name"), instance["InstanceId"]),
                    "region": region,
                    "metadata": safe_metadata(instance)
                }
            )
            # EC2 → VPC
            vpc_id = instance.get("VpcId")
            if vpc_id and vpc_id in vpc_map:
                Relationship.objects.update_or_create(
                    source=res, target=vpc_map[vpc_id],
                    relation_type="in_vpc"
                )
            # EC2 → Subnet
            subnet_id = instance.get("SubnetId")
            if subnet_id and subnet_id in subnet_map:
                Relationship.objects.update_or_create(
                    source=res, target=subnet_map[subnet_id],
                    relation_type="in_subnet"
                )
            # EC2 → SG
            for sg in instance.get("SecurityGroups", []):
                sg_id = sg["GroupId"]
                if sg_id in sg_map:
                    Relationship.objects.update_or_create(
                        source=res, target=sg_map[sg_id],
                        relation_type="attached_to"
                    )
            # EC2 → IAM Role (si existe)
            if "IamInstanceProfile" in instance:
                arn = instance["IamInstanceProfile"]["Arn"]
                role_name = arn.split("/")[-1]
                try:
                    role = iam_client.get_role(RoleName=role_name)["Role"]
                    role_res, _ = Resource.objects.update_or_create(
                        aws_id=role["RoleId"],
                        defaults={
                            "type": "IAMRole",
                            "name": role["RoleName"],
                            "region": region,
                            "metadata": safe_metadata(role)
                        }
                    )
                    Relationship.objects.update_or_create(
                        source=res, target=role_res,
                        relation_type="uses_role"
                    )
                except Exception:
                    pass

    # ---- RDS ----
    for db in rds_client.describe_db_instances()["DBInstances"]:
        res, _ = Resource.objects.update_or_create(
            aws_id=db["DBInstanceIdentifier"],
            defaults={
                "type": "RDS",
                "name": db["DBInstanceIdentifier"],
                "region": region,
                "metadata": safe_metadata(db)
            }
        )
        # RDS → VPC
        vpc_id = db.get("DBSubnetGroup", {}).get("VpcId")
        if vpc_id and vpc_id in vpc_map:
            Relationship.objects.update_or_create(
                source=res, target=vpc_map[vpc_id],
                relation_type="in_vpc"
            )
        # RDS → SG
        for sg in db.get("VpcSecurityGroups", []):
            sg_id = sg["VpcSecurityGroupId"]
            if sg_id in sg_map:
                Relationship.objects.update_or_create(
                    source=res, target=sg_map[sg_id],
                    relation_type="attached_to"
                )

    # ---- Load Balancers ----
    lbs = elb_client.describe_load_balancers()["LoadBalancers"]
    for lb in lbs:
        res, _ = Resource.objects.update_or_create(
            aws_id=lb["LoadBalancerArn"],
            defaults={
                "type": "LoadBalancer",
                "name": lb["LoadBalancerName"],
                "region": region,
                "metadata": safe_metadata(lb)
            }
        )
        # LB → VPC
        vpc_id = lb.get("VpcId")
        if vpc_id and vpc_id in vpc_map:
            Relationship.objects.update_or_create(
                source=res, target=vpc_map[vpc_id],
                relation_type="in_vpc"
            )
        # TODO: LB → Target Groups → EC2 (se puede ampliar)

    # ---- S3 ----
    s3_client = session.client("s3")
    for bucket in s3_client.list_buckets()["Buckets"]:
        Resource.objects.update_or_create(
            aws_id=bucket["Name"],
            defaults={
                "type": "S3",
                "name": bucket["Name"],
                "region": region,
                "metadata": safe_metadata(bucket)
            }
        )

    return True
