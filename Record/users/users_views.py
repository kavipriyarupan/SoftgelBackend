# users_views.py
from rest_framework import generics, status
from rest_framework.response import Response
from Record.models import UserCreation, Page, PageAccess, UserActivity
from ..serializers import PageSerializer, UserCreationSerializer
from rest_framework.views import APIView
from Report.dynamic_reports import get_all_db_names
from django.contrib.auth.hashers import make_password, check_password
from django.utils.dateparse import parse_datetime
from django.db.models import Q
from rest_framework.decorators import api_view
from datetime import datetime
import pytz

# For Creating a user (POST)
class UserListCreateView(generics.ListCreateAPIView):
    queryset = UserCreation.objects.all()
    serializer_class = UserCreationSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        print(f"Filtering by user_id: {user_id}")  # Debug log
        if user_id:
            queryset = queryset.filter(user_id=user_id)  # Ensure strict filtering
        return queryset

# Remaining (GET, PUT, DELETE)
class UserDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = UserCreation.objects.all()
    serializer_class = UserCreationSerializer
    lookup_field = 'id'

# For viewing all pages (GET)
class PageListView(generics.ListAPIView):
    queryset = Page.objects.filter(status=True)
    serializer_class = PageSerializer

# Get user and their page access (GET)
class UserPageAccessView(APIView):
    def get(self, request, user_id):
        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        pages = Page.objects.filter(status=True)
        data = []
        for page in pages:
            access = PageAccess.objects.filter(user=user, page=page).first()
            data.append({
                "id": page.id,
                "page": page.db_name,
                "hasAccess": access.is_access if access else False,
            })
        return Response(data, status=status.HTTP_200_OK)

# Update page access (POST)
# Update page access (POST)
class UpdatePageAccessView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        access_list = request.data.get("access_list", [])

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        # Get existing page access for the user
        existing_access = {pa.page_id: pa for pa in PageAccess.objects.filter(user=user)}

        # Process updates
        for item in access_list:
            page_id = item.get("id")
            has_access = item.get("hasAccess", False)
            if page_id in existing_access:
                # Update existing entry
                existing_access[page_id].is_access = has_access
                existing_access[page_id].save()
                del existing_access[page_id]  # Remove from dict to avoid deletion
            else:
                # Create new entry
                PageAccess.objects.create(user=user, page_id=page_id, is_access=has_access)

        # Delete remaining existing access entries (those not in access_list)
        if existing_access:
            PageAccess.objects.filter(id__in=existing_access.keys()).delete()

        return Response({"message": "Access updated successfully"}, status=status.HTTP_200_OK)
# User login/logout/change password history (GET)
@api_view(['GET'])
def user_activity_history(request):
    username = request.GET.get('username')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    filters = Q(activity__in=[UserActivity.LOGIN, UserActivity.LOGOUT, UserActivity.CHANGE_PASSWORD])
    if username:
        try:
            user = UserCreation.objects.get(username=username)
            filters &= Q(user=user)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

    try:
        if from_date:
            from_dt = datetime.strptime(from_date, "%Y-%m-%d")
            filters &= Q(timestamp__date__gte=from_dt)
        if to_date:
            to_dt = datetime.strptime(to_date, "%Y-%m-%d")
            filters &= Q(timestamp__date__lte=to_dt)
    except ValueError:
        return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=400)

    activities = UserActivity.objects.filter(filters).order_by('-timestamp')
    ist = pytz.timezone("Asia/Kolkata")
    data = [
        {
            "username": activity.user.username,
            "datetime": activity.timestamp.astimezone(ist).strftime("%d-%m-%Y %I:%M %p"),
            "status": activity.get_activity_display()
        }
        for activity in activities
    ]
    return Response(data)

# Report download history (GET)
@api_view(['GET'])
def report_download_history(request):
    username = request.GET.get('username')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    user_id = request.GET.get('user_id')  # For non-admin user-specific history
    is_admin = request.GET.get('is_admin', 'false').lower() == 'true'

    filters = Q(activity=UserActivity.REPORT_DOWNLOAD)
    if is_admin:
        # Admins can see all users' report downloads
        if username:
            try:
                user = UserCreation.objects.get(username=username)
                filters &= Q(user=user)
            except UserCreation.DoesNotExist:
                return Response({"error": "User not found"}, status=404)
    else:
        # Non-admins can only see their own report downloads
        try:
            user = UserCreation.objects.get(user_id=user_id)
            filters &= Q(user=user)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

    try:
        if from_date:
            from_dt = datetime.strptime(from_date, "%Y-%m-%d")
            filters &= Q(timestamp__date__gte=from_dt)
        if to_date:
            to_dt = datetime.strptime(to_date, "%Y-%m-%d")
            filters &= Q(timestamp__date__lte=to_dt)
    except ValueError:
        return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=400)

    activities = UserActivity.objects.filter(filters).order_by('-timestamp')
    ist = pytz.timezone("Asia/Kolkata")
    data = [
        {
            "username": activity.user.username,
            "datetime": activity.timestamp.astimezone(ist).strftime("%d-%m-%Y %I:%M %p"),
            "status": activity.get_activity_display(),
            "details": activity.details  # e.g., "PWGS Report"
        }
        for activity in activities
    ]
    return Response(data)

# Change password (POST)
class ChangePasswordView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        current_password = request.data.get("current_password")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if new_password != confirm_password:
            return Response({"error": "New passwords do not match."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        if not check_password(current_password, user.password):
            return Response({"error": "Current password is incorrect."}, status=status.HTTP_401_UNAUTHORIZED)

        user.password = make_password(new_password)
        user.save()
        UserActivity.objects.create(user=user, activity=UserActivity.CHANGE_PASSWORD)
        return Response({"message": "Password updated successfully."}, status=status.HTTP_200_OK)


# Login (POST)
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

        UserActivity.objects.create(user=user, activity=UserActivity.LOGIN)
        return Response({
            "message": "Login successful",
            "user_id": user.user_id,
            "role": user.role
        }, status=status.HTTP_200_OK)

# Logout (POST)
class LogoutView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        UserActivity.objects.create(user=user, activity=UserActivity.LOGOUT)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)

# Log report download (POST)
class LogReportDownloadView(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        db_name = request.data.get("db_name")

        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        # Verify user has access to the database
        if user.role != 1:  # Non-admins need PageAccess check
            if not PageAccess.objects.filter(user=user, page__db_name=db_name, is_access=True).exists():
                return Response({"error": "No access to this database"}, status=status.HTTP_403_FORBIDDEN)

        UserActivity.objects.create(
            user=user,
            activity=UserActivity.REPORT_DOWNLOAD,
            details=f"{db_name} Report"
        )
        return Response({"message": "Report download logged successfully"}, status=status.HTTP_200_OK)
    
#  Accessible databases (GET)
class UserAccessibleDatabasesView(APIView):
    def get(self, request, user_id):
        try:
            user = UserCreation.objects.get(user_id=user_id)
        except UserCreation.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        if user.role == 1:
            db_names = get_all_db_names()
            return Response(db_names, status=status.HTTP_200_OK)

        accessible_pages = PageAccess.objects.filter(user=user, is_access=True).select_related('page')
        db_names = [page_access.page.db_name for page_access in accessible_pages if page_access.page.status]
        return Response(db_names, status=status.HTTP_200_OK)
