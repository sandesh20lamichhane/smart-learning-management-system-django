from django.shortcuts import render
from django.shortcuts import render, redirect
from django.http import JsonResponse
from Admin.models import *
from django.contrib.auth.hashers import make_password
import json
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404, redirect

# Create your views here.

def userdetls(request):
    username = request.session.get('username')
    ob=Teacher.objects.get(email=username)
    return ob


@csrf_exempt
def home(request):
        # Fetch classes, students, and homework assignments for the teacher
    teacher=userdetls(request)
    teacher_classes = Class.objects.filter(Teachers=userdetls(request))
    teacher_students = User.objects.filter(course__in=teacher_classes)

    context = {
        'user': teacher,
        'teacher_classes': teacher_classes,
        'teacher_students': teacher_students,
    }
    

    return render(request, 'Teacher/home.html',context)




from django.http import HttpResponseForbidden

import os

PUBLIC_KEY_PATH = os.path.join(os.path.dirname(__file__), 'public_key.pem')

with open(PUBLIC_KEY_PATH, 'rb') as f:
    PUBLIC_KEY = f.read()



def create_exam(request):
    if request.method == 'POST':
        title = request.POST['title']
        start_time = request.POST['start_time']
        end_time = request.POST['end_time']
        class_id = request.POST['class_id']

        teacher = userdetls(request)
        related_class = Class.objects.get(id=class_id)

        exam = Exam.objects.create(
            title=title,
            start_time=start_time,
            end_time=end_time,
            created_by=teacher,
            related_class=related_class
        )
        return redirect('User2:add_questions', exam_id=exam.id)

    classes = Class.objects.all()
    return render(request, 'Teacher/create_exam.html', {'classes': classes})



from .utils.encryption import decrypt_text

with open('private_key.pem', 'rb') as f:
    PRIVATE_KEY = f.read()


from django.contrib import messages
from .utils.encryption import encrypt_text
import os

def add_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    # Handle adding new question
    if request.method == 'POST' and 'add_question' in request.POST:
        question_text = request.POST['question_text']
        marks = int(request.POST['marks'])
        encrypted = encrypt_text(question_text, PUBLIC_KEY)

        Question.objects.create(
            exam=exam,
            marks=marks,
            encrypted_text=encrypted
        )
        messages.success(request, "Question added successfully.")
        return redirect('User2:add_questions', exam_id=exam.id)

    # Handle editing question
    if request.method == 'POST' and 'edit_question' in request.POST:
        question_id = request.POST['question_id']
        question = get_object_or_404(Question, id=question_id)
        question_text = request.POST['question_text']
        marks = int(request.POST['marks'])

        encrypted = encrypt_text(question_text, PUBLIC_KEY)
        question.encrypted_text = encrypted
        question.marks = marks
        question.save()

        messages.success(request, "Question updated successfully.")
        return redirect('User2:add_questions', exam_id=exam.id)

    # Decrypt questions for display
    decrypted_questions = []
    for q in exam.questions.all():
        try:
            decrypted = decrypt_text(q.encrypted_text, PRIVATE_KEY)
        except:
            decrypted = "[DECRYPTION ERROR]"
        decrypted_questions.append({
            'id': q.id,
            'decrypted_text': decrypted,
            'marks': q.marks
        })
        
    # Handle edit mode
    edit_id = request.GET.get('edit_id')
    edit_question = None
    if edit_id:
        q = get_object_or_404(Question, id=edit_id)
        try:
            decrypted = decrypt_text(q.encrypted_text, PRIVATE_KEY)
        except:
            decrypted = ""
        edit_question = {
            'id': q.id,
            'decrypted_text': decrypted,
            'marks': q.marks
        }

    return render(request, 'Teacher/add_questions.html', {
        'exam': exam,
        'questions': decrypted_questions,  # Show only decrypted
        'edit_question': edit_question     # A single dict or None
    })



def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    exam_id = question.exam.id
    question.delete()
    messages.success(request, "Question deleted successfully.")
    return redirect('User2:add_questions', exam_id=exam_id)


def teacher_exam_list(request):
    teacher = userdetls(request)
    exams = Exam.objects.filter(created_by=teacher)
    return render(request, 'Teacher/teacher_exam_list.html', {'exams': exams})


def view_exam_submissions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, created_by=userdetls(request))
    answers = StudentAnswer.objects.filter(question__exam=exam).select_related('student', 'question')



    private_key_path = 'private_key.pem'
    with open(private_key_path, 'rb') as f:
        private_key_bytes = f.read()

    # Decrypt each question
    for ans in answers:
        try:
            ans.decrypted_question = decrypt_text(ans.question.encrypted_text, private_key_bytes)
        except Exception as e:
            ans.decrypted_question = f"[Decryption Failed: {e}]"

    return render(request, 'Teacher/exam_submissions.html', {
        'exam': exam,
        'answers': answers
    })
from collections import defaultdict

def view_exam_submissions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    answers = StudentAnswer.objects.filter(question__exam=exam)

    submitted_students = set(answer.student for answer in answers)

    return render(request, 'Teacher/exam_submissions.html', {
        'exam': exam,
        'submitted_students': submitted_students,
    })




def view_single_submission(request, exam_id, student_id):
    exam = get_object_or_404(Exam, id=exam_id)
    answers = StudentAnswer.objects.filter(question__exam=exam, student_id=student_id).select_related('question')

    private_key_path = "private_key.pem"
    with open(private_key_path, "rb") as f:
        private_key = f.read()

    decrypted_data = []
    for answer in answers:
        decrypted_question = decrypt_text(answer.question.encrypted_text, private_key) if answer.question.encrypted_text else ""
        marking = AnswerMarking.objects.filter(answer=answer).first()  # fetch mark/comment if any
        decrypted_data.append({
            'answer': answer,
            'question_text': decrypted_question,
            'marking': marking
        })

    return render(request, 'Teacher/view_single_submission.html', {
        'exam': exam,
        'student': answers.first().student if answers else None,
        'decrypted_data': decrypted_data,
        'video': answers.first().video if answers and answers.first().video else None
    })



from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages

@csrf_exempt
def mark_all_answers(request):
    if request.method == 'POST':
        teacher = userdetls(request)  # use your function to get logged-in teacher
        answer_ids = request.POST.getlist('answer_ids')

        for aid in answer_ids:
            try:
                answer = StudentAnswer.objects.get(id=aid)
                marks = request.POST.get(f'marks_{aid}')
                comments = request.POST.get(f'comments_{aid}', '')

                AnswerMarking.objects.update_or_create(
                    answer=answer,
                    defaults={
                        'marks_awarded': marks,
                        'comments': comments,
                        'marked_by': teacher
                    }
                )
            except StudentAnswer.DoesNotExist:
                continue

        messages.success(request, 'All marks saved successfully.')
        return redirect('User2:view_exam_submissions', exam_id=request.POST.get('exam_id'))

    return redirect('User2:view_exam_submissions', exam_id=request.POST.get('exam_id'))
