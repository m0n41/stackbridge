from apps.accounts.services.passwords import hash_password, verify_password

from .models import User, Role
from rest_framework import serializers

class RegisterSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации пользователя."""
    
    password = serializers.CharField(write_only=True, max_length=64)
    password_repeat = serializers.CharField(write_only=True, max_length=64)
    
    class Meta:
        model = User
        fields = ("email", "password", "password_repeat", "first_name", "last_name", "middle_name")
        extra_kwargs = {
            "email": {"validators": []},
        }
    
    def validate(self, attrs):
        if attrs["password"] != attrs["password_repeat"]:
            raise serializers.ValidationError({"password_repeat": "Пароли не совпадают."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop("password_repeat")
        raw_password = validated_data.pop("password")
        validated_data["password_hash"] = hash_password(raw_password)
        validated_data["role"] = Role.objects.get(code="user")
        return User.objects.create(**validated_data)
    
    def validate_email(self, email):
        email = email.lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Пользователь с таким email уже существует.")
        return email
    
class LoginSerializer(serializers.Serializer):
    """Сериализатор логина пользователя."""
    
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        user = User.objects.filter(email=attrs["email"].lower(), is_active=True).first()
        if user is None or not verify_password(attrs["password"], user.password_hash):
            raise serializers.ValidationError("Неверный email или пароль.")
        attrs["user"] = user
        return attrs
    
class UserProfileSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="role.code", read_only=True)
    
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "middle_name", "role", "is_active", "created_at")
        read_only_fields = fields
        
class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "middle_name")