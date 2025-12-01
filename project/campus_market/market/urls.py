from django.urls import path
from . import views
from django.urls import re_path

urlpatterns = [
    path('<int:num>', views.home, name='home'),
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('second_page/<str:file_name>', views.second_page, name='second_page'),
    path('mypage/',views.mypage,name="mypage"),
    path("show_cart/",views.show_cart,name='show_cart'),
    path("add_cart/<str:file_name>",views.add_cart,name='add_cart'),
    path("delete/<int:sid>",views.delete,name="delete"),
    path("record",views.record,name="record"),
    path("pay-success/<int:sid>",views.pay_success,name="pay_success"),
    re_path(r'^pay_success_2/(?P<str_ids>[\d,]+)/$', views.pay_success_2, name='pay_success_2'),
    path("please_login/",views.please_login,name="please_login"),
]