from django import forms
from .models import Coins,News,Tools,Messages,Feedback,Company,Contents,MyGp,Support,Reply

class MessageForm(forms.ModelForm):
	class Meta:
		model=Messages
		fields=['to_user','title','text']
		labels={'to_user':'发给','title':'标题','text':'内容'}

class FeedbackForm(forms.ModelForm):
	class Meta:
		model = Feedback
		fields = ['title','text']
		labels = {'title': '标题', 'text': '内容'}

class BuyGpForm(forms.ModelForm):
	class Meta:
		model=MyGp
		fields=['company','value']
		labels={'company':'虚拟公司','value':'金额'}

class SupportForm(forms.ModelForm):
	class Meta:
		model=Support
		fields=['company','less_value','value']
		labels={'company':'虚拟公司','less_value':'当市值低于多少时充值','value':'充值金额'}

class ContentsForm(forms.ModelForm):
	class Meta:
		model=Contents
		fields=['name','text','price','file']
		labels={'name':'作品名称','text':'作品描述','price':'定价','file':'作品文件'}

class CompanyForm(forms.ModelForm):
	class Meta:
		model=Company
		fields=['name']
		labels={'name':'虚拟公司名'}

class ReplyForm(forms.ModelForm):
	class Meta:
		model=Reply
		fields=['text']
		labels={'text':'内容'}