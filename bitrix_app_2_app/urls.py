"""
URL configuration for bitrix_app_2_app project.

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
from django.urls import path
from qr_generator_app import views

urlpatterns = [
    path('', views.index, name='index'),
    path('index_after', views.index_after, name='index_after'),
    path('generate_qr_form', views.generate_qr_form, name='generate_qr_form'),
    path('product/<str:token>/', views.product_view, name='product_view'),
]
