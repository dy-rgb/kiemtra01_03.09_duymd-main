"""
URL configuration for api_gateway project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/settings/
"""
from django.contrib import admin
from django.urls import path, include
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('gateway/', views.index, name='gateway_home'),
    path('gateway/staff/', views.staff_dashboard, name='staff_dashboard'),
    path('gateway/staff/update-stock/', views.update_stock, name='update_stock'),
    path('gateway/customer/', views.customer_interface, name='customer_interface'),
    path('gateway/customer/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('health/', views.health_check, name='health_check'),
]
