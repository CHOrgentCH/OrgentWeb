from django.db import models
from django.contrib.auth.models import User
from datetime import date, timedelta

# 虚拟币
class Coins(models.Model):
	value=models.FloatField()
	owner=models.ForeignKey(User,on_delete=models.CASCADE)

	class Meta:
		verbose_name_plural='Orgent币账号'

	def __str__(self):
		return f"{self.owner.username} 有 {self.value} Orgent币"

# 新闻
class News(models.Model):
	title=models.CharField(max_length=50)
	text=models.TextField()
	date_added=models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural='新闻'

	def __str__(self):
		return self.title

# 功能
class Tools(models.Model):
	name=models.CharField(max_length=50)
	link=models.TextField()

	class Meta:
		verbose_name_plural='工具/网站'

	def __str__(self):
		return self.name

# 消息
class Messages(models.Model):
	owner=models.ForeignKey(User,on_delete=models.CASCADE)
	to_user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='receive')
	title=models.CharField(max_length=50)
	text=models.TextField()
	date_added=models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural='消息'

	def __str__(self):
		return f"{self.owner.username} 发给 {self.to_user.username} 的 {self.title}"

# 公共消息
class Feedback(models.Model):
	title=models.CharField(max_length=50)
	text=models.TextField()
	date_added=models.DateTimeField(auto_now_add=True)
	owner = models.ForeignKey(User,on_delete=models.CASCADE)

	class Meta:
		verbose_name_plural='公共消息（原反馈）'

	def __str__(self):
		return f"{self.title} 来自 {self.owner.username}"

# 消息回复
class Reply(models.Model):
	owner=models.ForeignKey(User,on_delete=models.CASCADE)
	text=models.TextField()
	date_added=models.DateTimeField(auto_now_add=True)
	message=models.ForeignKey(Feedback,on_delete=models.CASCADE)

	class Meta:
		ordering=['-date_added']
		verbose_name_plural="公共消息回复"

	def __str__(self):
		return self.owner.username


# 虚拟公司
class Company(models.Model):
	name=models.CharField(max_length=25)
	value=models.IntegerField()
	date_added=models.DateTimeField(auto_now_add=True)
	owner=models.OneToOneField(User,on_delete=models.CASCADE)

	class Meta:
		verbose_name_plural='虚拟公司'

	def __str__(self):
		return self.name

# 作品
class Contents(models.Model):
	name=models.CharField(max_length=50)
	price=models.IntegerField()
	text=models.TextField()
	file=models.FileField(upload_to='media/')
	owner=models.ForeignKey(User,on_delete=models.CASCADE)
	date_added=models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural='作品'

	def __str__(self):
		return f"{self.name} 来自 {self.owner.username}"

# 我的虚拟股票
class MyGp(models.Model):
	company=models.ForeignKey(Company,on_delete=models.CASCADE)
	value=models.IntegerField()
	gpvalue=models.IntegerField()
	date_added=models.DateTimeField(auto_now_add=True)
	owner=models.ForeignKey(User,on_delete=models.CASCADE)

	class Meta:
		verbose_name_plural='用户购买的虚拟股票'

	def __str__(self):
		return f"{self.owner.username} 购买了 {self.company.name} 共 {self.value} Orgent币"

# 签到
class UserSign(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    last_sign_date=models.DateField(default=date(2026,1,1))
    continuous_days=models.IntegerField(default=0)

    class Meta:
    	verbose_name_plural='签到'

    def __str__(self):
        return f"{self.user.username} 连续签到了 {self.continuous_days} 天"

# 定期支持
class Support(models.Model):
	owner=models.ForeignKey(User,on_delete=models.CASCADE)
	company=models.ForeignKey(Company,on_delete=models.CASCADE)
	less_value=models.IntegerField()
	value=models.IntegerField()
	date_added=models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural="定期支持虚拟公司记录"

	def __str__(self):
		return f"{self.owner.username} 支持了 {self.company.name} ，当 {self.company.name} 的市值低于 {self.less_value} 时，自动充值 {self.value} Orgent币。"

# 用户日志
class Userlog(models.Model):
	owner=models.ForeignKey(User,on_delete=models.CASCADE)
	text=models.TextField()

	class Meta:
		verbose_name_plural="用户日志"

	def __str__(self):
		return f"{self.owner.username}"