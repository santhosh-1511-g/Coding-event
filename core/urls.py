from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('question/<int:question_id>/', views.question_view, name='question'),
    path('round1/', views.mcq_round_view, name='mcq_round'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('api/mcq-status/', views.mcq_status_api, name='mcq_status_api'),
]
