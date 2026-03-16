from django.contrib import admin
from .models import Student, Question, Submission, MCQQuestion, MCQSubmission, EventState

admin.site.register(Student)
admin.site.register(Question)
admin.site.register(Submission)
admin.site.register(MCQQuestion)
admin.site.register(MCQSubmission)
admin.site.register(EventState)
