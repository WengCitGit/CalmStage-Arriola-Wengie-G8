from django import forms


class PresentationCoachForm(forms.Form):
    title = forms.CharField(
        max_length=150,
        required=True,
        label="Presentation Title",
        widget=forms.TextInput(attrs={'placeholder': 'e.g., CalmStage Capstone Defense'})
    )
    pptx_file = forms.FileField(
        required=False,
        label="Upload PowerPoint (.pptx, max 5 MB)"
    )
    script_text = forms.CharField(
        required=False,
        label="Or Paste Your Presentation Script",
        widget=forms.Textarea(attrs={'rows': 6, 'placeholder': 'Paste your speaking script or slide outline here...'})
    )

    def clean(self):
        cleaned = super().clean()
        pptx = cleaned.get('pptx_file')
        script = (cleaned.get('script_text') or '').strip()

        if not pptx and not script:
            raise forms.ValidationError("Please upload a .pptx file or paste your presentation script.")

        if pptx:
            if not pptx.name.lower().endswith('.pptx'):
                self.add_error('pptx_file', "Only .pptx PowerPoint files are supported.")
            if pptx.size > 5 * 1024 * 1024:
                self.add_error('pptx_file', "PowerPoint file must be 5 MB or smaller.")
        elif len(script) < 40:
            self.add_error('script_text', "Please enter at least 40 characters so the AI coach can analyze your script.")

        return cleaned