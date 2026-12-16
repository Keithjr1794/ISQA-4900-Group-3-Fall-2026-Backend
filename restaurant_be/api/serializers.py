from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import (
    Category,
    Restaurant,
    Review,
    SavedRestaurant,
    UserProfile,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class RestaurantSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(
        source='category.name',
        read_only=True,
    )

    average_rating = serializers.FloatField(
        read_only=True,
    )

    review_count = serializers.IntegerField(
        read_only=True,
    )

    class Meta:
        model = Restaurant
        fields = '__all__'
        read_only_fields = ['created_by']



class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source='user.username',
        read_only=True,
    )

    restaurant_name = serializers.CharField(
        source='restaurant.name',
        read_only=True,
    )

    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ['user']


class SavedRestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedRestaurant
        fields = '__all__'
        read_only_fields = ['user']


class RegisterSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
        write_only=True,
    )

    email = serializers.EmailField(
        required=True,
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                message='An account with this email already exists.',
            )
        ],
    )

    password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
        style={'input_type': 'password'},
    )

    password2 = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
        style={'input_type': 'password'},
    )

    class Meta:
        model = User
        fields = (
            'username',
            'password',
            'password2',
            'email',
            'first_name',
            'last_name',
            'display_name',
        )
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name': {'required': False},
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({
                'password2': 'Passwords do not match.'
            })

        user = User(
            username=attrs['username'],
            email=attrs['email'],
            first_name=attrs.get('first_name', ''),
            last_name=attrs.get('last_name', ''),
        )

        try:
            validate_password(attrs['password'], user=user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({
                'password': error.messages
            })

        return attrs

      @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('password2', None)
        display_name = validated_data.pop('display_name', '')

        user = User.objects.create_user(**validated_data)

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.display_name = display_name
        profile.save()

        return user
