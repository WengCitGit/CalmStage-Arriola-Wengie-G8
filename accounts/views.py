from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.db.models import Avg, F
from django.shortcuts import redirect, render

from coping.models import CopingCard, UserFavoriteCard
from practice.models import CopingExerciseLog, RehearsalSession
from .decorators import role_required
from .forms import AccountRegistrationForm, UserProfileUpdateForm
from .models import CustomUser


def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AccountRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
            messages.success(
                request,
                f"Your CalmStage {user.get_role_display()} account has been created! Please log in."
            )
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors highlighted below.")
    else:
        form = AccountRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back to CalmStage, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, "You have been safely logged out of CalmStage.")
        return redirect('login')
    return redirect('dashboard')


@login_required
def dashboard_redirect_view(request):
    if request.user.role == CustomUser.Role.ADMIN:
        return redirect('admin_dashboard')
    elif request.user.role == CustomUser.Role.TEACHER:
        return redirect('teacher_dashboard')
    return redirect('student_dashboard')


@login_required
@role_required(CustomUser.Role.STUDENT)
def student_dashboard_view(request):
    favorite_count = UserFavoriteCard.objects.filter(user=request.user).count()
    custom_card_count = CopingCard.objects.filter(is_custom=True, created_by=request.user).count()
    default_card_count = CopingCard.objects.filter(is_custom=False).count()

    exercise_count = CopingExerciseLog.objects.filter(user=request.user).count()
    rehearsal_qs = RehearsalSession.objects.filter(user=request.user)
    rehearsal_count = rehearsal_qs.count()

    avg_drop = rehearsal_qs.aggregate(
        drop=Avg(F('pre_stress') - F('post_stress'))
    )['drop']
    avg_stress_reduction = round(avg_drop, 1) if avg_drop is not None else None

    context = {
        'page_title': 'Student Coping Dashboard',
        'favorite_count': favorite_count,
        'custom_card_count': custom_card_count,
        'default_card_count': default_card_count,
        'exercise_count': exercise_count,
        'rehearsal_count': rehearsal_count,
        'avg_stress_reduction': avg_stress_reduction,
        'coping_tools': [
            {
                'title': 'Guided Self-Talk & Coping Cards',
                'desc': f'Browse {default_card_count} curated prompts, {custom_card_count} custom cards, and {favorite_count} favorites.',
                'badge': 'EP-03 • Active',
                'url_name': 'card_list',
                'cta_label': 'Open Card Library',
                'active': True,
            },
            {
                'title': 'Breathing & Grounding Exercises',
                'desc': f'Guided 4-7-8, Box Breathing, and 5-4-3-2-1 sensory grounding ({exercise_count} sessions logged).',
                'badge': 'EP-02 • Active',
                'url_name': 'practice_exercises',
                'cta_label': 'Start Calming Session',
                'active': True,
            },
            {
                'title': 'Mock Presentation Pacing Timer',
                'desc': 'Rehearse with real-time Green, Yellow, and Red pacing cues plus pre/post stress check-ins.',
                'badge': 'EP-04 • Active',
                'url_name': 'rehearsal_timer',
                'cta_label': 'Launch Timer',
                'active': True,
            },
            {
                'title': 'Rehearsal History & Stress Analytics',
                'desc': f'Review {rehearsal_count} logged rehearsals and track your pre-to-post stress reduction trends.',
                'badge': 'EP-05 & EP-06 • Active',
                'url_name': 'practice_history',
                'cta_label': 'View Analytics',
                'active': True,
            },
            {
                'title': 'AI Presentation Deck & Script Coach',
                'desc': 'Upload a .pptx deck or paste a script for AI delivery feedback and defense Q&A prep.',
                'badge': 'EP-07 • Active',
                'url_name': 'ai_coach_dashboard',
                'cta_label': 'Open AI Coach',
                'active': True,
            },
        ]
    }
    return render(request, 'accounts/student_dashboard.html', context)


@login_required
@role_required(CustomUser.Role.TEACHER)
def teacher_dashboard_view(request):
    students = CustomUser.objects.filter(role=CustomUser.Role.STUDENT).order_by('last_name', 'first_name')
    default_card_count = CopingCard.objects.filter(is_custom=False).count()

    # Anonymized aggregate class readiness & stress metrics (EP-06)
    all_rehearsals = RehearsalSession.objects.all()
    total_rehearsals = all_rehearsals.count()
    total_exercises = CopingExerciseLog.objects.count()
    on_pace_count = all_rehearsals.filter(pacing_status=RehearsalSession.PacingStatus.ON_PACE).count()
    pacing_readiness_pct = round((on_pace_count / total_rehearsals) * 100) if total_rehearsals else 0

    stress_agg = all_rehearsals.aggregate(
        avg_pre=Avg('pre_stress'),
        avg_post=Avg('post_stress'),
        avg_drop=Avg(F('pre_stress') - F('post_stress')),
    )
    avg_pre_stress = round(stress_agg['avg_pre'], 1) if stress_agg['avg_pre'] is not None else None
    avg_post_stress = round(stress_agg['avg_post'], 1) if stress_agg['avg_post'] is not None else None
    avg_stress_reduction = round(stress_agg['avg_drop'], 1) if stress_agg['avg_drop'] is not None else None

    context = {
        'page_title': 'Teacher Dashboard',
        'students': students,
        'student_count': students.count(),
        'default_card_count': default_card_count,
        'total_rehearsals': total_rehearsals,
        'total_exercises': total_exercises,
        'on_pace_count': on_pace_count,
        'pacing_readiness_pct': pacing_readiness_pct,
        'avg_pre_stress': avg_pre_stress,
        'avg_post_stress': avg_post_stress,
        'avg_stress_reduction': avg_stress_reduction,
    }
    return render(request, 'accounts/teacher_dashboard.html', context)


@login_required
@role_required(CustomUser.Role.ADMIN)
def admin_dashboard_view(request):
    total_students = CustomUser.objects.filter(role=CustomUser.Role.STUDENT).count()
    total_teachers = CustomUser.objects.filter(role=CustomUser.Role.TEACHER).count()
    total_admins = CustomUser.objects.filter(role=CustomUser.Role.ADMIN).count()
    default_card_count = CopingCard.objects.filter(is_custom=False).count()
    recent_users = CustomUser.objects.order_by('-date_joined')[:5]

    context = {
        'page_title': 'Wellness Admin Dashboard',
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_admins': total_admins,
        'default_card_count': default_card_count,
        'recent_users': recent_users,
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'profile_user': request.user})


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Could not update profile. Please check the errors below.")
    else:
        form = UserProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})