from django.urls import path
from .views import attendance_list, add_attendance, edit_attendance, delete_attendance

urlpatterns = [
    path('', attendance_list, name='attendance_list'),
    path('add/', add_attendance, name='add_attendance'),
    path('edit/<int:pk>/', edit_attendance, name='edit_attendance'),
    path('delete/<int:pk>/', delete_attendance, name='delete_attendance'),
]
