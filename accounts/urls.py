from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Profile
    path('profile/', views.profile, name='profile'),
    
    # Payment Methods
    path('payment-methods/', views.payment_methods, name='payment_methods'),
    path('payment-methods/add/', views.add_payment_method, name='add_payment_method'),
    path('payment-methods/create-setup-intent/', views.create_setup_intent, name='create_setup_intent'),
    path('payment-methods/<uuid:payment_method_id>/delete/', views.delete_payment_method, name='delete_payment_method'),
    path('payment-methods/<uuid:payment_method_id>/set-default/', views.set_default_payment_method, name='set_default_payment_method'),
    
    # Django-payments URLs (handles Stripe callbacks, etc.)
    path('payments/', include('payments.urls')),
]
