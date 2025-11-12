from django.db import models
from django.contrib.auth.models import User
import random

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # 关联用户
    numbers = models.CharField(max_length=20)  # 存储号码（如"1,2,3,4,5"）
    purchase_time = models.DateTimeField(auto_now_add=True)  # 购买时间

    def __str__(self):
        return f"{self.user.username} - {self.numbers}"

class Draw(models.Model):
    winning_numbers = models.CharField(max_length=20)  # 中奖号码
    draw_time = models.DateTimeField(auto_now_add=True)  # 开奖时间

    @classmethod
    def perform_draw(cls):
        # 生成5个1-30的不重复随机数作为中奖号码
        winning_numbers = random.sample(range(1, 31), 5)
        winning_numbers_str = ','.join(map(str, winning_numbers))
        cls.objects.create(winning_numbers=winning_numbers_str)
        return winning_numbers_str

    def __str__(self):
        return f"Draw {self.id} - {self.winning_numbers}"
        
# Create your models here.