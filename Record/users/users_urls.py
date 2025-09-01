from django.urls import path
from .users_views import (
    PageListView,
    UpdatePageAccessView,
    UserPageAccessView,
    ChangePasswordView,
    user_activity_history,
    report_download_history,  # New endpoint
    UserListCreateView,
    UserDetailUpdateDeleteView,
    UserAccessibleDatabasesView,
    LoginView,
    LogoutView,
    LogReportDownloadView,
)

urlpatterns = [
    path('pages/', PageListView.as_view(), name='page-list'),
    path('user-access/<str:user_id>/', UserPageAccessView.as_view(), name='user-page-access'),
    path('update-access/', UpdatePageAccessView.as_view(), name='update-page-access'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('user-activity/', user_activity_history, name='user-activity-history'),
    path('report-download-history/', report_download_history, name='report-download-history'),  # New
    path('users/', UserListCreateView.as_view(), name='user-list-create'),
    path('users/<int:id>/', UserDetailUpdateDeleteView.as_view(), name='user-detail-update-delete'),
    path('accessible-dbs/<str:user_id>/', UserAccessibleDatabasesView.as_view(), name='user-accessible-dbs'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('log-report-download/', LogReportDownloadView.as_view(), name='log-report-download'),
]