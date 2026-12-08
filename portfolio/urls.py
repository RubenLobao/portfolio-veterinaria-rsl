"""Rotas do app: site público, autenticação e painel staff."""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import oauth, views

urlpatterns = [
    # Site público
    path('', views.home, name='home'),
    path('book/', views.book, name='book'),
    path('cadastro/', views.client_signup, name='client_signup'),
    # Autenticação (local e Google)
    path('entrar/', auth_views.LoginView.as_view(template_name='portfolio/login.html'), name='login'),
    path('sair/', auth_views.LogoutView.as_view(), name='logout'),
    path('entrar/google/', oauth.google_login, name='google_login'),
    path('entrar/google/callback/', oauth.google_callback, name='google_callback'),
    # Painel restrito a staff
    path('painel/', views.panel, name='panel'),
    path('painel/exportar/', views.panel_export, name='panel_export'),
    path('painel/<int:pk>/', views.panel_edit, name='panel_edit'),
    path('painel/<int:pk>/excluir/', views.panel_delete, name='panel_delete'),
]
