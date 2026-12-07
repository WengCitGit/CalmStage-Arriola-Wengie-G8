from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class CopingExerciseLog(models.Model):
    class ExerciseType(models.TextChoices):
        BREATHING_478 = '4-7-8', '4-7-8 Calming Breath'
        BOX_BREATHING = 'BOX', 'Box Breathing (4-4-4-4)'
        GROUNDING_54321 = '5-4-3-2-1', '5-4-3-2-1 Sensory Grounding'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exercise_logs'
    )
    exercise_type = models.CharField(
        max_length=20,
        choices=ExerciseType.choices,
        default=ExerciseType.BREATHING_478
    )
    duration_seconds = models.PositiveIntegerField(default=60)
    pre_stress = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    post_stress = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']

    @property
    def stress_change(self):
        if self.pre_stress is not None and self.post_stress is not None:
            return self.pre_stress - self.post_stress
        return None


class RehearsalSession(models.Model):
    class PacingStatus(models.TextChoices):
        ON_PACE = 'ON_PACE', 'On Pace (Green)'
        WARNING = 'WARNING', 'Near Time Limit (Yellow)'
        OVERTIME = 'OVERTIME', 'Over Time Limit (Red)'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rehearsal_sessions'
    )
    presentation_title = models.CharField(max_length=150)
    target_minutes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)]
    )
    actual_seconds = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    pacing_status = models.CharField(
        max_length=20,
        choices=PacingStatus.choices,
        default=PacingStatus.ON_PACE
    )
    pre_stress = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    post_stress = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    notes = models.TextField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def formatted_duration(self):
        mins, secs = divmod(self.actual_seconds, 60)
        return f"{mins}m {secs:02d}s"

    @property
    def stress_reduction(self):
        return self.pre_stress - self.post_stress