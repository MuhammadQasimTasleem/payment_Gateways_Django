# Payment Gateways Django — README

Overview
--------
This project demonstrates integration of two payment gateways in a Django app:
- Stripe (Checkout)
- Razorpay (Checkout)

It includes:
- Django project: `payment_site`
- App: `payments`
- Models: `Product`, `Order`
- Templates: product listing, product detail, Stripe redirect, Razorpay checkout, success, cancel
- Static CSS: `payments/static/payments/css/style.css`
- Media support for product images

Prerequisites (Windows / PowerShell)
-----------------------------------
- Python 3.8+
- Git (optional)
- Virtual environment recommended

Setup — local development
-------------------------
Open PowerShell in project root (where `manage.py` is):

1. Create & activate venv (if not already):
```powershell
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:
```powershell
pip install -r requirements.txt
# if requirements.txt missing or you need to add:
pip install django stripe razorpay python-dotenv Pillow
pip freeze > requirements.txt
```

3. Create `.env` (project root) and add secrets — DO NOT COMMIT `.env`:
```text
# filepath: .env
DJANGO_SECRET_KEY=<generated_django_secret>
DEBUG=True

# Stripe (test)
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...

# Razorpay (test)
RAZORPAY_KEY_ID=rzp_test_...
RAZORPAY_KEY_SECRET=...
```

4. Ensure `.gitignore` contains:
```
.env
venv/
db.sqlite3
__pycache__/
*.pyc
```

5. Apply migrations and create superuser:
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

6. (Optional) Add sample product via admin or shell:
```powershell
python manage.py runserver
# visit http://127.0.0.1:8000/admin/ and add Products
# OR via shell:
python manage.py shell
>>> from payments.models import Product
>>> Product.objects.create(name='Demo', price='9.99', description='Test', )
>>> exit()
```

Run server:
```powershell
python manage.py runserver
# Open http://127.0.0.1:8000/
```

Where code lives
----------------
- Project settings: `payment_site/settings.py` — loads env via python-dotenv
- URLs: `payment_site/urls.py` (includes `payments.urls`)
- App: `payments/`
  - models: `payments/models.py` (Product, Order)
  - views: `payments/views.py` (home, product_page, create_payment, success, cancel)
  - urls: `payments/urls.py`
  - templates: `payments/templates/payments/` (index.html, product.html, razorpay_checkout.html, success.html, cancel.html)
  - static css: `payments/static/payments/css/style.css`

Stripe Integration — summary & testing
-------------------------------------
1. Get test keys:
   - Sign in at https://dashboard.stripe.com → Developers → API keys
   - Copy `Publishable key` and `Secret key` (use test keys)

2. Add keys to `.env` (STRIPE_PUBLIC_KEY, STRIPE_SECRET_KEY).

3. In views, stripe is configured:
```python
import stripe
from django.conf import settings
stripe.api_key = settings.STRIPE_SECRET_KEY
```

4. Stripe Checkout session is created server-side and user is redirected to Stripe-hosted checkout. Use test card:
- Card number: 4242 4242 4242 4242
- Any future expiry, CVC, postal code

Razorpay Integration — summary & testing
---------------------------------------
1. Create Razorpay account and get test keys:
   - Sign in at https://razorpay.com → Dashboard → Test mode → API Keys → Generate Key

2. Add keys to `.env` (RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET).

3. Server creates a Razorpay order using Razorpay Python SDK (amount in paise for INR). Template `razorpay_checkout.html` loads Razorpay checkout JS and calls `Razorpay(options)` with order_id.

4. Test flow:
   - Use Razorpay test cards or the checkout popup (in test mode real card isn't charged).
   - For production, verify signature on server side.

Server-side Razorpay signature verification (recommended)
--------------------------------------------------------
Add endpoint to verify payment. Example (snippet for `views.py`):

```python
# verify snippet (do not forget imports)
from django.views.decorators.csrf import csrf_exempt
import razorpay
from django.http import JsonResponse

@csrf_exempt
def verify_razorpay(request):
    if request.method == "POST":
        data = request.POST
        params_dict = {
            'razorpay_order_id': data.get('razorpay_order_id'),
            'razorpay_payment_id': data.get('razorpay_payment_id'),
            'razorpay_signature': data.get('razorpay_signature')
        }
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        try:
            client.utility.verify_payment_signature(params_dict)
            # mark order as paid
            return JsonResponse({'status':'success'})
        except razorpay.errors.SignatureVerificationError:
            return JsonResponse({'status':'failed'}, status=400)
```

Notes, security & deployment
---------------------------
- Never commit `.env` or API secrets. Use environment variables in production (Heroku config vars, system env, Docker secrets, CI secrets).
- If secrets were pushed to Git, rotate them immediately.
- For production:
  - Use HTTPS
  - Use webhooks for Stripe and Razorpay to confirm payments instead of relying solely on return URLs.
  - Store only non-sensitive identifiers in DB; do not store secret keys.
- Static files: `payments/static/` used in templates. `MEDIA_ROOT` and `MEDIA_URL` are configured for image uploads. Install Pillow.

Useful commands & tips
----------------------
- Generate Django secret key:
```powershell
python - <<'PY'
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
PY
```

- Test Razorpay client from Django shell:
```powershell
python manage.py shell
>>> import os, razorpay
>>> client = razorpay.Client(auth=(os.getenv('RAZORPAY_KEY_ID'), os.getenv('RAZORPAY_KEY_SECRET')))
>>> client.order.create({"amount":100, "currency":"INR", "receipt":"test", "payment_capture":"1"})
```

Removing secrets from git history (if needed)
---------------------------------------------
If you accidentally committed secrets:
1. Add `.env` to `.gitignore`
2. Remove tracked file and commit:
```bash
git rm --cached .env
git commit -m "Remove .env from tracking"
git push
```
3. If secrets were inside other files (like settings.py), rewrite history using `git filter-repo` or BFG and then rotate keys in provider dashboards.

Further improvements
--------------------
- Add Stripe webhook endpoint to mark orders paid.
- Implement Razorpay webhook / signature verification and persist payment info.
- Add tests for payment flows using mocks.
- Improve error handling and logging.

Contact / References
--------------------
- Stripe API docs: https://stripe.com/docs/api
- Stripe Checkout docs: https://stripe.com/docs/payments/checkout
- Razorpay docs: https://razorpay.com/docs/
- python-dotenv: https://pypi.org/project/python-dotenv/

This README describes what to update and where in this repository. If you want, I can:
- produce ready-to-paste code for Razorpay verification endpoint and URL,
- provide a short deployment checklist for Azure/AWS/Heroku.
Which would you like next?