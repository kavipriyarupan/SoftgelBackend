from django.urls import path
from .admin_views  import (
    AdminResetPasswordView,
    ToggleUserBlockStatusView
)

urlpatterns = [
      path("admin-reset-password/", AdminResetPasswordView.as_view(), name="admin-reset-password"),
      path("toggle-block-status/", ToggleUserBlockStatusView.as_view(), name="toggle-block-status"),
]

