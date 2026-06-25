from django.urls import path
from .views import *

app_name="User"


urlpatterns = [
path('user_home', user_home, name='user_home'),
path('profile/', view_profile, name='view_profile'),
path('profile/edit/', edit_profile, name='edit_profile'),
path('student/exams/', student_exam_list, name='student_exam_list'),
path('student/exams/<int:exam_id>/attend/', student_attend_exam, name='student_attend_exam'),

path('student/results/', attended_exams, name='student_attended_exams'),
path('student/result/<int:exam_id>/', view_exam_result, name='student_view_exam_result'),

]

