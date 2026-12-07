from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg, F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import CustomUser
from .forms import ExerciseLogForm, RehearsalSessionForm
from .models import CopingExerciseLog, RehearsalSession


@login_required
@role_required(CustomUser.Role.STUDENT)
def exercises_view(request):
    if request.method == 'POST':
        form = ExerciseLogForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                log = form.save(commit=False)
                log.user = request.user
                log.save()
            messages.success(request, f"Logged completed {log.get_exercise_type_display()} session!")
            return redirect('practice_history')
        messages.error(request, "Could not log exercise session. Please check your inputs.")
    else:
        form = ExerciseLogForm()

    recent_logs = CopingExerciseLog.objects.filter(user=request.user)[:5]
    return render(request, 'practice/exercises.html', {'form': form, 'recent_logs': recent_logs})


@login_required
@role_required(CustomUser.Role.STUDENT)
def rehearsal_timer_view(request):
    if request.method == 'POST':
        form = RehearsalSessionForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                session = form.save(commit=False)
                session.user = request.user
                target_secs = session.target_minutes * 60
                ratio = session.actual_seconds / target_secs
                if ratio >= 1.0:
                    session.pacing_status = RehearsalSession.PacingStatus.OVERTIME
                elif ratio >= 0.75:
                    session.pacing_status = RehearsalSession.PacingStatus.WARNING
                else:
                    session.pacing_status = RehearsalSession.PacingStatus.ON_PACE
                session.save()
            messages.success(request, f'Rehearsal "{session.presentation_title}" saved ({session.get_pacing_status_display()}).')
            return redirect('practice_history')
        messages.error(request, "Please run the timer and fill out all required fields before saving.")
    else:
        form = RehearsalSessionForm()

    return render(request, 'practice/rehearsal_timer.html', {'form': form})


@login_required
@role_required(CustomUser.Role.STUDENT)
def practice_history_view(request):
    rehearsals = RehearsalSession.objects.select_related('user').filter(user=request.user)
    exercises = CopingExerciseLog.objects.select_related('user').filter(user=request.user)

    avg_reduction = rehearsals.aggregate(
        avg_drop=Avg(F('pre_stress') - F('post_stress'))
    )['avg_drop']

    context = {
        'rehearsals': rehearsals,
        'exercises': exercises,
        'total_rehearsals': rehearsals.count(),
        'total_exercises': exercises.count(),
        'avg_reduction': round(avg_reduction, 1) if avg_reduction is not None else None,
    }
    return render(request, 'practice/history.html', context)


@login_required
@role_required(CustomUser.Role.STUDENT)
@require_POST
def delete_rehearsal_view(request, pk):
    session = get_object_or_404(RehearsalSession, pk=pk, user=request.user)
    with transaction.atomic():
        title = session.presentation_title
        session.delete()
    messages.info(request, f'Deleted rehearsal log "{title}".')
    return redirect('practice_history')