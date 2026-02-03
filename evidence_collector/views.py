from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from core.models import Case, Evidence, TimelineEvent
from django.contrib import messages

@login_required
def dashboard(request):
    # Get stats
    total_evidence = Evidence.objects.filter(collector=request.user, status='COLLECTED').count()
    cases_needing_collection = Case.objects.filter(status='COLLECTION', assigned_to=request.user).count()
    recent_collections = Evidence.objects.filter(collector=request.user).order_by('-collected_at')[:5]
    
    context = {
        'total_evidence': total_evidence,
        'cases_needing_collection': cases_needing_collection,
        'recent_collections': recent_collections,
    }
    return render(request, 'evidence_collector/dashboard.html', context)

@login_required
def case_list(request):
    # Show cases that are in 'COLLECTION' state and assigned to this collector
    cases = Case.objects.filter(status='COLLECTION', assigned_to=request.user).order_by('-priority', '-created_at')
    return render(request, 'evidence_collector/case_list.html', {'cases': cases})

@login_required
def collect_evidence(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        evidence_type = request.POST.get('evidence_type')
        image = request.FILES.get('image')
        
        evidence = Evidence.objects.create(
            case=case,
            collector=request.user,
            title=title,
            description=description,
            evidence_type=evidence_type,
            image=image,
            status='COLLECTED'
        )
        
        # Log the action
        TimelineEvent.objects.create(
            case=case,
            event_type='EVIDENCE_COLLECTED',
            description=f"Evidence collected: {title} by {request.user.username}",
            user=request.user
        )
        
        messages.success(request, f"Evidence '{title}' successfully added to Case {case.case_id}")
        
        # If this is the first evidence or we want to allow more, stay here or go back
        if 'add_another' in request.POST:
            return redirect('evidence_collector:collect_evidence', case_id=case.id)
        return redirect('evidence_collector:dashboard')

    return render(request, 'evidence_collector/collect_evidence.html', {'case': case})
@login_required
def transfer_evidence(request):
    if request.method == 'POST':
        selected_evidence_ids = request.POST.getlist('evidence_ids')
        
        if not selected_evidence_ids:
            messages.error(request, "No evidence selected for transfer.")
            return redirect('evidence_collector:transfer_evidence')
            
        evidence_items = Evidence.objects.filter(id__in=selected_evidence_ids, collector=request.user, status='COLLECTED')
        count = evidence_items.count()
        
        for evidence in evidence_items:
            evidence.status = 'TRANSIT'
            evidence.save()
            
            # Log to Timeline
            TimelineEvent.objects.create(
                case=evidence.case,
                event_type='EVIDENCE_TRANSFERRED',
                description=f"Evidence '{evidence.title}' transferred to Lab by {request.user.username}",
                user=request.user
            )

        messages.success(request, f"{count} evidence item(s) successfully transferred to the Lab.")
        return redirect('evidence_collector:dashboard')
        
    # GET: Show eligible evidence
    evidence_list = Evidence.objects.filter(collector=request.user, status='COLLECTED').order_by('-collected_at')
    return render(request, 'evidence_collector/transfer_evidence.html', {'evidence_list': evidence_list})
