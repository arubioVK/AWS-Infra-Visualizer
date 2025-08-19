from rest_framework.decorators import api_view
from rest_framework.response import Response
from core.models import Resource, Relationship
from core.serializers import ResourceSerializer, RelationshipSerializer
from core.services.aws_scanner import scan_resources

@api_view(["POST"])
def scan(request):
    """Escanea AWS con las credenciales del usuario"""
    aws_access_key = request.data.get("aws_access_key")
    aws_secret_key = request.data.get("aws_secret_key")
    region = request.data.get("region", "us-east-1")

    scan_resources(aws_access_key, aws_secret_key, region)
    return Response({"status": "scan completed"})


@api_view(["GET"])
def graph(request):
    """Devuelve recursos y relaciones en formato grafo"""
    resources = Resource.objects.all()
    relationships = Relationship.objects.all()

    nodes = ResourceSerializer(resources, many=True).data
    edges = RelationshipSerializer(relationships, many=True).data

    return Response({"nodes": nodes, "edges": edges})
