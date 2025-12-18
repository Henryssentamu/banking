from .views import CustomAuthView
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView



urlpatterns = [
    path('token/', CustomAuthView.as_view(), name= 'custom_token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(),name= 'token_refresh')
]