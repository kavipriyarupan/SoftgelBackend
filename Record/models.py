from django.db import models
from django.utils import timezone
from Report.dynamic_reports import get_all_db_names

# For creating Userrole
class UserRole(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.CharField(max_length=50, unique=True)  
    name = models.CharField(max_length=50, default='user', unique=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.id} - {self.name}"

# For creating User
class UserCreation(models.Model):
    ROLE_CHOICES = (
        (1, 'Admin'),
        (2, 'User'),
    )

    user_id = models.CharField(max_length=50, unique=True)
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=128)  # Store hashed password
    password_reminder_days = models.IntegerField(default=45)
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.CharField(max_length=100)
    updated_at = models.DateTimeField(auto_now=True)
    role = models.IntegerField(choices=ROLE_CHOICES, default=2)
    is_block = models.BooleanField(default=False)
    is_permanent_block = models.BooleanField(default=False)

    def __str__(self):
        return self.user_id

# For tracking activities
class UserActivity(models.Model):
    LOGIN = 1   
    LOGOUT = 2
    CHANGE_PASSWORD = 3
    REPORT_DOWNLOAD = 4  # New activity type

    ACTIVITY_CHOICES = [
        (LOGIN, 'Login'),
        (LOGOUT, 'Logout'),
        (CHANGE_PASSWORD, 'Change Password'),
        (REPORT_DOWNLOAD, 'Report Download'),
    ]

    user = models.ForeignKey('UserCreation', on_delete=models.CASCADE)
    timestamp = models.DateTimeField(default=timezone.now)
    activity = models.PositiveSmallIntegerField(choices=ACTIVITY_CHOICES)
    details = models.CharField(max_length=255, blank=True, null=True)  # To store report name or DB name

    def __str__(self):
        return f"{self.user.user_id} - {self.get_activity_display()} at {self.timestamp}"

class Page(models.Model):
    id = models.AutoField(primary_key=True)
    db_name = models.CharField(max_length=100, unique=True, null=True, blank=True)
    status = models.BooleanField(default=True)
    is_auth_db = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.id} - {self.db_name or 'N/A'}"

    @staticmethod
    def sync_pages():
        """Sync Page table with active databases, deleting outdated pages."""
        db_names = get_all_db_names()  # Excludes Plant, includes PWGS
        # Delete pages for non-existent databases
        Page.objects.exclude(db_name__in=db_names).delete()
        # Create pages for active databases
        for db_name in db_names:
            Page.objects.get_or_create(
                db_name=db_name,
                defaults={'status': True, 'is_auth_db': False}
            )

# For PageAccess for users   
class PageAccess(models.Model):
    user = models.ForeignKey(UserCreation, on_delete=models.CASCADE)
    page = models.ForeignKey(Page, on_delete=models.CASCADE)
    is_access = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.user_id} - {self.page.db_name} - Access: {self.is_access}"