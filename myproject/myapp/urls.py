"""
myapp/urls.py – PatientCare MRCMS (Phase 8)
"""

from django.urls import path, re_path
from . import views

app_name = 'myapp'

urlpatterns = [
    # ── Public ──
    path('',            views.home,            name='home'),
    path('about/',      views.about,           name='about'),
    path('contact/',    views.contact,         name='contact'),

    # ── Auth ──
    path('login/',      views.login_page,      name='login'),
    path('logout/',     views.logout_view,     name='logout'),
    path('register/',   views.register,        name='register'),

    # ── Role-based dashboards ──
    path('dashboard/',          views.dashboard,       name='dashboard'),
    path('admin-dashboard/',    views.admin_dashboard, name='admin_dashboard'),
    path('doctor/portal/',      views.doctor_portal,   name='doctor_portal'),
    path('doctor/profile/edit/',views.doctor_profile_edit, name='doctor_profile_edit'),
    path('doctor/reports/',     views.doctor_reports,  name='doctor_reports'),
    path('doctor/visit-history/',views.doctor_visit_history, name='doctor_visit_history'),
    path('patient/portal/',     views.patient_portal,  name='patient_portal'),

    # ── Admin: doctor management ──
    path('admin-dashboard/add-doctor/', views.add_doctor, name='add_doctor'),
    path('admin-dashboard/doctor/<int:pk>/<str:action>/', views.admin_doctor_status, name='admin_doctor_status'),

    # ── Phase 5: Patient Management (Doctor/Admin) ──
    path('patients/',                   views.patient_list,   name='patient_list'),
    path('patients/add/',               views.patient_add,    name='patient_add'),
    path('patients/<int:pk>/',          views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/edit/',     views.patient_edit,   name='patient_edit'),

    # ── Phase 5: Patient self-service ──
    path('my-profile/',         views.my_profile,      name='my_profile'),
    path('my-profile/edit/',    views.my_profile_edit, name='my_profile_edit'),
    path('my-profile/allergies/', views.patient_allergies, name='patient_allergies'),
    path('my-profile/allergies/<int:pk>/delete/', views.patient_allergy_delete, name='patient_allergy_delete'),

    # ── Phase 6: Patient Case Taking System (Doctor/Admin) ──
    path('cases/',              views.case_list,       name='case_list'),
    path('cases/new/',          views.case_create,     name='case_create'),
    path('cases/<int:pk>/',     views.case_detail,     name='case_detail'),
    path('cases/<int:pk>/edit/',views.case_edit,       name='case_edit'),

    # ── Phase 7: Appointment Management ──
    path('appointments/book/',                      views.book_appointment,           name='book_appointment'),
    path('appointments/my/',                        views.patient_appointments,       name='patient_appointments'),
    path('appointments/doctor/',                    views.doctor_appointments,        name='doctor_appointments'),
    path('appointments/admin/',                     views.admin_appointments,         name='admin_appointments'),
    path('appointments/<int:pk>/cancel/',           views.cancel_appointment,         name='cancel_appointment'),
    path('appointments/<int:pk>/<str:status_action>/', views.update_appointment_status, name='update_appointment_status'),

    # ── Phase 8: Diagnosis and Prescription Management ──
    path('cases/<int:case_id>/diagnosis/',          views.case_diagnosis_manage,     name='case_diagnosis_manage'),
    path('cases/<int:case_id>/prescription/new/',   views.prescription_create,        name='prescription_create'),
    path('prescriptions/<int:pk>/',                 views.prescription_detail,        name='prescription_detail'),
    path('prescriptions/',                          views.prescription_list,          name='prescription_list'),

    # ── Phase 9: Cookies, Sessions & Medical History Reports ──
    path('preferences/theme/<str:theme_name>/',     views.set_theme_cookie,           name='set_theme_cookie'),
    path('preferences/theme-delete/',               views.delete_theme_cookie,        name='delete_theme_cookie'),
    path('session/clear-data/',                     views.clear_session_data,         name='clear_session_data'),
    path('medical-history/',                        views.patient_medical_history,    name='patient_medical_history'),
    path('patients/<int:pk>/history/',              views.patient_history_for_doctor, name='patient_history_for_doctor'),

    # ── Catch-all 404 ──
    re_path(r'^.*$', views.page_not_found, name='page_not_found'),
]
