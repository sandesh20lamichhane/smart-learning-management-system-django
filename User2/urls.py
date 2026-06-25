from django.urls import path
from .views import *


app_name="User2"

urlpatterns = [
path('', home, name='home'),
path('create-exam/', create_exam, name='create_exam'),
path('add-questions/<int:exam_id>/', add_questions, name='add_questions'),
    path('delete-question/<int:question_id>/', delete_question, name='delete_question'),
path('teacher/exams/', teacher_exam_list, name='teacher_exam_list'),
path('teacher/exams/<int:exam_id>/submissions/', view_exam_submissions, name='view_exam_submissions'),
path('teacher/exams/<int:exam_id>/submissions/<int:student_id>/', view_single_submission, name='view_single_submission'),
path('mark-all-answers/', mark_all_answers, name='mark_all_answers'),

]
