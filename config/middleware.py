from django.conf import settings


class DisableAuthForTestingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print(f"Middleware running, DISABLE_AUTH_FOR_TESTING={getattr(settings, 'DISABLE_AUTH_FOR_TESTING', False)}")
        if getattr(settings, 'DISABLE_AUTH_FOR_TESTING', False):
            from django.contrib.auth import get_user_model
            from django.contrib.auth.models import AnonymousUser

            # fabricate a "logged in" user so IsAuthenticated passes,
            # and give it every permission so HasModelPermission passes too
            User = get_user_model()
            request.user = User.objects.filter(is_superuser=True).first() or AnonymousUser()

        return self.get_response(request)