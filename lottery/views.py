from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Ticket, Draw
import random
from django.contrib.auth import logout


# 登录视图：自定义登录逻辑，支持错误提示
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # 基础验证：用户名和密码不为空
        if not username or not password:
            messages.error(request, '用户名和密码不能为空')
            return render(request, 'login.html')

        # 用户认证
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')  # 登录成功跳转主页
        else:
            messages.error(request, '无效的用户名或密码')
            return render(request, 'login.html')
    return render(request, 'login.html')

 
def logout_view(request):
    logout(request)  # 调用 Django 内置注销方法
    # 可添加自定义逻辑（如记录注销时间、用户行为等）
    return redirect('home')  # 注销后重定向到首页（或其他页面）

# 首页视图：展示最近5次开奖结果
def home(request):
    draws = Draw.objects.all().order_by('-id')[:5]  # 按ID倒序取最近5条
    return render(request, "home.html", {"draws": draws})

# 注册视图：使用Django自带表单，优化错误提示
def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'用户 {username} 注册成功！请登录')
            return redirect("login")
        else:
            # 提取表单错误信息
            errors = form.errors.values()
            messages.error(request, f'注册失败：{"；".join([e[0] for e in errors])}')
    else:
        form = UserCreationForm()
    return render(request, "register.html", {"form": form})

# 购买彩票视图：验证号码格式，支持随机生成不重复号码
@login_required
def buy_ticket(request):
    if request.method == "POST":
        nums_str = request.POST.get("numbers", "").strip()
        nums = None

        # 验证用户输入的号码
        if nums_str:
            num_list = nums_str.split(',')
            # 检查数量（必须5个）
            if len(num_list) != 5:
                messages.error(request, '请输入5个号码，用逗号分隔（例如：1,2,3,4,5）')
                return render(request, "buy_ticket.html")
            try:
                numbers = [int(num.strip()) for num in num_list]
                # 检查重复
                if len(set(numbers)) != 5:
                    messages.error(request, '号码不能重复')
                    return render(request, "buy_ticket.html")
                # 检查范围（1-30）
                for num in numbers:
                    if not (1 <= num <= 30):
                        messages.error(request, '号码必须在1到30之间')
                        return render(request, "buy_ticket.html")
                nums = ','.join(map(str, numbers))
            except ValueError:
                messages.error(request, '号码格式错误，请输入整数（例如：1,2,3,4,5）')
                return render(request, "buy_ticket.html")
        else:
            # 生成5个1-30的不重复随机数
            numbers = random.sample(range(1, 31), 5)
            nums = ','.join(map(str, numbers))

        # 创建彩票记录
        Ticket.objects.create(user=request.user, numbers=nums)
        messages.success(request, f'彩票购买成功！您的号码：{nums}')
        return redirect("home")
    return render(request, "buy_ticket.html")

# 我的开奖结果视图：展示当前用户的彩票记录
@login_required
def my_results(request):
    tickets = Ticket.objects.filter(user=request.user).order_by('-id')  # 按购买时间倒序
    return render(request, "results.html", {"tickets": tickets})

# 管理员仪表盘视图：仅限管理员访问，支持手动开奖
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:  # 检查是否为管理员（is_staff=True）
        messages.error(request, '无管理员权限，无法访问')
        return redirect("home")

    # 限制数据量，避免加载过慢
    tickets = Ticket.objects.all().order_by('-id')[:10]  # 最近10条彩票
    draws = Draw.objects.all().order_by('-id')[:5]       # 最近5次开奖

    if request.method == "POST":
        # 执行开奖（假设Draw模型已定义perform_draw类方法）
        try:
            winning_numbers = Draw.perform_draw()  # 生成中奖号码并保存
            messages.success(request, f'开奖成功！本期号码：{winning_numbers}')
        except Exception as e:
            messages.error(request, f'开奖失败：{str(e)}')
        return redirect("admin_dashboard")

    return render(request, "admin_dashboard.html", {"tickets": tickets, "draws": draws})