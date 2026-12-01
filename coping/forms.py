from django import forms
from .models import CopingCard


class StudentCustomCardForm(forms.ModelForm):
    title = forms.CharField(
        max_length=100,
        required=True,
        label="Card Title",
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Thesis Defense Calm Cue'})
    )
    card_text = forms.CharField(
        required=True,
        label="Positive Self-Talk Statement (Max 250 characters)",
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Write a short, encouraging reminder to read right before presenting...'
        })
    )

    class Meta:
        model = CopingCard
        fields = ['title', 'card_text']

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise forms.ValidationError("Card title cannot be blank.")
        return title

    def clean_card_text(self):
        text = self.cleaned_data.get('card_text', '').strip()
        if not text:
            raise forms.ValidationError("Coping card text cannot be empty.")
        if len(text) > 250:
            raise forms.ValidationError(
                f"Coping card text cannot exceed 250 characters (currently {len(text)} characters)."
            )
        return text


class AdminDefaultCardForm(forms.ModelForm):
    DEFAULT_CATEGORY_CHOICES = [
        (CopingCard.Category.REFRAMING, 'Cognitive Reframing'),
        (CopingCard.Category.GROUNDING, 'Sensory Grounding'),
        (CopingCard.Category.CONFIDENCE, 'Speaker Confidence'),
    ]

    title = forms.CharField(max_length=100, required=True, label="Card Title")
    category = forms.ChoiceField(choices=DEFAULT_CATEGORY_CHOICES, required=True)
    card_text = forms.CharField(
        required=True,
        label="Coping Statement (Max 250 characters)",
        widget=forms.Textarea(attrs={'rows': 4})
    )

    class Meta:
        model = CopingCard
        fields = ['title', 'category', 'card_text']

    def clean_card_text(self):
        text = self.cleaned_data.get('card_text', '').strip()
        if not text:
            raise forms.ValidationError("Coping card text cannot be empty.")
        if len(text) > 250:
            raise forms.ValidationError(
                f"Coping card text cannot exceed 250 characters (currently {len(text)} characters)."
            )
        return text