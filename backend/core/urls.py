from django.urls import path
from . import views

urlpatterns = [
    path("scan/", views.scan, name="scan"),
    path("graph/", views.graph, name="graph"),
]
