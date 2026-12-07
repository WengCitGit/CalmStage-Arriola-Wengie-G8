from django.conf import settings
from django.db import models


class PresentationReview(models.Model):
    class SourceType(models.TextChoices):
        PPTX = 'PPTX', 'PowerPoint Deck (.pptx)'
        SCRIPT = 'SCRIPT', 'Presentation Script'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='presentation_reviews'
    )
    title = models.CharField(max_length=150)
    source_type = models.CharField(max_length=10, choices=SourceType.choices)
    extracted_text = models.TextField()
    overall_summary = models.TextField()
    strengths = models.JSONField(default=list)
    improvements = models.JSONField(default=list)
    qa_pairs = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_source_type_display()})"