from rest_framework import viewsets, generics
from courses.models import Category
from courses import serializers

class CategoryViewSet(viewsets.ViewSet, generics.ListAPIView):
    queryset = Category.objects.filter(active=True)
    serializer_class = serializers.CategorySerializer