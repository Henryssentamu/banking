from django.shortcuts import render
from rest_framework.view import APIView
from rest_framework.response import Response
from .serializers import CustomAuthSerializer

class CustomAuthView(APIView):
    """
        custom view to handle authentication
    """
    def post(self, request, *args, **kwargs):
        """
            handle post request for user authentication
            return : jwt token on successful authentiction
        """
        serializer = CustomAuthSerializer(data=request.data, context={'request':request})
        try:
            serializer.is_valid(raise_exception= True)
            return Response(serializer.validated_data, status=200)
        except Exception as e:
            return Response( serializer.errors,status=400)
        


# Create your views here.
