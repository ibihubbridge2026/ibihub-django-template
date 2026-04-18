from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from apps.users import serializers

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Create a new user account (public)."""

    permission_classes = (permissions.AllowAny,)
    serializer_class = serializers.UserRegistrationSerializer

    def get_queryset(self):
        return User.objects.none()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        out = serializers.UserPublicSerializer(user).data
        return Response(out, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """Obtain JWT access and refresh tokens (username + password)."""

    permission_classes = (permissions.AllowAny,)
    serializer_class = serializers.CustomTokenObtainPairSerializer


class RefreshView(TokenRefreshView):
    """Rotate refresh token and return a new access token."""

    permission_classes = (permissions.AllowAny,)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Read or update the authenticated user's profile."""

    serializer_class = serializers.UserProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx
