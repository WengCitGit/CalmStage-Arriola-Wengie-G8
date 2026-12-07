from django.urls import path
from . import views

urlpatterns = [
    path('', views.coach_dashboard_view, name='ai_coach_dashboard'),
    path('review/<int:pk>/', views.coach_review_detail_view, name='coach_review_detail'),
    path('review/<int:pk>/delete/', views.coach_review_delete_view, name='coach_review_delete'),
]