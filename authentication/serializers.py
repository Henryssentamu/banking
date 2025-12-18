from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import serializers
from django.contrib.auth import authenticate
import logging
logging = logging.getLogger(__name__) # it configures logging for this module ie accessing the logger instance


class CustomAuthSerializer(serializers.serializer):
    """ custom serializer to handle authentication for different user types"""
    username = serializers.CharField()
    password = serializers.CharField(write_only = True)
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        if not username or not password:
            logging.warning("authentication failed: username or password not provided")
            raise serializers.ValidationError('username and password are required to login')
        user = authenticate(request=self.context.get('request'),username= username,password=password)
        refresh = RefreshToken.for_user(user)
        data = {
            'refresh':str(refresh),
            'access':str(refresh.access_token),
            'user_type': (
                'employee' if hasattr(user, 'employee') else 
                'superuser'
            ),
            'user_id':(
                user.employee_id if hasattr(user, 'employee') else
                str(user.pk) if hasattr(user, 'id') else
                user.email
            )
        }

        if hasattr(user, 'get_full_name'):
            data['full_name'] = user.get_full_name()
        elif hasattr(user, 'full_name'):
            data['full_name'] = f"{user.first_name}{user.last_name}"
        elif hasattr(user, 'first_name') and hasattr(user, 'last_name'):
            data['full_name'] = f"{user.first_name}{user.last_name}"

        logging.info("authentication successfull: generated token for user %s", username)

        return data