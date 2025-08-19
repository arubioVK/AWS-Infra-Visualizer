from django.db import models

class Resource(models.Model):
    aws_id = models.CharField(max_length=200, unique=True)
    type = models.CharField(max_length=50)  # EC2, S3, VPC, etc.
    name = models.CharField(max_length=200, blank=True, null=True)
    region = models.CharField(max_length=50, blank=True, null=True)
    metadata = models.JSONField(default=dict)  # detalles extra
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} - {self.name or self.aws_id}"


class Relationship(models.Model):
    source = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="outgoing")
    target = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="incoming")
    relation_type = models.CharField(max_length=50)  # ej: "attached-to", "in-subnet"

    def __str__(self):
        return f"{self.source} -> {self.target} ({self.relation_type})"
