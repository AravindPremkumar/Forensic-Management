from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def get_redirect_url(user):
    if user.groups.filter(name='administrator').exists():
        return 'administrator:dashboard'
    elif user.groups.filter(name='police_officer').exists():
        return 'police_officer:dashboard'
    elif user.groups.filter(name='evidence_collector').exists():
        return 'evidence_collector:dashboard'
    elif user.groups.filter(name='lab_analyst').exists():
        return 'lab_analyst:dashboard'
    elif user.groups.filter(name='court').exists():
        return 'court:dashboard'
    return 'login'  # Fallback

def landing_view(request):
    return render(request, 'core/landing.html')

def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect(get_redirect_url(user))
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'core/login.html')

def register_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        e = request.POST.get('email')
        p = request.POST.get('password')
        cp = request.POST.get('confirm_password')
        role = request.POST.get('role')

        if p != cp:
            messages.error(request, "Passwords do not match")
            return render(request, 'core/register.html')
        
        if User.objects.filter(username=u).exists():
            messages.error(request, "Username already taken")
            return render(request, 'core/register.html')

        user = User.objects.create_user(username=u, email=e, password=p)
        
        if role:
            group, created = Group.objects.get_or_create(name=role)
            user.groups.add(group)
        
        # Log the registration action
        from administrator.models import AuditLog
        AuditLog.objects.create(
            user=user,
            action='REGISTER',
            description=f"New user registered: {u} as {role}"
        )

        login(request, user)
        messages.success(request, f"Welcome {u}! Account created successfully.")
        return redirect(get_redirect_url(user))

    return render(request, 'core/register.html')

def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('login')
