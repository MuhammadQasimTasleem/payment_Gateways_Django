from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # root of site
    path('product/<int:product_id>/', views.product_page, name='product_page'),
    path('create-payment/<int:product_id>/', views.create_payment, name='create_payment'),
    path('success/', views.payment_success, name='payment_success'),
    path('cancel/', views.payment_cancel, name='payment_cancel'),
]