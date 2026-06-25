from django.db import models

# Create your models here.
class AdminUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    password = models.CharField(max_length=128)
    def __str__(self):
        return self.username

from django.utils import timezone





class Teacher(models.Model):
    Name=models.CharField(max_length=35)
    Age=models.IntegerField()
    Gender=models.CharField(max_length=12)
    email=models.CharField(max_length=50,primary_key=True)
    password=models.CharField(max_length=28)
    created_at = models.DateTimeField(auto_now_add=True)  


class Class(models.Model):
    id=models.AutoField(primary_key=True)
    Class=models.CharField(max_length=10,unique=True)
    Teachers=models.ManyToManyField(Teacher)
    created_at = models.DateTimeField(auto_now_add=True)  



class User(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    password = models.CharField(max_length=128)
    first_name = models.CharField(max_length=30, blank=True, null=True)
    last_name = models.CharField(max_length=30, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    course=models.ForeignKey(Class,on_delete=models.CASCADE,blank=True,null=True)
    def __str__(self):
        return self.username




class Exam(models.Model):
    title = models.CharField(max_length=200)
    created_by = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    encrypted = models.BooleanField(default=True)  # Exam questions are encrypted
    related_class = models.ForeignKey(Class, on_delete=models.CASCADE)  

class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="questions")
    marks = models.IntegerField()
    encrypted_text = models.BinaryField(blank=True, null=True)  # Encrypted version

class StudentAnswer(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    typed_answer = models.TextField(blank=True, null=True)
    pdf_answer = models.FileField(upload_to='answers/', blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    video = models.FileField(upload_to='exam_videos/', null=True, blank=True)


class AnswerMarking(models.Model):
    answer = models.OneToOneField(StudentAnswer, on_delete=models.CASCADE)
    marks_awarded = models.IntegerField()
    comments = models.TextField(blank=True)
    marked_by = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True)
    marked_at = models.DateTimeField(auto_now=True)
