from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from core.models import Case, LabReport, TimelineEvent
import datetime

def is_police(user):
    return user.groups.filter(name='police_officer').exists()

@login_required
@user_passes_test(is_police)
def dashboard(request):
    my_cases = Case.objects.filter(Q(assigned_to=request.user) | Q(created_by=request.user)).distinct()
    # Count lab reports for my cases
    lab_reports_count = LabReport.objects.filter(case__in=my_cases).count()
    # Cases needing assignment
    pending_assignment_count = my_cases.filter(status='OPEN').count()
    # Recent activities for my cases
    recent_activities = TimelineEvent.objects.filter(case__in=my_cases).order_by('-timestamp')[:5]
    return render(request, 'police_officer/dashboard.html', {
        'my_cases': my_cases,
        'lab_reports_count': lab_reports_count,
        'pending_assignment_count': pending_assignment_count,
        'recent_activities': recent_activities
    })

@login_required
@user_passes_test(is_police)
def register_case(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        case_type = request.POST.get('case_type')
        priority = request.POST.get('priority')
        
        # New fields retrieval
        fir_number = request.POST.get('fir_number')
        crime_location = request.POST.get('crime_location')
        date_of_incident = request.POST.get('date_of_incident')
        victim_info = request.POST.get('victim_info')
        suspect_info = request.POST.get('suspect_info')

        # Generate unique case ID: CASE-YYYY-XXXX
        year = datetime.date.today().year
        last_case = Case.objects.filter(case_id__contains=f"CASE-{year}").order_by('-case_id').first()
        
        if last_case:
            last_id = int(last_case.case_id.split('-')[-1])
            new_id = f"CASE-{year}-{str(last_id + 1).zfill(3)}"
        else:
            new_id = f"CASE-{year}-001"

        case = Case.objects.create(
            case_id=new_id,
            title=title,
            description=description,
            case_type=case_type,
            priority=priority,
            fir_number=fir_number,
            crime_location=crime_location,
            date_of_incident=date_of_incident if date_of_incident else None,
            victim_info=victim_info,
            suspect_info=suspect_info,
            created_by=request.user,
            assigned_to=request.user,
            status='OPEN'
        )
        
        # Log to AuditLog
        from administrator.models import AuditLog
        AuditLog.objects.create(
            user=request.user,
            action='CASE_REGISTERED',
            description=f"New case registered: {new_id} - {title}"
        )

        # Log to Timeline
        TimelineEvent.objects.create(
            case=case,
            event_type='CASE_REGISTERED',
            description="Case was formally registered in the system.",
            user=request.user
        )

        messages.success(request, f"Case {new_id} registered successfully!")
        return redirect('police_officer:dashboard')

    return render(request, 'police_officer/register_case.html')

@login_required
@user_passes_test(is_police)
def case_detail(request, case_id):
    from django.contrib.auth.models import User
    case = get_object_or_404(Case, case_id=case_id)
    # Fetch users in 'evidence_collector' group
    collectors = User.objects.filter(groups__name='evidence_collector', is_active=True)
    return render(request, 'police_officer/case_detail.html', {
        'case': case,
        'collectors': collectors
    })

@login_required
@user_passes_test(is_police)
def assign_case(request, case_id):
    if request.method == 'POST':
        case = get_object_or_404(Case, case_id=case_id)
        collector_id = request.POST.get('collector_id')
        
        from django.contrib.auth.models import User
        collector = get_object_or_404(User, id=collector_id)
        
        case.assigned_to = collector
        case.status = 'COLLECTION'
        case.save()
        
        # Log the action
        from administrator.models import AuditLog
        AuditLog.objects.create(
            user=request.user,
            action='CASE_ASSIGNED',
            description=f"Case {case.case_id} assigned to evidence collector: {collector.username}"
        )

        # Log to Timeline
        TimelineEvent.objects.create(
            case=case,
            event_type='CASE_ASSIGNED',
            description=f"Case assigned to evidence collector: {collector.username}",
            user=request.user
        )
        
        messages.success(request, f"Case assigned to {collector.username} for evidence collection.")
        return redirect('police_officer:case_detail', case_id=case.case_id)
    
    return redirect('police_officer:dashboard')
@login_required
@user_passes_test(is_police)
def edit_case(request, case_id):
    case = get_object_or_404(Case, case_id=case_id)
    
    if request.method == 'POST':
        case.title = request.POST.get('title')
        case.description = request.POST.get('description')
        case.case_type = request.POST.get('case_type')
        case.priority = request.POST.get('priority')
        case.fir_number = request.POST.get('fir_number')
        case.crime_location = request.POST.get('crime_location')
        
        date_of_incident = request.POST.get('date_of_incident')
        if date_of_incident:
            case.date_of_incident = date_of_incident
            
        case.victim_info = request.POST.get('victim_info')
        case.suspect_info = request.POST.get('suspect_info')
        case.investigation_findings = request.POST.get('investigation_findings')
        
        case.save()
        
        # Log the action
        from administrator.models import AuditLog
        AuditLog.objects.create(
            user=request.user,
            action='CASE_UPDATED',
            description=f"Case {case.case_id} details updated by {request.user.username}"
        )

        # Log to Timeline
        TimelineEvent.objects.create(
            case=case,
            event_type='CASE_UPDATED',
            description="Case details were updated by the investigating officer.",
            user=request.user
        )
        
        messages.success(request, f"Case {case.case_id} updated successfully!")
        return redirect('police_officer:case_detail', case_id=case.case_id)
        
    return render(request, 'police_officer/edit_case.html', {'case': case})

@login_required
@user_passes_test(is_police)
def lab_results(request):
    # Police can monitor lab results for cases they created or are assigned to
    cases = Case.objects.filter(Q(created_by=request.user) | Q(assigned_to=request.user)).distinct()
    reports = LabReport.objects.filter(case__in=cases).order_by('-created_at')
    return render(request, 'police_officer/lab_results.html', {'reports': reports})

@login_required
@user_passes_test(is_police)
def view_lab_report(request, report_id):
    report = get_object_or_404(LabReport, id=report_id)
    # Check if police has access to this case
    if report.case.created_by != request.user and report.case.assigned_to != request.user:
        messages.error(request, "You do not have access to this lab report.")
        return redirect('police_officer:dashboard')
    
    return render(request, 'police_officer/view_report.html', {'report': report})
@login_required
@user_passes_test(is_police)
def update_findings(request, case_id):
    if request.method == 'POST':
        case = get_object_or_404(Case, case_id=case_id)
        findings = request.POST.get('investigation_findings')
        
        case.investigation_findings = findings
        if case.status == 'OPEN':
            case.status = 'INVESTIGATION'
        case.save()
        
        # Log the action
        from administrator.models import AuditLog
        AuditLog.objects.create(
            user=request.user,
            action='FINDINGS_UPDATED',
            description=f"Investigation findings updated for case: {case.case_id}"
        )

        # Log to Timeline
        TimelineEvent.objects.create(
            case=case,
            event_type='FINDINGS_UPDATED',
            description="Investigation progress and findings were updated.",
            user=request.user
        )
        
        messages.success(request, "Investigation findings updated successfully.")
        return redirect('police_officer:case_detail', case_id=case.case_id)
    
    return redirect('police_officer:dashboard')
