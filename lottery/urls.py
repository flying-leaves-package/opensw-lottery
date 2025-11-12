# lottery/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # 首页
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('buy_ticket/', views.buy_ticket, name='buy_ticket'),
    path('results/', views.my_results, name='results'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view, name='logout'),
]