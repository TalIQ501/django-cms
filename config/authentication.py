from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication


class TestingBypassAuthentication(BaseAuthentication):
    def authenticate(self, request):
        if not getattr(settings, 'DISABLE_AUTH_FOR_TESTING', False):
            return None  # declined — let real authenticators handle it

        User = get_user_model()
        user = User.objects.filter(is_superuser=True).first()
        if user is None:
            return None

        return (user, None)  # (user, auth) tuple DRF expects