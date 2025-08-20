from rest_framework import serializers
from core.models import Resource, Relationship

class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ["id", "aws_id", "type", "name", "region"]

class RelationshipSerializer(serializers.ModelSerializer):
    source = serializers.PrimaryKeyRelatedField(read_only=True)
    target = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Relationship
        fields = ["id", "source", "target", "relation_type"]
