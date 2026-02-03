from django.db import models
from django.contrib.auth.models import User

class Case(models.Model):
    STATUS_CHOICES = (
        ('OPEN', 'Open'),
        ('COLLECTION', 'Evidence Collection'),
        ('INVESTIGATION', 'Under Investigation'),
        ('LAB_ANALYSIS', 'Lab Analysis'),
        ('COURT', 'Court Proceedings'),
        ('CLOSED', 'Closed'),
    )

    PRIORITY_CHOICES = (
        ('HIGH', 'High'),
        ('MEDIUM', 'Medium'),
        ('LOW', 'Low'),
    )

    case_id = models.CharField(max_length=20, unique=True, help_text="Unique Case Identifier (e.g., CASE-2024-001)")
    title = models.CharField(max_length=200)
    description = models.TextField()
    case_type = models.CharField(max_length=100, help_text="Type of crime (e.g., Homicide, Theft)")
    
    # New Fields
    fir_number = models.CharField(max_length=50, blank=True, null=True, verbose_name="FIR Number")
    crime_location = models.CharField(max_length=255, blank=True, null=True)
    date_of_incident = models.DateTimeField(blank=True, null=True)
    victim_info = models.TextField(blank=True, null=True, verbose_name="Victim Information")
    suspect_info = models.TextField(blank=True, null=True, verbose_name="Suspect Information")
    investigation_findings = models.TextField(blank=True, null=True, verbose_name="Investigation Findings")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_cases')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_cases')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.case_id} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']

class Evidence(models.Model):
    EVIDENCE_STATUS = (
        ('COLLECTED', 'Collected'),
        ('TRANSIT', 'In Transit'),
        ('IN_LAB', 'In Lab'),
        ('ANALYZED', 'Analyzed'),
    )
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='evidences')
    collector = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='collected_evidences')
    title = models.CharField(max_length=200)
    description = models.TextField()
    evidence_type = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=EVIDENCE_STATUS, default='COLLECTED')
    image = models.ImageField(upload_to='evidence_images/', blank=True, null=True, verbose_name="Evidence Image")
    collected_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.case.case_id})"

class LabReport(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='lab_reports')
    evidence = models.OneToOneField(Evidence, on_delete=models.CASCADE, related_name='lab_report', null=True, blank=True)
    analyst = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='analyst_reports')
    result_details = models.TextField()
    findings = models.TextField()
    conclusion = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.case.case_id} - {self.created_at}"

class TimelineEvent(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='timeline_events')
    event_type = models.CharField(max_length=100) # e.g., 'CASE_CREATED', 'STATUS_CHANGE', 'FINDINGS_UPDATED'
    description = models.TextField()
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.case.case_id} - {self.event_type} - {self.timestamp}"
