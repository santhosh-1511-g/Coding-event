from django.db import models
from django.contrib.auth.models import User

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=50, unique=True)
    is_qualified_for_round2 = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} ({self.roll_number})"

class MCQQuestion(models.Model):
    text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    time_limit = models.IntegerField(default=30, help_text="Time in seconds for this question")
    points = models.IntegerField(default=5)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"MCQ: {self.text[:50]}"

class MCQSubmission(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    question = models.ForeignKey(MCQQuestion, on_delete=models.CASCADE)
    answer = models.CharField(max_length=1)
    is_correct = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

class Question(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    buggy_code = models.TextField()
    expected_solution = models.TextField(help_text="The exact substring to check within the submitted code for correctness.")
    points = models.IntegerField(default=10)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

class Submission(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    submitted_code = models.TextField()
    is_correct = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        status = "Correct" if self.is_correct else "Wrong"
        return f"{self.student.user.username} - {self.question.title} - {status}"

class EventState(models.Model):
    current_round = models.IntegerField(default=1, choices=[(1, 'Round 1: MCQs'), (2, 'Round 2: Debugging')])
    active_mcq = models.ForeignKey(MCQQuestion, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Event State"

    def __str__(self):
        return f"Round {self.current_round} - Active MCQ: {self.active_mcq}"
