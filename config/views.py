from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect


# Create your views here.
def custom_404(request, exception=None):
    """
    Custom 404 error handler
    """
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    """
    Custom 500 error handler
    """
    return render(request, 'errors/500.html', status=500)


def index(request):
    """
    Serve the main landing page
    """
    # Redirect to dashboard if user is authenticated
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'index.html')


@login_required(login_url='/login')
def dashboard(request):
    """
    Serve the dashboard page (protected)
    """
    return render(request, 'main/dashboard.html')