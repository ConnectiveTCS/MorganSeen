from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import IntegrityError
from rest_framework import serializers


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "username", "password"]
        extra_kwargs = {"username": {"required": False}}

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def create(self, validated_data):
        email = validated_data["email"].lower()
        try:
            return User.objects.create_user(username=email, email=email, password=validated_data["password"])
        except IntegrityError as error:
            raise serializers.ValidationError({"email": "An account with this email already exists."}) from error


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["email"].lower(), password=attrs["password"])
        if user is None:
            try:
                matched = User.objects.get(email__iexact=attrs["email"])
            except User.DoesNotExist:
                matched = None
            if matched:
                user = authenticate(username=matched.username, password=attrs["password"])
        if user is None:
            raise serializers.ValidationError("Email or password did not match.")
        attrs["user"] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "username"]
