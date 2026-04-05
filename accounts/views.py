from uuid import uuid4
import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth import logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import PaymentMethod, UserProfile
import stripe

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


def logout_view(request):
    """Log out the current user and redirect to home."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('pages:home')


def signup(request):
    """Register a new user account and create Stripe customer."""
    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        email = (request.POST.get('email') or '').strip()
        company = (request.POST.get('company') or '').strip()
        phone = (request.POST.get('phone') or '').strip()

        if form.is_valid():
            user = form.save(commit=False)
            user.email = email
            user.save()

            profile = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'company': company,
                    'phone': phone,
                }
            )[0]

            # Create Stripe customer for this user
            try:
                stripe_customer = stripe.Customer.create(
                    email=email,
                    name=user.get_full_name() or user.username,
                    metadata={
                        'django_user_id': str(user.id),
                        'company': company,
                    }
                )
                profile.stripe_customer_id = stripe_customer.id
                profile.save()
            except stripe.error.StripeError as e:
                messages.warning(request, f'Could not create payment account: {str(e)}')

            login(request, user)
            messages.success(request, 'Account created successfully.')
            return redirect('accounts:payment_methods')
    else:
        form = UserCreationForm()

    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def payment_methods(request):
    """List all saved payment methods for the logged-in user"""
    profile = UserProfile.objects.get_or_create(user=request.user)[0]
    methods = PaymentMethod.objects.filter(user=request.user, is_active=True)
    return render(request, 'accounts/payment_methods.html', {
        'payment_methods': methods,
        'stripe_publishable_key': getattr(settings, 'STRIPE_PUBLISHABLE_KEY', ''),
        'stripe_customer_id': profile.stripe_customer_id,
    })


@login_required
def create_setup_intent(request):
    """Create a Stripe SetupIntent for card capture"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    profile = UserProfile.objects.get_or_create(user=request.user)[0]
    
    try:
        # Create or get Stripe customer
        if not profile.stripe_customer_id:
            stripe_customer = stripe.Customer.create(
                email=request.user.email,
                name=request.user.get_full_name() or request.user.username,
                metadata={'django_user_id': str(request.user.id)}
            )
            profile.stripe_customer_id = stripe_customer.id
            profile.save()
        
        # Create SetupIntent for this customer
        setup_intent = stripe.SetupIntent.create(
            customer=profile.stripe_customer_id,
            payment_method_types=['card'],
            metadata={'django_user_id': str(request.user.id)}
        )
        
        return JsonResponse({
            'client_secret': setup_intent.client_secret,
        })
    except stripe.error.StripeError as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def add_payment_method(request):
    """Add a new payment method using Stripe Elements"""
    profile = UserProfile.objects.get_or_create(user=request.user)[0]
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            payment_method_id = (data.get('payment_method_id') or '').strip()
            set_default = data.get('set_default', False)
            
            if not payment_method_id:
                return JsonResponse({'error': 'No payment method provided'}, status=400)
            
            # Retrieve the payment method from Stripe to get card details
            payment_method = stripe.PaymentMethod.retrieve(payment_method_id)
            
            # Save payment method to our database
            billing_details = payment_method.get('billing_details') or {}
            card_details = payment_method.get('card') or {}
            
            pm = PaymentMethod.objects.create(
                user=request.user,
                stripe_payment_method_id=payment_method_id,
                payment_type='card',
                card_brand=card_details.get('brand', '').title(),
                card_last4=str(card_details.get('last4', '')),
                card_exp_month=card_details.get('exp_month'),
                card_exp_year=card_details.get('exp_year'),
                billing_name=billing_details.get('name', ''),
                billing_email=billing_details.get('email', ''),
                is_default=set_default,
                is_active=True,
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Payment method saved successfully',
                'payment_method_id': str(pm.id)
            })
        except stripe.error.StripeError as e:
            return JsonResponse({'error': f'Stripe error: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    # GET: Show the payment method form
    return render(request, 'accounts/add_payment_method.html', {
        'stripe_publishable_key': getattr(settings, 'STRIPE_PUBLISHABLE_KEY', ''),
        'stripe_customer_id': profile.stripe_customer_id,
    })


@login_required
def delete_payment_method(request, payment_method_id):
    """Delete a saved payment method"""
    method = get_object_or_404(PaymentMethod, id=payment_method_id, user=request.user)
    
    if request.method == 'POST':
        # Detach from Stripe if it has a real Stripe ID
        if method.stripe_payment_method_id and not method.stripe_payment_method_id.startswith('local-'):
            try:
                stripe.PaymentMethod.detach(method.stripe_payment_method_id)
            except stripe.error.StripeError as e:
                messages.warning(request, f'Could not detach from Stripe: {str(e)}')
        
        method.is_active = False
        method.save()
        messages.success(request, 'Payment method removed successfully.')
        return redirect('accounts:payment_methods')
    
    return render(request, 'accounts/confirm_delete_payment.html', {'method': method})


@login_required
def set_default_payment_method(request, payment_method_id):
    """Set a payment method as default"""
    method = get_object_or_404(PaymentMethod, id=payment_method_id, user=request.user)
    method.is_default = True
    method.save()
    messages.success(request, 'Default payment method updated.')
    return redirect('accounts:payment_methods')


@login_required
def profile(request):
    """User profile page"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': profile})

