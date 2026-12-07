from django import forms
from .models import CopingExerciseLog, RehearsalSession

STRESS_CHOICES = [
    (1, '1 - Calm & Steady'),
    (2, '2 - Mildly Nervous'),
    (3, '3 - Moderately Tense'),
    (4, '4 - High Anxiety'),
    (5, '5 - Overwhelmed'),
]


class ExerciseLogForm(forms.ModelForm):
    pre_stress = forms.TypedChoiceField(
        choices=[('', 'Skip check-in')] + STRESS_CHOICES,
        coerce=int,
        required=False,
        label="Stress Before Exercise (1-5)"
    )
    post_stress = forms.TypedChoiceField(
        choices=[('', 'Skip check-in')] + STRESS_CHOICES,
        coerce=int,
        required=False,
        label="Stress After Exercise (1-5)"
    )

    class Meta:
        model = CopingExerciseLog
        fields = ['exercise_type', 'duration_seconds', 'pre_stress', 'post_stress']


class RehearsalSessionForm(forms.ModelForm):
    presentation_title = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., CSIT327 Final System Defense'})
    )
    target_minutes = forms.IntegerField(min_value=1, max_value=120, initial=5)
    actual_seconds = forms.IntegerField(min_value=1, widget=forms.HiddenInput())
    pre_stress = forms.TypedChoiceField(choices=STRESS_CHOICES, coerce=int, label="Pre-Session Stress (1-5)")
    post_stress = forms.TypedChoiceField(choices=STRESS_CHOICES, coerce=int, label="Post-Session Stress (1-5)")

    class Meta:
        model = RehearsalSession
        fields = ['presentation_title', 'target_minutes', 'actual_seconds', 'pre_stress', 'post_stress', 'notes']

    def clean_presentation_title(self):
        title = self.cleaned_data.get('presentation_title', '').strip()
        if not title:
            raise forms.ValidationError("Presentation title cannot be blank.")
        return title