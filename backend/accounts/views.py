from django.conf import settings
from django.core.cache import cache
from rest_framework.exceptions import Throttled
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import TIMSTokenObtainPairSerializer, UserSerializer


def _lockout_key(email):
    return f"login_failures:{email.lower()}"


class LoginView(TokenObtainPairView):
    """Wraps SimpleJWT's login with a cache-backed lockout:
    LOGIN_MAX_ATTEMPTS failures in a row locks that email out for
    LOGIN_LOCKOUT_MINUTES, reset on the next successful login."""

    serializer_class = TIMSTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        email = request.data.get("email", "")
        key = _lockout_key(email)
        failures = cache.get(key, 0)

        if failures >= settings.LOGIN_MAX_ATTEMPTS:
            raise Throttled(detail="Too many failed attempts. Try again in a few minutes.")

        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            cache.delete(key)
        else:
            cache.set(key, failures + 1, timeout=settings.LOGIN_LOCKOUT_MINUTES * 60)

        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
