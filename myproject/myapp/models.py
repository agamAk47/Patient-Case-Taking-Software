"""
myapp/models.py – PatientCare MRCMS – Phase 3
Complete database models for a Patient Case Taking & Medical Record Management System.

Relationship Map:
  User ──(1:1)── Patient
  User ──(1:1)── Doctor
  Patient ──(FK)── Appointment ──(FK)── Doctor
  Patient ──(FK)── PatientCase ──(FK)── Doctor
  PatientCase ──(1:1)── Prescription ──(FK)── PrescriptionItem
  PatientCase ──(FK)── ChiefComplaint
  PatientCase ──(FK)── VitalSigns
  PatientCase ──(FK)── Diagnosis
  Patient ──(1:1)── PersonalHistory
  Patient ──(FK)── MedicalHistory
  Patient ──(FK)── FamilyHistory
  Patient ──(FK)── MedicationHistory
  Patient ──(FK)── Allergy
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import timedelta
from django.utils import timezone


# ═══════════════════════════════════════════════════════
# SHARED CHOICES
# ═══════════════════════════════════════════════════════

GENDER_CHOICES = [
    ('M', 'Male'),
    ('F', 'Female'),
    ('O', 'Other'),
]

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
    ('Unknown', 'Unknown'),
]

SEVERITY_CHOICES = [
    ('Mild', 'Mild'),
    ('Moderate', 'Moderate'),
    ('Severe', 'Severe'),
]

MARITAL_CHOICES = [
    ('Single', 'Single'),
    ('Married', 'Married'),
    ('Divorced', 'Divorced'),
    ('Widowed', 'Widowed'),
    ('Other', 'Other'),
]


# ═══════════════════════════════════════════════════════
# 1. PATIENT
# ═══════════════════════════════════════════════════════

class Patient(models.Model):
    """
    Extends Django's built-in User model (OneToOne).
    Stores demographic, contact, and emergency-contact information.
    One User account ↔ One Patient profile.
    """
    # Link to auth User
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='patient_profile',
        help_text='Django User account for this patient (optional login).',
    )

    # Demographics
    date_of_birth = models.DateField(null=True, blank=True)
    gender        = models.CharField(max_length=1, choices=GENDER_CHOICES, default='M')
    blood_group   = models.CharField(max_length=8, choices=BLOOD_GROUP_CHOICES, default='Unknown')
    marital_status= models.CharField(max_length=10, choices=MARITAL_CHOICES, blank=True)
    occupation    = models.CharField(max_length=100, blank=True)
    photo         = models.ImageField(upload_to='patients/photos/', null=True, blank=True)

    # Contact
    phone         = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True)
    email         = models.EmailField(blank=True)
    address       = models.TextField(blank=True)
    city          = models.CharField(max_length=80, blank=True)
    state         = models.CharField(max_length=80, blank=True)
    pin_code      = models.CharField(max_length=10, blank=True)

    # Emergency Contact
    emergency_contact_name     = models.CharField(max_length=100, blank=True)
    emergency_contact_phone    = models.CharField(max_length=15, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)

    # Insurance
    insurance_number = models.CharField(max_length=50, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} (ID: {self.pk})"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def age(self):
        """Calculate age from date_of_birth."""
        from datetime import date
        if self.date_of_birth:
            today = date.today()
            return (today - self.date_of_birth).days // 365
        return None


# ═══════════════════════════════════════════════════════
# 2. DOCTOR
# ═══════════════════════════════════════════════════════

class Doctor(models.Model):
    """
    Extends Django's built-in User model (OneToOne).
    Stores professional details of a doctor.
    One User account ↔ One Doctor profile.
    """
    SPECIALIZATION_CHOICES = [
        ('General Medicine', 'General Medicine'),
        ('Cardiology', 'Cardiology'),
        ('Dermatology', 'Dermatology'),
        ('Endocrinology', 'Endocrinology'),
        ('ENT', 'ENT'),
        ('Gastroenterology', 'Gastroenterology'),
        ('Gynecology', 'Gynecology'),
        ('Neurology', 'Neurology'),
        ('Oncology', 'Oncology'),
        ('Ophthalmology', 'Ophthalmology'),
        ('Orthopedics', 'Orthopedics'),
        ('Pediatrics', 'Pediatrics'),
        ('Psychiatry', 'Psychiatry'),
        ('Pulmonology', 'Pulmonology'),
        ('Radiology', 'Radiology'),
        ('Surgery', 'Surgery'),
        ('Urology', 'Urology'),
        ('Other', 'Other'),
    ]

    user             = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
    )
    specialization   = models.CharField(max_length=100, choices=SPECIALIZATION_CHOICES, default='General Medicine')
    qualification    = models.CharField(max_length=200, help_text='e.g. MBBS, MD, MS')
    license_number   = models.CharField(max_length=50, unique=True, help_text='Medical council registration number')
    phone            = models.CharField(max_length=15, blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    bio              = models.TextField(blank=True, help_text='Short professional biography')
    photo            = models.ImageField(upload_to='doctors/photos/', null=True, blank=True)
    is_active        = models.BooleanField(default=True)
    APPROVAL_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    approval_status  = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='approved')
    rejected_at      = models.DateTimeField(null=True, blank=True, help_text='Timestamp when doctor was rejected by admin')
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['user__first_name']
        verbose_name = 'Doctor'
        verbose_name_plural = 'Doctors'

    def __str__(self):
        raw_name = (self.user.get_full_name() or self.user.username).strip()
        clean_name = raw_name[3:].strip() if raw_name.lower().startswith('dr.') else (raw_name[2:].strip() if raw_name.lower().startswith('dr') else raw_name)
        return f"Dr. {clean_name} ({self.specialization})"

    @property
    def full_name(self):
        raw_name = (self.user.get_full_name() or self.user.username).strip()
        clean_name = raw_name[3:].strip() if raw_name.lower().startswith('dr.') else (raw_name[2:].strip() if raw_name.lower().startswith('dr') else raw_name)
        return clean_name

    @property
    def is_rejected(self):
        return self.approval_status == 'rejected'

    @property
    def deletion_due_date(self):
        if self.rejected_at:
            return self.rejected_at + timedelta(days=5)
        return None

    @property
    def days_until_deletion(self):
        if self.rejected_at:
            delta = (self.rejected_at + timedelta(days=5)) - timezone.now()
            return max(0, delta.days)
        return 5

    @property
    def hours_until_deletion(self):
        if self.rejected_at:
            delta = (self.rejected_at + timedelta(days=5)) - timezone.now()
            total_seconds = max(0, int(delta.total_seconds()))
            return total_seconds // 3600
        return 120


# ═══════════════════════════════════════════════════════
# 3. APPOINTMENT
# ═══════════════════════════════════════════════════════

class Appointment(models.Model):
    """
    Schedules a meeting between a Patient and a Doctor.
    Many Appointments → One Patient.
    Many Appointments → One Doctor.
    """
    STATUS_CHOICES = [
        ('Pending',    'Pending'),
        ('Approved',   'Approved'),
        ('Confirmed',  'Confirmed'),
        ('Rejected',   'Rejected'),
        ('Completed',  'Completed'),
        ('Cancelled',  'Cancelled'),
        ('No-Show',    'No-Show'),
    ]

    patient          = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor           = models.ForeignKey(Doctor,  on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    reason           = models.CharField(max_length=255, blank=True, help_text='Reason for visit')
    notes            = models.TextField(blank=True, help_text='Additional appointment notes')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'

    def __str__(self):
        return (f"Appt #{self.pk} – {self.patient.full_name} with "
                f"{self.doctor.full_name} on {self.appointment_date}")


# ═══════════════════════════════════════════════════════
# 4. PATIENT CASE  (Consultation Record)
# ═══════════════════════════════════════════════════════

class PatientCase(models.Model):
    """
    One consultation visit = One PatientCase.
    Ties together Patient, Doctor, Appointment, and all clinical details.
    Many Cases → One Patient.
    Many Cases → One Doctor.
    """
    patient     = models.ForeignKey(Patient,     on_delete=models.CASCADE, related_name='cases')
    doctor      = models.ForeignKey(Doctor,      on_delete=models.CASCADE, related_name='cases')
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='case')
    case_number = models.CharField(max_length=20, unique=True, help_text='Auto or manual case ID')
    case_date   = models.DateField()
    STATUS_CHOICES = [
        ('Draft',     'Draft'),
        ('Completed', 'Completed'),
    ]
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Completed')
    presenting_complaint       = models.TextField(help_text='Brief presenting complaint summary')
    history_of_present_illness = models.TextField(blank=True, help_text='Onset, progression, aggravating/relieving factors')
    past_medical_history_notes = models.TextField(blank=True, help_text='Previous diseases, surgeries, hospitalizations, chronic illnesses')
    family_history_notes       = models.TextField(blank=True, help_text='Diabetes, hypertension, heart disease, hereditary conditions')
    personal_history_notes     = models.TextField(blank=True, help_text='Diet, appetite, sleep, exercise, smoking, alcohol, lifestyle')
    medication_allergy_notes   = models.TextField(blank=True, help_text='Current/past medicines, drug allergies, food allergies, reactions')
    examination_findings       = models.TextField(blank=True, help_text='General inspection, physical examination findings')
    treatment_plan             = models.TextField(blank=True, help_text='Comprehensive treatment plan')
    case_notes  = models.TextField(blank=True, help_text='Doctor\'s general consultation notes')
    follow_up_date = models.DateField(null=True, blank=True)
    is_active   = models.BooleanField(default=True, help_text='Active / closed case')

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-case_date', '-created_at']
        verbose_name = 'Patient Case'
        verbose_name_plural = 'Patient Cases'

    def __str__(self):
        return f"Case #{self.case_number} – {self.patient.full_name} ({self.case_date})"

    def save(self, *args, **kwargs):
        """Auto-generate case_number if not provided."""
        if not self.case_number:
            from datetime import date
            prefix = date.today().strftime('%Y%m%d')
            last = PatientCase.objects.filter(
                case_number__startswith=f'PC{prefix}'
            ).order_by('case_number').last()
            seq = int(last.case_number[-4:]) + 1 if last else 1
            self.case_number = f'PC{prefix}{seq:04d}'
        super().save(*args, **kwargs)


# ═══════════════════════════════════════════════════════
# 5. CHIEF COMPLAINT
# ═══════════════════════════════════════════════════════

class ChiefComplaint(models.Model):
    """
    One case can have multiple chief complaints.
    Many ChiefComplaints → One PatientCase.
    """
    case      = models.ForeignKey(PatientCase, on_delete=models.CASCADE, related_name='chief_complaints')
    complaint = models.CharField(max_length=300, help_text='Specific complaint e.g. "Headache"')
    location  = models.CharField(max_length=150, blank=True, help_text='e.g. Right lower abdomen, Frontal')
    duration  = models.CharField(max_length=100, blank=True, help_text='e.g. "3 days", "2 weeks"')
    severity  = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='Mild')
    frequency = models.CharField(max_length=100, blank=True, help_text='e.g. Constant, Intermittent')
    onset     = models.CharField(max_length=100, blank=True, help_text='e.g. Sudden, Gradual')
    associated_symptoms = models.TextField(blank=True, help_text='e.g. Nausea, fever')
    notes     = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Chief Complaint'
        verbose_name_plural = 'Chief Complaints'

    def __str__(self):
        return f"{self.complaint} ({self.severity}) – Case {self.case.case_number}"


# ═══════════════════════════════════════════════════════
# 6. MEDICAL HISTORY
# ═══════════════════════════════════════════════════════

class MedicalHistory(models.Model):
    """
    Past or current medical conditions of a patient.
    Many MedicalHistory records → One Patient.
    """
    patient   = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_histories')
    condition = models.CharField(max_length=200, help_text='e.g. Diabetes Type 2, Hypertension')
    since_when = models.CharField(max_length=100, blank=True, help_text='e.g. "2018", "Since childhood"')
    is_active = models.BooleanField(default=True, help_text='Current or resolved condition')
    notes     = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Medical History'
        verbose_name_plural = 'Medical Histories'

    def __str__(self):
        status = 'Active' if self.is_active else 'Resolved'
        return f"{self.condition} [{status}] – {self.patient.full_name}"


# ═══════════════════════════════════════════════════════
# 7. FAMILY HISTORY
# ═══════════════════════════════════════════════════════

class FamilyHistory(models.Model):
    """
    Hereditary or family-related medical conditions.
    Many FamilyHistory records → One Patient.
    """
    RELATION_CHOICES = [
        ('Father', 'Father'),
        ('Mother', 'Mother'),
        ('Sibling', 'Sibling'),
        ('Grandparent', 'Grandparent'),
        ('Uncle/Aunt', 'Uncle/Aunt'),
        ('Other', 'Other'),
    ]

    patient   = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='family_histories')
    relation  = models.CharField(max_length=20, choices=RELATION_CHOICES)
    condition = models.CharField(max_length=200)
    notes     = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Family History'
        verbose_name_plural = 'Family Histories'

    def __str__(self):
        return f"{self.relation}: {self.condition} – {self.patient.full_name}"


# ═══════════════════════════════════════════════════════
# 8. PERSONAL HISTORY  (Lifestyle)
# ═══════════════════════════════════════════════════════

class PersonalHistory(models.Model):
    """
    Lifestyle and personal habits of a patient.
    One PersonalHistory ↔ One Patient (OneToOne).
    """
    SMOKING_CHOICES = [
        ('Non-smoker', 'Non-smoker'),
        ('Ex-smoker', 'Ex-smoker'),
        ('Current smoker', 'Current smoker'),
    ]
    ALCOHOL_CHOICES = [
        ('Non-drinker', 'Non-drinker'),
        ('Occasional', 'Occasional'),
        ('Regular', 'Regular'),
        ('Heavy', 'Heavy'),
    ]
    DIET_CHOICES = [
        ('Vegetarian', 'Vegetarian'),
        ('Non-vegetarian', 'Non-vegetarian'),
        ('Vegan', 'Vegan'),
        ('Mixed', 'Mixed'),
    ]
    EXERCISE_CHOICES = [
        ('Sedentary', 'Sedentary'),
        ('Light', 'Light'),
        ('Moderate', 'Moderate'),
        ('Active', 'Active'),
        ('Very Active', 'Very Active'),
    ]

    patient            = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='personal_history')
    smoking_status     = models.CharField(max_length=20, choices=SMOKING_CHOICES, default='Non-smoker')
    alcohol_status     = models.CharField(max_length=15, choices=ALCOHOL_CHOICES, default='Non-drinker')
    diet_type          = models.CharField(max_length=20, choices=DIET_CHOICES, default='Mixed')
    exercise_frequency = models.CharField(max_length=15, choices=EXERCISE_CHOICES, default='Sedentary')
    occupation_hazards = models.TextField(blank=True, help_text='Work-related hazards if any')
    sleep_hours        = models.PositiveSmallIntegerField(null=True, blank=True,
                            validators=[MinValueValidator(1), MaxValueValidator(24)],
                            help_text='Average sleep hours per night')
    stress_level       = models.CharField(max_length=10, choices=SEVERITY_CHOICES, blank=True,
                            help_text='Self-reported stress level')
    notes              = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Personal History'
        verbose_name_plural = 'Personal Histories'

    def __str__(self):
        return f"Personal History of {self.patient.full_name}"


# ═══════════════════════════════════════════════════════
# 9. MEDICATION HISTORY
# ═══════════════════════════════════════════════════════

class MedicationHistory(models.Model):
    """
    Current or past medications taken by the patient (not prescribed in THIS visit).
    Many MedicationHistory records → One Patient.
    """
    patient        = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medication_histories')
    medication_name= models.CharField(max_length=200)
    dosage         = models.CharField(max_length=100, blank=True, help_text='e.g. 500 mg')
    frequency      = models.CharField(max_length=100, blank=True, help_text='e.g. Twice daily')
    start_date     = models.DateField(null=True, blank=True)
    end_date       = models.DateField(null=True, blank=True)
    is_current     = models.BooleanField(default=True)
    prescribed_by  = models.CharField(max_length=150, blank=True, help_text='Prescribing doctor\'s name')
    notes          = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Medication History'
        verbose_name_plural = 'Medication Histories'

    def __str__(self):
        status = 'Current' if self.is_current else 'Past'
        return f"{self.medication_name} [{status}] – {self.patient.full_name}"


# ═══════════════════════════════════════════════════════
# 10. ALLERGY
# ═══════════════════════════════════════════════════════

class Allergy(models.Model):
    """
    Known allergies of a patient.
    Many Allergies → One Patient.
    """
    TYPE_CHOICES = [
        ('Drug', 'Drug'),
        ('Food', 'Food'),
        ('Environmental', 'Environmental'),
        ('Insect', 'Insect'),
        ('Latex', 'Latex'),
        ('Other', 'Other'),
    ]

    patient      = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='allergies')
    allergen     = models.CharField(max_length=200, help_text='e.g. Penicillin, Peanuts')
    allergen_type= models.CharField(max_length=20, choices=TYPE_CHOICES, default='Drug')
    reaction     = models.CharField(max_length=300, blank=True, help_text='e.g. Rash, Anaphylaxis')
    severity     = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='Mild')
    notes        = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Allergy'
        verbose_name_plural = 'Allergies'

    def __str__(self):
        return f"{self.allergen} ({self.allergen_type}, {self.severity}) – {self.patient.full_name}"


# ═══════════════════════════════════════════════════════
# 11. VITAL SIGNS
# ═══════════════════════════════════════════════════════

class VitalSigns(models.Model):
    """
    Vitals recorded during a consultation.
    Many VitalSigns records → One PatientCase (allows recording vitals at start and end of visit).
    """
    case                     = models.ForeignKey(PatientCase, on_delete=models.CASCADE, related_name='vitals')
    temperature              = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                help_text='Body temperature in °C')
    blood_pressure_systolic  = models.PositiveSmallIntegerField(null=True, blank=True,
                                help_text='Systolic BP in mmHg')
    blood_pressure_diastolic = models.PositiveSmallIntegerField(null=True, blank=True,
                                help_text='Diastolic BP in mmHg')
    pulse_rate               = models.PositiveSmallIntegerField(null=True, blank=True,
                                help_text='Pulse rate in bpm')
    respiratory_rate         = models.PositiveSmallIntegerField(null=True, blank=True,
                                help_text='Respiratory rate per minute')
    oxygen_saturation        = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                validators=[MinValueValidator(0), MaxValueValidator(100)],
                                help_text='SpO2 in %')
    weight                   = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True,
                                help_text='Weight in kg')
    height                   = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                help_text='Height in cm')
    bmi                      = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                help_text='Body Mass Index')
    examination_findings     = models.TextField(blank=True, help_text='Examination observations')
    recorded_at              = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Vital Signs'
        verbose_name_plural = 'Vital Signs'
        ordering = ['-recorded_at']

    def __str__(self):
        return f"Vitals for Case {self.case.case_number} at {self.recorded_at.strftime('%d %b %Y %H:%M')}"

    @property
    def bmi(self):
        """Calculate BMI from weight and height."""
        if self.weight and self.height and self.height > 0:
            height_m = float(self.height) / 100
            return round(float(self.weight) / (height_m ** 2), 1)
        return None

    @property
    def blood_pressure(self):
        """Return formatted BP string."""
        if self.blood_pressure_systolic and self.blood_pressure_diastolic:
            return f"{self.blood_pressure_systolic}/{self.blood_pressure_diastolic} mmHg"
        return "—"


# ═══════════════════════════════════════════════════════
# 12. DIAGNOSIS
# ═══════════════════════════════════════════════════════

class Diagnosis(models.Model):
    """
    One or more diagnoses per case (Primary, Secondary, Differential).
    Many Diagnoses → One PatientCase.
    """
    TYPE_CHOICES = [
        ('Primary',      'Primary'),
        ('Secondary',    'Secondary'),
        ('Differential', 'Differential'),
        ('Provisional',  'Provisional'),
    ]

    case           = models.ForeignKey(PatientCase, on_delete=models.CASCADE, related_name='diagnoses')
    diagnosis_text = models.CharField(max_length=500, help_text='Diagnosis description')
    icd_code       = models.CharField(max_length=20, blank=True, help_text='ICD-10 code e.g. J06.9')
    diagnosis_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Primary')
    notes          = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Diagnosis'
        verbose_name_plural = 'Diagnoses'
        ordering = ['diagnosis_type']

    def __str__(self):
        return f"[{self.diagnosis_type}] {self.diagnosis_text} – Case {self.case.case_number}"


# ═══════════════════════════════════════════════════════
# 13. PRESCRIPTION
# ═══════════════════════════════════════════════════════

class Prescription(models.Model):
    """
    One Prescription per PatientCase (OneToOne).
    Contains general instructions; individual medicines are in PrescriptionItem.
    """
    case              = models.OneToOneField(PatientCase, on_delete=models.CASCADE,
                            related_name='prescription')
    prescription_date = models.DateField(auto_now_add=True)
    general_instructions = models.TextField(blank=True,
                            help_text='e.g. Take medicines after food. Drink plenty of water.')
    follow_up_in      = models.CharField(max_length=100, blank=True,
                            help_text='e.g. After 7 days, After 2 weeks')
    notes             = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Prescription'
        verbose_name_plural = 'Prescriptions'
        ordering = ['-prescription_date']

    def __str__(self):
        return f"Rx for {self.case.patient.full_name} – {self.prescription_date}"


# ═══════════════════════════════════════════════════════
# 14. PRESCRIPTION ITEM
# ═══════════════════════════════════════════════════════

class PrescriptionItem(models.Model):
    """
    Individual medicine line in a Prescription.
    Many PrescriptionItems → One Prescription.
    """
    ROUTE_CHOICES = [
        ('Oral', 'Oral'),
        ('Topical', 'Topical'),
        ('Injectable', 'Injectable'),
        ('Inhalation', 'Inhalation'),
        ('Sublingual', 'Sublingual'),
        ('Nasal', 'Nasal'),
        ('Ophthalmic', 'Ophthalmic'),
        ('Otic', 'Otic'),
        ('Rectal', 'Rectal'),
        ('Other', 'Other'),
    ]
    FREQUENCY_CHOICES = [
        ('Once daily', 'Once daily'),
        ('Twice daily', 'Twice daily'),
        ('Thrice daily', 'Thrice daily'),
        ('Four times daily', 'Four times daily'),
        ('Every 4 hours', 'Every 4 hours'),
        ('Every 6 hours', 'Every 6 hours'),
        ('Every 8 hours', 'Every 8 hours'),
        ('As needed (SOS)', 'As needed (SOS)'),
        ('At bedtime', 'At bedtime'),
        ('Before meals', 'Before meals'),
        ('After meals', 'After meals'),
        ('Other', 'Other'),
    ]

    prescription    = models.ForeignKey(Prescription, on_delete=models.CASCADE,
                            related_name='items')
    medicine_name   = models.CharField(max_length=200)
    dosage          = models.CharField(max_length=100, help_text='e.g. 500 mg, 10 ml')
    frequency       = models.CharField(max_length=30, choices=FREQUENCY_CHOICES, default='Twice daily')
    duration        = models.CharField(max_length=100, help_text='e.g. 5 days, 2 weeks')
    route           = models.CharField(max_length=20, choices=ROUTE_CHOICES, default='Oral')
    instructions    = models.CharField(max_length=300, blank=True,
                            help_text='e.g. Take after food with warm water')
    notes           = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Prescription Item'
        verbose_name_plural = 'Prescription Items'

    def __str__(self):
        return (f"{self.medicine_name} {self.dosage} – "
                f"{self.frequency} for {self.duration} ({self.route})")
