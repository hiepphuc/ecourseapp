from courses.models import Category, Course
from rest_framework import serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

# class CourseSerializer(serializers.ModelSerializer):
#      class Meta:
#         model = Course
#         fields = ['id', 'subject', 'image', 'created_date', 'image', 'category_id']