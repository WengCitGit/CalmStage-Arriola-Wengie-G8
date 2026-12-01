from django.urls import path
from . import views

urlpatterns = [
    path('', views.card_list_view, name='card_list'),
    path('create/', views.card_create_view, name='card_create'),
    path('<int:pk>/', views.card_detail_view, name='card_detail'),
    path('<int:pk>/edit/', views.card_update_view, name='card_update'),
    path('<int:pk>/delete/', views.card_delete_view, name='card_delete'),
    path('<int:pk>/favorite/', views.toggle_favorite_view, name='toggle_favorite'),
]