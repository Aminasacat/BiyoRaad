from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import WaterSourceViewSet


router = DefaultRouter()
router.register('water-sources', WaterSourceViewSet, basename='water-source')

urlpatterns = [path('', include(router.urls))]
