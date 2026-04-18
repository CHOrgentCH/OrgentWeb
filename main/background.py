from django.db import transaction
from .models import Company,Support,Coins,Userlog
from django.db.models.signals import post_migrate
from django.dispatch import receiver
import threading
import time
import random

UpdateGpStart=False
GpUpdater=None

class UpdateGp(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.running=True

    def stop(self):
        print("已停止自动更新。")
        self.running=False

    def run(self):
        print("已开启自动更新。")
        while self.running:
            self.updatevalue()
            time.sleep(6)

    def updatevalue(self):
        try:
            sup=Support.objects.all()
            allgp=Company.objects.all()
            if not allgp:
                return
            if not sup:
                print("当前没有人支持虚拟公司。")

            for company in allgp:
                with transaction.atomic():
                    lockgp=Company.objects.select_for_update().get(id=company.id)
                    change=random.choice([0.975,0.98,0.985,0.99,0.995,1,1.005,1.010,1.015,1.02,1.025])
                    newgp=max(0,lockgp.value*change)
                    ttttt=lockgp.value
                    lockgp.value=newgp
                    lockgp.save()
                    print("已经更新{}，当前市值{}，变动{}".format(lockgp.name,lockgp.value,(lockgp.value-ttttt)))
            for i in sup:
                coin,create=Coins.objects.get_or_create(owner=i.owner,defaults={'value':40})
                if i.company.value>50000:
                    cp=i.company
                    cp.value+=random.choice([-20000,-15000,-10000,-5000,0])
                    cp.value=max(0,cp.value)
                    logs,create=Userlog.objects.get_or_create(owner=i.owner,defaults={'text':""})
                    logs.text+=f"你支持的 {i.company} 市值过高，已关闭你的支持计划，你可以重新开始。||"
                    logs.save()
                    i.delete()
                    cp.save()
                if i.company.value < i.less_value:
                    if coin.value >= i.value:
                        coin.value-=i.value;
                        coin.value=max(0,coin.value)
                        cp=i.company
                        cp.value+=i.value
                        cp.value=max(0,cp.value)
                        coin.save()
                        cp.save()
                        print("{} 支持的 {}，市值为 {} 时自动充值了 {} ，现在市值为 {}。".format(i.owner.username,i.company.name,(i.company.value-i.value),i.value,i.company.value));

        except Exception as e:
            print("出现了错误，原因是{}".format(str(e)))           

def UpdateStart():
    global UpdateGpStart,GpUpdater
    if not UpdateGpStart:
        GpUpdater=UpdateGp()
        gpthread = threading.Thread(target=GpUpdater.start,daemon=True)
        gpthread.start()
        UpdateGpStart=True
        print("线程 UpdateGp 已运行。")

def UpdateStop():
    global UpdateGpStart,GpUpdater
    if GpUpdater and GpUpdater.is_alive():
        GpUpdater.stop()
        UpdateGpStart=False
        print("线程 UpdateGp 已停止。")