from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class UserSerializer(serializers.ModelSerializer):
    home_entity_name = serializers.CharField(source="home_entity.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "name", "email", "role", "designation", "home_entity", "home_entity_name"]


class TIMSTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = User.USERNAME_FIELD

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
