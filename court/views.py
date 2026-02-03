from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from core.models import Case, LabReport

@login_required
def dashboard(request):
    # Cases needing court review (e.g., in COURT status or CLOSED)
    court_cases = Case.objects.filter(status='COURT').order_by('-updated_at')
    
    # Reports generated
    total_reports = LabReport.objects.count()
    
    context = {
        'court_cases': court_cases,
        'total_reports': total_reports
    }
    return render(request, 'court/dashboard.html', context)

@login_required
def generate_court_report(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    lab_reports = LabReport.objects.filter(case=case)
    
    # We will generate a comprehensive HTML report similar to the lab report PDF download logic
    # but aggregating ALL evidence and findings for the judge.
    
    from django.template.loader import get_template
    from xhtml2pdf import pisa
    from django.http import HttpResponse

    template_path = 'court/court_case_dossier.html'
    context = {
        'case': case,
        'lab_reports': lab_reports,
        'generated_by': request.user
    }
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Court_Dossier_{case.case_id}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
