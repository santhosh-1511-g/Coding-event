import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bughunt.settings')
django.setup()

from core.models import Student, MCQQuestion, MCQSubmission, EventState

print("--- Debug Information ---")
print(f"Total Students: {Student.objects.count()}")
for s in Student.objects.all():
    print(f"  - {s.user.username} (Roll: {s.roll_number})")

state = EventState.objects.get(id=1)
print(f"Current Round: {state.current_round}")
print(f"Active MCQ: {state.active_mcq}")

if state.active_mcq:
    subs = MCQSubmission.objects.filter(question=state.active_mcq)
    print(f"Submissions for active MCQ: {subs.count()}")
    for sub in subs:
        print(f"  - {sub.student.user.username}: {sub.answer}")

print("--- End Debug ---")
