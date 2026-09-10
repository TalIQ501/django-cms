from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication


class TestingBypassAuthentication(BaseAuthentication):
    def authenticate(self, request):
        if not getattr(settings, 'DISABLE_AUTH', False):
            return None

        raw = request.headers.get('X-Test-As-User')
        test_username = raw.lower() if raw else None
        
        User = get_user_model()

        if test_username:
            user = User.objects.filter(username=test_username).first()
            if user is None:
                from rest_framework.exceptions import AuthenticationFailed
                raise AuthenticationFailed(f"No test user found with username '{test_username}'")
        else:
            user = User.objects.filter(is_superuser=True).first()
            if user is None:
                return None

        return (user, None)