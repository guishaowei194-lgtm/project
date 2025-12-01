from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
import os
from django.conf import settings
from .models import Goods,Cart
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views import View
from django.utils import timezone
from .models import Order,OrderItem
import random
import uuid
import string
from django.core.paginator import Paginator

def home(request,num=1):
    folder_path = os.path.join(settings.BASE_DIR, "market/static/market/picture")
    keyword=request.GET.get("keyword",None)
    mywhere=""
    if keyword is not None:
        list=Goods.objects.filter(name__contains=keyword)
        mywhere="?keyword="+keyword
    else:
        list=Goods.objects.all()
    p=Paginator(list,14)
    if num<1:
        num=1
    if num>p.num_pages:
        num=p.num_pages
    good_list=p.page(num)
    items = []
    for good in good_list:
        img_url=f"/static/market/picture/{good.image}"
        items.append({
            "img_url": img_url,
            "name": good.name,
            "price":good.price,
            "intro":good.desc,
            "f":good.image,
            })
    return render(request, "market/home.html", {"items": items,"pIndex":num,"pagelist":p.page_range,"mywhere":mywhere})

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "market/register.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "market/login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("home")

def second_page(request,file_name):
    good=Goods.objects.get(image=file_name)
    context={"url": f"/static/market/picture/{file_name}",
                "name":good.name,
                "price":good.price,
                "intro":good.desc,
                "file_name":file_name,
                "id":good.id,
             }
    return render(request,"market/second_page.html",context)

def mypage(request):
    return render(request,"market/mypage.html")

@login_required
def add_cart(request,file_name):
    user=request.user
    goods=Goods.objects.get(image=file_name)
    cart_item,created=Cart.objects.get_or_create(user=user,goods=goods)
    if not created:
        cart_item.count+=1
        cart_item.save()
    return redirect('second_page',file_name=file_name)

@login_required
def show_cart(request):
    cart_items=Cart.objects.filter(user=request.user)
    total_price=sum(item.goods.price*item.count for item in cart_items)
    items=[]
    ids=[]
    num=0
    for item in cart_items:
        good=Goods.objects.get(name=item.goods)
        num+=item.count
        subtotal=good.price*item.count
        context={
            "url":f"/static/market/picture/{good.image}",
            "price":good.price,
            "intro":good.desc,
            "name":good.name,
            "count":item.count,
            "id":item.id,
            "subtotal":subtotal,
            "file_name":good.image,
        }
        items.append(context)
        ids.append(item.id)
    str_ids=",".join(map(str,ids))
    return render(request,"market/show_cart.html",{"items":items,"total_price":total_price,"num":num,"str_ids":str_ids})

def delete(request,sid=0):
    cart_items=Cart.objects.get(id=sid)
    cart_items.delete()
    return redirect('show_cart')
    
def record(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items').order_by("-create_time")
    return render(request, "market/record.html", {"orders": orders})

@login_required
def pay_success(request,sid=0):
    goods=Goods.objects.get(id=sid)
    current_user=request.user
    order_no = f"ORDER_{timezone.now().strftime('%Y%m%d')}_{str(uuid.uuid4())[:3].upper()}"
    order = Order.objects.create(
        order_id=order_no,
        user=current_user,
        total_amount=goods.price, 
        status='paid'
    ) 
    OrderItem.objects.create(
        order=order,
        product_id=goods.id,
        product_name=goods.name,
        quantity=1,
        price=goods.price
    ) 
    context = {
        "order_no": order.order_id,
        "goods_name": goods.name,
        "goods_price": goods.price,
        "order_time": order.create_time.strftime("%Y-%m-%d %H:%M:%S")
    }
    return render(request, "market/pay_success.html", context)

@login_required
def pay_success_2(request,str_ids=0):
    ids=list(map(int,str_ids.split(",")))
    for sid in ids:
        goods=Cart.objects.get(id=sid)
        current_user=request.user
        order_no = f"ORDER_{timezone.now().strftime('%Y%m%d')}_{str(uuid.uuid4())[:3].upper()}"
        order = Order.objects.create(
            order_id=order_no,
            user=current_user,
            total_amount=goods.goods.price, 
            status='paid'
        ) 
        OrderItem.objects.create(
            order=order,
            product_id=goods.id,
            product_name=goods.goods.name,
            quantity=1, 
            price=goods.goods.price,
        ) 
        goods.delete()

    return render(request, "market/pay_success_2.html")

def please_login(request):
    return render(request,'market/please_login.html')


