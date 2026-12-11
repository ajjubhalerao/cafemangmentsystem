from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('menu/', views.menu_view, name='menu'),
    path('menu/delete/<int:food_id>/', views.delete_food_view, name='delete_food'),
    path('order/', views.place_order_view, name='place_order'),
    path('bill/<int:order_id>/', views.bill_view, name='bill'),
]
