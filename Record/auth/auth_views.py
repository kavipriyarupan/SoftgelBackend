from rest_framework import generics, status
from rest_framework.response import Response
from Record.models import UserCreation,Page,PageAccess,UserActivity
from ..serializers import PageSerializer,UserCreationSerializer
from rest_framework.views import APIView
from django.contrib.auth.hashers import make_password, check_password
from django.utils.dateparse import parse_datetime
from django.db.models import Q
from rest_framework.decorators import api_view
from datetime import datetime
import pytz  



# For LOGIN(POST)
# LoginView
class LoginView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        password = request.data.get("password")

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        if user.is_permanent_block:
            return Response({"error": "Sorry we are not let u in please contact admin for more info"}, status=status.HTTP_403_FORBIDDEN)

        if user.is_block:
            return Response({"error": "User is blocked"}, status=status.HTTP_403_FORBIDDEN)

        if not check_password(password, user.password):
            return Response({"error": "Invalid password"}, status=status.HTTP_401_UNAUTHORIZED)

        #  Log login activity
        UserActivity.objects.create(user=user, activity=UserActivity.LOGIN)

        return Response({
            "message": "Login successful",
            "user_id": user.user_id,
            "role": user.role
        }, status=status.HTTP_200_OK)

# Logout view:
class LogoutView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        # ✅ Log logout activity
        UserActivity.objects.create(user=user, activity=UserActivity.LOGOUT)

        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)

