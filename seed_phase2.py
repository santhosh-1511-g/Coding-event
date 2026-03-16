import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bughunt.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Student, Question, MCQQuestion, EventState

# 1. Update Debugging Questions with Orders
q1 = Question.objects.filter(title='Python: For Loop Syntax').first()
if q1:
    q1.order = 1
    q1.save()

q2 = Question.objects.filter(title='C++: Missing Semicolon').first()
if q2:
    q2.order = 2
    q2.save()

# 2. Add MCQs
mcqs = [
    {
        'text': 'Which of the following is NOT a fundamental feature of OOP?',
        'a': 'Abstraction', 'b': 'Polymorphism', 'c': 'Compilation', 'd': 'Inheritance',
        'correct': 'C', 'time': 15, 'order': 1
    },
    {
        'text': 'What is the time complexity of searching for an element in a balanced Binary Search Tree?',
        'a': 'O(n)', 'b': 'O(log n)', 'c': 'O(n log n)', 'd': 'O(1)',
        'correct': 'B', 'time': 20, 'order': 2
    },
    {
        'text': 'In Python, which keyword is used to handle exceptions?',
        'a': 'catch', 'b': 'except', 'c': 'throw', 'd': 'error',
        'correct': 'B', 'time': 10, 'order': 3
    }
]

for m in mcqs:
    MCQQuestion.objects.get_or_create(
        text=m['text'],
        defaults={
            'option_a': m['a'],
            'option_b': m['b'],
            'option_c': m['c'],
            'option_d': m['d'],
            'correct_answer': m['correct'],
            'time_limit': m['time'],
            'order': m['order']
        }
    )

# 3. Setup Event State
first_mcq = MCQQuestion.objects.order_by('order').first()
state, _ = EventState.objects.get_or_create(id=1)
state.current_round = 1
state.active_mcq = first_mcq
state.save()

# 4. Ensure student1 is qualified for testing Round 2 later
student_user = User.objects.filter(username='student1').first()
if student_user:
    student = student_user.student
    student.is_qualified_for_round2 = True
    student.save()

print("Phase 2 Seed Complete:")
print(f"Current Round: {state.current_round}")
print(f"Active MCQ: {state.active_mcq.text[:50] if state.active_mcq else 'None'}")
print("Student 'student1' is now qualified for Round 2 (for testing).")
