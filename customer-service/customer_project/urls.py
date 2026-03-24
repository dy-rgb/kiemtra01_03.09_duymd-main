"""
URL configuration for customer_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from app.views import (
    CustomerRegistrationView,
    CustomTokenObtainPairView,
    CustomerProfileView,
    search_products_view,
    product_details_view,
    search_history_view
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # Authentication
    path('api/auth/register/', CustomerRegistrationView.as_view(), name='customer-register'),
    path('api/auth/login/', CustomTokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    # Customer Profile
    path('api/profile/', CustomerProfileView.as_view(), name='customer-profile'),
    # Product Search
    path('api/search/', search_products_view, name='search-products'),
    path('api/product-details/', product_details_view, name='product-details'),
    # Search History
    path('api/search-history/', search_history_view, name='search-history'),
]
