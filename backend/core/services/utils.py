import json
from django.core.serializers.json import DjangoJSONEncoder

def safe_metadata(data):
    """Convierte cualquier objeto a JSON serializable (ej: datetime)."""
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))
