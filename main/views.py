from django.shortcuts import render,get_object_or_404,redirect,HttpResponse
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages as sysmsg
from .models import Coins,News,Tools,Messages,Feedback,Company,Contents,MyGp,UserSign,Support,Userlog,Reply
from .forms import MessageForm,FeedbackForm,BuyGpForm,SupportForm,ContentsForm,CompanyForm,ReplyForm
from django.http import JsonResponse
from datetime import datetime,timedelta,date
from django.utils import timezone
import random

def index(request):
	news=News.objects.order_by('-date_added')
	if request.user.is_authenticated:
		logs,create=Userlog.objects.get_or_create(owner=request.user,defaults={'text':""})
		sign,_=UserSign.objects.get_or_create(user=request.user)
		todayd=date.today()
		nextgetc=(sign.continuous_days+1)*5
		mygps=MyGp.objects.filter(owner=request.user).order_by('date_added')
		coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
		two_days_ago=datetime.now()-timedelta(days=2)
		messages=Messages.objects.filter(
    		to_user=request.user,
    		date_added__gte=two_days_ago
		).order_by('-date_added')
		context={'news':news,'mygps':mygps,'coin':coin,'messages':messages,'sign':sign,'today':todayd,'nextget':nextgetc,'logs':logs}
		return render(request,'index.html',context)
	else:
		str_ms="你还没有登录，不能查看该内容"
		coin_ms=0.0
		context={'news':news,'mygps':str_ms,'coin':coin_ms}
		return render(request,'index.html',context)

def contents(request):
	contents=Contents.objects.only('date_added').order_by('-date_added')
	context={'contents':contents}
	return render(request,'contents.html',context)

@login_required
def content(request,content_id):
	content=Contents.objects.get(id=content_id)
	coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
	context={'content':content,'coin':coin}
	return render(request,'content.html',context)

@login_required
def messages(request):
	messages=Messages.objects.filter(to_user=request.user)
	send_messages=Messages.objects.filter(owner=request.user)
	if request.method != 'POST':
		form=MessageForm()
	else:
		form=MessageForm(request.POST)
		if form.is_valid():
			newform1 = form.save(commit=False)
			newform1.owner = request.user
			newform1.save()
			return HttpResponseRedirect(reverse('main:messages'))
	context={'messages':messages,'form':form,'sendmsg':send_messages}
	return render(request,'messages.html',context)

@login_required
def public_message(request):
	feedback=Feedback.objects.order_by('-date_added')
	if request.method != 'POST':
		form = FeedbackForm()
	else:
		form = FeedbackForm(request.POST)
		if form.is_valid():
			newform = form.save(commit=False)
			newform.owner = request.user
			newform.save()
			return HttpResponseRedirect(reverse('main:public_message'))
	context = {'feedbacks': feedback, 'form': form}
	return render(request,'feedback.html',context)

def tools(request):
	tools=Tools.objects.order_by('name')
	context={'tools':tools}
	return render(request,'tools.html',context)

@login_required
def buy_contents(request,content_id):
	content=get_object_or_404(Contents, id=content_id)
	if request.user!=content.owner:
		logs,create=Userlog.objects.get_or_create(owner=request.user,defaults={'text':""})
		logs1,create=Userlog.objects.get_or_create(owner=content.owner,defaults={'text':""})
		coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
		coin1,create=Coins.objects.get_or_create(owner=content.owner,defaults={'value':40})
		if coin.value < content.price:
			sysmsg.error(request,"Orgent币不足。")
			return redirect(reverse('users:profile'))
		coin.value-=content.price
		tmpc=coin.value
		coin1.value+=content.price
		tmpd=coin1.value
		coin1.save()
		coin.save()
		strb=f"你花费 {content.price} Orgent币购买了 {content.owner.username} 发布的 {content.name}，当前剩余 {tmpc} Orgent币。||"
		strr=f"{request.user.username} 花费了 {content.price} Orgent币购买了你发布的 {content.name}，你获得了 {content.price} Orgent币，当前剩余 {tmpd} Orgent币。||"
		logs.text+=strb
		logs1.text+=strr
		logs.save()
		logs1.save()
	context={'link':content.file.url}
	return render(request,'strip.html',context)

@login_required
def stocks(request):
	from .background import UpdateStart
	UpdateStart()
	company=Company.objects.all()
	mycpy=Company.objects.filter(owner=request.user)
	mygp=MyGp.objects.filter(owner=request.user).order_by('date_added')
	mysp=Support.objects.filter(owner=request.user).order_by('date_added')
	cpysp=None
	if mycpy:
		cpysp=Support.objects.filter(company=mycpy[0])
	coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
	if request.method != 'POST':
		form=BuyGpForm()
	else:
		form=BuyGpForm(request.POST)
		if form.is_valid():
			newform=form.save(commit=False)
			selectgp=form.cleaned_data['company']
			selectvalue=form.cleaned_data['value']
			tempvalue=0.1*selectvalue
			selectvalue=selectvalue+tempvalue
			if coin.value < int(selectvalue):
				sysmsg.error(request,"Orgent币不足。")
			else:
				if selectvalue >= 0:
					newform.owner=request.user
					newform.gpvalue=selectgp.value
					coin.value-=int(selectvalue)
					coin.save()
					newform.save()
					sysmsg.success(request,"成功购买 {} 共{} Orgent币，手续费共{} Orgent币。".format(selectgp.name,selectvalue,tempvalue))
					return HttpResponseRedirect(reverse('main:stocks'))
				else:
					sysmsg.error(request,"无效的投资金额。")

	context={'form':form,'companies':company,'mygps':mygp,'coins':coin,'support':mysp,'mycpy':mycpy,'cpysp':cpysp}
	return render(request,'stocks.html',context)

@login_required
def supportgp(request):
	sppp=Support.objects.order_by('-date_added')
	coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
	if request.method != 'POST':
		form=SupportForm()
	else:
		form=SupportForm(request.POST)
		if form.is_valid():
			newform=form.save(commit=False)
			gpname=form.cleaned_data['company']
			gpless=form.cleaned_data['less_value']
			gpvalue=form.cleaned_data['value']
			if gpvalue > 200:
				sysmsg.error(request,"你一次支持的金额过多，不能超过200 Orgent币")
				return HttpResponseRedirect(reverse('main:supportgp'))
			newform.owner=request.user
			newform.save()
			sysmsg.success(request,f"你支持了 {gpname.name} ，当 {gpname.name} 的市值低于 {gpless} 时，自动充值 {gpvalue} Orgent币。")
			return HttpResponseRedirect(reverse('main:supportgp'))
	context={'form':form,'support':sppp,'coins':coin}
	return render(request,'support_gp.html',context)

@login_required
def deletesp(request,sp_id):
	sp=get_object_or_404(Support,owner=request.user,id=sp_id)
	sp.delete()
	sysmsg.success(request,"成功取消了该支持计划。")
	return HttpResponseRedirect(reverse('main:supportgp'))

def get_company_values(request):
	companies=Company.objects.all()
	data={
		'code':200,
		'msg':'success',
		'names':[str(company.name) for company in companies],
		'values':[int(company.value) for company in companies],
	}
	return JsonResponse(data)

def echarts(request):
	return render(request,'echarts.js')

@login_required
def soldgp(request,gp_id):
	mygp=get_object_or_404(MyGp, id=gp_id,owner=request.user)
	coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
	nowgpvalue=mygp.company.value
	nowprice=mygp.value*nowgpvalue/mygp.gpvalue*1.0;
	coin.value+=float(nowprice*0.93)
	coin.value=round(coin.value,2)
	coin.save()
	mygp.delete()
	sysmsg.success(request,"成功卖出该虚拟股票。你获得了{} Orgent币（包括卖出时扣除的手续费）。手续费共{} Orgent币。当前剩余{} Orgent币".format(round((nowprice*0.93)-mygp.value,2),round(nowprice*0.07,2),coin.value))
	return HttpResponseRedirect(reverse('main:stocks'))

PRIZES = [20, 0, 10, 0, 30, 0, 0, 50, 5, 0]

@login_required
def lottery(request):
    coins, _ = Coins.objects.get_or_create(owner=request.user, defaults={'value': 40.00})
    return render(request, 'lottery.html', {'user_coins': coins.value})

@login_required
def lottery_play(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'msg': '仅支持POST请求'})
    user = request.user
    coins, _ = Coins.objects.get_or_create(owner=user, defaults={'value': 40.00})
    if coins.value < 10:
        return JsonResponse({
            'code': 402,
            'msg': 'Orgent币不足',
            'current_coins': coins.value
        })
    coins.value -= 10
    coins.save()
    index = random.randint(0, 9)
    win_coins = PRIZES[index]
    if win_coins > 0:
        coins.value += win_coins
        coins.save()

    return JsonResponse({
        'code': 200,
        'index': index,
        'win_coins': win_coins,
        'current_coins': coins.value
    })

@login_required
def get_user_coins(request):
    coins, _ = Coins.objects.get_or_create(owner=request.user, defaults={'value': 40.00})
    return JsonResponse({
        'code': 200,
        'current_coins': coins.value
    })

@login_required
def deletemsg(request,msg_id):
	mymsg=get_object_or_404(Messages, id=msg_id,owner=request.user)
	mymsg.delete()
	sysmsg.success(request,"成功删除该消息。")
	return HttpResponseRedirect(reverse('main:messages'))

@login_required
def editmsg(request,msg_id):
	msg=Messages.objects.get(id=msg_id)
	if request.method != 'POST':
		form=MessageForm(instance=msg)
	else:
		form=MessageForm(instance=msg,data=request.POST)
		if form.is_valid():
			newform1 = form.save(commit=False)
			newform1.owner = request.user
			newform1.save()
			return HttpResponseRedirect(reverse('main:messages'))
	context={'form':form,'msg':msg}
	return render(request,'edit_messages.html',context)

@login_required
def deletepublicmsg(request,pmsg_id):
	mymsg=get_object_or_404(Feedback, id=pmsg_id,owner=request.user)
	mymsg.delete()
	sysmsg.success(request,"成功删除该消息。")
	return HttpResponseRedirect(reverse('main:public_message'))

@login_required
def editpublicmsg(request,pmsg_id):
	msg=Feedback.objects.get(id=pmsg_id)
	if request.method != 'POST':
		form=FeedbackForm(instance=msg)
	else:
		form=FeedbackForm(instance=msg,data=request.POST)
		if form.is_valid():
			newform1 = form.save(commit=False)
			newform1.owner = request.user
			newform1.save()
			return HttpResponseRedirect(reverse('main:public_message'))
	context={'form':form,'msg':msg}
	return render(request,'edit_public_messages.html',context)

@login_required
def viewmsg(request,msg_id):
	msg=Messages.objects.get(id=msg_id)
	context={'msg':msg}
	return render(request,'viewmsg.html',context)

@login_required
def viewpmsg(request,pmsg_id):
	msg=Feedback.objects.get(id=pmsg_id)
	rep=Reply.objects.filter(message=msg)
	context={'msg':msg,'reply':rep}
	return render(request,'viewpmsg.html',context)

@login_required
def sign_in(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse('main:index'))
    user=request.user
    today=date.today()
    yesterday=today-timedelta(days=1)
    sign,created=UserSign.objects.get_or_create(user=user)
    if sign.last_sign_date==today:
        return HttpResponseRedirect(reverse('main:index'))
    if sign.last_sign_date==yesterday:
        sign.continuous_days+=1
    else:
        sign.continuous_days=1
    sign.last_sign_date=today
    sign.save()
    reward=sign.continuous_days*5
    coins,_=Coins.objects.get_or_create(owner=user)
    coins.value+=reward
    coins.save()
    return HttpResponseRedirect(reverse('main:index'))

def news(request):
	news=News.objects.order_by('-date_added')
	context={'news':news}
	return render(request,'news.html',context)

@login_required
def add_content(request):
	if request.method != 'POST':
		form=ContentsForm()
	else:
		form=ContentsForm(request.POST,request.FILES)
		if form.is_valid():
			form1=form.save(commit=False)
			form1.owner=request.user
			form1.save()
			return HttpResponseRedirect(reverse('main:contents'))
	context={'form':form}
	return render(request,'new_content.html',context)

@login_required
def add_company(request):
	if request.method != 'POST':
		form=CompanyForm()
	else:
		form=CompanyForm(request.POST)
		if form.is_valid():
			form1=form.save(commit=False)
			cpname=form.cleaned_data['name']
			cccp=Company.objects.filter(name=cpname)
			if cccp:
				sysmsg.error(request,"不能创建重复的虚拟公司。")
				return HttpResponseRedirect(reverse('main:stocks'))
			form1.owner=request.user
			form1.value=1000
			form1.save()
			logs,create=Userlog.objects.get_or_create(owner=request.user,defaults={'text':""})
			logs.text+=f"成功创建虚拟公司。||"
			logs.save()
			sysmsg.success(request,f"成功创建虚拟公司。")
			return HttpResponseRedirect(reverse('main:stocks'))
	context={'form':form}
	return render(request,'new_company.html',context)

@login_required
def del_company(request,py_id):
	cp=Company.objects.get(id=py_id)
	coin,create=Coins.objects.get_or_create(owner=request.user,defaults={'value':40})
	tp1=cp.value-1000
	coin.value+=cp.value
	coin.value-=1000
	tp2=coin.value
	logs,create=Userlog.objects.get_or_create(owner=request.user,defaults={'text':""})
	logs.text+=f"成功破产了你的虚拟公司，剩余市值减去初始市值1000后共 {tp1} Orgent币已经转入，账号剩余 {tp2} Orgent币。||"
	logs.save()
	coin.save()
	cp.delete()
	sysmsg.success(request,f"成功破产了你的虚拟公司，剩余市值减去初始市值1000后共 {tp1} Orgent币已经转入，账号剩余 {tp2} Orgent币。")
	return HttpResponseRedirect(reverse('main:stocks'))

@login_required
def add_reply(request,msg_id):
	msg=Feedback.objects.get(id=msg_id)
	if request.method != 'POST':
		form=ReplyForm()
	else:
		form=ReplyForm(request.POST)
		if form.is_valid():
			form1=form.save(commit=False)
			form1.owner=request.user
			form1.message=Feedback.objects.get(id=msg_id)
			form1.save()
			return HttpResponseRedirect(reverse('main:public_message'))
	context={'form':form,'msg':msg}
	return render(request,'new_reply.html',context)

@login_required
def del_reply(request,msg_id,r_id):
	r=Reply.objects.get(id=r_id)
	r.delete()
	return HttpResponseRedirect(reverse('main:public_message'))