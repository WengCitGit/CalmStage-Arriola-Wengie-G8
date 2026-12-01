from django.contrib import admin
from .models import CopingCard, UserFavoriteCard


@admin.register(CopingCard)
class CopingCardAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_custom', 'created_by', 'created_at')
    list_filter = ('category', 'is_custom')
    search_fields = ('title', 'card_text')


@admin.register(UserFavoriteCard)
class UserFavoriteCardAdmin(admin.ModelAdmin):
    list_display = ('user', 'card', 'favorited_at')