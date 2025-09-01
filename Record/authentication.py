from django.contrib.auth.backends import BaseBackend
from Record.models import UserCreation
from django.contrib.auth.hashers import check_password

class UserIdAuthBackend(BaseBackend):
    def authenticate(self, request, user_id=None, password=None):
        try:
            user = UserCreation.objects.get(user_id=user_id)
            if check_password(password, user.password):
                return user
        except UserCreation.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return UserCreation.objects.get(pk=user_id)
        except UserCreation.DoesNotExist:
            return None
