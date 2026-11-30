from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, time, timedelta
from myapp.models import (
    Doctor, Patient, PatientCase, Appointment,
    Prescription, PrescriptionItem, Diagnosis, Allergy, MedicalHistory
)

class Command(BaseCommand):
    help = 'Seeds initial demo users and clinical records for PatientCare MRCMS'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Seeding demo data...'))

        # 1. Admin Superuser
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@hospital.org',
                'first_name': 'Hospital',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin@123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user (admin / admin@123)'))

        # 2. Approved Doctor (Dr. Rajesh Sharma)
        doc_user, created = User.objects.get_or_create(
            username='dr_sharma',
            defaults={
                'email': 'dr_sharma@hospital.org',
                'first_name': 'Rajesh',
                'last_name': 'Sharma',
            }
        )
        if created:
            doc_user.set_password('Doctor@123')
            doc_user.save()

        doctor, _ = Doctor.objects.get_or_create(
            user=doc_user,
            defaults={
                'specialization': 'General Medicine',
                'qualification': 'MBBS, MD (Medicine)',
                'license_number': 'MCI-2015-88492',
                'phone': '9876543210',
                'experience_years': 9,
                'bio': 'Senior Consultant Physician specializing in adult internal medicine and chronic care.',
                'approval_status': 'approved',
                'is_active': True,
                'consultation_fee': 500.00,
            }
        )
        self.stdout.write(self.style.SUCCESS('Created doctor: Dr. Rajesh Sharma (dr_sharma / Doctor@123)'))

        # 3. Patient (Ramesh Kumar)
        pat_user, created = User.objects.get_or_create(
            username='ramesh_k',
            defaults={
                'email': 'ramesh.k@gmail.com',
                'first_name': 'Ramesh',
                'last_name': 'Kumar',
            }
        )
        if created:
            pat_user.set_password('Patient@123')
            pat_user.save()

        patient, _ = Patient.objects.get_or_create(
            user=pat_user,
            defaults={
                'date_of_birth': date(1992, 4, 15),
                'gender': 'M',
                'blood_group': 'B+',
                'phone': '9812345678',
                'address': 'Flat 304, Green Heights',
                'city': 'New Delhi',
                'emergency_contact_name': 'Sunita Kumar',
                'emergency_contact_phone': '9812345679',
            }
        )
        self.stdout.write(self.style.SUCCESS('Created patient: Ramesh Kumar (ramesh_k / Patient@123)'))

        # 4. Sample Case, Prescription & Appointment
        if not PatientCase.objects.filter(patient=patient).exists():
            c1 = PatientCase.objects.create(
                patient=patient,
                doctor=doctor,
                case_date=date(2026, 11, 28),
                presenting_complaint='Persistent dry cough and mild fever for 4 days.',
                history_of_present_illness='Patient reports onset following viral exposure. Temperature up to 100.4 F.',
                examination_findings='Throat congested. Lungs clear to auscultation bilaterally. SpO2 98%.',
                treatment_plan='Antipyretics, hydration, and steam inhalation. Follow up if fever persists beyond 3 days.',
                status='active',
                is_active=True,
            )
            rx = Prescription.objects.create(
                case=c1,
                prescription_date=date(2026, 11, 28),
                general_instructions='Drink plenty of warm fluids. Take medications post meals.',
                follow_up_in='5 days',
            )
            PrescriptionItem.objects.create(
                prescription=rx,
                medicine_name='Paracetamol 650mg',
                dosage='1 tablet',
                frequency='TDS (3 times a day)',
                duration='3 days',
                route='Oral',
                instructions='After food if fever > 99 F'
            )
            Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appointment_date=date.today() + timedelta(days=2),
                appointment_time=time(10, 30),
                status='approved',
                reason='Follow-up consultation for respiratory symptoms'
            )
            self.stdout.write(self.style.SUCCESS('Created initial consultation records and appointments.'))

        self.stdout.write(self.style.SUCCESS('Data seeding completed successfully!'))
