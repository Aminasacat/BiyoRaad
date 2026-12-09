from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DistrictViewSet,
    LocationOptionsView,
    RegionViewSet,
    TownViewSet,
)


router = DefaultRouter()
router.register('regions', RegionViewSet, basename='region')
router.register('districts', DistrictViewSet, basename='district')
router.register('towns', TownViewSet, basename='town')

urlpatterns = [
    path('locations/', LocationOptionsView.as_view(), name='location-options'),
    path('', include(router.urls)),
]
