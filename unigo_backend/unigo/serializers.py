from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import User
import re

class UserRegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone_number', 'role', 'password', 'password2', 'bio', 'university', 'campus', 'department', 'classYear']
        extra_kwargs = {'password': {'write_only': True}, 'password2': {'write_only': True}}

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value.lower()).exists():
            raise serializers.ValidationError("Bu email zaten kayıtlı")
        return value.lower()

    def validate_phone_number(self, value):
        if value and User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Bu telefon numarası zaten kayıtlı")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Şifre en az 8 karakter olmalı")
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError("Şifre en az bir büyük harf içermeli")
        if not re.search(r'[a-z]', value):
            raise serializers.ValidationError("Şifre en az bir küçük harf içermeli")
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Şifre en az bir sayı içermeli")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
            raise serializers.ValidationError("Şifre en az bir özel karakter içermeli")
        return value

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password2": "Şifreler eşleşmiyor"})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data['full_name'],
            role=validated_data.get('role', 'student'),
            phone_number=validated_data.get('phone_number', ''),
            bio=validated_data.get('bio', ''),
            university=validated_data.get('university', ''),
            campus=validated_data.get('campus', ''),
            department=validated_data.get('department', ''),
            classYear=validated_data.get('classYear', '')
        )

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'phone_number', 'bio', 'university',
            'campus', 'department', 'classYear', 'role', 'status'
        ]
        read_only_fields = ['id', 'role', 'status']

    def validate_email(self, value):
        instance = self.instance
        if value and instance and value.lower() != instance.email.lower():
            if User.objects.filter(email__iexact=value.lower()).exclude(id=instance.id).exists():
                raise serializers.ValidationError("Bu email başkasına ait")
        return value.lower()

    def validate_phone_number(self, value):
        instance = self.instance
        if value and instance and value != instance.phone_number:
            if User.objects.filter(phone_number=value).exclude(id=instance.id).exists():
                raise serializers.ValidationError("Bu telefon numarası başkasına ait")
        return value