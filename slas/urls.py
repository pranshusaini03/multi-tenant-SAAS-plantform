from django.urls import path
from .views import SLAView
urlpatterns = [
    path('', SLAView.as_view(), name='sla-list-create-update')
    ]