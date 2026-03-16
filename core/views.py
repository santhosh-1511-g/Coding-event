from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Sum, Count, Case, When, IntegerField
import json

from .models import Student, Question, Submission, MCQQuestion, MCQSubmission, EventState

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        roll_number = request.POST.get('roll_number')
        
        if User.objects.filter(username=username).exists():
            return render(request, 'core/register.html', {'error': 'Username already exists.'})
        
        if Student.objects.filter(roll_number=roll_number).exists():
            return render(request, 'core/register.html', {'error': 'Roll number already registered.'})
            
        user = User.objects.create_user(username=username, password=password)
        Student.objects.create(user=user, roll_number=roll_number)
        
        login(request, user)
        return redirect('dashboard')
        
    return render(request, 'core/register.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return render(request, 'core/dashboard.html', {'error': 'Student profile not found.'})
    
    event_state, _ = EventState.objects.get_or_create(id=1)
    
    # Round 2 Questions with solve status
    questions = Question.objects.all().order_by('order')
    question_data = []
    
    last_solved = True
    for q in questions:
        is_solved = Submission.objects.filter(student=student, question=q, is_correct=True).exists()
        is_unlocked = last_solved
        question_data.append({
            'question': q,
            'is_solved': is_solved,
            'is_unlocked': is_unlocked
        })
        last_solved = is_solved

    context = {
        'questions_data': question_data,
        'student': student,
        'event_state': event_state
    }
    return render(request, 'core/dashboard.html', context)

def check_and_advance_mcq(event_state):
    """Utility to advance the MCQ if all students have submitted."""
    if event_state.current_round == 1 and event_state.active_mcq:
        total_students = Student.objects.count()
        if total_students == 0:
            return False
            
        current_submissions = MCQSubmission.objects.filter(question=event_state.active_mcq).count()
        if current_submissions >= total_students:
            next_mcq = MCQQuestion.objects.filter(order__gt=event_state.active_mcq.order).first()
            event_state.active_mcq = next_mcq
            event_state.save()
            return True
    return False

@login_required
def mcq_round_view(request):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')
    
    event_state, _ = EventState.objects.get_or_create(id=1)
    
    # Proactive check on GET as well
    if check_and_advance_mcq(event_state):
        return redirect('mcq_round')

    if event_state.current_round != 1 or not event_state.active_mcq:
        return redirect('dashboard')
    
    mcq = event_state.active_mcq
    already_submitted = MCQSubmission.objects.filter(student=student, question=mcq).exists()
    
    if request.method == 'POST' and not already_submitted:
        answer = request.POST.get('answer')
        is_correct = (answer == mcq.correct_answer)
        MCQSubmission.objects.create(
            student=student,
            question=mcq,
            answer=answer,
            is_correct=is_correct
        )
        
        # Check and advance after submission
        check_and_advance_mcq(event_state)
        return redirect('mcq_round')

    context = {
        'mcq': mcq,
        'already_submitted': already_submitted,
        'event_state': event_state
    }
    return render(request, 'core/mcq_round.html', context)

@login_required
def mcq_status_api(request):
    event_state, _ = EventState.objects.get_or_create(id=1)
    
    # Pollers trigger the advance check
    check_and_advance_mcq(event_state)
    
    return JsonResponse({
        'active_mcq_id': event_state.active_mcq.id if event_state.active_mcq else None,
        'current_round': event_state.current_round
    })

@login_required
def leaderboard_view(request):
    event_state, _ = EventState.objects.get_or_create(id=1)
    
    # Calculate Round 1 scores
    r1_scores = MCQSubmission.objects.filter(is_correct=True).values('student__user__username', 'student__roll_number').annotate(
        score=Sum('question__points')
    ).order_by('-score')
    
    # Calculate Round 2 scores
    r2_scores = Submission.objects.filter(is_correct=True).values('student__user__username', 'student__roll_number').annotate(
        score=Sum('question__points')
    ).order_by('-score')
    
    context = {
        'r1_scores': r1_scores,
        'r2_scores': r2_scores,
        'current_round': event_state.current_round
    }
    return render(request, 'core/leaderboard.html', context)

@login_required
def question_view(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')
    
    # Check eligibility for Round 2
    event_state, _ = EventState.objects.get_or_create(id=1)
    if not student.is_qualified_for_round2 and event_state.current_round == 2:
        return render(request, 'core/better_luck.html')

    # Check Sequential Logic
    previous_questions = Question.objects.filter(order__lt=question.order)
    for pq in previous_questions:
        if not Submission.objects.filter(student=student, question=pq, is_correct=True).exists():
            return redirect('dashboard')

    is_solved = Submission.objects.filter(student=student, question=question, is_correct=True).exists()
    
    # Get next question if available
    next_question = Question.objects.filter(order__gt=question.order).first()

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            submitted_code = data.get('code', '')
            
            clean_expected = question.expected_solution.strip()
            is_correct = clean_expected in submitted_code
            
            # Record submission
            Submission.objects.create(
                student=student,
                question=question,
                submitted_code=submitted_code,
                is_correct=is_correct
            )
            
            # DO NOT reveal correctness on the UI as per requirement
            return JsonResponse({'success': True, 'message': 'Code submitted successfully!'})
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    context = {
        'question': question,
        'is_solved': is_solved,
        'next_question': next_question
    }
    return render(request, 'core/question.html', context)
