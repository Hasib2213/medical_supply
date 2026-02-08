from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from accounts.models import CustomUser, Address, UserAuditLog

class UserRegistrationSerializer(serializers.ModelSerializer):
    """User registration serializer"""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'password', 'password_confirm', 'phone_number')
    
    def validate(self, data):
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError({'password': 'Passwords do not match'})
        return data
    
    def create(self, validated_data):
        user = CustomUser.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """User login serializer"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        user = authenticate(username=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid email or password')
        data['user'] = user
        return data


class AddressSerializer(serializers.ModelSerializer):
    """Address serializer for user addresses"""
    
    class Meta:
        model = Address
        fields = ('id', 'address_type', 'first_name', 'last_name', 'street_address',
                 'apartment_suite', 'city', 'state_province', 'postal_code', 'country',
                 'phone_number', 'company_name', 'is_default', 'created_at')
        read_only_fields = ('id', 'created_at')
    
    def create(self, validated_data):
        user = self.context['request'].user
        # If marking as default, unmark others
        if validated_data.get('is_default'):
            Address.objects.filter(user=user).update(is_default=False)
        return Address.objects.create(user=user, **validated_data)
    
    def update(self, instance, validated_data):
        if validated_data.get('is_default'):
            Address.objects.filter(user=instance.user).exclude(id=instance.id).update(is_default=False)
        return super().update(instance, validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile serializer"""
    addresses = AddressSerializer(many=True, read_only=True)
    
    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'last_name', 'phone_number', 'profile_image',
                 'company_name', 'tax_id', 'is_email_verified', 'is_phone_verified',
                 'addresses', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_email_verified', 'is_phone_verified')


class ChangePasswordSerializer(serializers.Serializer):
    """Change password serializer"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect')
        return value


class UserAuditLogSerializer(serializers.ModelSerializer):
    """Audit log serializer"""
    
    class Meta:
        model = UserAuditLog
        fields = ('id', 'action', 'ip_address', 'user_agent', 'is_success', 'created_at')
        read_only_fields = ('id', 'created_at')