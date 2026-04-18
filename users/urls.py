from django.urls import path
from django.contrib.auth.views import LoginView
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('changepwd/', views.change_password, name='changepwd'),
    path('profile/', views.profile, name='profile'),
    path('delete/', views.delete_account, name='delete'),
    path('transfer/', views.transfer, name='transfer'),
    path('transfer/do/', views.dotransfer, name='dotransfer'),
]