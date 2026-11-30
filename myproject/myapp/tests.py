from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import date, timedelta
from myapp.models import (
    Patient, Doctor, PatientCase, Appointment,
    Diagnosis, Prescription, PrescriptionItem, VitalSigns
)


class PatientCareSystemTests(TestCase):
    """
    Comprehensive Test Suite for PatientCare MRCMS (Phase 10).
    Covers all 13 core functional areas, security constraints, and role permissions.
    """

    def setUp(self):
        # 1. Create Admin User
        self.admin_user = User.objects.create_superuser(
            username='test_admin',
            email='admin@patientcare.test',
            password='AdminPassword123'
        )

        # 2. Create Doctor User and Profile
        self.doc_user = User.objects.create_user(
            username='test_doctor',
            email='doctor@patientcare.test',
            password='DoctorPassword123',
            first_name='Anand',
            last_name='Verma'
        )
        self.doctor = Doctor.objects.create(
            user=self.doc_user,
            specialization='Cardiology',
            qualification='MBBS, MD',
            license_number='DOC-TEST-001',
            phone='9876543210'
        )

        # 3. Create Patient A User and Profile
        self.pat_user_a = User.objects.create_user(
            username='patient_a',
            email='patient_a@test.com',
            password='PatientPassword123',
            first_name='Rohan',
            last_name='Sharma'
        )
        self.patient_a = Patient.objects.create(
            user=self.pat_user_a,
            date_of_birth=date(1990, 5, 15),
            gender='M',
            blood_group='O+',
            phone='9123456780',
            address='123 Park Street, Mumbai'
        )

        # 4. Create Patient B User and Profile (for cross-access security test)
        self.pat_user_b = User.objects.create_user(
            username='patient_b',
            email='patient_b@test.com',
            password='PatientPassword123',
            first_name='Meera',
            last_name='Nair'
        )
        self.patient_b = Patient.objects.create(
            user=self.pat_user_b,
            date_of_birth=date(1995, 8, 20),
            gender='F',
            blood_group='B+',
            phone='9123456781',
            address='456 Lake View, Pune'
        )

        self.client = Client()

    # ───────────────────────────────────────────────────────────
    # 1. HOMEPAGE
    # ───────────────────────────────────────────────────────────
    def test_homepage(self):
        """Test homepage is publicly accessible and renders correctly."""
        response = self.client.get(reverse('myapp:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'PatientCare')
        self.assertTemplateUsed(response, 'myapp/home.html')

    # ───────────────────────────────────────────────────────────
    # 2. PATIENT REGISTRATION
    # ───────────────────────────────────────────────────────────
    def test_patient_registration(self):
        """Test patient self-registration creates User, Patient profile, and hashes password."""
        reg_data = {
            'username': 'new_patient_99',
            'email': 'new_patient@test.com',
            'first_name': 'Kavita',
            'last_name': 'Deshmukh',
            'password1': 'SecurePassword@123',
            'password2': 'SecurePassword@123',
            'phone': '9876500000',
            'gender': 'F',
            'date_of_birth': '1998-04-12',
            'blood_group': 'A+',
            'address': '78 Hill Road, Nagpur',
        }
        response = self.client.post(reverse('myapp:register'), reg_data, follow=True)
        self.assertEqual(response.status_code, 200)

        # Verify User and profile creation
        self.assertTrue(User.objects.filter(username='new_patient_99').exists())
        user = User.objects.get(username='new_patient_99')
        # Ensure password is securely hashed (never stored in plain text)
        self.assertTrue(user.password.startswith('pbkdf2_') or user.password.startswith('argon2'))
        self.assertTrue(user.check_password('SecurePassword@123'))
        self.assertTrue(hasattr(user, 'patient_profile'))
        self.assertEqual(user.patient_profile.blood_group, 'A+')

    # ───────────────────────────────────────────────────────────
    # 3. LOGIN AND LOGOUT
    # ───────────────────────────────────────────────────────────
    def test_login_and_logout(self):
        """Test authentication, session storage on login, and session flush on logout."""
        # Test Login
        response = self.client.post(reverse('myapp:login'), {
            'username': 'test_doctor',
            'password': 'DoctorPassword123'
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('_auth_user_id' in self.client.session)
        self.assertEqual(self.client.session.get('user_role'), 'Doctor')
        self.assertIn('login_time', self.client.session)

        # Test Logout
        logout_res = self.client.get(reverse('myapp:logout'), follow=True)
        self.assertEqual(logout_res.status_code, 200)
        # Verify session flushed
        self.assertFalse('_auth_user_id' in self.client.session)

    # ───────────────────────────────────────────────────────────
    # 4. ROLE-BASED DASHBOARD ACCESS
    # ───────────────────────────────────────────────────────────
    def test_role_based_dashboard_access(self):
        """Test strict role-based permission boundaries across Admin, Doctor, and Patient."""
        # A. Patient tries to access Admin Dashboard -> redirected
        self.client.login(username='patient_a', password='PatientPassword123')
        res_admin = self.client.get(reverse('myapp:admin_dashboard'), follow=False)
        self.assertEqual(res_admin.status_code, 302)

        # Patient tries to access Doctor Portal -> redirected
        res_doc = self.client.get(reverse('myapp:doctor_portal'), follow=False)
        self.assertEqual(res_doc.status_code, 302)

        # Patient accesses own Patient Portal -> allowed
        res_pat = self.client.get(reverse('myapp:patient_portal'))
        self.assertEqual(res_pat.status_code, 200)
        self.client.logout()

        # B. Doctor accesses Doctor Portal -> allowed
        self.client.login(username='test_doctor', password='DoctorPassword123')
        res_doc_ok = self.client.get(reverse('myapp:doctor_portal'))
        self.assertEqual(res_doc_ok.status_code, 200)

        # Doctor tries to access Admin Dashboard -> redirected
        res_doc_admin = self.client.get(reverse('myapp:admin_dashboard'), follow=False)
        self.assertEqual(res_doc_admin.status_code, 302)
        self.client.logout()

        # C. Admin accesses Admin Dashboard -> allowed
        self.client.login(username='test_admin', password='AdminPassword123')
        res_admin_ok = self.client.get(reverse('myapp:admin_dashboard'))
        self.assertEqual(res_admin_ok.status_code, 200)
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 5. PATIENT CREATION
    # ───────────────────────────────────────────────────────────
    def test_patient_creation(self):
        """Test Doctor can add a new patient through clinical patient management."""
        self.client.login(username='test_doctor', password='DoctorPassword123')
        patient_data = {
            'first_name': 'Amit',
            'last_name': 'Patel',
            'username': 'amit_patel_created',
            'email': 'amit.patel@test.com',
            'password1': 'PatientPass@123',
            'password2': 'PatientPass@123',
            'phone': '9811223344',
            'gender': 'M',
            'date_of_birth': '1985-02-14',
            'blood_group': 'B+',
            'address': 'Sector 14, Gandhinagar',
        }
        response = self.client.post(reverse('myapp:patient_add'), patient_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Patient.objects.filter(phone='9811223344').exists())
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 6. PATIENT PROFILE UPDATES
    # ───────────────────────────────────────────────────────────
    def test_patient_profile_updates(self):
        """Test patient can update their own demographic and contact information."""
        self.client.login(username='patient_a', password='PatientPassword123')
        edit_data = {
            'first_name': 'Rohan Updated',
            'last_name': 'Sharma',
            'phone': '9998887776',
            'email': 'rohan.updated@test.com',
            'date_of_birth': '1990-05-15',
            'gender': 'M',
            'blood_group': 'O+',
            'address': 'New Flat 402, Highline Avenue, Mumbai',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'pin_code': '400001',
        }
        response = self.client.post(reverse('myapp:my_profile_edit'), edit_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.patient_a.refresh_from_db()
        self.assertEqual(self.patient_a.phone, '9998887776')
        self.assertEqual(self.patient_a.city, 'Mumbai')
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 7. CASE-TAKING FORM SUBMISSION
    # ───────────────────────────────────────────────────────────
    def test_case_taking_form_submission(self):
        """Test Doctor can record a consultation case with vitals and clinical notes."""
        self.client.login(username='test_doctor', password='DoctorPassword123')
        case_data = {
            'patient': self.patient_a.pk,
            'case_date': date.today().strftime('%Y-%m-%d'),
            'status': 'Completed',
            'complaint': 'Severe headache and throbbing temple pain for 3 days.',
            'location': 'Head',
            'duration': '3 days',
            'severity': 'Moderate',
            'frequency': 'Constant',
            'onset': 'Gradual',
            'associated_symptoms': 'Nausea',
            'history_of_present_illness': 'Started gradually on Monday morning, aggravated by bright lights.',
            'past_medical_history_notes': 'Occasional migraines in 2022.',
            'family_history_notes': 'Father has hypertension.',
            'personal_history_notes': 'Sedentary desk job, 6 hours sleep daily.',
            'medication_allergy_notes': 'No known drug allergies.',
            'blood_pressure_systolic': 125,
            'blood_pressure_diastolic': 82,
            'pulse_rate': 76,
            'temperature': 98.4,
            'respiratory_rate': 16,
            'oxygen_saturation': 98,
            'weight': 70.0,
            'height': 175.0,
            'examination_findings': 'Mild temple tenderness, neurologically intact.',
            'diagnosis_text': 'Tension headache',
            'diagnosis_type': 'Primary',
            'treatment_plan': 'Prescribed Naproxen 500mg SOS, hydration and screen breaks.',
            'prescription_medicines': 'Naproxen 500mg',
            'general_instructions': 'Take after meals',
            'case_notes': 'Advised to return if headache persists beyond 5 days.',
            'follow_up_date': (date.today() + timedelta(days=7)).strftime('%Y-%m-%d'),
        }
        response = self.client.post(reverse('myapp:case_create'), case_data, follow=True)
        self.assertEqual(response.status_code, 200)

        # Verify case created in database
        self.assertTrue(PatientCase.objects.filter(patient=self.patient_a, doctor=self.doctor).exists())
        case = PatientCase.objects.filter(patient=self.patient_a, doctor=self.doctor).latest('created_at')
        self.assertEqual(case.status.lower(), 'completed')
        self.assertIn('headache', case.presenting_complaint.lower())
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 8. CASE RECORD EDITING
    # ───────────────────────────────────────────────────────────
    def test_case_record_editing(self):
        """Test Doctor can edit an existing consultation record without losing history."""
        case = PatientCase.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            case_number='CASE-TEST-EDIT',
            case_date=date.today(),
            status='Draft',
            presenting_complaint='Initial mild fever',
            treatment_plan='Paracetamol 650mg'
        )
        self.client.login(username='test_doctor', password='DoctorPassword123')
        edit_data = {
            'patient': self.patient_a.pk,
            'case_date': date.today().strftime('%Y-%m-%d'),
            'status': 'Completed',
            'complaint': 'Fever resolved, mild lingering dry cough',
            'location': 'Throat',
            'duration': '2 days',
            'severity': 'Mild',
            'frequency': 'Intermittent',
            'onset': 'Sudden',
            'associated_symptoms': 'None',
            'treatment_plan': 'Discontinue antipyretic, steam inhalation twice daily',
            'prescription_medicines': 'Cough syrup',
            'general_instructions': 'Warm fluids',
            'case_notes': 'Follow-up consultation after 48 hours',
            'blood_pressure_systolic': 120,
            'blood_pressure_diastolic': 80,
            'pulse_rate': 72,
            'temperature': 98.2,
            'respiratory_rate': 14,
            'oxygen_saturation': 99,
            'weight': 68.0,
            'height': 172.0,
            'diagnosis_text': 'Post-viral bronchial cough',
            'diagnosis_type': 'Primary',
        }
        response = self.client.post(reverse('myapp:case_edit', kwargs={'pk': case.pk}), edit_data, follow=True)
        self.assertEqual(response.status_code, 200)
        case.refresh_from_db()
        self.assertEqual(case.status.lower(), 'completed')
        self.assertIn('dry cough', case.presenting_complaint)
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 9. APPOINTMENT BOOKING
    # ───────────────────────────────────────────────────────────
    def test_appointment_booking(self):
        """Test Patient books an appointment and system creates it with 'pending' status."""
        self.client.login(username='patient_a', password='PatientPassword123')
        booking_date = date.today() + timedelta(days=2)
        appt_data = {
            'doctor': self.doctor.pk,
            'appointment_date': booking_date.strftime('%Y-%m-%d'),
            'appointment_time': '10:30',
            'reason': 'Routine cardiovascular checkup and ECG review',
        }
        response = self.client.post(reverse('myapp:book_appointment'), appt_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Appointment.objects.filter(
            patient=self.patient_a,
            doctor=self.doctor,
            appointment_date=booking_date
        ).exists())
        appt = Appointment.objects.get(patient=self.patient_a, doctor=self.doctor, appointment_date=booking_date)
        self.assertEqual(appt.status.lower(), 'pending')
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 10. APPOINTMENT APPROVAL AND REJECTION
    # ───────────────────────────────────────────────────────────
    def test_appointment_approval_and_rejection(self):
        """Test Doctor can approve and subsequently reject/cancel appointment bookings."""
        appt = Appointment.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            appointment_date=date.today() + timedelta(days=3),
            appointment_time='11:00',
            reason='Follow-up on blood pressure',
            status='Pending'
        )
        self.client.login(username='test_doctor', password='DoctorPassword123')

        # Approve appointment
        res_approve = self.client.post(
            reverse('myapp:update_appointment_status', kwargs={'pk': appt.pk, 'status_action': 'approve'}),
            follow=True
        )
        self.assertEqual(res_approve.status_code, 200)
        appt.refresh_from_db()
        self.assertEqual(appt.status.lower(), 'approved')

        # Reject appointment
        res_reject = self.client.post(
            reverse('myapp:update_appointment_status', kwargs={'pk': appt.pk, 'status_action': 'reject'}),
            follow=True
        )
        self.assertEqual(res_reject.status_code, 200)
        appt.refresh_from_db()
        self.assertEqual(appt.status.lower(), 'rejected')
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 11. DIAGNOSIS CREATION
    # ───────────────────────────────────────────────────────────
    def test_diagnosis_creation(self):
        """Test Doctor can record diagnoses with ICD-10 coding linked to a case."""
        case = PatientCase.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            case_number='CASE-TEST-DIAG',
            case_date=date.today(),
            status='completed',
            presenting_complaint='Persistent high BP readings'
        )
        self.client.login(username='test_doctor', password='DoctorPassword123')
        diag_data = {
            'diagnosis_text': 'Essential (primary) hypertension',
            'icd_code': 'I10',
            'diagnosis_type': 'Primary',
            'notes': 'Stage 1 hypertension confirmed over multiple clinical readings'
        }
        response = self.client.post(
            reverse('myapp:case_diagnosis_manage', kwargs={'case_id': case.pk}),
            diag_data,
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Diagnosis.objects.filter(case=case, icd_code='I10').exists())
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 12. PRESCRIPTION CREATION
    # ───────────────────────────────────────────────────────────
    def test_prescription_creation(self):
        """Test Doctor can issue digital prescription with multi-item medications."""
        case = PatientCase.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            case_number='CASE-TEST-RX',
            case_date=date.today(),
            status='completed',
            presenting_complaint='Clinical hypertension diagnosis'
        )
        self.client.login(username='test_doctor', password='DoctorPassword123')
        rx_data = {
            'prescription_date': date.today().strftime('%Y-%m-%d'),
            'general_instructions': 'Take after meals. Low sodium diet recommended.',
            'follow_up_in': '4 weeks',
            'notes': 'Monitor BP thrice weekly at home.',
            # Inline formset management fields
            'items-TOTAL_FORMS': '1',
            'items-INITIAL_FORMS': '0',
            'items-MIN_NUM_FORMS': '0',
            'items-MAX_NUM_FORMS': '1000',
            # Item 0
            'items-0-medicine_name': 'Telmisartan 40mg',
            'items-0-dosage': '1 Tablet',
            'items-0-frequency': 'Once daily',
            'items-0-route': 'Oral',
            'items-0-duration': '30 Days',
            'items-0-instructions': 'Take with water after breakfast',
        }
        response = self.client.post(
            reverse('myapp:prescription_create', kwargs={'case_id': case.pk}),
            rx_data,
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(hasattr(case, 'prescription'))
        self.assertEqual(case.prescription.items.count(), 1)
        self.assertEqual(case.prescription.items.first().medicine_name, 'Telmisartan 40mg')
        self.client.logout()

    # ───────────────────────────────────────────────────────────
    # 13. PATIENT-SPECIFIC RECORD ACCESS (SECURITY & PRIVACY)
    # ───────────────────────────────────────────────────────────
    def test_patient_specific_record_access(self):
        """Verify Patient B cannot access Patient A's private prescriptions or medical records."""
        # Create private case and prescription for Patient A
        case_a = PatientCase.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            case_number='CASE-A-PRIVATE',
            case_date=date.today(),
            status='completed',
            presenting_complaint='Confidential cardiology assessment'
        )
        rx_a = Prescription.objects.create(
            case=case_a,
            prescription_date=date.today(),
            general_instructions='Private patient A instructions'
        )

        # Log in as Patient B
        self.client.login(username='patient_b', password='PatientPassword123')

        # 1. Patient B tries to view Patient A's prescription detail -> blocked/redirected
        res_rx = self.client.get(reverse('myapp:prescription_detail', kwargs={'pk': rx_a.pk}), follow=False)
        self.assertEqual(res_rx.status_code, 302)

        # 2. Patient B tries to view Patient A's case detail -> blocked/redirected
        res_case = self.client.get(reverse('myapp:case_detail', kwargs={'pk': case_a.pk}), follow=False)
        self.assertEqual(res_case.status_code, 302)

        # 3. Patient B views prescription list -> only their own records returned
        res_list = self.client.get(reverse('myapp:prescription_list'))
        self.assertEqual(res_list.status_code, 200)
        # Ensure Patient A's prescription is not in Patient B's list
        self.assertNotIn(rx_a, res_list.context['prescriptions'])
        self.client.logout()
