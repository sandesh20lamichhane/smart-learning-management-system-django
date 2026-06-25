from django.urls import path
from .views import *

app_name="Admin"


urlpatterns = [
 path('admin_home',admin_home, name='admin_home'),
 path("admin/add_teacher/", add_teacher, name="add_teacher"),
    path('view-teachers/', view_teachers, name='view_teachers'),
    path('create-class/', create_class, name='create_class'),
    path('view-classes/', view_classes, name='view_classes'),
    path('edit-class/<int:class_id>/', edit_class, name='edit_class'),
    path('delete-class/<int:class_id>/', delete_class, name='delete_class'),
    path('view_users/', view_users, name='view_all_users'),
    path('edit-user/<int:user_id>/', edit_user, name='edit_user'),
    path('delete-user/<int:user_id>/', delete_user, name='delete_user'),
path('admin/exams/', admin_exam_list, name='admin_exam_list'),
path('admin/exams/<int:exam_id>/submissions/', admin_exam_submissions, name='admin_exam_submissions'),
path('admin/exams/<int:exam_id>/reappear/<int:student_id>/', approve_reappear, name='approve_reappear'),

]
