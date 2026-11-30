"""
myapp/admin.py – PatientCare MRCMS – Phase 3
Full admin configuration with Inlines, list_display, search_fields, list_filter.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Patient, Doctor, Appointment,
    PatientCase, ChiefComplaint,
    MedicalHistory, FamilyHistory, PersonalHistory,
    MedicationHistory, Allergy,
    VitalSigns, Diagnosis,
    Prescription, PrescriptionItem,
)


# ─────────────────────────────────────────────
# Customize the Admin site header
# ─────────────────────────────────────────────
admin.site.site_header  = '🏥 PatientCare MRCMS – Admin'
admin.site.site_title   = 'PatientCare Admin'
admin.site.index_title  = 'Medical Record Management Dashboard'


# ══════════════════════════════════════════════
# INLINE ADMIN CLASSES
# ══════════════════════════════════════════════

class ChiefComplaintInline(admin.TabularInline):
    model  = ChiefComplaint
    extra  = 1
    fields = ('complaint', 'duration', 'severity', 'notes')


class VitalSignsInline(admin.StackedInline):
    model  = VitalSigns
    extra  = 1
    fields = (
        ('temperature', 'pulse_rate', 'respiratory_rate'),
        ('blood_pressure_systolic', 'blood_pressure_diastolic', 'oxygen_saturation'),
        ('weight', 'height'),
    )


class DiagnosisInline(admin.TabularInline):
    model  = Diagnosis
    extra  = 1
    fields = ('diagnosis_type', 'diagnosis_text', 'icd_code', 'notes')


class PrescriptionItemInline(admin.TabularInline):
    model  = PrescriptionItem
    extra  = 2
    fields = ('medicine_name', 'dosage', 'frequency', 'duration', 'route', 'instructions')


class MedicalHistoryInline(admin.TabularInline):
    model  = MedicalHistory
    extra  = 1
    fields = ('condition', 'since_when', 'is_active', 'notes')


class FamilyHistoryInline(admin.TabularInline):
    model  = FamilyHistory
    extra  = 1
    fields = ('relation', 'condition', 'notes')


class AllergyInline(admin.TabularInline):
    model  = Allergy
    extra  = 1
    fields = ('allergen', 'allergen_type', 'reaction', 'severity')


class MedicationHistoryInline(admin.TabularInline):
    model  = MedicationHistory
    extra  = 1
    fields = ('medication_name', 'dosage', 'frequency', 'is_current', 'prescribed_by')


class AppointmentInline(admin.TabularInline):
    model  = Appointment
    extra  = 0
    fields = ('doctor', 'appointment_date', 'appointment_time', 'status', 'reason')
    readonly_fields = ('created_at',)


# ══════════════════════════════════════════════
# 1. PATIENT ADMIN
# ══════════════════════════════════════════════

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'full_name_display', 'gender', 'blood_group',
        'phone', 'city', 'age_display', 'created_at',
    )
    list_filter   = ('gender', 'blood_group', 'marital_status', 'city', 'state')
    search_fields = (
        'user__first_name', 'user__last_name', 'user__username',
        'phone', 'email', 'city',
    )
    readonly_fields = ('created_at', 'updated_at', 'age_display', 'full_name_display')
    ordering      = ('-created_at',)
    list_per_page = 25

    fieldsets = (
        ('👤 User Account', {
            'fields': ('user',)
        }),
        ('📋 Demographics', {
            'fields': (
                ('date_of_birth', 'age_display'),
                ('gender', 'blood_group', 'marital_status'),
                'occupation', 'photo',
            )
        }),
        ('📞 Contact Information', {
            'fields': (
                ('phone', 'alternate_phone'),
                'email', 'address',
                ('city', 'state', 'pin_code'),
            )
        }),
        ('🆘 Emergency Contact', {
            'fields': (
                'emergency_contact_name',
                'emergency_contact_phone',
                'emergency_contact_relation',
            )
        }),
        ('🏥 Insurance', {
            'fields': ('insurance_number',)
        }),
        ('🕐 Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    inlines = [
        MedicalHistoryInline,
        FamilyHistoryInline,
        AllergyInline,
        MedicationHistoryInline,
        AppointmentInline,
    ]

    @admin.display(description='Full Name')
    def full_name_display(self, obj):
        return obj.full_name

    @admin.display(description='Age')
    def age_display(self, obj):
        age = obj.age
        return f"{age} yrs" if age else "—"


# ══════════════════════════════════════════════
# 2. DOCTOR ADMIN
# ══════════════════════════════════════════════

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'full_name_display', 'specialization',
        'qualification', 'license_number', 'experience_years',
        'consultation_fee', 'is_active',
    )
    list_filter   = ('specialization', 'is_active', 'experience_years')
    search_fields = (
        'user__first_name', 'user__last_name', 'user__username',
        'specialization', 'license_number',
    )
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('user__first_name',)

    fieldsets = (
        ('👤 User Account', {
            'fields': ('user',)
        }),
        ('🩺 Professional Details', {
            'fields': (
                'specialization', 'qualification',
                'license_number', 'experience_years',
                'consultation_fee', 'phone',
            )
        }),
        ('📝 Bio & Photo', {
            'fields': ('bio', 'photo')
        }),
        ('⚙️ Status', {
            'fields': ('is_active',)
        }),
        ('🕐 Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    @admin.display(description='Full Name')
    def full_name_display(self, obj):
        return obj.full_name


# ══════════════════════════════════════════════
# 3. APPOINTMENT ADMIN
# ══════════════════════════════════════════════

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'patient', 'doctor',
        'appointment_date', 'appointment_time',
        'status', 'reason', 'created_at',
    )
    list_filter   = ('status', 'appointment_date', 'doctor')
    search_fields = (
        'patient__user__first_name', 'patient__user__last_name',
        'doctor__user__first_name', 'doctor__user__last_name',
        'reason',
    )
    list_editable = ('status',)
    date_hierarchy = 'appointment_date'
    ordering = ('-appointment_date', '-appointment_time')
    readonly_fields = ('created_at', 'updated_at')


# ══════════════════════════════════════════════
# 4. PATIENT CASE ADMIN
# ══════════════════════════════════════════════

@admin.register(PatientCase)
class PatientCaseAdmin(admin.ModelAdmin):
    list_display  = (
        'case_number', 'patient', 'doctor',
        'case_date', 'presenting_complaint_short',
        'follow_up_date', 'is_active', 'created_at',
    )
    list_filter   = ('is_active', 'case_date', 'doctor')
    search_fields = (
        'case_number',
        'patient__user__first_name', 'patient__user__last_name',
        'doctor__user__first_name', 'doctor__user__last_name',
        'presenting_complaint',
    )
    list_editable = ('is_active',)
    date_hierarchy = 'case_date'
    readonly_fields = ('case_number', 'created_at', 'updated_at')

    fieldsets = (
        ('📁 Case Info', {
            'fields': ('case_number', 'case_date', 'is_active')
        }),
        ('👥 Parties', {
            'fields': ('patient', 'doctor', 'appointment')
        }),
        ('📋 Clinical', {
            'fields': ('presenting_complaint', 'case_notes', 'follow_up_date')
        }),
        ('🕐 Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    inlines = [ChiefComplaintInline, VitalSignsInline, DiagnosisInline]

    @admin.display(description='Chief Complaint')
    def presenting_complaint_short(self, obj):
        return obj.presenting_complaint[:60] + '…' if len(obj.presenting_complaint) > 60 else obj.presenting_complaint


# ══════════════════════════════════════════════
# 5. CHIEF COMPLAINT ADMIN
# ══════════════════════════════════════════════

@admin.register(ChiefComplaint)
class ChiefComplaintAdmin(admin.ModelAdmin):
    list_display  = ('id', 'case', 'complaint', 'duration', 'severity', 'created_at')
    list_filter   = ('severity',)
    search_fields = ('complaint', 'case__case_number')


# ══════════════════════════════════════════════
# 6. MEDICAL HISTORY ADMIN
# ══════════════════════════════════════════════

@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    list_display  = ('id', 'patient', 'condition', 'since_when', 'is_active', 'created_at')
    list_filter   = ('is_active',)
    search_fields = ('condition', 'patient__user__first_name', 'patient__user__last_name')
    list_editable = ('is_active',)


# ══════════════════════════════════════════════
# 7. FAMILY HISTORY ADMIN
# ══════════════════════════════════════════════

@admin.register(FamilyHistory)
class FamilyHistoryAdmin(admin.ModelAdmin):
    list_display  = ('id', 'patient', 'relation', 'condition', 'created_at')
    list_filter   = ('relation',)
    search_fields = ('condition', 'patient__user__first_name', 'patient__user__last_name')


# ══════════════════════════════════════════════
# 8. PERSONAL HISTORY ADMIN
# ══════════════════════════════════════════════

@admin.register(PersonalHistory)
class PersonalHistoryAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'patient', 'smoking_status',
        'alcohol_status', 'diet_type', 'exercise_frequency', 'stress_level',
    )
    list_filter   = ('smoking_status', 'alcohol_status', 'diet_type', 'exercise_frequency')
    search_fields = ('patient__user__first_name', 'patient__user__last_name')


# ══════════════════════════════════════════════
# 9. MEDICATION HISTORY ADMIN
# ══════════════════════════════════════════════

@admin.register(MedicationHistory)
class MedicationHistoryAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'patient', 'medication_name',
        'dosage', 'frequency', 'is_current', 'prescribed_by',
    )
    list_filter   = ('is_current',)
    search_fields = (
        'medication_name', 'prescribed_by',
        'patient__user__first_name', 'patient__user__last_name',
    )
    list_editable = ('is_current',)


# ══════════════════════════════════════════════
# 10. ALLERGY ADMIN
# ══════════════════════════════════════════════

@admin.register(Allergy)
class AllergyAdmin(admin.ModelAdmin):
    list_display  = ('id', 'patient', 'allergen', 'allergen_type', 'reaction', 'severity')
    list_filter   = ('allergen_type', 'severity')
    search_fields = ('allergen', 'reaction', 'patient__user__first_name', 'patient__user__last_name')


# ══════════════════════════════════════════════
# 11. VITAL SIGNS ADMIN
# ══════════════════════════════════════════════

@admin.register(VitalSigns)
class VitalSignsAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'case', 'temperature', 'bp_display',
        'pulse_rate', 'oxygen_saturation',
        'weight', 'height', 'bmi_display', 'recorded_at',
    )
    search_fields = ('case__case_number', 'case__patient__user__first_name')
    readonly_fields = ('recorded_at', 'bmi_display')

    @admin.display(description='BP (mmHg)')
    def bp_display(self, obj):
        return obj.blood_pressure

    @admin.display(description='BMI')
    def bmi_display(self, obj):
        return obj.bmi or '—'


# ══════════════════════════════════════════════
# 12. DIAGNOSIS ADMIN
# ══════════════════════════════════════════════

@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display  = ('id', 'case', 'diagnosis_type', 'diagnosis_text', 'icd_code', 'created_at')
    list_filter   = ('diagnosis_type',)
    search_fields = ('diagnosis_text', 'icd_code', 'case__case_number')


# ══════════════════════════════════════════════
# 13. PRESCRIPTION ADMIN
# ══════════════════════════════════════════════

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'case', 'prescription_date',
        'item_count', 'follow_up_in', 'created_at',
    )
    search_fields = (
        'case__case_number',
        'case__patient__user__first_name',
        'case__patient__user__last_name',
    )
    readonly_fields = ('prescription_date', 'created_at', 'updated_at')
    inlines = [PrescriptionItemInline]

    @admin.display(description='No. of Medicines')
    def item_count(self, obj):
        return obj.items.count()


# ══════════════════════════════════════════════
# 14. PRESCRIPTION ITEM ADMIN
# ══════════════════════════════════════════════

@admin.register(PrescriptionItem)
class PrescriptionItemAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'prescription', 'medicine_name',
        'dosage', 'frequency', 'duration', 'route',
    )
    list_filter   = ('route', 'frequency')
    search_fields = ('medicine_name', 'prescription__case__case_number')
