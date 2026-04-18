from django.shortcuts import render,redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.models import User
from django.contrib.auth import update_session_auth_hash
from main.models import Coins,News,Tools,Messages,Feedback,Company,Contents

@login_required
def logout_view(request):
	logout(request)
	return HttpResponseRedirect(reverse('main:index'))

def register(request):
	if request.method!='POST':
		form=UserCreationForm()
	else:
		form=UserCreationForm(data=request.POST)
		if form.is_valid():
			new_user=form.save()
			Coins.objects.get_or_create(owner=new_user, defaults={'value': 40})
			authenticated_user=authenticate(username=new_user.username,password=request.POST['password1'])
			login(request,authenticated_user)
			return HttpResponseRedirect(reverse('main:index'))
	context={'form':form}
	return render(request,'register.html',context)

@login_required
def change_password(request):
    if request.method != 'POST':
        form = PasswordChangeForm(user=request.user)
    else:
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request,form.user)
            return HttpResponseRedirect(reverse('main:index'))
    context = {'form': form}
    return render(request, 'change_password.html', context)

@login_required
def profile(request):
	coin,created=Coins.objects.get_or_create(owner=request.user,defaults={'value': 40})
	context={'user_info': request.user,'coin_balance': coin.value}
	return render(request,'profile.html',context)

@login_required
def delete_account(request):
	request.user.delete()
	return HttpResponseRedirect(reverse('main:index'))

@login_required
def transfer(request):
	coin,created=Coins.objects.get_or_create(owner=request.user,defaults={'value': 40})
	context={'coins':coin}
	return render(request,'transfer.html',context)

@login_required
def dotransfer(request):
	if request.method != 'POST':
		return redirect(reverse('users:transfer'))

	to_user=request.POST.get('to_user').strip()
	to_coin=request.POST.get('to_coin').strip()

	if not to_user:
		messages.error(request,"Orgent ID不能为空。")
		return redirect(reverse('users:transfer'))

	try:
		to_coin=int(to_coin)
	except ValueError:
		messages.error(request,"转账金额无效。")
		return redirect(reverse('users:transfer'))

	if to_coin <= 0:
		messages.error(request,"转账金额必须大于0。")
		return redirect(reverse('users:transfer'))

	if to_user == str(request.user):
		messages.error(request,"不能向自己转账。")
		return redirect(reverse('users:transfer'))

	try:
		to_user=User.objects.get(username=to_user)
	except User.DoesNotExist:
		messages.error(request,"该 Orgent ID 不存在。")
		return redirect(reverse('users:transfer'))

	coin,created=Coins.objects.get_or_create(owner=request.user,defaults={'value': 40})
	toucoin,created=Coins.objects.get_or_create(owner=to_user,defaults={'value': 40})

	if coin.value < to_coin:
		return redirect(reverse('users:transfer'))

	coin.value-=to_coin;
	coin.save()
	toucoin.value+=to_coin;
	toucoin.save()
	messages.success(request,"成功转账。")
	return redirect(reverse('users:transfer'))