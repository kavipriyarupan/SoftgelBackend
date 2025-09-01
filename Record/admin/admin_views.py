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

# Admin change user password:
class AdminResetPasswordView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        new_password = request.data.get("new_password")

        if not user_id or not new_password:
            return Response({"error": "User ID and new password are required."}, status=400)

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        user.password = make_password(new_password)
        user.save()

        # Log admin password reset as change password
        UserActivity.objects.create(user=user, activity=UserActivity.CHANGE_PASSWORD)

        return Response({"message": "Password reset successfully."}, status=200)


# For admin lock/unlock and permanently block:
class ToggleUserBlockStatusView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        is_block = request.data.get("is_block")
        is_permanent_block = request.data.get("is_permanent_block")

        if user_id is None:
            return Response({"error": "User ID is required."}, status=400)

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        if is_block is not None:
            user.is_block = is_block

        if is_permanent_block is not None:
            user.is_permanent_block = is_permanent_block

        user.save()
        return Response({"message": "User status updated."}, status=200)
