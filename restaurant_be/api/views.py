from django.contrib.auth.models import User
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, generics, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)
from rest_framework.response import Response

from .models import Category, Restaurant, Review, SavedRestaurant
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    CategorySerializer,
    RegisterSerializer,
    RestaurantSerializer,
    ReviewSerializer,
    SavedRestaurantSerializer,
)


# CATEGORIES

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


# RESTAURANTS

class RestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.select_related('category').all()
    serializer_class = RestaurantSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['category']
    search_fields = ['name', 'city', 'state', 'description']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


# REVIEWS

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related('user', 'restaurant').all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['restaurant']

    def perform_create(self, serializer):
        restaurant = serializer.validated_data['restaurant']

        if Review.objects.filter(
            user=self.request.user,
            restaurant=restaurant,
        ).exists():
            raise ValidationError({
                'restaurant': (
                    'You already reviewed this restaurant. '
                    'Please edit your existing review.'
                )
            })

        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        restaurant = serializer.validated_data.get(
            'restaurant',
            serializer.instance.restaurant,
        )

        duplicate = Review.objects.filter(
            user=serializer.instance.user,
            restaurant=restaurant,
        ).exclude(pk=serializer.instance.pk).exists()

        if duplicate:
            raise ValidationError({
                'restaurant': 'You already reviewed this restaurant.'
            })

        serializer.save()


# SAVED RESTAURANTS (MY PLACES)

class SavedRestaurantViewSet(viewsets.ModelViewSet):
    serializer_class = SavedRestaurantSerializer
    permission_classes = [IsAuthenticated]

    return Response({'id': user_id, 'is_active': is_active})
