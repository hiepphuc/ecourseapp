from django.urls import path, include
from courses import views

urlpatterns = [
    path('', views.index, name='home')
]
