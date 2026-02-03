from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages

from .models import AuditLog

def is_admin(user):
    return user.groups.filter(name='administrator').exists() or user.is_superuser

@login_required
@user_passes_test(is_admin)
def dashboard(request):
    from core.models import Case
    total_users = User.objects.count()
    active_cases = Case.objects.exclude(status='CLOSED').count()
    recent_logs = AuditLog.objects.all()[:5]
    return render(request, 'administrator/dashboard.html', {
        'total_users': total_users,
        'active_cases': active_cases,
        'recent_logs': recent_logs
    })

@login_required
@user_passes_test(is_admin)
def manage_users(request):
    users = User.objects.all().exclude(id=request.user.id) # Don't manage self
    return render(request, 'administrator/manage_users.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def toggle_user_status(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "Cannot deactivate a superuser.")
    else:
        user.is_active = not user.is_active
        user.save()
        status = "activated" if user.is_active else "deactivated"
        
        # Log the action
        AuditLog.objects.create(
            user=request.user,
            action='ACTIVATE' if user.is_active else 'DEACTIVATE',
            description=f"User {user.username} was {status}"
        )
        
        messages.success(request, f"User {user.username} has been {status}.")
    return redirect('administrator:manage_users')

@login_required
@user_passes_test(is_admin)
def monitor_cases(request):
    from core.models import Case
    # Filtering
    status = request.GET.get('status')
    if status:
        cases = Case.objects.filter(status=status)
    else:
        cases = Case.objects.all()
        
    return render(request, 'administrator/monitor_cases.html', {'cases': cases})

@login_required
@user_passes_test(is_admin)
def view_audit_logs(request):
    from django.core.paginator import Paginator
    
    logs_list = AuditLog.objects.all()
    paginator = Paginator(logs_list, 20) # Show 20 logs per page

    page_number = request.GET.get('page')
    logs = paginator.get_page(page_number)
    
    return render(request, 'administrator/audit_logs.html', {'logs': logs})
