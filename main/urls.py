from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('contents/', views.contents, name='contents'),
    path('messages/', views.messages, name='messages'),
    path('public_message/', views.public_message, name='public_message'),
    path('stocks/', views.stocks, name='stocks'),
    path('tools/', views.tools, name='tools'),
    path('contents/<int:content_id>/', views.content, name="content"),
    path('contents/<int:content_id>/buy/', views.buy_contents, name="buy_content"),
    path('api/GpValues/', views.get_company_values, name='get_company_values'),
    path('use_echarts/', views.echarts, name='echarts'),
    path('soldGp/<int:gp_id>/', views.soldgp, name='soldgp'),
    path('lottery/', views.lottery, name='lottery'),
    path('lottery/play/', views.lottery_play, name='lottery_play'),
    path('messages/<int:msg_id>/delete',views.deletemsg,name='deletemsg'),
    path('messages/<int:msg_id>/edit',views.editmsg,name='editmsg'),
    path('public_message/<int:pmsg_id>/delete',views.deletepublicmsg,name='deletepublicmsg'),
    path('public_message/<int:pmsg_id>/edit',views.editpublicmsg,name='editpublicmsg'),
    path('messages/<int:msg_id>/',views.viewmsg,name='viewmsg'),
    path('public_message/<int:pmsg_id>/',views.viewpmsg,name='viewpmsg'),
    path('sign/',views.sign_in,name='sign'),
    path('news/',views.news,name='news'),
    path('supportgp/',views.supportgp,name='supportgp'),
    path('supportgp/<int:sp_id>/delete',views.deletesp,name='deletesp'),
    path('contents/add_content',views.add_content,name='newcnt'),
    path('stocks/add_company',views.add_company,name='newcpy'),
    path('stocks/del_company/<int:py_id>',views.del_company,name='delcpy'),
    path('public_message/<int:msg_id>/new_reply',views.add_reply,name='add_reply'),
    path('public_message/<int:msg_id>/replies/<int:r_id>/delete',views.del_reply,name='del_reply'),
]