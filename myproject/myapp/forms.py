"""
myapp/forms.py – PatientCare MRCMS (Phase 4)
All Django forms for authentication and registration.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from .models import Patient, Doctor, GENDER_CHOICES, BLOOD_GROUP_CHOICES


# ─────────────────────────────────────────────────────────
# SHARED WIDGET HELPER
# ─────────────────────────────────────────────────────────
def _inp(placeholder, type_='text', extra_class=''):
    return forms.TextInput(attrs={
        'class': f'form-control {extra_class}',
        'placeholder': placeholder,
    })


def _sel(extra_class=''):
    return forms.Select(attrs={'class': f'form-select {extra_class}'})


def _pwd(placeholder):
    return forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': placeholder,
    })


def _email(placeholder):
    return forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': placeholder,
    })


def _date():
    return forms.DateInput(attrs={
        'class': 'form-control',
        'type': 'date',
    })


def _tel(placeholder):
    return forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': placeholder,
        'type': 'tel',
    })


def _textarea(placeholder, rows=3):
    return forms.Textarea(attrs={
        'class': 'form-control',
        'placeholder': placeholder,
        'rows': rows,
    })


# ─────────────────────────────────────────────────────────
# LOGIN FORM
# ─────────────────────────────────────────────────────────
class LoginForm(forms.Form):
    username = forms.CharField(
        label='Username',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label='Password',
        widget=_pwd('Enter your password'),
    )

    def clean(self):
        cleaned = super().clean()
        username = cleaned.get('username', '').strip()
        password = cleaned.get('password', '')
        if username and password:
            self._user = authenticate(username=username, password=password)
            if self._user is None:
                raise ValidationError('Invalid username or password. Please try again.')
            if not self._user.is_active:
                raise ValidationError('Your account has been disabled. Contact admin.')
        return cleaned

    def get_user(self):
        return getattr(self, '_user', None)


# ─────────────────────────────────────────────────────────
# PATIENT REGISTRATION FORM
# ─────────────────────────────────────────────────────────
class PatientRegistrationForm(forms.Form):
    # ── Account credentials ──
    first_name = forms.CharField(
        label='First Name', max_length=50,
        widget=_inp('First name'),
    )
    last_name = forms.CharField(
        label='Last Name', max_length=50,
        widget=_inp('Last name'),
    )
    username = forms.CharField(
        label='Username', max_length=150,
        widget=_inp('Choose a username'),
    )
    email = forms.EmailField(
        label='Email Address', required=False,
        widget=_email('your@email.com'),
    )
    password1 = forms.CharField(
        label='Password',
        widget=_pwd('Create a password'),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=_pwd('Repeat your password'),
    )

    # ── Demographics ──
    date_of_birth = forms.DateField(
        label='Date of Birth',
        widget=_date(),
    )
    gender = forms.ChoiceField(
        label='Gender', choices=GENDER_CHOICES,
        widget=_sel(),
    )
    blood_group = forms.ChoiceField(
        label='Blood Group', choices=BLOOD_GROUP_CHOICES,
        widget=_sel(),
    )

    # ── Contact ──
    phone = forms.CharField(
        label='Phone Number', max_length=15,
        widget=_tel('10-digit mobile number'),
    )
    address = forms.CharField(
        label='Address', required=False,
        widget=_textarea('Full address', rows=2),
    )
    city = forms.CharField(
        label='City', max_length=80, required=False,
        widget=_inp('City'),
    )
    state = forms.CharField(
        label='State', max_length=80, required=False,
        widget=_inp('State'),
    )

    # ── Validation ──
    def clean_username(self):
        uname = self.cleaned_data['username'].strip()
        if User.objects.filter(username=uname).exists():
            raise ValidationError('This username is already taken. Choose another.')
        return uname

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if email and User.objects.filter(email=email).exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = phone.replace('+', '').replace('-', '').replace(' ', '')
        if not digits.isdigit():
            raise ValidationError('Enter a valid phone number (digits only).')
        if len(digits) < 10:
            raise ValidationError('Phone number must be at least 10 digits.')
        return phone

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1', '')
        p2 = cleaned.get('password2', '')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        if p1 and len(p1) < 8:
            self.add_error('password1', 'Password must be at least 8 characters.')
        return cleaned

    def save(self):
        """Create User + Patient profile atomically."""
        from django.db import transaction

        cd = self.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=cd['username'],
                password=cd['password1'],
                first_name=cd['first_name'],
                last_name=cd['last_name'],
                email=cd.get('email', ''),
            )
            Patient.objects.create(
                user=user,
                date_of_birth=cd['date_of_birth'],
                gender=cd['gender'],
                blood_group=cd['blood_group'],
                phone=cd['phone'],
                email=cd.get('email', ''),
                address=cd.get('address', ''),
                city=cd.get('city', ''),
                state=cd.get('state', ''),
            )
        return user


# ─────────────────────────────────────────────────────────
# DOCTOR REGISTRATION FORM  (admin-managed)
# ─────────────────────────────────────────────────────────
class DoctorRegistrationForm(forms.Form):
    # ── Account credentials ──
    first_name = forms.CharField(
        label='First Name', max_length=50,
        widget=_inp('First name'),
    )
    last_name = forms.CharField(
        label='Last Name', max_length=50,
        widget=_inp('Last name'),
    )
    username = forms.CharField(
        label='Username', max_length=150,
        widget=_inp('Choose a username'),
    )
    email = forms.EmailField(
        label='Email Address', required=False,
        widget=_email('doctor@hospital.com'),
    )
    password1 = forms.CharField(
        label='Password',
        widget=_pwd('Create a strong password'),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=_pwd('Repeat the password'),
    )

    # ── Professional info ──
    SPECIALIZATION_CHOICES = [
        ('General Medicine', 'General Medicine'),
        ('Cardiology', 'Cardiology'),
        ('Dermatology', 'Dermatology'),
        ('Endocrinology', 'Endocrinology'),
        ('ENT', 'ENT'),
        ('Gastroenterology', 'Gastroenterology'),
        ('General Surgery', 'General Surgery'),
        ('Gynaecology', 'Gynaecology'),
        ('Neurology', 'Neurology'),
        ('Oncology', 'Oncology'),
        ('Ophthalmology', 'Ophthalmology'),
        ('Orthopaedics', 'Orthopaedics'),
        ('Paediatrics', 'Paediatrics'),
        ('Psychiatry', 'Psychiatry'),
        ('Pulmonology', 'Pulmonology'),
        ('Radiology', 'Radiology'),
        ('Urology', 'Urology'),
        ('Other', 'Other'),
    ]
    specialization = forms.ChoiceField(
        label='Specialization', choices=SPECIALIZATION_CHOICES,
        widget=_sel(),
    )
    qualification = forms.CharField(
        label='Qualification', max_length=200,
        widget=_inp('e.g. MBBS, MD, MS'),
    )
    registration_number = forms.CharField(
        label='Medical Registration No.', max_length=50,
        widget=_inp('MCI registration number'),
    )
    phone = forms.CharField(
        label='Phone', max_length=15,
        widget=_tel('Doctor contact number'),
    )
    experience_years = forms.IntegerField(
        label='Years of Experience', min_value=0, max_value=60,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
    )

    # ── Validation ──
    def clean_username(self):
        uname = self.cleaned_data['username'].strip()
        if User.objects.filter(username=uname).exists():
            raise ValidationError('Username already taken.')
        return uname

    def clean_registration_number(self):
        reg = self.cleaned_data['registration_number'].strip()
        if Doctor.objects.filter(license_number=reg).exists():
            raise ValidationError('A doctor with this registration number already exists.')
        return reg

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1', '')
        p2 = cleaned.get('password2', '')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        if p1 and len(p1) < 8:
            self.add_error('password1', 'Password must be at least 8 characters.')
        return cleaned

    def save(self):
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=cd['username'],
                password=cd['password1'],
                first_name=cd['first_name'],
                last_name=cd['last_name'],
                email=cd.get('email', ''),
            )
            Doctor.objects.create(
                user=user,
                specialization=cd['specialization'],
                qualification=cd['qualification'],
                license_number=cd['registration_number'],
                phone=cd['phone'],
                experience_years=cd['experience_years'],
            )
        return user


# ─────────────────────────────────────────────────────────
# PHASE 5 — PATIENT MANAGEMENT FORMS
# ─────────────────────────────────────────────────────────

class PatientAddForm(forms.Form):
    """
    Doctor uses this to add a brand-new patient + Django User account.
    """
    # ── Account ──
    first_name = forms.CharField(max_length=50, widget=_inp('First name'))
    last_name  = forms.CharField(max_length=50, widget=_inp('Last name'))
    username   = forms.CharField(max_length=150, widget=_inp('Username for patient login'))
    email      = forms.EmailField(required=False, widget=_email('patient@email.com'))
    password1  = forms.CharField(label='Password', widget=_pwd('Create password'))
    password2  = forms.CharField(label='Confirm Password', widget=_pwd('Repeat password'))

    # ── Demographics ──
    date_of_birth  = forms.DateField(widget=_date())
    gender         = forms.ChoiceField(choices=GENDER_CHOICES, widget=_sel())
    blood_group    = forms.ChoiceField(choices=BLOOD_GROUP_CHOICES, widget=_sel())
    marital_status = forms.ChoiceField(
        required=False,
        choices=[('', '-- Select --')] + [
            ('Single','Single'),('Married','Married'),
            ('Divorced','Divorced'),('Widowed','Widowed'),('Other','Other'),
        ],
        widget=_sel(),
    )
    occupation = forms.CharField(max_length=100, required=False, widget=_inp('Occupation'))

    # ── Contact ──
    phone           = forms.CharField(max_length=15, widget=_tel('Mobile number'))
    alternate_phone = forms.CharField(max_length=15, required=False, widget=_tel('Alternate number'))
    address         = forms.CharField(required=False, widget=_textarea('Full address', 2))
    city            = forms.CharField(max_length=80, required=False, widget=_inp('City'))
    state           = forms.CharField(max_length=80, required=False, widget=_inp('State'))
    pin_code        = forms.CharField(max_length=10, required=False, widget=_inp('PIN code'))

    # ── Emergency Contact ──
    emergency_contact_name     = forms.CharField(max_length=100, required=False, widget=_inp('Emergency contact name'))
    emergency_contact_phone    = forms.CharField(max_length=15, required=False, widget=_tel('Emergency contact phone'))
    emergency_contact_relation = forms.CharField(max_length=50, required=False, widget=_inp('Relation (e.g. Spouse)'))

    # ── Insurance ──
    insurance_number = forms.CharField(max_length=50, required=False, widget=_inp('Insurance / ABHA number'))

    def clean_username(self):
        u = self.cleaned_data['username'].strip()
        if User.objects.filter(username=u).exists():
            raise ValidationError('Username already taken.')
        return u

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = phone.replace('+','').replace('-','').replace(' ','')
        if not digits.isdigit() or len(digits) < 10:
            raise ValidationError('Enter a valid phone number (min 10 digits).')
        return phone

    def clean(self):
        cd = super().clean()
        p1, p2 = cd.get('password1',''), cd.get('password2','')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        if p1 and len(p1) < 8:
            self.add_error('password1', 'Password must be at least 8 characters.')
        return cd

    def save(self):
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=cd['username'],
                password=cd['password1'],
                first_name=cd['first_name'],
                last_name=cd['last_name'],
                email=cd.get('email', ''),
            )
            Patient.objects.create(
                user=user,
                date_of_birth=cd['date_of_birth'],
                gender=cd['gender'],
                blood_group=cd['blood_group'],
                marital_status=cd.get('marital_status', ''),
                occupation=cd.get('occupation', ''),
                phone=cd['phone'],
                alternate_phone=cd.get('alternate_phone', ''),
                email=cd.get('email', ''),
                address=cd.get('address', ''),
                city=cd.get('city', ''),
                state=cd.get('state', ''),
                pin_code=cd.get('pin_code', ''),
                emergency_contact_name=cd.get('emergency_contact_name', ''),
                emergency_contact_phone=cd.get('emergency_contact_phone', ''),
                emergency_contact_relation=cd.get('emergency_contact_relation', ''),
                insurance_number=cd.get('insurance_number', ''),
            )
        return user


class PatientEditForm(forms.Form):
    """
    Doctor edits patient demographics + contact info.
    Does NOT change username/password.
    """
    # ── Account ──
    first_name = forms.CharField(max_length=50, widget=_inp('First name'))
    last_name  = forms.CharField(max_length=50, widget=_inp('Last name'))
    email      = forms.EmailField(required=False, widget=_email('patient@email.com'))

    # ── Demographics ──
    date_of_birth  = forms.DateField(widget=_date())
    gender         = forms.ChoiceField(choices=GENDER_CHOICES, widget=_sel())
    blood_group    = forms.ChoiceField(choices=BLOOD_GROUP_CHOICES, widget=_sel())
    marital_status = forms.ChoiceField(
        required=False,
        choices=[('', '-- Select --')] + [
            ('Single','Single'),('Married','Married'),
            ('Divorced','Divorced'),('Widowed','Widowed'),('Other','Other'),
        ],
        widget=_sel(),
    )
    occupation = forms.CharField(max_length=100, required=False, widget=_inp('Occupation'))

    # ── Contact ──
    phone           = forms.CharField(max_length=15, widget=_tel('Mobile number'))
    alternate_phone = forms.CharField(max_length=15, required=False, widget=_tel('Alternate number'))
    address         = forms.CharField(required=False, widget=_textarea('Full address', 2))
    city            = forms.CharField(max_length=80, required=False, widget=_inp('City'))
    state           = forms.CharField(max_length=80, required=False, widget=_inp('State'))
    pin_code        = forms.CharField(max_length=10, required=False, widget=_inp('PIN code'))

    # ── Emergency Contact ──
    emergency_contact_name     = forms.CharField(max_length=100, required=False, widget=_inp('Emergency contact name'))
    emergency_contact_phone    = forms.CharField(max_length=15, required=False, widget=_tel('Emergency contact phone'))
    emergency_contact_relation = forms.CharField(max_length=50, required=False, widget=_inp('Relation (e.g. Spouse)'))

    # ── Insurance ──
    insurance_number = forms.CharField(max_length=50, required=False, widget=_inp('Insurance / ABHA number'))

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = phone.replace('+','').replace('-','').replace(' ','')
        if not digits.isdigit() or len(digits) < 10:
            raise ValidationError('Enter a valid phone number (min 10 digits).')
        return phone

    def save(self, patient):
        """Update existing Patient + User."""
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            patient.user.first_name = cd['first_name']
            patient.user.last_name  = cd['last_name']
            patient.user.email      = cd.get('email', '')
            patient.user.save(update_fields=['first_name','last_name','email'])

            patient.date_of_birth              = cd['date_of_birth']
            patient.gender                     = cd['gender']
            patient.blood_group                = cd['blood_group']
            patient.marital_status             = cd.get('marital_status', '')
            patient.occupation                 = cd.get('occupation', '')
            patient.phone                      = cd['phone']
            patient.alternate_phone            = cd.get('alternate_phone', '')
            patient.email                      = cd.get('email', '')
            patient.address                    = cd.get('address', '')
            patient.city                       = cd.get('city', '')
            patient.state                      = cd.get('state', '')
            patient.pin_code                   = cd.get('pin_code', '')
            patient.emergency_contact_name     = cd.get('emergency_contact_name', '')
            patient.emergency_contact_phone    = cd.get('emergency_contact_phone', '')
            patient.emergency_contact_relation = cd.get('emergency_contact_relation', '')
            patient.insurance_number           = cd.get('insurance_number', '')
            patient.save()
        return patient


class PatientProfileForm(forms.Form):
    """
    Patient edits their own profile (limited fields — no blood group change by patient).
    """
    first_name = forms.CharField(max_length=50, widget=_inp('First name'))
    last_name  = forms.CharField(max_length=50, widget=_inp('Last name'))
    email      = forms.EmailField(required=False, widget=_email('your@email.com'))

    occupation     = forms.CharField(max_length=100, required=False, widget=_inp('Your occupation'))
    marital_status = forms.ChoiceField(
        required=False,
        choices=[('', '-- Select --')] + [
            ('Single','Single'),('Married','Married'),
            ('Divorced','Divorced'),('Widowed','Widowed'),('Other','Other'),
        ],
        widget=_sel(),
    )

    phone           = forms.CharField(max_length=15, widget=_tel('Mobile number'))
    alternate_phone = forms.CharField(max_length=15, required=False, widget=_tel('Alternate number'))
    address         = forms.CharField(required=False, widget=_textarea('Your address', 2))
    city            = forms.CharField(max_length=80, required=False, widget=_inp('City'))
    state           = forms.CharField(max_length=80, required=False, widget=_inp('State'))
    pin_code        = forms.CharField(max_length=10, required=False, widget=_inp('PIN code'))

    emergency_contact_name     = forms.CharField(max_length=100, required=False, widget=_inp('Emergency contact name'))
    emergency_contact_phone    = forms.CharField(max_length=15, required=False, widget=_tel('Emergency contact phone'))
    emergency_contact_relation = forms.CharField(max_length=50, required=False, widget=_inp('Relation'))

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = phone.replace('+','').replace('-','').replace(' ','')
        if not digits.isdigit() or len(digits) < 10:
            raise ValidationError('Enter a valid phone number (min 10 digits).')
        return phone

    def save(self, patient):
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            patient.user.first_name = cd['first_name']
            patient.user.last_name  = cd['last_name']
            patient.user.email      = cd.get('email', '')
            patient.user.save(update_fields=['first_name','last_name','email'])

            patient.occupation                 = cd.get('occupation', '')
            patient.marital_status             = cd.get('marital_status', '')
            patient.phone                      = cd['phone']
            patient.alternate_phone            = cd.get('alternate_phone', '')
            patient.email                      = cd.get('email', '')
            patient.address                    = cd.get('address', '')
            patient.city                       = cd.get('city', '')
            patient.state                      = cd.get('state', '')
            patient.pin_code                   = cd.get('pin_code', '')
            patient.emergency_contact_name     = cd.get('emergency_contact_name', '')
            patient.emergency_contact_phone    = cd.get('emergency_contact_phone', '')
            patient.emergency_contact_relation = cd.get('emergency_contact_relation', '')
            patient.save()
        return patient


# ─────────────────────────────────────────────────────────
# PHASE 6 — COMPLETE CASE-TAKING FORM
# ─────────────────────────────────────────────────────────
from .models import (
    PatientCase, ChiefComplaint, VitalSigns,
    Diagnosis, Prescription, PrescriptionItem, SEVERITY_CHOICES
)

class CaseTakingForm(forms.Form):
    """
    Unified 9-section clinical case-taking form for authorized doctors.
    """
    # ── 1. PATIENT SELECTION & META ──
    patient = forms.ModelChoiceField(
        queryset=Patient.objects.select_related('user').all(),
        label="Select Patient",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'patientSelect'}),
        help_text="Choose existing patient to take clinical case"
    )
    case_date = forms.DateField(
        label="Consultation Date",
        widget=_date(),
        initial=forms.fields.datetime.date.today
    )
    status = forms.ChoiceField(
        choices=[('Completed', 'Completed Case'), ('Draft', 'Save as Draft')],
        initial='Completed',
        widget=_sel(),
        label="Case Status"
    )

    # ── 2. CHIEF COMPLAINTS ──
    complaint = forms.CharField(
        label="Chief Complaint",
        max_length=300,
        widget=_inp("e.g. Acute chest pain, Severe migraine, High fever"),
        help_text="Primary reason for patient consultation"
    )
    location = forms.CharField(
        label="Location / Region",
        max_length=150,
        required=False,
        widget=_inp("e.g. Epigastric, Left frontal, Lower back")
    )
    duration = forms.CharField(
        label="Duration",
        max_length=100,
        widget=_inp("e.g. 3 days, 2 weeks, 4 hours")
    )
    severity = forms.ChoiceField(
        label="Severity",
        choices=SEVERITY_CHOICES,
        initial='Moderate',
        widget=_sel()
    )
    frequency = forms.CharField(
        label="Frequency",
        max_length=100,
        required=False,
        widget=_inp("e.g. Continuous, Intermittent, Episodic")
    )
    onset = forms.CharField(
        label="Onset Type",
        max_length=100,
        required=False,
        widget=_inp("e.g. Sudden after meals, Gradual over months")
    )
    associated_symptoms = forms.CharField(
        label="Associated Symptoms",
        required=False,
        widget=_textarea("e.g. Nausea, diaphoresis, shortness of breath, chills", rows=2)
    )

    # ── 3. HISTORY OF PRESENT ILLNESS (HPI) ──
    history_of_present_illness = forms.CharField(
        label="History of Present Illness (HPI)",
        required=False,
        widget=_textarea("Describe timeline, progression, aggravating/relieving factors, previous episodes", rows=3)
    )

    # ── 4. PAST MEDICAL HISTORY ──
    past_medical_history_notes = forms.CharField(
        label="Past Medical / Surgical History",
        required=False,
        widget=_textarea("Prior diseases, hospitalizations, surgeries, chronic illnesses, childhood diseases", rows=3)
    )

    # ── 5. FAMILY HISTORY ──
    family_history_notes = forms.CharField(
        label="Family History",
        required=False,
        widget=_textarea("Diabetes, hypertension, ischemic heart disease, cancer, asthma, hereditary conditions in family", rows=2)
    )

    # ── 6. PERSONAL HISTORY ──
    personal_history_notes = forms.CharField(
        label="Personal & Lifestyle History",
        required=False,
        widget=_textarea("Diet (veg/non-veg), appetite, sleep patterns, bowel/bladder habits, smoking, alcohol, exercise", rows=2)
    )

    # ── 7. MEDICATION & ALLERGY HISTORY ──
    medication_allergy_notes = forms.CharField(
        label="Current Medications & Known Allergies",
        required=False,
        widget=_textarea("Ongoing medications, past adverse drug reactions, food/environmental allergies", rows=2)
    )

    # ── 8. PHYSICAL EXAMINATION & VITALS ──
    blood_pressure_systolic = forms.IntegerField(
        label="Systolic BP (mmHg)",
        required=False,
        min_value=40, max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '120'})
    )
    blood_pressure_diastolic = forms.IntegerField(
        label="Diastolic BP (mmHg)",
        required=False,
        min_value=30, max_value=200,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '80'})
    )
    temperature = forms.DecimalField(
        label="Temperature (°C)",
        required=False,
        max_digits=5, decimal_places=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '37.0'})
    )
    pulse_rate = forms.IntegerField(
        label="Pulse Rate (bpm)",
        required=False,
        min_value=30, max_value=250,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '72'})
    )
    respiratory_rate = forms.IntegerField(
        label="Resp Rate (/min)",
        required=False,
        min_value=5, max_value=80,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '18'})
    )
    oxygen_saturation = forms.DecimalField(
        label="SpO2 (%)",
        required=False,
        max_digits=5, decimal_places=1,
        min_value=50, max_value=100,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '98'})
    )
    height = forms.DecimalField(
        label="Height (cm)",
        required=False,
        max_digits=5, decimal_places=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '170', 'id': 'heightInput'})
    )
    weight = forms.DecimalField(
        label="Weight (kg)",
        required=False,
        max_digits=6, decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '70', 'id': 'weightInput'})
    )
    examination_findings = forms.CharField(
        label="Physical Examination Findings",
        required=False,
        widget=_textarea("General appearance, pallor, icterus, cyanosis, clubbing, lymphadenopathy, edema, systemic exam (CVS, RS, PA, CNS)", rows=3)
    )

    # ── 9. DOCTOR'S ASSESSMENT & PRESCRIPTION ──
    diagnosis_text = forms.CharField(
        label="Doctor's Diagnosis",
        max_length=500,
        widget=_inp("e.g. Acute Gastroenteritis, Essential Hypertension Grade 1"),
        help_text="Primary diagnosis or diagnostic impression"
    )
    diagnosis_type = forms.ChoiceField(
        label="Diagnosis Type",
        choices=[
            ('Primary', 'Primary Diagnosis'),
            ('Provisional', 'Provisional Diagnosis'),
            ('Differential', 'Differential Diagnosis'),
            ('Secondary', 'Secondary Diagnosis'),
        ],
        initial='Primary',
        widget=_sel()
    )
    treatment_plan = forms.CharField(
        label="Treatment / Management Plan",
        required=False,
        widget=_textarea("Investigations ordered, lifestyle changes, dietary recommendations, treatment goals", rows=2)
    )
    prescription_medicines = forms.CharField(
        label="Prescription / Medicines",
        required=False,
        widget=_textarea("One medicine per line, e.g.:\nTab. Paracetamol 500mg - 1-0-1 for 3 days\nCap. Amoxicillin 500mg - 1-0-1 for 5 days after food", rows=3),
        help_text="Enter prescribed medicines, dosages, and durations"
    )
    general_instructions = forms.CharField(
        label="General Instructions for Patient",
        required=False,
        widget=_textarea("e.g. Take medicines after food. Plenty of oral fluids. Avoid spicy meals.", rows=2)
    )
    follow_up_date = forms.DateField(
        label="Follow-Up Date",
        required=False,
        widget=_date()
    )
    case_notes = forms.CharField(
        label="Confidential Doctor Notes",
        required=False,
        widget=_textarea("Internal notes, prognosis, warnings", rows=2)
    )

    def save(self, doctor, existing_case=None):
        """
        Saves or updates consultation case atomically across:
        PatientCase, ChiefComplaint, VitalSigns, Diagnosis, Prescription, PrescriptionItem.
        """
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            if existing_case:
                case = existing_case
                case.patient = cd['patient']
                case.case_date = cd['case_date']
                case.status = cd['status']
                case.presenting_complaint = cd['complaint']
                case.history_of_present_illness = cd.get('history_of_present_illness', '')
                case.past_medical_history_notes = cd.get('past_medical_history_notes', '')
                case.family_history_notes = cd.get('family_history_notes', '')
                case.personal_history_notes = cd.get('personal_history_notes', '')
                case.medication_allergy_notes = cd.get('medication_allergy_notes', '')
                case.examination_findings = cd.get('examination_findings', '')
                case.treatment_plan = cd.get('treatment_plan', '')
                case.case_notes = cd.get('case_notes', '')
                case.follow_up_date = cd.get('follow_up_date')
                case.save()
            else:
                case = PatientCase.objects.create(
                    doctor=doctor,
                    patient=cd['patient'],
                    case_date=cd['case_date'],
                    status=cd['status'],
                    presenting_complaint=cd['complaint'],
                    history_of_present_illness=cd.get('history_of_present_illness', ''),
                    past_medical_history_notes=cd.get('past_medical_history_notes', ''),
                    family_history_notes=cd.get('family_history_notes', ''),
                    personal_history_notes=cd.get('personal_history_notes', ''),
                    medication_allergy_notes=cd.get('medication_allergy_notes', ''),
                    examination_findings=cd.get('examination_findings', ''),
                    treatment_plan=cd.get('treatment_plan', ''),
                    case_notes=cd.get('case_notes', ''),
                    follow_up_date=cd.get('follow_up_date'),
                )

            # 2. Chief Complaint
            cc = case.chief_complaints.first()
            if not cc:
                cc = ChiefComplaint(case=case)
            cc.complaint = cd['complaint']
            cc.location = cd.get('location', '')
            cc.duration = cd.get('duration', '')
            cc.severity = cd.get('severity', 'Moderate')
            cc.frequency = cd.get('frequency', '')
            cc.onset = cd.get('onset', '')
            cc.associated_symptoms = cd.get('associated_symptoms', '')
            cc.save()

            # 3. Vital Signs & BMI
            vitals = case.vitals.first()
            if not vitals:
                vitals = VitalSigns(case=case)
            vitals.blood_pressure_systolic = cd.get('blood_pressure_systolic')
            vitals.blood_pressure_diastolic = cd.get('blood_pressure_diastolic')
            vitals.temperature = cd.get('temperature')
            vitals.pulse_rate = cd.get('pulse_rate')
            vitals.respiratory_rate = cd.get('respiratory_rate')
            vitals.oxygen_saturation = cd.get('oxygen_saturation')
            h = cd.get('height')
            w = cd.get('weight')
            vitals.height = h
            vitals.weight = w
            vitals.examination_findings = cd.get('examination_findings', '')
            vitals.save()

            # 4. Diagnosis
            diag = case.diagnoses.first()
            if not diag:
                diag = Diagnosis(case=case)
            diag.diagnosis_text = cd['diagnosis_text']
            diag.diagnosis_type = cd.get('diagnosis_type', 'Primary')
            diag.save()

            # 5. Prescription
            rx, _ = Prescription.objects.get_or_create(case=case)
            rx.general_instructions = cd.get('general_instructions', '')
            rx.follow_up_in = str(cd.get('follow_up_date', '')) if cd.get('follow_up_date') else ''
            rx.notes = cd.get('treatment_plan', '')
            rx.save()

            # Optional: parse prescription medicines lines
            rx_text = cd.get('prescription_medicines', '').strip()
            if rx_text:
                rx.items.all().delete()
                for line in rx_text.splitlines():
                    line = line.strip()
                    if line:
                        PrescriptionItem.objects.create(
                            prescription=rx,
                            medicine_name=line,
                            dosage='As prescribed',
                            frequency='As prescribed',
                            duration='Standard'
                        )

        return case


# ─────────────────────────────────────────────────────────
# PHASE 7 — APPOINTMENT MANAGEMENT FORMS
# ─────────────────────────────────────────────────────────
from .models import Appointment
import datetime

class AppointmentBookingForm(forms.ModelForm):
    """
    Used by patients to book an appointment with an active doctor.
    Includes validation against past dates and slot clashes.
    """
    TIME_SLOT_CHOICES = [
        ('', '-- Select Time Slot --'),
        ('09:00', '09:00 AM'),
        ('09:30', '09:30 AM'),
        ('10:00', '10:00 AM'),
        ('10:30', '10:30 AM'),
        ('11:00', '11:00 AM'),
        ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'),
        ('14:00', '02:00 PM'),
        ('14:30', '02:30 PM'),
        ('15:00', '03:00 PM'),
        ('15:30', '03:30 PM'),
        ('16:00', '04:00 PM'),
        ('16:30', '04:30 PM'),
        ('17:00', '05:00 PM'),
    ]

    appointment_time = forms.ChoiceField(
        choices=TIME_SLOT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Appointment Time Slot"
    )

    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'appointment_time', 'reason']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-select', 'id': 'doctorSelect'}),
            'appointment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'min': datetime.date.today().strftime('%Y-%m-%d')
            }),
            'reason': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Routine consultation, Persistent cough, Follow-up review'
            }),
        }
        labels = {
            'doctor': 'Select Consulting Doctor',
            'appointment_date': 'Preferred Date',
            'reason': 'Reason for Consultation',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.filter(is_active=True).select_related('user')
        self.fields['doctor'].label_from_instance = lambda obj: f"Dr. {obj.full_name} ({obj.specialization})"

    def clean_appointment_date(self):
        appt_date = self.cleaned_data.get('appointment_date')
        if appt_date and appt_date < datetime.date.today():
            raise forms.ValidationError("Appointment date cannot be in the past. Please select today or a future date.")
        return appt_date

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appt_date = cleaned_data.get('appointment_date')
        appt_time = cleaned_data.get('appointment_time')

        if doctor and appt_date and appt_time:
            # Convert string time slot to time object if needed
            if isinstance(appt_time, str):
                try:
                    time_parts = [int(p) for p in appt_time.split(':')]
                    appt_time_obj = datetime.time(time_parts[0], time_parts[1])
                except (ValueError, IndexError):
                    appt_time_obj = None
            else:
                appt_time_obj = appt_time

            # Prevent duplicate active bookings for the same doctor at the same slot
            clashing = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appt_date,
                appointment_time=appt_time_obj
            ).exclude(status__in=['Cancelled', 'Rejected'])

            if self.instance and self.instance.pk:
                clashing = clashing.exclude(pk=self.instance.pk)

            if clashing.exists():
                raise forms.ValidationError(
                    f"Dr. {doctor.full_name} is already booked at {appt_time} on {appt_date}. Please choose another time slot or date."
                )

        return cleaned_data


class AppointmentAdminForm(forms.ModelForm):
    """
    Used by admins to create or update any appointment record.
    """
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_date', 'appointment_time', 'status', 'reason', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


# ─────────────────────────────────────────────────────────
# PHASE 8 — DIAGNOSIS & PRESCRIPTION FORMS
# ─────────────────────────────────────────────────────────
from django.forms import inlineformset_factory
from .models import Diagnosis, Prescription, PrescriptionItem

class DiagnosisForm(forms.ModelForm):
    """
    Form for adding or editing diagnoses for a clinical case.
    """
    class Meta:
        model = Diagnosis
        fields = ['diagnosis_text', 'diagnosis_type', 'icd_code', 'notes']
        widgets = {
            'diagnosis_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter primary or differential diagnosis e.g. Type 2 Diabetes Mellitus'
            }),
            'diagnosis_type': forms.Select(attrs={'class': 'form-select'}),
            'icd_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional ICD-10 code e.g. E11.9'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Clinical observations, severity indicators, reasoning'
            }),
        }
        labels = {
            'diagnosis_text': 'Diagnosis Description',
            'diagnosis_type': 'Classification',
            'icd_code': 'ICD-10 Code (Optional)',
            'notes': 'Clinical Observations & Notes',
        }


class PrescriptionForm(forms.ModelForm):
    """
    Form for general prescription instructions and follow-up.
    """
    class Meta:
        model = Prescription
        fields = ['general_instructions', 'follow_up_in', 'notes']
        widgets = {
            'general_instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'e.g. Take medicines after meals with warm water. Plenty of oral fluids. Avoid oily food.'
            }),
            'follow_up_in': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. After 7 days, 2 weeks, SOS'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Special doctor recommendations, dietary restrictions, lifestyle advice'
            }),
        }
        labels = {
            'general_instructions': 'Patient Advice & General Instructions',
            'follow_up_in': 'Follow-Up In / Review Schedule',
            'notes': 'Treatment Plan & Recommendations',
        }


PrescriptionItemFormSet = inlineformset_factory(
    Prescription,
    PrescriptionItem,
    fields=['medicine_name', 'dosage', 'frequency', 'duration', 'route', 'instructions'],
    extra=2,
    can_delete=True,
    widgets={
        'medicine_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Tab. Paracetamol'}),
        'dosage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 500 mg'}),
        'frequency': forms.Select(attrs={'class': 'form-select'}),
        'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5 days'}),
        'route': forms.Select(attrs={'class': 'form-select'}),
        'instructions': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. After meals'}),
    }
)


# ─────────────────────────────────────────────────────────
# DOCTOR PROFILE EDIT FORM
# ─────────────────────────────────────────────────────────
class DoctorProfileForm(forms.ModelForm):
    """
    Allows a doctor to update their own contact details and professional profile.
    """
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Official Email Address'})
    )

    class Meta:
        model = Doctor
        fields = [
            'specialization', 'qualification', 'license_number',
            'phone', 'experience_years', 'consultation_fee', 'bio'
        ]
        widgets = {
            'specialization': forms.Select(attrs={'class': 'form-select'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, MD, MS'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medical Council License No.'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number (e.g. +91 9876543210)'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of Experience'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Consultation Fee in ₹'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief professional summary'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        doctor = super().save(commit=False)
        if commit:
            doctor.save()
            user = doctor.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.email = self.cleaned_data['email']
            user.save()
        return doctor


# ─────────────────────────────────────────────────────────
# ALLERGY FORM
# ─────────────────────────────────────────────────────────
from .models import Allergy

class AllergyForm(forms.ModelForm):
    """
    Form for adding/updating patient allergies.
    """
    class Meta:
        model = Allergy
        fields = ['allergen', 'allergen_type', 'reaction', 'severity', 'notes']
        widgets = {
            'allergen': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Penicillin, Peanuts, Pollen'}),
            'allergen_type': forms.Select(attrs={'class': 'form-select'}),
            'reaction': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Skin rash, shortness of breath'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Additional clinical notes'}),
        }


# ─────────────────────────────────────────────────────────
# DOCTOR SELF-REGISTRATION FORM (Requires Admin Approval)
# ─────────────────────────────────────────────────────────
class DoctorSelfRegistrationForm(forms.Form):
    first_name = forms.CharField(label='First Name', max_length=50, widget=_inp('First name'))
    last_name = forms.CharField(label='Last Name', max_length=50, widget=_inp('Last name'))
    username = forms.CharField(label='Username', max_length=150, widget=_inp('Choose a username'))
    email = forms.EmailField(label='Email Address', required=True, widget=_email('doctor@example.com'))
    password1 = forms.CharField(label='Password', widget=_pwd('Create password (min 8 chars)'))
    password2 = forms.CharField(label='Confirm Password', widget=_pwd('Repeat password'))

    specialization = forms.ChoiceField(
        label='Specialization', choices=Doctor.SPECIALIZATION_CHOICES, widget=_sel()
    )
    qualification = forms.CharField(label='Qualification', max_length=200, widget=_inp('e.g. MBBS, MD, MS'))
    license_number = forms.CharField(label='Medical Registration / License No.', max_length=50, widget=_inp('MCI / State Council Reg No.'))
    phone = forms.CharField(label='Phone Number', max_length=15, widget=_tel('10-digit mobile number'))
    experience_years = forms.IntegerField(
        label='Years of Experience', min_value=0, max_value=60, initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of experience'})
    )
    consultation_fee = forms.DecimalField(
        label='Consultation Fee (₹)', min_value=0, max_value=50000, initial=500.00,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Consultation Fee'})
    )
    bio = forms.CharField(label='Professional Bio', required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Brief clinical summary'}))

    def clean_username(self):
        uname = self.cleaned_data['username'].strip()
        if User.objects.filter(username=uname).exists():
            raise ValidationError('Username already taken.')
        return uname

    def clean_license_number(self):
        lic = self.cleaned_data['license_number'].strip()
        if Doctor.objects.filter(license_number=lic).exists():
            raise ValidationError('A doctor with this license/registration number already exists.')
        return lic

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = phone.replace('+', '').replace('-', '').replace(' ', '')
        if not digits.isdigit() or len(digits) < 10:
            raise ValidationError('Enter a valid phone number (min 10 digits).')
        return phone

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1', '')
        p2 = cleaned.get('password2', '')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        if p1 and len(p1) < 8:
            self.add_error('password1', 'Password must be at least 8 characters.')
        return cleaned

    def save(self):
        from django.db import transaction
        cd = self.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=cd['username'],
                password=cd['password1'],
                first_name=cd['first_name'],
                last_name=cd['last_name'],
                email=cd['email'],
            )
            doctor = Doctor.objects.create(
                user=user,
                specialization=cd['specialization'],
                qualification=cd['qualification'],
                license_number=cd['license_number'],
                phone=cd['phone'],
                experience_years=cd['experience_years'],
                consultation_fee=cd['consultation_fee'],
                bio=cd.get('bio', ''),
                approval_status='pending',
                is_active=False,  # Inactive until admin approves
            )
        return user, doctor
