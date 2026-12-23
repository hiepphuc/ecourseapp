from django.urls import path, include
from courses import views
from rest_framework.routers import DefaultRouter

r = DefaultRouter()
r.register('categories', views.CategoryViewSet)

urlpatterns = [
    path('', include(r.urls))
]
