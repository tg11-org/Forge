from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('investors/', views.investors, name='investors'),
    path('investors/opportunities/', views.investor_opportunities, name='investor_opportunities'),
    path('investors/contact/', views.investor_contact, name='investor_contact'),
]
