"""
myapp/views.py – PatientCare MRCMS (Phase 4)
Complete authentication + role-based dashboards using FBVs.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from django.db.models import Count, Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from datetime import date, timedelta

from .models import (
    Patient, Doctor, PatientCase, Appointment,
    MedicalHistory, Allergy, Prescription,
)
from .forms import (
    LoginForm, PatientRegistrationForm, DoctorRegistrationForm,
    DoctorProfileForm, AllergyForm, DoctorSelfRegistrationForm,
)


# ═══════════════════════════════════════════════════════════
# HELPER: Automatic Cleanup of Rejected Doctor Accounts (5-Day Retention Policy via Cookies)
# ═══════════════════════════════════════════════════════════
def cleanup_expired_rejected_doctors(request=None, response=None):
    """
    Checks for doctor accounts rejected by admin whose 5-day retention period has passed.
    Uses cookies (rejected_doc_<id>_deletion) and database timestamps (rejected_at).
    Permanently deletes expired accounts and clears associated cookies.
    """
    now = timezone.now()
    purged_count = 0

    # 1. Database check: any doctor rejected 5 or more days ago (5 days = 120 hours)
    expired_doctors = list(Doctor.objects.filter(
        approval_status='rejected',
        rejected_at__isnull=False,
        rejected_at__lte=now - timedelta(days=5)
    ).select_related('user'))

    for doc in expired_doctors:
        doc_id = doc.pk
        user = doc.user
        try:
            user.delete()
            purged_count += 1
        except Exception:
            pass
        if response:
            response.delete_cookie(f'rejected_doc_{doc_id}_deletion')

    # 2. Cookie check: inspect cookies in request
    if request:
        for key, val in list(request.COOKIES.items()):
            if key.startswith('rejected_doc_') and key.endswith('_deletion'):
                try:
                    exp_ts = int(val)
                    if exp_ts <= int(now.timestamp()):
                        doc_id = key.replace('rejected_doc_', '').replace('_deletion', '')
                        doc = Doctor.objects.filter(pk=doc_id, approval_status='rejected').select_related('user').first()
                        if doc:
                            doc.user.delete()
                            purged_count += 1
                        if response:
                            response.delete_cookie(key)
                except (ValueError, TypeError):
                    pass

    return purged_count


# ═══════════════════════════════════════════════════════════
# HELPER: role-based redirect
# ═══════════════════════════════════════════════════════════
def _redirect_by_role(user):
    if user.is_superuser or user.is_staff:
        return redirect('myapp:admin_dashboard')
    if hasattr(user, 'doctor_profile'):
        return redirect('myapp:doctor_portal')
    if hasattr(user, 'patient_profile'):
        return redirect('myapp:patient_portal')
    # fallback
    return redirect('myapp:login')


# ═══════════════════════════════════════════════════════════
# PUBLIC PAGES
# ═══════════════════════════════════════════════════════════
def home(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)
    features = [
        {'icon': 'bi-person-vcard-fill',        'color': 'blue',   'title': 'Patient Registration',  'description': 'Register new patients and maintain complete demographic and contact profiles.'},
        {'icon': 'bi-clipboard2-pulse-fill',     'color': 'green',  'title': 'Case Taking',           'description': 'Capture chief complaints, clinical history, examination findings, and diagnosis.'},
        {'icon': 'bi-file-earmark-medical-fill', 'color': 'teal',   'title': 'Medical Records',       'description': 'Access, update, and manage complete patient medical histories securely.'},
        {'icon': 'bi-calendar2-check-fill',      'color': 'orange', 'title': 'Appointments',          'description': 'Schedule and track patient appointments with smart conflict detection.'},
        {'icon': 'bi-prescription2',             'color': 'purple', 'title': 'Prescriptions',         'description': 'Generate and store digital prescriptions tied to each consultation record.'},
        {'icon': 'bi-shield-lock-fill',          'color': 'red',    'title': 'Secure & Private',      'description': 'Role-based access control and audit logs to protect patient data.'},
    ]
    context = {
        'page_title': 'Welcome to PatientCare',
        'features': features,
        'total_patients': Patient.objects.count(),
        'total_cases': PatientCase.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_prescriptions': Prescription.objects.count(),
        'total_doctors': Doctor.objects.filter(approval_status='approved').count(),
    }
    return render(request, 'myapp/home.html', context)


def about(request):
    team = [
        {
            'name': 'Shivam Keshari',
            'role': 'Lead Full-Stack Developer & Architect',
            'bio': 'Full-stack Django architect specializing in healthcare systems, database design, and end-to-end development.',
            'phone': '9347804434',
            'email': 'shivamkeshari2327@gmail.com',
            'linkedin': 'https://www.linkedin.com/in/shivam-k23/',
            'github': 'https://github.com/SHIVAMKESHARI23',
        },
        {
            'name': 'Agam Kumar',
            'role': 'Frontend & UI/UX Developer',
            'bio': 'Frontend specialist focused on responsive healthcare interfaces, user experience, and interactive components.',
            'phone': '83229980621',
            'email': 'agamkr.rakesh@gmail.com',
            'linkedin': 'https://www.linkedin.com/in/agam-kumar-1ba2b0299',
            'github': 'https://github.com/agamAk47',
        },
        {
            'name': 'Manish Kumar Singh',
            'role': 'Backend & Database Engineer',
            'bio': 'Backend developer focused on clinical data modeling, database architecture, and secure API integrations.',
            'phone': '9760846762',
            'email': 'singh.manish.rudp@gmail.com',
            'linkedin': 'https://www.linkedin.com/in/manishsingh82/',
            'github': 'https://github.com/Manishsingh863788',
        },
    ]
    context = {
        'page_title': 'About PatientCare',
        'team': team,
        'total_patients': Patient.objects.count(),
        'total_cases': PatientCase.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_doctors': Doctor.objects.filter(approval_status='approved').count(),
    }
    return render(request, 'myapp/about.html', context)


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Thank you! Your message has been received. We will get back to you soon.')
        return redirect('myapp:contact')
    return render(request, 'myapp/contact.html', {'page_title': 'Contact Us'})


def _track_session_activity(request, page_name="Dashboard"):
    """
    Phase 9 - Sessions: Demonstrates storing and updating simple non-sensitive session data.
    Never stores sensitive passwords or private health data in session.
    """
    if request.user.is_authenticated:
        request.session['session_page_views'] = request.session.get('session_page_views', 0) + 1
        request.session['last_page'] = page_name
        request.session['last_active'] = timezone.now().strftime("%I:%M:%S %p")


# ═══════════════════════════════════════════════════════════
# AUTH: LOGIN
# ═══════════════════════════════════════════════════════════
def login_page(request):
    # Run automatic purge check for any expired rejected doctor accounts
    cleanup_expired_rejected_doctors(request)

    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    form = LoginForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()

            # Check if this user is a doctor whose registration was rejected
            if hasattr(user, 'doctor_profile'):
                doc = user.doctor_profile
                if doc.approval_status == 'rejected':
                    # Check if 5 days have elapsed since admin rejection
                    if doc.rejected_at and (timezone.now() >= doc.rejected_at + timedelta(days=5)):
                        user.delete()
                        messages.error(
                            request,
                            'Your doctor registration was rejected by the administration and has been permanently '
                            'removed from the database following the 5-day retention policy.'
                        )
                        response = redirect('myapp:login')
                        response.delete_cookie(f'rejected_doc_{doc.pk}_deletion')
                        response.delete_cookie('doctor_rejection_deletion')
                        return response

            login(request, user)
            # Phase 9: Store simple non-sensitive session telemetry upon authentication
            role_name = 'Admin' if (user.is_superuser or user.is_staff) else ('Doctor' if hasattr(user, 'doctor_profile') else 'Patient')
            request.session['login_time'] = timezone.now().strftime("%d %b %Y, %I:%M %p")
            request.session['user_role'] = role_name
            request.session['session_page_views'] = 1
            request.session['last_page'] = 'Login'
            request.session['last_active'] = timezone.now().strftime("%I:%M:%S %p")

            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            # honour ?next= param
            next_url = request.GET.get('next', '')
            response = redirect(next_url) if next_url else _redirect_by_role(user)

            # If doctor is rejected (within 5 days), ensure cookie is set
            if hasattr(user, 'doctor_profile') and user.doctor_profile.approval_status == 'rejected':
                doc = user.doctor_profile
                due_dt = (doc.rejected_at + timedelta(days=5)) if doc.rejected_at else (timezone.now() + timedelta(days=5))
                rem_sec = max(0, int((due_dt - timezone.now()).total_seconds()))
                response.set_cookie(
                    f'rejected_doc_{doc.pk}_deletion',
                    value=str(int(due_dt.timestamp())),
                    max_age=rem_sec,
                    samesite='Lax'
                )
                response.set_cookie(
                    'doctor_rejection_deletion',
                    value=str(int(due_dt.timestamp())),
                    max_age=rem_sec,
                    samesite='Lax'
                )

            return response

    return render(request, 'myapp/login.html', {'form': form, 'page_title': 'Login'})


# ═══════════════════════════════════════════════════════════
# AUTH: LOGOUT
# ═══════════════════════════════════════════════════════════
def logout_view(request):
    """
    Phase 9 - Sessions: Demonstrates clearing session data on logout.
    request.session.flush() purges database session record and deletes session cookie.
    """
    request.session.flush()
    logout(request)
    messages.info(request, 'You have been logged out successfully. Session data cleared.')
    return redirect('myapp:login')


# ═══════════════════════════════════════════════════════════
# AUTH: REGISTRATION (PATIENT & DOCTOR)
# ═══════════════════════════════════════════════════════════
def register(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    role = request.GET.get('role', 'patient')
    if request.method == 'POST':
        role = request.POST.get('role', 'patient')
        if role == 'doctor':
            doc_form = DoctorSelfRegistrationForm(request.POST)
            patient_form = PatientRegistrationForm()
            if doc_form.is_valid():
                try:
                    user, doctor = doc_form.save()
                    # Log in doctor and take them to doctor portal to see pending status
                    login(request, user)
                    messages.warning(
                        request,
                        'Your doctor registration has been submitted and is currently pending admin approval. You can view your status here.'
                    )
                    return redirect('myapp:doctor_portal')
                except Exception as e:
                    messages.error(request, f'Registration failed: {str(e)}')
            form = doc_form
        else:
            patient_form = PatientRegistrationForm(request.POST)
            doc_form = DoctorSelfRegistrationForm()
            if patient_form.is_valid():
                try:
                    user = patient_form.save()
                    login(request, user)
                    messages.success(
                        request,
                        f'Registration successful! Welcome to PatientCare, {user.first_name}!'
                    )
                    return redirect('myapp:patient_portal')
                except Exception as e:
                    messages.error(request, f'Registration failed: {str(e)}')
            form = patient_form
    else:
        patient_form = PatientRegistrationForm()
        doc_form = DoctorSelfRegistrationForm()
        form = doc_form if role == 'doctor' else patient_form

    return render(request, 'myapp/register.html', {
        'form': form,
        'patient_form': patient_form,
        'doc_form': doc_form,
        'selected_role': role,
        'page_title': 'Registration',
    })


# ═══════════════════════════════════════════════════════════
# ADMIN: ADD DOCTOR  (admin-only)
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def add_doctor(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'Access denied. Admin only.')
        return _redirect_by_role(request.user)

    form = DoctorRegistrationForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            try:
                user = form.save()
                messages.success(request, f'Doctor "{user.get_full_name()}" added successfully!')
                return redirect('myapp:admin_dashboard')
            except Exception as e:
                messages.error(request, f'Could not add doctor: {str(e)}')

    return render(request, 'myapp/add_doctor.html', {'form': form, 'page_title': 'Add New Doctor'})


# ═══════════════════════════════════════════════════════════
# ADMIN DASHBOARD (Phase 9 - Aggregated Metrics & Reports)
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def admin_dashboard(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'Access denied. You are not an admin.')
        return _redirect_by_role(request.user)

    # Automatically purge any doctor account rejected > 5 days ago (via cookies & DB)
    purged = cleanup_expired_rejected_doctors(request)
    if purged > 0:
        messages.info(request, f'Notice: {purged} expired rejected doctor account(s) purged from database after 5-day retention.')

    _track_session_activity(request, "Admin Dashboard")
    today = date.today()

    # Exact Phase 9 Admin Dashboard Requirements:
    # 1. Total patients
    total_patients        = Patient.objects.count()
    # 2. Total doctors (active/approved)
    total_doctors         = Doctor.objects.filter(approval_status='approved').count()
    # 3. Total appointments
    total_appointments    = Appointment.objects.count()
    # 4. Pending appointments
    pending_appointments  = Appointment.objects.filter(status='pending').count()

    # Additional analytical aggregations
    approved_appointments = Appointment.objects.filter(status='approved').count()
    completed_appointments= Appointment.objects.filter(status='completed').count()
    total_cases           = PatientCase.objects.count()
    total_users           = User.objects.count()
    today_appointments    = Appointment.objects.filter(appointment_date=today).select_related('patient', 'doctor').order_by('appointment_time')
    recent_patients       = Patient.objects.select_related('user').order_by('-user__date_joined')[:8]
    recent_cases          = PatientCase.objects.select_related('patient', 'doctor').prefetch_related('diagnoses').order_by('-case_date')[:6]
    all_doctors           = Doctor.objects.filter(approval_status='approved').select_related('user')
    pending_doctor_requests = Doctor.objects.filter(approval_status='pending').select_related('user')
    rejected_doctor_requests = Doctor.objects.filter(approval_status='rejected').select_related('user')

    # Phase 9: Cookie & Session Telemetry
    cookie_theme = request.COOKIES.get('user_theme', 'light')
    session_info = {
        'session_key': request.session.session_key,
        'login_time': request.session.get('login_time', 'Active'),
        'user_role': request.session.get('user_role', 'Admin'),
        'page_views': request.session.get('session_page_views', 1),
        'last_active': request.session.get('last_active', 'Just now'),
    }

    context = {
        'page_title'            : 'Admin Dashboard',
        'total_patients'        : total_patients,
        'total_doctors'         : total_doctors,
        'total_appointments'    : total_appointments,
        'pending_appointments'  : pending_appointments,
        'approved_appointments' : approved_appointments,
        'completed_appointments': completed_appointments,
        'total_cases'           : total_cases,
        'total_users'           : total_users,
        'today_appointments'    : today_appointments,
        'recent_patients'       : recent_patients,
        'recent_cases'          : recent_cases,
        'all_doctors'           : all_doctors,
        'pending_doctor_requests': pending_doctor_requests,
        'rejected_doctor_requests': rejected_doctor_requests,
        'today'                 : today.strftime('%A, %d %B %Y'),
        'cookie_theme'          : cookie_theme,
        'session_info'          : session_info,
    }
    return render(request, 'myapp/admin_dashboard.html', context)


# ═══════════════════════════════════════════════════════════
# DOCTOR PORTAL (Phase 9 - Aggregated Metrics & Reports)
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def doctor_portal(request):
    # Must be a doctor
    if not hasattr(request.user, 'doctor_profile'):
        if request.user.is_superuser or request.user.is_staff:
            return redirect('myapp:admin_dashboard')
        messages.error(request, 'Access denied. No doctor profile found.')
        return redirect('myapp:login')

    doctor = request.user.doctor_profile
    _track_session_activity(request, "Doctor Dashboard")
    today  = date.today()

    if doctor.approval_status != 'approved':
        if doctor.approval_status == 'rejected':
            # Check if 5 days have passed since rejection
            if doctor.rejected_at and (timezone.now() >= doctor.rejected_at + timedelta(days=5)):
                user = doctor.user
                doc_id = doctor.pk
                user.delete()
                messages.error(
                    request,
                    'Your rejected doctor account reached the 5-day retention limit and has been permanently purged from the database.'
                )
                response = redirect('myapp:login')
                response.delete_cookie(f'rejected_doc_{doc_id}_deletion')
                response.delete_cookie('doctor_rejection_deletion')
                return response

            # Account within 5-day retention window
            deletion_dt = (doctor.rejected_at + timedelta(days=5)) if doctor.rejected_at else (timezone.now() + timedelta(days=5))
            rem_sec = max(0, int((deletion_dt - timezone.now()).total_seconds()))
            rem_days = rem_sec // 86400
            rem_hrs = (rem_sec % 86400) // 3600

            response = render(request, 'myapp/doctor_portal.html', {
                'page_title': f'Doctor Portal – {doctor.full_name}',
                'doctor': doctor,
                'is_pending_approval': True,
                'is_rejected': True,
                'deletion_due_date': deletion_dt,
                'remaining_days': rem_days,
                'remaining_hours': rem_hrs,
                'today': today.strftime('%A, %d %B %Y'),
            })
            # Set/refresh rejection tracking cookie on doctor browser
            response.set_cookie(
                'doctor_rejection_deletion',
                value=str(int(deletion_dt.timestamp())),
                max_age=rem_sec,
                samesite='Lax'
            )
            return response

        return render(request, 'myapp/doctor_portal.html', {
            'page_title': f'Doctor Portal – {doctor.full_name}',
            'doctor': doctor,
            'is_pending_approval': True,
            'is_rejected': False,
            'today': today.strftime('%A, %d %B %Y'),
        })

    # Exact Phase 9 Doctor Dashboard Requirements:
    # 1. Total assigned patients
    total_assigned_patients = Patient.objects.filter(
        Q(cases__doctor=doctor) | Q(appointments__doctor=doctor)
    ).distinct().count()
    # 2. Total consultations
    total_consultations     = PatientCase.objects.filter(doctor=doctor).count()
    # 3. Upcoming appointments
    upcoming_appointments   = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'pending'],
        appointment_date__gte=today
    ).select_related('patient').order_by('appointment_date', 'appointment_time')[:10]
    # 4. Recent patient cases
    recent_patient_cases    = PatientCase.objects.filter(
        doctor=doctor
    ).select_related('patient', 'patient__user').prefetch_related('diagnoses').order_by('-case_date', '-created_at')[:8]

    today_appointments   = Appointment.objects.filter(doctor=doctor, appointment_date=today).select_related('patient').order_by('appointment_time')
    total_prescriptions  = Prescription.objects.filter(case__doctor=doctor).count()
    all_appointments     = Appointment.objects.filter(doctor=doctor).count()

    # Phase 9: Cookie & Session Telemetry
    cookie_theme = request.COOKIES.get('user_theme', 'light')
    session_info = {
        'session_key': request.session.session_key,
        'login_time': request.session.get('login_time', 'Active'),
        'user_role': request.session.get('user_role', 'Doctor'),
        'page_views': request.session.get('session_page_views', 1),
        'last_active': request.session.get('last_active', 'Just now'),
    }

    context = {
        'page_title'             : f'Doctor Portal – {doctor.full_name}',
        'doctor'                 : doctor,
        'total_assigned_patients': total_assigned_patients,
        'total_patients'         : total_assigned_patients,
        'total_consultations'    : total_consultations,
        'total_cases'            : total_consultations,
        'upcoming_appointments'  : upcoming_appointments,
        'recent_patient_cases'   : recent_patient_cases,
        'recent_cases'           : recent_patient_cases,
        'today_appointments'     : today_appointments,
        'total_prescriptions'    : total_prescriptions,
        'all_appointments'       : all_appointments,
        'today'                  : today.strftime('%A, %d %B %Y'),
        'cookie_theme'           : cookie_theme,
        'session_info'           : session_info,
    }
    return render(request, 'myapp/doctor_portal.html', context)


# ═══════════════════════════════════════════════════════════
# PATIENT PORTAL (Phase 9 - Aggregated Metrics & Reports)
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def patient_portal(request):
    # Must be a patient
    if not hasattr(request.user, 'patient_profile'):
        if request.user.is_superuser or request.user.is_staff:
            return redirect('myapp:admin_dashboard')
        if hasattr(request.user, 'doctor_profile'):
            return redirect('myapp:doctor_portal')
        messages.error(request, 'Access denied. No patient profile found.')
        return redirect('myapp:login')

    patient = request.user.patient_profile
    _track_session_activity(request, "Patient Dashboard")
    today   = date.today()

    # Exact Phase 9 Patient Dashboard Requirements:
    # 1. Total consultations
    total_consultations      = PatientCase.objects.filter(patient=patient).count()
    # 2. Upcoming appointments
    upcoming_appointments    = Appointment.objects.filter(
        patient=patient,
        appointment_date__gte=today
    ).exclude(status__in=['cancelled', 'rejected']).select_related('doctor', 'doctor__user').order_by('appointment_date', 'appointment_time')[:5]
    # 3. Recent prescriptions
    recent_prescriptions     = Prescription.objects.filter(
        case__patient=patient
    ).select_related('case', 'case__doctor', 'case__doctor__user').prefetch_related('items').order_by('-created_at')[:5]
    # 4. Medical history overview (chronological previous consultations with doctor, diagnosis, and treatment)
    medical_history_overview = PatientCase.objects.filter(
        patient=patient
    ).select_related('doctor', 'doctor__user').prefetch_related('diagnoses', 'prescription').order_by('-case_date', '-created_at')[:5]

    medical_histories   = MedicalHistory.objects.filter(patient=patient).order_by('-is_active')
    allergies           = Allergy.objects.filter(patient=patient)
    total_allergies     = allergies.count()
    total_appointments  = Appointment.objects.filter(patient=patient).count()
    total_prescriptions = Prescription.objects.filter(case__patient=patient).count()

    # Phase 9: Cookie & Session Telemetry
    cookie_theme = request.COOKIES.get('user_theme', 'light')
    session_info = {
        'session_key': request.session.session_key,
        'login_time': request.session.get('login_time', 'Active'),
        'user_role': request.session.get('user_role', 'Patient'),
        'page_views': request.session.get('session_page_views', 1),
        'last_active': request.session.get('last_active', 'Just now'),
    }

    context = {
        'page_title'              : f'Patient Portal – {patient.full_name}',
        'patient'                 : patient,
        'total_consultations'     : total_consultations,
        'total_cases'             : total_consultations,
        'upcoming_appointments'   : upcoming_appointments,
        'recent_prescriptions'    : recent_prescriptions,
        'medical_history_overview': medical_history_overview,
        'recent_cases'            : medical_history_overview,
        'medical_histories'       : medical_histories,
        'allergies'               : allergies,
        'total_prescriptions'     : total_prescriptions,
        'total_allergies'         : total_allergies,
        'total_appointments'      : total_appointments,
        'today'                   : today.strftime('%A, %d %B %Y'),
        'cookie_theme'            : cookie_theme,
        'session_info'            : session_info,
    }
    return render(request, 'myapp/patient_portal.html', context)


# ═══════════════════════════════════════════════════════════
# GENERIC DASHBOARD (redirects by role)
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def dashboard(request):
    return _redirect_by_role(request.user)


# ═══════════════════════════════════════════════════════════
# CUSTOM ERROR HANDLERS (404 & 500)
# ═══════════════════════════════════════════════════════════
def custom_404(request, exception=None):
    return render(request, 'myapp/404.html', status=404)


def custom_500(request):
    return render(request, 'myapp/500.html', status=500)


def page_not_found(request):
    return render(request, 'myapp/404.html', status=404)


# ═══════════════════════════════════════════════════════════
# PHASE 5 — PATIENT MANAGEMENT VIEWS
# ═══════════════════════════════════════════════════════════
from .forms import PatientAddForm, PatientEditForm, PatientProfileForm
from .models import MedicalHistory, FamilyHistory, MedicationHistory, Allergy
from django.db.models import Q


# ── Helper: is doctor? ──────────────────────────────────
def _is_doctor(user):
    return hasattr(user, 'doctor_profile') and user.doctor_profile.approval_status == 'approved' and user.doctor_profile.is_active

def _is_pending_doctor(user):
    return hasattr(user, 'doctor_profile') and user.doctor_profile.approval_status != 'approved'

def _is_patient(user):
    return hasattr(user, 'patient_profile')

def _is_admin(user):
    return user.is_superuser or user.is_staff


# ───────────────────────────────────────────────────────────
# DOCTOR: Patient List  (search + filter)
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def patient_list(request):
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    q        = request.GET.get('q', '').strip()
    gender   = request.GET.get('gender', '').strip()
    blood_grp= request.GET.get('blood_group', '').strip()

    patients = Patient.objects.select_related('user').all()

    if q:
        patients = patients.filter(
            Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q)  |
            Q(user__username__icontains=q)   |
            Q(phone__icontains=q)            |
            Q(city__icontains=q)
        )

    if gender:
        patients = patients.filter(gender=gender)
    if blood_grp:
        patients = patients.filter(blood_group=blood_grp)

    from .models import GENDER_CHOICES, BLOOD_GROUP_CHOICES
    context = {
        'page_title'  : 'All Patients',
        'patients'    : patients,
        'q'           : q,
        'gender'      : gender,
        'blood_grp'   : blood_grp,
        'total'       : patients.count(),
        'gender_choices'     : GENDER_CHOICES,
        'blood_group_choices': BLOOD_GROUP_CHOICES,
    }
    return render(request, 'patients/patient_list.html', context)


# ───────────────────────────────────────────────────────────
# DOCTOR: Add New Patient
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def patient_add(request):
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    form = PatientAddForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            try:
                user = form.save()
                pat  = user.patient_profile
                messages.success(request, f'Patient "{pat.full_name}" added successfully!')
                return redirect('myapp:patient_detail', pk=pat.pk)
            except Exception as e:
                messages.error(request, f'Error adding patient: {e}')

    context = {
        'page_title': 'Add New Patient',
        'form'      : form,
        'action'    : 'Add',
    }
    return render(request, 'patients/patient_form.html', context)


# ───────────────────────────────────────────────────────────
# DOCTOR: Patient Detail
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def patient_detail(request, pk):
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    from django.shortcuts import get_object_or_404
    patient = get_object_or_404(Patient, pk=pk)

    cases             = PatientCase.objects.filter(patient=patient).select_related('doctor').order_by('-case_date')
    medical_histories = MedicalHistory.objects.filter(patient=patient)
    family_histories  = FamilyHistory.objects.filter(patient=patient)
    medication_hist   = MedicationHistory.objects.filter(patient=patient)
    allergies         = Allergy.objects.filter(patient=patient)

    try:
        personal_hist = patient.personal_history
    except Exception:
        personal_hist = None

    context = {
        'page_title'       : f'Patient: {patient.full_name}',
        'patient'          : patient,
        'cases'            : cases,
        'medical_histories': medical_histories,
        'family_histories' : family_histories,
        'medication_hist'  : medication_hist,
        'allergies'        : allergies,
        'personal_hist'    : personal_hist,
    }
    return render(request, 'patients/patient_detail.html', context)


# ───────────────────────────────────────────────────────────
# DOCTOR: Edit Patient
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def patient_edit(request, pk):
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    from django.shortcuts import get_object_or_404
    patient = get_object_or_404(Patient, pk=pk)

    # Pre-fill initial data from existing patient
    initial = {
        'first_name'               : patient.user.first_name,
        'last_name'                : patient.user.last_name,
        'email'                    : patient.user.email,
        'date_of_birth'            : patient.date_of_birth,
        'gender'                   : patient.gender,
        'blood_group'              : patient.blood_group,
        'marital_status'           : patient.marital_status,
        'occupation'               : patient.occupation,
        'phone'                    : patient.phone,
        'alternate_phone'          : patient.alternate_phone,
        'address'                  : patient.address,
        'city'                     : patient.city,
        'state'                    : patient.state,
        'pin_code'                 : patient.pin_code,
        'emergency_contact_name'   : patient.emergency_contact_name,
        'emergency_contact_phone'  : patient.emergency_contact_phone,
        'emergency_contact_relation': patient.emergency_contact_relation,
        'insurance_number'         : patient.insurance_number,
    }

    form = PatientEditForm(request.POST or None, initial=initial)

    if request.method == 'POST':
        if form.is_valid():
            try:
                form.save(patient)
                messages.success(request, f'Patient "{patient.full_name}" updated successfully!')
                return redirect('myapp:patient_detail', pk=patient.pk)
            except Exception as e:
                messages.error(request, f'Update failed: {e}')

    context = {
        'page_title': f'Edit Patient: {patient.full_name}',
        'form'      : form,
        'patient'   : patient,
        'action'    : 'Update',
    }
    return render(request, 'patients/patient_form.html', context)


# ───────────────────────────────────────────────────────────
# PATIENT: My Profile (view own)
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def my_profile(request):
    if not _is_patient(request.user):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    patient           = request.user.patient_profile
    medical_histories = MedicalHistory.objects.filter(patient=patient)
    family_histories  = FamilyHistory.objects.filter(patient=patient)
    medication_hist   = MedicationHistory.objects.filter(patient=patient)
    allergies         = Allergy.objects.filter(patient=patient)
    cases             = PatientCase.objects.filter(patient=patient).select_related('doctor').order_by('-case_date')

    try:
        personal_hist = patient.personal_history
    except Exception:
        personal_hist = None

    context = {
        'page_title'       : 'My Profile',
        'patient'          : patient,
        'cases'            : cases,
        'medical_histories': medical_histories,
        'family_histories' : family_histories,
        'medication_hist'  : medication_hist,
        'allergies'        : allergies,
        'personal_hist'    : personal_hist,
    }
    return render(request, 'patients/my_profile.html', context)


# ───────────────────────────────────────────────────────────
# PATIENT: Edit Own Profile
# ───────────────────────────────────────────────────────────
@login_required(login_url='/login/')
def my_profile_edit(request):
    if not _is_patient(request.user):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    patient = request.user.patient_profile

    initial = {
        'first_name'               : patient.user.first_name,
        'last_name'                : patient.user.last_name,
        'email'                    : patient.user.email,
        'occupation'               : patient.occupation,
        'marital_status'           : patient.marital_status,
        'phone'                    : patient.phone,
        'alternate_phone'          : patient.alternate_phone,
        'address'                  : patient.address,
        'city'                     : patient.city,
        'state'                    : patient.state,
        'pin_code'                 : patient.pin_code,
        'emergency_contact_name'   : patient.emergency_contact_name,
        'emergency_contact_phone'  : patient.emergency_contact_phone,
        'emergency_contact_relation': patient.emergency_contact_relation,
    }

    form = PatientProfileForm(request.POST or None, initial=initial)

    if request.method == 'POST':
        if form.is_valid():
            try:
                form.save(patient)
                messages.success(request, 'Your profile has been updated successfully!')
                return redirect('myapp:my_profile')
            except Exception as e:
                messages.error(request, f'Update failed: {e}')

    context = {
        'page_title': 'Edit My Profile',
        'form'      : form,
        'patient'   : patient,
    }
    return render(request, 'patients/my_profile_edit.html', context)


# ═══════════════════════════════════════════════════════════
# PHASE 6 — PATIENT CASE TAKING SYSTEM VIEWS
# ═══════════════════════════════════════════════════════════
from .forms import CaseTakingForm
from django.shortcuts import get_object_or_404


@login_required(login_url='/login/')
def case_list(request):
    """
    List all consultation cases with filtering by status and search by patient/case number.
    Authorized doctors and admins only.
    """
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied. Doctor access required.')
        return _redirect_by_role(request.user)

    cases = PatientCase.objects.select_related('patient', 'doctor', 'patient__user').order_by('-case_date', '-created_at')

    # If doctor is not admin, show their cases or all cases
    if _is_doctor(request.user) and not _is_admin(request.user):
        doctor = request.user.doctor_profile
        # allow viewing all clinic cases or filter by current doctor
    else:
        doctor = None

    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    patient_id = request.GET.get('patient_id', '').strip()

    if q:
        cases = cases.filter(
            Q(case_number__icontains=q) |
            Q(patient__user__first_name__icontains=q) |
            Q(patient__user__last_name__icontains=q) |
            Q(presenting_complaint__icontains=q)
        )

    if status_filter:
        cases = cases.filter(status=status_filter)

    if patient_id:
        cases = cases.filter(patient_id=patient_id)

    context = {
        'page_title': 'Consultation Cases',
        'cases': cases,
        'q': q,
        'status_filter': status_filter,
        'total': cases.count(),
        'doctor': doctor,
    }
    return render(request, 'case_taking/case_list.html', context)


@login_required(login_url='/login/')
def case_create(request):
    """
    Unified 9-section case taking form.
    Only authorized doctors (or admin) can create new case records.
    """
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied. Only authorized doctors can create consultation records.')
        return _redirect_by_role(request.user)

    doctor = getattr(request.user, 'doctor_profile', None)
    if not doctor and _is_admin(request.user):
        # Admin can use the first doctor or prompt
        doctor = Doctor.objects.first()

    selected_patient_id = request.GET.get('patient_id', '')
    selected_patient = None
    initial_data = {}

    if selected_patient_id:
        try:
            selected_patient = Patient.objects.get(pk=selected_patient_id)
            initial_data['patient'] = selected_patient
        except Patient.DoesNotExist:
            pass

    form = CaseTakingForm(request.POST or None, initial=initial_data)

    if request.method == 'POST':
        if form.is_valid():
            try:
                case = form.save(doctor=doctor)
                status_str = "as Draft" if case.status == 'Draft' else "successfully"
                messages.success(request, f'Consultation Case #{case.case_number} for {case.patient.full_name} saved {status_str}!')
                return redirect('myapp:case_detail', pk=case.pk)
            except Exception as e:
                messages.error(request, f'Error saving case record: {e}')

    all_patients = Patient.objects.select_related('user').all()

    context = {
        'page_title': 'New Clinical Case Taking',
        'form': form,
        'action': 'Create',
        'doctor': doctor,
        'selected_patient': selected_patient,
        'all_patients': all_patients,
    }
    return render(request, 'case_taking/case_form.html', context)


@login_required(login_url='/login/')
def case_detail(request, pk):
    """
    View complete case record.
    Doctors and Admins can view any case.
    Patients can ONLY view their own consultation record.
    """
    case = get_object_or_404(
        PatientCase.objects.select_related('patient', 'doctor', 'patient__user', 'doctor__user'),
        pk=pk
    )

    # Privacy Check
    if _is_patient(request.user):
        if case.patient != request.user.patient_profile:
            messages.error(request, 'Access denied. You cannot view other patients\' clinical records.')
            return redirect('myapp:patient_portal')

    cc = case.chief_complaints.first()
    vitals = case.vitals.first()
    diagnosis = case.diagnoses.first()
    try:
        prescription = case.prescription
    except Prescription.DoesNotExist:
        prescription = None

    context = {
        'page_title': f'Case #{case.case_number} – {case.patient.full_name}',
        'case': case,
        'patient': case.patient,
        'doctor': case.doctor,
        'cc': cc,
        'vitals': vitals,
        'diagnosis': diagnosis,
        'prescription': prescription,
    }
    return render(request, 'case_taking/case_detail.html', context)


@login_required(login_url='/login/')
def case_edit(request, pk):
    """
    Edit an existing consultation record.
    Doctors only.
    """
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied. Doctor access required.')
        return _redirect_by_role(request.user)

    case = get_object_or_404(PatientCase, pk=pk)
    doctor = getattr(request.user, 'doctor_profile', case.doctor)

    cc = case.chief_complaints.first()
    vitals = case.vitals.first()
    diagnosis = case.diagnoses.first()
    try:
        prescription = case.prescription
        rx_meds = "\n".join([item.medicine_name for item in prescription.items.all()])
        rx_inst = prescription.general_instructions
    except Prescription.DoesNotExist:
        rx_meds = ""
        rx_inst = ""

    initial = {
        'patient': case.patient,
        'case_date': case.case_date,
        'status': case.status,
        'complaint': cc.complaint if cc else case.presenting_complaint,
        'location': cc.location if cc else '',
        'duration': cc.duration if cc else '',
        'severity': cc.severity if cc else 'Moderate',
        'frequency': cc.frequency if cc else '',
        'onset': cc.onset if cc else '',
        'associated_symptoms': cc.associated_symptoms if cc else '',
        'history_of_present_illness': case.history_of_present_illness,
        'past_medical_history_notes': case.past_medical_history_notes,
        'family_history_notes': case.family_history_notes,
        'personal_history_notes': case.personal_history_notes,
        'medication_allergy_notes': case.medication_allergy_notes,
        'blood_pressure_systolic': vitals.blood_pressure_systolic if vitals else None,
        'blood_pressure_diastolic': vitals.blood_pressure_diastolic if vitals else None,
        'temperature': vitals.temperature if vitals else None,
        'pulse_rate': vitals.pulse_rate if vitals else None,
        'respiratory_rate': vitals.respiratory_rate if vitals else None,
        'oxygen_saturation': vitals.oxygen_saturation if vitals else None,
        'height': vitals.height if vitals else None,
        'weight': vitals.weight if vitals else None,
        'examination_findings': case.examination_findings,
        'diagnosis_text': diagnosis.diagnosis_text if diagnosis else '',
        'diagnosis_type': diagnosis.diagnosis_type if diagnosis else 'Primary',
        'treatment_plan': case.treatment_plan,
        'prescription_medicines': rx_meds,
        'general_instructions': rx_inst,
        'follow_up_date': case.follow_up_date,
        'case_notes': case.case_notes,
    }

    form = CaseTakingForm(request.POST or None, initial=initial)

    if request.method == 'POST':
        if form.is_valid():
            try:
                form.save(doctor=doctor, existing_case=case)
                messages.success(request, f'Case #{case.case_number} updated successfully!')
                return redirect('myapp:case_detail', pk=case.pk)
            except Exception as e:
                messages.error(request, f'Update failed: {e}')

    all_patients = Patient.objects.select_related('user').all()

    context = {
        'page_title': f'Edit Case #{case.case_number}',
        'form': form,
        'case': case,
        'action': 'Edit',
        'doctor': doctor,
        'selected_patient': case.patient,
        'all_patients': all_patients,
    }
    return render(request, 'case_taking/case_form.html', context)


# ═══════════════════════════════════════════════════════════
# PHASE 7 — APPOINTMENT MANAGEMENT VIEWS
# ═══════════════════════════════════════════════════════════
from .forms import AppointmentBookingForm, AppointmentAdminForm


@login_required(login_url='/login/')
def book_appointment(request):
    """
    Patient books a consultation appointment with an active doctor.
    """
    if not _is_patient(request.user):
        if _is_doctor(request.user):
            return redirect('myapp:doctor_appointments')
        if _is_admin(request.user):
            return redirect('myapp:admin_appointments')
        messages.error(request, 'Only registered patients can book appointments.')
        return redirect('myapp:home')

    patient = request.user.patient_profile
    selected_doctor_id = request.GET.get('doctor_id', '')
    initial_data = {}

    if selected_doctor_id:
        try:
            initial_data['doctor'] = Doctor.objects.get(pk=selected_doctor_id, is_active=True)
        except Doctor.DoesNotExist:
            pass

    form = AppointmentBookingForm(request.POST or None, initial=initial_data)

    if request.method == 'POST':
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = patient
            appointment.status = 'Pending'
            appointment.save()
            messages.success(
                request,
                f"Appointment request submitted successfully with Dr. {appointment.doctor.full_name} for {appointment.appointment_date} at {appointment.appointment_time}."
            )
            return redirect('myapp:patient_appointments')
        else:
            messages.error(request, 'Please correct the errors below.')

    available_doctors = Doctor.objects.filter(is_active=True).select_related('user')

    context = {
        'page_title': 'Book Doctor Appointment',
        'form': form,
        'patient': patient,
        'available_doctors': available_doctors,
    }
    return render(request, 'appointments/book_appointment.html', context)


@login_required(login_url='/login/')
def patient_appointments(request):
    """
    Patient views their appointments and statuses.
    """
    if not _is_patient(request.user):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    patient = request.user.patient_profile
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor', 'doctor__user').order_by('-appointment_date', '-appointment_time')

    context = {
        'page_title': 'My Appointments',
        'patient': patient,
        'appointments': appointments,
        'total': appointments.count(),
        'pending_count': appointments.filter(status='Pending').count(),
        'approved_count': appointments.filter(status__in=['Approved', 'Confirmed']).count(),
    }
    return render(request, 'appointments/patient_appointments.html', context)


@login_required(login_url='/login/')
def cancel_appointment(request, pk):
    """
    Allows patient or admin to cancel an appointment if pending or approved.
    """
    appointment = get_object_or_404(Appointment, pk=pk)

    # Permission check: patient owns it or user is admin
    if _is_patient(request.user):
        if appointment.patient != request.user.patient_profile:
            messages.error(request, 'Access denied. You cannot cancel this appointment.')
            return redirect('myapp:patient_appointments')
    elif not _is_admin(request.user) and not _is_doctor(request.user):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    if appointment.status in ['Completed', 'Cancelled']:
        messages.warning(request, f'Cannot cancel an appointment that is already {appointment.status.lower()}.')
    else:
        appointment.status = 'Cancelled'
        appointment.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'Appointment on {appointment.appointment_date} has been cancelled.')

    if _is_patient(request.user):
        return redirect('myapp:patient_appointments')
    elif _is_doctor(request.user):
        return redirect('myapp:doctor_appointments')
    return redirect('myapp:admin_appointments')


@login_required(login_url='/login/')
def doctor_appointments(request):
    """
    Doctor views and manages all appointment requests, upcoming schedules, and history.
    """
    if not _is_doctor(request.user):
        if _is_admin(request.user):
            return redirect('myapp:admin_appointments')
        messages.error(request, 'Access denied. Doctor access required.')
        return _redirect_by_role(request.user)

    doctor = request.user.doctor_profile
    all_appts = Appointment.objects.filter(doctor=doctor).select_related('patient', 'patient__user').order_by('-appointment_date', '-appointment_time')

    pending_requests = all_appts.filter(status='Pending').order_by('appointment_date', 'appointment_time')
    upcoming = all_appts.filter(status__in=['Approved', 'Confirmed']).order_by('appointment_date', 'appointment_time')
    completed = all_appts.filter(status='Completed')
    history = all_appts.filter(status__in=['Cancelled', 'Rejected', 'No-Show'])

    context = {
        'page_title': 'Appointment Schedule & Requests',
        'doctor': doctor,
        'pending_requests': pending_requests,
        'upcoming': upcoming,
        'completed': completed,
        'history': history,
        'total': all_appts.count(),
    }
    return render(request, 'appointments/doctor_appointments.html', context)


@login_required(login_url='/login/')
def update_appointment_status(request, pk, status_action):
    """
    Doctor or Admin updates an appointment status:
    approve, reject, complete, cancel.
    """
    appointment = get_object_or_404(Appointment, pk=pk)

    # Permission check
    if _is_doctor(request.user):
        if appointment.doctor != request.user.doctor_profile:
            messages.error(request, 'Access denied. You can only manage your own appointments.')
            return redirect('myapp:doctor_appointments')
    elif not _is_admin(request.user):
        messages.error(request, 'Access denied.')
        return _redirect_by_role(request.user)

    status_map = {
        'approve': 'Approved',
        'reject': 'Rejected',
        'complete': 'Completed',
        'cancel': 'Cancelled',
    }

    action_lower = status_action.lower()
    if action_lower in status_map:
        new_status = status_map[action_lower]
        appointment.status = new_status
        appointment.save(update_fields=['status', 'updated_at'])
        messages.success(request, f"Appointment #{appointment.pk} status updated to '{new_status}'.")
    else:
        messages.error(request, "Invalid status action.")

    if _is_doctor(request.user):
        return redirect('myapp:doctor_appointments')
    return redirect('myapp:admin_appointments')


@login_required(login_url='/login/')
def admin_appointments(request):
    """
    Admin views and manages all clinic appointments with search & filter.
    """
    if not _is_admin(request.user):
        messages.error(request, 'Access denied. Administrator privileges required.')
        return _redirect_by_role(request.user)

    appointments = Appointment.objects.select_related('patient', 'doctor', 'patient__user', 'doctor__user').order_by('-appointment_date', '-appointment_time')

    status_filter = request.GET.get('status', '').strip()
    doctor_id = request.GET.get('doctor_id', '').strip()
    q = request.GET.get('q', '').strip()

    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if doctor_id:
        appointments = appointments.filter(doctor_id=doctor_id)
    if q:
        appointments = appointments.filter(
            Q(patient__user__first_name__icontains=q) |
            Q(patient__user__last_name__icontains=q) |
            Q(doctor__user__first_name__icontains=q) |
            Q(doctor__user__last_name__icontains=q) |
            Q(reason__icontains=q)
        )

    all_doctors = Doctor.objects.filter(is_active=True).select_related('user')

    context = {
        'page_title': 'All Clinic Appointments',
        'appointments': appointments,
        'all_doctors': all_doctors,
        'status_filter': status_filter,
        'doctor_id': doctor_id,
        'q': q,
        'total': appointments.count(),
        'STATUS_CHOICES': Appointment.STATUS_CHOICES,
    }
    return render(request, 'appointments/admin_appointments.html', context)


# ═══════════════════════════════════════════════════════════
# PHASE 8 — DIAGNOSIS & PRESCRIPTION MANAGEMENT VIEWS
# ═══════════════════════════════════════════════════════════
from .forms import DiagnosisForm, PrescriptionForm, PrescriptionItemFormSet
from .models import Diagnosis, Prescription, PrescriptionItem


@login_required(login_url='/login/')
def case_diagnosis_manage(request, case_id):
    """
    Doctor adds or manages diagnosis and clinical observations for a case.
    """
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied. Doctor access required.')
        return _redirect_by_role(request.user)

    case = get_object_or_404(PatientCase, pk=case_id)
    form = DiagnosisForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            diag = form.save(commit=False)
            diag.case = case
            diag.save()
            messages.success(request, f"Diagnosis '{diag.diagnosis_text}' added successfully!")
            action = request.POST.get('submit_action', 'save')
            if action == 'rx':
                return redirect('myapp:prescription_create', case_id=case.pk)
            return redirect('myapp:case_diagnosis_manage', case_id=case.pk)

    diagnoses = case.diagnoses.all().order_by('-created_at')

    context = {
        'page_title': f'Manage Diagnosis – Case #{case.case_number}',
        'case': case,
        'patient': case.patient,
        'diagnoses': diagnoses,
        'form': form,
    }
    return render(request, 'diagnosis/diagnosis_manage.html', context)


@login_required(login_url='/login/')
def prescription_create(request, case_id):
    """
    Doctor creates or edits a digital prescription with multiple medicine items.
    """
    if not (_is_doctor(request.user) or _is_admin(request.user)):
        messages.error(request, 'Access denied. Only authorized doctors can issue prescriptions.')
        return _redirect_by_role(request.user)

    case = get_object_or_404(PatientCase, pk=case_id)
    prescription, created = Prescription.objects.get_or_create(case=case)

    form = PrescriptionForm(request.POST or None, instance=prescription)
    formset = PrescriptionItemFormSet(request.POST or None, instance=prescription)

    if request.method == 'POST':
        if form.is_valid() and formset.is_valid():
            rx = form.save()
            formset.save()
            messages.success(request, f"Prescription for {case.patient.full_name} saved successfully with {rx.items.count()} medicine(s)!")
            return redirect('myapp:prescription_detail', pk=rx.pk)
        else:
            messages.error(request, "Please check the form for errors.")

    diagnoses = case.diagnoses.all()

    context = {
        'page_title': f'Create Prescription – {case.patient.full_name}',
        'case': case,
        'patient': case.patient,
        'prescription': prescription,
        'form': form,
        'formset': formset,
        'diagnoses': diagnoses,
    }
    return render(request, 'prescriptions/prescription_create.html', context)


@login_required(login_url='/login/')
def prescription_detail(request, pk):
    """
    Official digital printable prescription page.
    Doctors, Admins, or the Patient themselves can view it.
    """
    prescription = get_object_or_404(
        Prescription.objects.select_related('case', 'case__patient', 'case__doctor', 'case__patient__user', 'case__doctor__user'),
        pk=pk
    )
    case = prescription.case
    patient = case.patient
    doctor = case.doctor

    # Permission check: Patients can only view their own prescription
    if _is_patient(request.user):
        if patient != request.user.patient_profile:
            messages.error(request, 'Access denied. You cannot view other patients\' prescriptions.')
            return redirect('myapp:prescription_list')

    items = prescription.items.all()
    diagnoses = case.diagnoses.all()

    context = {
        'page_title': f'Prescription Rx – {patient.full_name}',
        'prescription': prescription,
        'case': case,
        'patient': patient,
        'doctor': doctor,
        'items': items,
        'diagnoses': diagnoses,
    }
    return render(request, 'prescriptions/prescription_detail.html', context)


@login_required(login_url='/login/')
def prescription_list(request):
    """
    Prescription history list:
    - If Patient: shows their own prescriptions.
    - If Doctor: shows prescriptions issued by them (or all).
    - If Admin: shows all clinic prescriptions.
    """
    q = request.GET.get('q', '').strip()

    if _is_patient(request.user):
        patient = request.user.patient_profile
        prescriptions = Prescription.objects.filter(case__patient=patient).select_related('case', 'case__doctor')
        role = 'patient'
    elif _is_doctor(request.user):
        doctor = request.user.doctor_profile
        prescriptions = Prescription.objects.filter(case__doctor=doctor).select_related('case', 'case__patient')
        role = 'doctor'
    else:
        prescriptions = Prescription.objects.select_related('case', 'case__patient', 'case__doctor')
        role = 'admin'

    if q:
        prescriptions = prescriptions.filter(
            Q(case__case_number__icontains=q) |
            Q(case__patient__user__first_name__icontains=q) |
            Q(case__patient__user__last_name__icontains=q) |
            Q(general_instructions__icontains=q)
        )

    context = {
        'page_title': 'Prescriptions & Medication History',
        'prescriptions': prescriptions,
        'total': prescriptions.count(),
        'role': role,
        'q': q,
    }
    return render(request, 'prescriptions/prescription_list.html', context)


# ═══════════════════════════════════════════════════════════
# PHASE 9: COOKIES & SESSIONS PREFERENCES
# ═══════════════════════════════════════════════════════════
def set_theme_cookie(request, theme_name):
    """
    Phase 9 - Cookies: Demonstrates setting a non-sensitive preference cookie.
    Allowed themes: 'light', 'dark', 'emerald'.
    Never stores passwords or sensitive health records in cookies.
    """
    valid_themes = ['light', 'dark', 'emerald']
    theme = theme_name.lower() if theme_name.lower() in valid_themes else 'light'
    redirect_url = request.META.get('HTTP_REFERER') or reverse('myapp:dashboard')
    response = HttpResponseRedirect(redirect_url)
    # Set non-sensitive preference cookie with 30-day expiration
    response.set_cookie(
        key='user_theme',
        value=theme,
        max_age=30 * 24 * 60 * 60,
        httponly=False,
        samesite='Lax'
    )
    messages.success(request, f"Theme preference '{theme.capitalize()}' saved to cookie.")
    return response


def delete_theme_cookie(request):
    """
    Phase 9 - Cookies: Demonstrates deleting a cookie in Django.
    """
    redirect_url = request.META.get('HTTP_REFERER') or reverse('myapp:dashboard')
    response = HttpResponseRedirect(redirect_url)
    response.delete_cookie('user_theme')
    messages.info(request, "Theme preference cookie deleted. Reverted to system default.")
    return response


def clear_session_data(request):
    """
    Phase 9 - Sessions: Demonstrates selectively clearing non-sensitive session telemetry
    without destroying the authenticated login state.
    """
    for key in ['session_page_views', 'last_page', 'last_active']:
        if key in request.session:
            del request.session[key]
    request.session.modified = True
    messages.info(request, "Custom session metrics cleared successfully.")
    redirect_url = request.META.get('HTTP_REFERER') or reverse('myapp:dashboard')
    return HttpResponseRedirect(redirect_url)


# ═══════════════════════════════════════════════════════════
# PHASE 9: CHRONOLOGICAL MEDICAL HISTORY
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def patient_medical_history(request):
    """
    Phase 9 - Medical History (Patient view):
    - Display previous consultations chronologically (newest first).
    - Display doctor name, consultation date, diagnosis and treatment information.
    - Restricted so patients can only view their own history.
    """
    if not hasattr(request.user, 'patient_profile'):
        if _is_doctor(request.user) or request.user.is_superuser:
            return redirect('myapp:patient_list')
        messages.error(request, 'Access denied. Only registered patients can view this page.')
        return redirect('myapp:login')

    patient = request.user.patient_profile
    _track_session_activity(request, "Medical History")

    # Retrieve all consultations chronologically with ORM optimizations
    cases = PatientCase.objects.filter(
        patient=patient
    ).select_related(
        'doctor', 'doctor__user'
    ).prefetch_related(
        'diagnoses', 'prescription', 'prescription__items', 'vitals'
    ).order_by('-case_date', '-created_at')

    context = {
        'page_title': f'Medical History – {patient.full_name}',
        'patient': patient,
        'cases': cases,
        'total_cases': cases.count(),
        'is_doctor_view': False,
    }
    return render(request, 'patients/medical_history.html', context)


@login_required(login_url='/login/')
def patient_history_for_doctor(request, pk):
    """
    Phase 9 - Medical History (Doctor/Admin view):
    - Doctor views a specific patient's previous consultations chronologically.
    - Shows doctor name, consultation date, diagnosis and treatment information.
    """
    if not (_is_doctor(request.user) or request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'Access denied. Authorized clinical personnel only.')
        return redirect('myapp:dashboard')

    patient = get_object_or_404(Patient, pk=pk)
    _track_session_activity(request, f"Patient History (PT-{patient.pk:04d})")

    # Chronological previous consultations
    cases = PatientCase.objects.filter(
        patient=patient
    ).select_related(
        'doctor', 'doctor__user'
    ).prefetch_related(
        'diagnoses', 'prescription', 'prescription__items', 'vitals'
    ).order_by('-case_date', '-created_at')

    context = {
        'page_title': f'Consultation History – {patient.full_name} (PT-{patient.pk:04d})',
        'patient': patient,
        'cases': cases,
        'total_cases': cases.count(),
        'is_doctor_view': True,
    }
    return render(request, 'patients/medical_history.html', context)


# ═══════════════════════════════════════════════════════════
# DOCTOR PROFILE EDIT VIEW
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def doctor_profile_edit(request):
    """
    Allows the logged-in doctor to update their contact and clinical credentials.
    """
    if not hasattr(request.user, 'doctor_profile'):
        messages.error(request, 'Access denied. You must be logged in as a doctor.')
        return redirect('myapp:login')

    doctor = request.user.doctor_profile
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your doctor profile has been updated successfully!')
            return redirect('myapp:doctor_portal')
    else:
        form = DoctorProfileForm(instance=doctor)

    return render(request, 'myapp/doctor_profile_edit.html', {
        'page_title': 'Edit Doctor Profile',
        'doctor': doctor,
        'form': form,
    })


# ═══════════════════════════════════════════════════════════
# DOCTOR REPORTS VIEW
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def doctor_reports(request):
    """
    Detailed analytics and clinical statistics for the doctor.
    """
    if not _is_doctor(request.user):
        messages.error(request, 'Approval required. You do not have permission to view clinical reports.')
        return redirect('myapp:doctor_portal')

    doctor = request.user.doctor_profile
    cases = PatientCase.objects.filter(doctor=doctor)
    appointments = Appointment.objects.filter(doctor=doctor)
    prescriptions = Prescription.objects.filter(case__doctor=doctor)

    status_counts = {
        'completed': cases.filter(status='Completed').count(),
        'in_progress': cases.filter(status='In Progress').count(),
        'draft': cases.filter(status='Draft').count(),
    }
    
    appt_counts = {
        'total': appointments.count(),
        'pending': appointments.filter(status='pending').count(),
        'approved': appointments.filter(status='approved').count(),
        'completed': appointments.filter(status='completed').count(),
        'cancelled': appointments.filter(status='cancelled').count(),
    }

    return render(request, 'myapp/doctor_reports.html', {
        'page_title': 'Clinical Reports & Analytics',
        'doctor': doctor,
        'cases': cases[:20],
        'total_cases': cases.count(),
        'status_counts': status_counts,
        'appt_counts': appt_counts,
        'total_prescriptions': prescriptions.count(),
    })


# ═══════════════════════════════════════════════════════════
# DOCTOR VISIT HISTORY VIEW
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def doctor_visit_history(request):
    """
    Searchable, filterable visit and consultation history for the logged-in doctor.
    """
    if not _is_doctor(request.user):
        messages.error(request, 'Approval required. You do not have permission to view visit records.')
        return redirect('myapp:doctor_portal')

    doctor = request.user.doctor_profile
    cases = PatientCase.objects.filter(doctor=doctor).select_related('patient', 'patient__user').order_by('-case_date')
    q = request.GET.get('q', '').strip()
    if q:
        cases = cases.filter(
            Q(case_number__icontains=q) |
            Q(patient__user__first_name__icontains=q) |
            Q(patient__user__last_name__icontains=q) |
            Q(patient__patient_id__icontains=q)
        )

    return render(request, 'myapp/doctor_visit_history.html', {
        'page_title': 'Patient Visit History',
        'doctor': doctor,
        'cases': cases,
        'search_query': q,
    })


# ═══════════════════════════════════════════════════════════
# PATIENT ALLERGIES MANAGEMENT
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def patient_allergies(request):
    """
    Patient portal: view and record drug/food/environmental allergies.
    """
    if not hasattr(request.user, 'patient_profile'):
        messages.error(request, 'Access denied. You must be logged in as a patient.')
        return redirect('myapp:login')

    patient = request.user.patient_profile
    if request.method == 'POST':
        form = AllergyForm(request.POST)
        if form.is_valid():
            allergy = form.save(commit=False)
            allergy.patient = patient
            allergy.save()
            messages.success(request, f'Allergy to "{allergy.allergen}" recorded successfully.')
            return redirect('myapp:patient_allergies')
    else:
        form = AllergyForm()

    allergies = patient.allergies.all().order_by('-created_at')
    return render(request, 'patients/my_allergies.html', {
        'page_title': 'My Medical Allergies',
        'patient': patient,
        'allergies': allergies,
        'form': form,
    })


@login_required(login_url='/login/')
def patient_allergy_delete(request, pk):
    """
    Remove an allergy entry from the patient's record.
    """
    if not hasattr(request.user, 'patient_profile'):
        messages.error(request, 'Access denied.')
        return redirect('myapp:login')

    patient = request.user.patient_profile
    allergy = get_object_or_404(Allergy, pk=pk, patient=patient)
    if request.method == 'POST':
        name = allergy.allergen
        allergy.delete()
        messages.success(request, f'Allergy record "{name}" removed.')
    return redirect('myapp:patient_allergies')


# ═══════════════════════════════════════════════════════════
# ADMIN: APPROVE / REJECT / PURGE DOCTOR REGISTRATION
# ═══════════════════════════════════════════════════════════
@login_required(login_url='/login/')
def admin_doctor_status(request, pk, action):
    """
    Allows admins to approve, reject, or purge self-registered doctors.
    When rejected:
      - Sets doctor.approval_status = 'rejected'
      - Records rejected_at timestamp
      - Sets a 5-day retention cookie 'rejected_doc_<id>_deletion'
      - Doctor account will be automatically purged from database after 5 days
    """
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'Access denied. Admin only.')
        return _redirect_by_role(request.user)

    # First clean up any expired doctor accounts
    cleanup_expired_rejected_doctors(request)

    doctor = get_object_or_404(Doctor, pk=pk)
    response = redirect('myapp:admin_dashboard')

    if action == 'approve':
        doctor.approval_status = 'approved'
        doctor.is_active = True
        doctor.rejected_at = None
        doctor.save()
        messages.success(request, f'Dr. {doctor.full_name} has been approved and activated.')
        response.delete_cookie(f'rejected_doc_{doctor.pk}_deletion')
        return response

    elif action == 'reject':
        now = timezone.now()
        doctor.approval_status = 'rejected'
        doctor.is_active = False
        doctor.rejected_at = now
        doctor.save()

        due_date = now + timedelta(days=5)
        deletion_ts = int(due_date.timestamp())

        messages.warning(
            request,
            f'Registration for Dr. {doctor.full_name} has been rejected. '
            f'A 5-day retention cookie (rejected_doc_{doctor.pk}_deletion) has been set. '
            f'The account will be automatically removed from the database on {due_date.strftime("%d %b %Y, %I:%M %p")}.'
        )

        # Set 5-day retention cookie (5 * 24 * 60 * 60 = 432,000 seconds)
        response.set_cookie(
            f'rejected_doc_{doctor.pk}_deletion',
            value=str(deletion_ts),
            max_age=5 * 24 * 60 * 60,
            samesite='Lax'
        )
        return response

    elif action == 'purge':
        doc_name = doctor.full_name
        doc_id = doctor.pk
        user = doctor.user
        user.delete()
        messages.success(request, f'Dr. {doc_name} account has been permanently removed from the database.')
        response.delete_cookie(f'rejected_doc_{doc_id}_deletion')
        return response

    return response
