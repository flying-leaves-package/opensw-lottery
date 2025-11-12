from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from lottery import views

urlpatterns = [
    path('admin/', admin.site.urls),  # Django自带管理后台
    # 应用路由挂载到根路径，访问路径如/login/、/register/
    path('', include('lottery.urls')),
    # 登出路由：使用Django自带视图，登出后跳转登录页
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    # 根路径主页
    path('', views.home, name='home'),
]