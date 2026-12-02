from django.conf import settings
from django.core.validators import MaxLengthValidator
from django.db import models


class CopingCard(models.Model):
    class Category(models.TextChoices):
        REFRAMING = 'Reframing', 'Cognitive Reframing'
        GROUNDING = 'Grounding', 'Sensory Grounding'
        CONFIDENCE = 'Confidence', 'Speaker Confidence'
        CUSTOM = 'Custom', 'Personal Custom'

    title = models.CharField(max_length=100)
    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.REFRAMING
    )
    card_text = models.TextField(
        max_length=250,
        validators=[MaxLengthValidator(250)]
    )
    is_custom = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_coping_cards',
        null=True,
        blank=True
    )
    favorited_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='UserFavoriteCard',
        related_name='favorite_coping_cards',
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.category})"


class UserFavoriteCard(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorite_entries'
    )
    card = models.ForeignKey(
        CopingCard,
        on_delete=models.CASCADE,
        related_name='favorited_entries'
    )
    favorited_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'card')
        ordering = ['-favorited_at']

    def __str__(self):
        return f"{self.user.username} -> {self.card.title}"