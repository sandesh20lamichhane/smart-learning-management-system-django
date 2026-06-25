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
    ob=User.objects.get(username=username)
    return ob

@csrf_exempt
def user_home(request):
    return render(request, 'User/home.html',{})




def view_profile(request):
    user = userdetls(request)
    return render(request, 'User/view_profile.html', {'user': user})


def edit_profile(request):
    user =userdetls(request)
    if request.method == 'POST':
        data = json.loads(request.body)
        user.username = data.get('username', user.username)
        user.email = data.get('email', user.email)
        user.phone_number = data.get('phone_number', user.phone_number)
        user.address = data.get('address', user.address)
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        if data['date_of_birth']!="":
            user.date_of_birth = data.get('date_of_birth', user.date_of_birth)
        user.save()
        return JsonResponse({'message': 'Profile updated successfully'})
    return render(request, 'User/edit_profile.html', {'user': user})


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages  
from django.utils import timezone
from django.db.models import Exists, OuterRef

def student_exam_list(request):
    student = userdetls(request)
    student_class = student.course
    now = timezone.localtime(timezone.now())


    print(now)

    answered_exam = StudentAnswer.objects.filter(
        student=student,
        question__exam=OuterRef('pk')
    )

    exams = Exam.objects.annotate(
        already_attempted=Exists(answered_exam)
    ).filter(
        related_class=student_class,
        start_time__lte=now,
        end_time__gte=now,
        already_attempted=False
    )
    print(exams)

    return render(request, 'User/student_exam_list.html', {
        'exams': exams
    })

import os
from User2.utils.encryption import *

KEY_FILE = "private_key.pem"

if not os.path.exists(KEY_FILE):
    private_key, public_key = generate_keys()

    with open("private_key.pem", "wb") as f:
        f.write(private_key)

    with open("public_key.pem", "wb") as f:
        f.write(public_key)

with open(KEY_FILE, "rb") as f:
    PRIVATE_KEY = f.read()

def student_attend_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    student = userdetls(request)
    now = timezone.now()

    # Check if already submitted
    if StudentAnswer.objects.filter(student=student, question__exam=exam).exists():
        return render(request, 'Student/student_exam_page.html', {
            'exam': exam,
            'error': 'You have already submitted this exam.'
        })

    # Time check
    if now < exam.start_time or now > exam.end_time:
        return render(request, 'Student/student_exam_page.html', {
            'exam': exam,
            'error': 'You can only attend this exam between the scheduled time.'
        })

    # On submit
    if request.method == 'POST':
    
        video_file = request.FILES.get('video_blob')

        for question in exam.questions.all():
            typed = request.POST.get(f'typed_answer_{question.id}')
            pdf = request.FILES.get(f'pdf_answer_{question.id}')

            StudentAnswer.objects.create(
                student=student,
                question=question,
                typed_answer=typed if typed else None,
                pdf_answer=pdf if pdf else None,
                video=video_file if video_file else None
            )

        messages.success(request, "Exam submitted successfully.")
        return redirect('User:student_exam_list')

    # Decrypt questions
    questions = []
    for q in exam.questions.all():
        try:
            decrypted = decrypt_text(q.encrypted_text, PRIVATE_KEY)
        except:
            decrypted = "[DECRYPT ERROR]"
        questions.append({'id': q.id, 'decrypted_text': decrypted, 'marks': q.marks})

    return render(request, 'User/student_exam_page.html', {
        'exam': exam,
        'questions': questions
    })





def attended_exams(request):
    student = userdetls(request)
    exam_ids = StudentAnswer.objects.filter(student=student).values_list('question__exam', flat=True).distinct()
    exams = Exam.objects.filter(id__in=exam_ids)
    return render(request, 'User/student_attended_exams.html', {'exams': exams})



def view_exam_result(request, exam_id):
    student = userdetls(request)
    exam = get_object_or_404(Exam, id=exam_id)

    answers = StudentAnswer.objects.filter(student=student, question__exam=exam).select_related('question')

    result_list = []
    for ans in answers:
        question_text = decrypt_text(ans.question.encrypted_text, PRIVATE_KEY)
        marking = getattr(ans, 'answermarking', None)

        result_list.append({
            'question_text': question_text,
            'typed_answer': ans.typed_answer,
            'pdf_answer': ans.pdf_answer,
            'marks_awarded': marking.marks_awarded if marking else None,
            'comments': marking.comments if marking else None,
        })

    return render(request, 'User/student_exam_result_detail.html', {
        'exam': exam,
        'answers': result_list
    })
