from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackEnd(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        try:
            # Handle multiple users with same email by getting all matching users
            users = UserModel.objects.filter(email=username, is_active=True)
            
            # Try to authenticate each user with the given password
            for user in users:
                if user.check_password(password):
                    return user
            
            # If no user authenticated successfully, return None
            return None
        except Exception as e:
            return None