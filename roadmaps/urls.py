from django.urls import path

from . import views

urlpatterns = [
    path("readyz/", views.ready, name="ready"),
    path("", views.dashboard, name="dashboard"),
    path("runs/<int:pk>/", views.roadmap_detail, name="roadmap-detail"),
]
