from django.urls import path
from .views import *

urlpatterns = [
    # List all teachers OR create new teacher
    path('teachers/', TeacherAPIView.as_view()),

    # Get, update, or delete a specific teacher by ID
    path('teachers/<str:id>/', TeacherAPIView.as_view()),
    path('students/',StudentAPIView.as_view()),
    path('students/<str:id>/',StudentAPIView.as_view()),
    path('courses/', CoursesAPIView.as_view()),
    path('courses/<str:id>/', CoursesAPIView.as_view()),
    path('result/', ResultApiView.as_view()),
    path('result/<str:id>/', ResultApiView.as_view()),

]
