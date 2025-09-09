from django.urls import path
from .views import RegisterView, LoginView, verify_token
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('verify-token/', verify_token, name='verify_token'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]