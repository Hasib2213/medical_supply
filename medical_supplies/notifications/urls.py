from django.urls import path, include
from rest_framework.routers import DefaultRouter
from notifications.views import EmailLogViewSet, ContactMessageView

router = DefaultRouter()
router.register(r'email-logs', EmailLogViewSet, basename='email-log')
router.register(r'contact', ContactMessageView, basename='contact')

urlpatterns = [
    path('notifications/', include(router.urls)),
]