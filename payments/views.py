import stripe
import uuid
import razorpay
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Product, Order

stripe.api_key = settings.STRIPE_SECRET_KEY

# initialize razorpay client
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def product_page(request, product_id):
    product = Product.objects.get(id=product_id)
    return render(request, 'payments/product.html', {'product': product})

def create_payment(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    order = Order.objects.create(
        product=product,
        order_id=str(uuid.uuid4()),
        payment_method=request.POST.get('payment_method', 'stripe')
    )

    if request.POST.get('payment_method') == 'stripe':
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': product.name,
                    },
                    'unit_amount': int(product.price * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('payment_success')),
            cancel_url=request.build_absolute_uri(reverse('payment_cancel')),
        )
        return redirect(checkout_session.url)

    elif request.POST.get('payment_method') == 'razorpay':
        # Razorpay expects amount in smallest currency unit (paise for INR)
        # Adjust currency & amount according to your product currency.
        amount_paise = int(product.price * 100)  # if product.price in INR
        razorpay_order = razorpay_client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "receipt": order.order_id,
            "payment_capture": "1"
        })
        context = {
            "product": product,
            "order": order,
            "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            "razorpay_order_id": razorpay_order.get('id'),
            "amount_paise": amount_paise,
            "currency": "INR",
        }
        return render(request, "payments/razorpay_checkout.html", context)

    else:
        return redirect('product_page', product_id=product.id)

def payment_success(request):
    return render(request, 'payments/success.html')

def payment_cancel(request):
    return render(request, 'payments/cancel.html')

def home(request):
    products = Product.objects.all()
    return render(request, 'payments/index.html', {'products': products})