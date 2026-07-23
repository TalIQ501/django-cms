from django.conf import settings
from django.db import transaction


class DisableAuthForTestingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, 'DISABLE_AUTH_FOR_TESTING', False):
            from django.contrib.auth import get_user_model
            from django.contrib.auth.models import AnonymousUser

            User = get_user_model()
            request.user = User.objects.filter(is_superuser=True).first() or AnonymousUser()

        return self.get_response(request)

class RollbackWritesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not getattr(settings, 'ROLLBACK_WRITES_FOR_TESTING', False):
            return self.get_response(request)

        with transaction.atomic():
            response = self.get_response(request)
            transaction.set_rollback(True)
        return response
