from .views import LoginView, RegisterView, LogoutView,CreateUerView

from rest_framework_simplejwt.views import TokenRefreshView
from django.urls import path

urlpatterns = [

    path('api/auth/login/', LoginView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/create-user/', CreateUerView.as_view(), name='create-user'),
]
