from django.shortcuts import render


def home(request):
    """Home page view"""
    return render(request, 'pages/home.html')


def about(request):
    """About page view"""
    return render(request, 'pages/about.html')


def contact(request):
    """Contact page view"""
    return render(request, 'pages/contact.html')


def investors(request):
    """Investor information page"""
    return render(request, 'pages/investors.html')


def investor_opportunities(request):
    """Investment opportunities page"""
    return render(request, 'pages/investor_opportunities.html')


def investor_contact(request):
    """Investor contact page"""
    return render(request, 'pages/investor_contact.html')
