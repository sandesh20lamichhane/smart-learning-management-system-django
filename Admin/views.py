from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import *
from django.contrib.auth.hashers import make_password
import json
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404, redirect
from django.utils.timezone import now, timedelta


# Create your views here.
@csrf_exempt
def admin_home(request):
    recent_days = 30
    recent_users = User.objects.filter(date_joined__gte=now() - timedelta(days=recent_days)).order_by('-date_joined')
    recent_teachers = Teacher.objects.filter(created_at__gte=now() - timedelta(days=recent_days)).order_by('-created_at')
    recent_classes = Class.objects.filter(created_at__gte=now() - timedelta(days=recent_days)).order_by('-created_at')

    activities = []

    for user in recent_users:
        activities.append(f"✔️ New student registered: {user.first_name} {user.last_name} (Class {user.course.Class if user.course else 'N/A'})")

    for teacher in recent_teachers:
        activities.append(f"✔️ Teacher added: {teacher.Name}")

    for cl in recent_classes:
        activities.append(f"✔️ New class created: {cl.Class}")

    # Optional: sort by datetime (if needed, attach timestamp to each)
    activities = activities[:10]  # Limit to recent 10

    return render(request, 'Admin/home.html', {
        'activities': activities
    })

def view_all_users(request):
    users = User.objects.all()
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            if user.is_active:
                user.is_active = False
                user.save()
            else:
                user.is_active = True
                user.save()
            return JsonResponse({'message': 'User blocked successfully'})
        except User.DoesNotExist:
            return JsonResponse({'message': 'User not found'})
    return render(request, 'Admin/admin_viewusers.html', {'users': users})


@csrf_exempt
def add_teacher(request):
    
    if request.method == "POST":
        try:
            name = request.POST.get("name")
            age = request.POST.get("age")
            gender = request.POST.get("gender")
            email = request.POST.get("email")
            password = request.POST.get("password")

            if name and age and gender and email and password:
                Teacher.objects.create(Name=name, Age=age, Gender=gender, email=email, password=password)
                return redirect("Admin:view_teachers") 
        except Exception as e:
            return render(request, "Admin/add_teacher.html",{"d":1})

    return render(request, "Admin/add_teacher.html")

def view_teachers(request):
    teachers = Teacher.objects.all()
    return render(request, 'Admin/view_teachers.html', {'teachers': teachers})


def create_class(request):
    if request.method == "POST":
        class_name = request.POST.get("class_name")
        teacher_emails = request.POST.getlist("teachers")
        
        if Class.objects.filter(Class=class_name).exists():
            return render(request, 'Admin/create_class.html', {'teachers': Teacher.objects.all(), 'error': 'Class already exists!'})

        new_class = Class(Class=class_name)
        new_class.save()

        teachers = Teacher.objects.filter(email__in=teacher_emails)
        new_class.Teachers.set(teachers)  # Assign multiple teachers
        new_class.save()

        return redirect("Admin:view_classes")

    teachers = Teacher.objects.all()
    return render(request, "Admin/create_class.html", {"teachers": teachers})

# View All Classes
def view_classes(request):
    classes = Class.objects.all()
    return render(request, "Admin/view_classes.html", {"classes": classes})

# Edit Class
def edit_class(request, class_id):
    class_obj = get_object_or_404(Class, id=class_id)
    
    if request.method == "POST":
        class_name = request.POST.get("class_name")
        teacher_emails = request.POST.getlist("teachers")

        class_obj.Class = class_name
        class_obj.Teachers.set(Teacher.objects.filter(email__in=teacher_emails))
        class_obj.save()

        return redirect("Admin:view_classes")

    teachers = Teacher.objects.all()
    return render(request, "Admin/create_class.html", {"class_obj": class_obj, "teachers": teachers})

def delete_class(request, class_id):
    class_obj = get_object_or_404(Class, id=class_id)
    class_obj.delete()
    return redirect("Admin:view_classes")


def view_users(request):
    users = User.objects.all()
    return render(request, "Admin/admin_viewusers.html", {"users": users})

# Edit User
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    courses = Class.objects.all()

    if request.method == "POST":
        user.username = request.POST.get("username")
        user.email = request.POST.get("email")
        user.phone_number = request.POST.get("phone_number")
        user.address = request.POST.get("address")
        
        course_id = request.POST.get("course")
        user.course = Class.objects.get(id=course_id) if course_id else None
        
        user.save()
        return redirect("Admin:view_all_users")

    return render(request, "Admin/edit_user.html", {"user": user, "courses": courses})

# Delete User
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect("Admin:view_all_users")


def admin_exam_list(request):
    exams = Exam.objects.all().order_by('-start_time')
    return render(request, 'Admin/exam_list.html', {'exams': exams})



def admin_exam_submissions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    # Get unique students who submitted to this exam
    student_ids = StudentAnswer.objects.filter(question__exam=exam).values_list('student', flat=True).distinct()

    # For each student, pick one answer (to show video and submission date)
    student_submissions = []
    for student_id in student_ids:
        one_answer = StudentAnswer.objects.filter(question__exam=exam, student_id=student_id).first()
        if one_answer:
            student_submissions.append(one_answer)

    return render(request, 'Admin/exam_submissions.html', {
        'exam': exam,
        'student_submissions': student_submissions
    })

def approve_reappear(request, exam_id, student_id):
    if request.method == 'POST':
        StudentAnswer.objects.filter(student_id=student_id, question__exam_id=exam_id).delete()
    return redirect('Admin:admin_exam_submissions', exam_id=exam_id)
