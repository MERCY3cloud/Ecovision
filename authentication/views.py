"""
Custom views and error handlers for Django templates
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

def login_page(request):
    """
    Serve the login page
    """
    # Redirect to dashboard if already logged in
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'auth/login.html')


def signup_page(request):
    """
    Serve the signup page
    """
    # Redirect to dashboard if already logged in
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'auth/signup.html')


@login_required(login_url='/login')
def dashboard(request):
    """
    Serve the dashboard page (protected)
    """
    return render(request, 'main/dashboard.html')
