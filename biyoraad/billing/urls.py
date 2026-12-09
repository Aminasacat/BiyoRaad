from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BillViewSet, MeterViewSet, PaymentViewSet, WaterUsageViewSet

router = DefaultRouter()
router.register('meters', MeterViewSet, basename='meter')
router.register('usages', WaterUsageViewSet, basename='usage')
router.register('bills', BillViewSet, basename='bill')
router.register('payments', PaymentViewSet, basename='payment')

urlpatterns = [path('', include(router.urls))]
