from django.urls import path
from . import views

urlpatterns = [
    path('exercises/', views.exercises_view, name='practice_exercises'),
    path('rehearsal/', views.rehearsal_timer_view, name='rehearsal_timer'),
    path('history/', views.practice_history_view, name='practice_history'),
    path('rehearsal/<int:pk>/delete/', views.delete_rehearsal_view, name='delete_rehearsal'),
]