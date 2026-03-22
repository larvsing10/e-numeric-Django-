from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path("recherche/", views.recherche, name="recherche"),
    path("mail/<str:mail_id>/", views.mail_detail, name="mail_detail"),
    path("threads/", views.threads, name="threads"),
    path("thread/<str:mail_id>/", views.thread_detail, name="thread_detail"),
    path('graphe/', views.graphe, name='graphe'),
]