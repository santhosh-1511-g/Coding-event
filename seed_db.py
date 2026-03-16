import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bughunt.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Student, Question

# Create Superuser
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser created: admin / admin123")

# Create a sample student if not exists
user, created = User.objects.get_or_create(username='student1')
if created:
    user.set_password('pass123')
    user.save()
    Student.objects.get_or_create(user=user, roll_number='2024CSE001')
    print("Student user created: student1 / pass123")

# Create Sample Questions
questions = [
    {
        'title': 'Python: For Loop Syntax',
        'description': 'The code below is supposed to print numbers from 0 to 4, but it has a syntax error. Fix it!',
        'buggy_code': 'for i in range(5)\n    print(i)',
        'expected_solution': 'for i in range(5):',
        'points': 10
    },
    {
        'title': 'C++: Missing Semicolon',
        'description': 'Typical beginner mistake. Fix the missing semicolon in the main function.',
        'buggy_code': '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello World"\n    return 0;\n}',
        'expected_solution': 'cout << "Hello World";',
        'points': 20
    }
]

for q in questions:
    Question.objects.get_or_create(
        title=q['title'],
        defaults={
            'description': q['description'],
            'buggy_code': q['buggy_code'],
            'expected_solution': q['expected_solution'],
            'points': q['points']
        }
    )
print("Demo questions added.")
