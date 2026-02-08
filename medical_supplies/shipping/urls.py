from django.urls import path, include
from rest_framework.routers import DefaultRouter
from shipping.views import ShippingZoneViewSet, ShippingMethodViewSet

router = DefaultRouter()
router.register(r'zones', ShippingZoneViewSet, basename='shipping-zone')
router.register(r'methods', ShippingMethodViewSet, basename='shipping-method')

urlpatterns = [
    path('shipping/', include(router.urls)),
]