# PatientCare: Medical Record Management & Clinical Case Taking System (MRCMS)
## Comprehensive Technical Documentation, Architecture & Use Case Specifications

---

## 1. Executive Summary

**PatientCare MRCMS** is an enterprise-grade clinical management and medical record platform architected on **Python 3.12** and **Django 6.1**. Designed to eliminate paper degradation, fragmented outpatient records, and prescription errors, PatientCare establishes an immutable, auditable, and centralized electronic health record (EHR) ecosystem.

The system features:
- **Role-Based Access Control (RBAC)** across three distinct personas: **Hospital Administrator**, **Attending Doctor**, and **Registered Patient**.
- **Structured 9-Section Clinical Case Taking**: Standardized consultation capture covering Chief Complaints, History of Present Illness (HPI), Physical Examination, Vital Signs, Diagnoses (ICD-10), and Treatment Plans.
- **Conflict-Free Appointment Engine**: Real-time slot booking preventing double-booking and schedule collisions.
- **Electronic Prescription (e-Rx)**: Multi-drug prescriptions with standardized dosage, frequency, duration, route, and printable format.
- **Dual Database Architecture**: Development on SQLite with zero-configuration automatic cloud deployment to **PostgreSQL** on **Render**.

---

## 2. Engineering Team

| Developer | Role & Specialization | Contact & Profiles |
| :--- | :--- | :--- |
| **Shivam Keshari** | **Lead Full-Stack Developer & Architect**<br>• System Architecture & Django MVT Design<br>• Role-Based Security & Production Deployment<br>• Database Schema & Automated Data Feeder | 📞 +91 9347804434<br>✉️ [shivamkeshari2327@gmail.com](mailto:shivamkeshari2327@gmail.com)<br>🔗 [LinkedIn Profile](https://www.linkedin.com/in/shivam-k23/)<br>🐙 [GitHub: SHIVAMKESHARI23](https://github.com/SHIVAMKESHARI23) |
| **Agam Kumar** | **Frontend & UI/UX Developer**<br>• Responsive Bootstrap 5 Architecture<br>• Dark / Light Theme Contrast Optimization<br>• Interactive Patient & Doctor Portals | 📞 +91 83229980621<br>✉️ [agamkr.rakesh@gmail.com](mailto:agamkr.rakesh@gmail.com)<br>🔗 [LinkedIn Profile](https://www.linkedin.com/in/agam-kumar-1ba2b0299)<br>🐙 [GitHub: agamAk47](https://github.com/agamAk47) |
| **Manish Kumar Singh** | **Backend & Database Engineer**<br>• Clinical Data Modeling & Relational Integrity<br>• PostgreSQL Migration & Query Optimization<br>• Formsets & Dynamic Validation Handlers | 📞 +91 9760846762<br>✉️ [singh.manish.rudp@gmail.com](mailto:singh.manish.rudp@gmail.com)<br>🔗 [LinkedIn Profile](https://www.linkedin.com/in/manishsingh82/)<br>🐙 [GitHub: Manishsingh863788](https://github.com/Manishsingh863788) |

---

## 3. System Architecture

The project follows Django's battle-tested **Model-View-Template (MVT)** architecture with WSGI/ASGI application gateways, secure middleware pipelines, and cloud database adapters.

```mermaid
flowchart TD
    Client["User Browser (Desktop / Mobile)"]
    
    subgraph Edge["Web Gateway & Security Layer"]
        CDN["Render CDN / Edge Gateway"]
        SSL["HTTPS / TLS Termination"]
        WhiteNoise["WhiteNoise Static File Server"]
    end
    
    subgraph DjangoApp["Django Web Application (Gunicorn WSGI)"]
        Middleware["Middleware Pipeline\n(Security, Sessions, CSRF, Auth, WhiteNoise)"]
        URLRouter["URL Conf & Dispatcher (myapp.urls)"]
        
        subgraph ViewLayer["Business Logic & Access Controllers"]
            AdminViews["Admin Telemetry & Doctor Approval Views"]
            DoctorViews["Clinical Consultation & Case Taking Views"]
            PatientViews["Self-Service Portal & Appointment Views"]
            AuthViews["Authentication & Role Redirect Handler"]
        end
        
        subgraph FormLayer["Validation & Formset Handlers"]
            CaseForms["9-Section Case Taking Form"]
            RxFormset["Prescription Item Inline Formsets"]
            ApptForms["Appointment Booking & Validation Forms"]
        end
    end
    
    subgraph Persistence["Persistence & Database Layer"]
        ORM["Django ORM (Object Relational Mapping)"]
        PostgresDB[("PostgreSQL Database (Render Managed)")]
        SQLiteDB[("SQLite 3 (Local Development)")]
    end
    
    Client --> CDN --> SSL --> WhiteNoise --> Middleware --> URLRouter
    URLRouter --> ViewLayer
    ViewLayer --> FormLayer
    ViewLayer --> ORM
    ORM --> PostgresDB
    ORM -.-> SQLiteDB
```

---

## 4. Entity-Relationship (ER) Diagram

The system models clinical data with strict relational integrity, cascading rules, and unique constraints across 14 models.

```mermaid
erDiagram
    auth_user ||--o| myapp_doctor : "extends doctor profile"
    auth_user ||--o| myapp_patient : "extends patient profile"
    
    myapp_doctor ||--o{ myapp_appointment : "scheduled for"
    myapp_patient ||--o{ myapp_appointment : "requests"
    
    myapp_doctor ||--o{ myapp_patientcase : "conducts consultation"
    myapp_patient ||--o{ myapp_patientcase : "attends consultation"
    myapp_appointment |o--o| myapp_patientcase : "links to"
    
    myapp_patientcase ||--|| myapp_prescription : "generates"
    myapp_prescription ||--|{ myapp_prescriptionitem : "contains medicines"
    
    myapp_patientcase ||--o{ myapp_diagnosis : "assesses"
    myapp_patientcase ||--o{ myapp_chiefcomplaint : "records symptoms"
    myapp_patientcase ||--o{ myapp_vitalsigns : "logs clinical vitals"
    
    myapp_patient ||--o{ myapp_medicalhistory : "past medical history"
    myapp_patient ||--o{ myapp_familyhistory : "hereditary conditions"
    myapp_patient ||--o| myapp_personalhistory : "lifestyle and habits"
    myapp_patient ||--o{ myapp_allergy : "drug and food allergies"

    myapp_doctor {
        int id PK
        int user_id FK
        string specialization
        string qualification
        string license_number UK
        string approval_status
        datetime rejected_at
        decimal consultation_fee
        bool is_active
    }

    myapp_patient {
        int id PK
        int user_id FK
        date date_of_birth
        string gender
        string blood_group
        string phone
        string emergency_contact_name
        string emergency_contact_phone
    }

    myapp_appointment {
        int id PK
        int patient_id FK
        int doctor_id FK
        date appointment_date
        time appointment_time
        string status
        string reason
    }

    myapp_patientcase {
        int id PK
        string case_number UK
        int patient_id FK
        int doctor_id FK
        int appointment_id FK
        date case_date
        text presenting_complaint
        text case_notes
        date follow_up_date
        bool is_active
    }

    myapp_prescription {
        int id PK
        int case_id FK
        date prescription_date
        text general_instructions
        string follow_up_in
    }

    myapp_prescriptionitem {
        int id PK
        int prescription_id FK
        string medicine_name
        string dosage
        string frequency
        string duration
        string route
        string instructions
    }
```

---

## 5. Detailed Use Cases

### Use Case UC-1: Doctor Self-Registration & Administrative Governance
- **Primary Actor**: Doctor, Hospital Administrator.
- **Preconditions**:
  1. Doctor is a qualified medical professional with a valid medical council registration.
  2. Administrator is logged in with staff/superuser privileges.
- **Main Success Scenario**:
  1. Doctor visits the portal registration page and selects "Register as Doctor".
  2. Doctor fills in credentials, medical license number, qualifications, specialization, and consultation fee.
  3. System creates the account with status `approval_status = 'pending'` and `is_active = True`.
  4. System prevents the pending doctor from accessing patient records or taking cases, displaying an "Approval Required" banner.
  5. Administrator views pending doctor applications on the Admin Governance Dashboard.
  6. Administrator reviews license details and clicks **"Approve"**.
  7. System sets `approval_status = 'approved'`. Doctor receives full access to OPD case taking, patient history, and prescription tools.
- **Alternate Scenario (Rejection & 5-Day Auto-Purge Policy)**:
  - Administrator rejects doctor application.
  - System sets `approval_status = 'rejected'` and stamps `rejected_at = now()`.
  - The rejected doctor is notified. Accounts rejected beyond 5 days are purged from the database automatically.

---

### Use Case UC-2: Patient Registration & Profile Maintenance
- **Primary Actor**: Patient.
- **Preconditions**: Patient has an active email address and valid contact number.
- **Main Success Scenario**:
  1. Patient navigates to `/register/` and submits username, password, email, blood group, DOB, and emergency contact details.
  2. System creates a `User` with PBKDF2/SHA-256 hashed password and binds an associated `Patient` profile.
  3. Patient logs in and accesses their private dashboard.
  4. Patient can view historical consultations, review issued prescriptions, check upcoming appointments, and record known drug/food allergies.
- **Security & Authorization Rules**:
  - Direct Object Reference Protection (IDOR Prevention): Patients cannot view records belonging to any other patient; queries are strictly filtered by `patient__user=request.user`.

---

### Use Case UC-3: Conflict-Free Appointment Scheduling Lifecycle
- **Primary Actor**: Patient, Doctor.
- **Preconditions**: Doctor has an approved status; patient profile exists.
- **Main Success Scenario**:
  1. Patient navigates to "Book Appointment", selects the desired Doctor, Date, and Time Slot.
  2. System validates that the requested doctor has no existing appointment at that exact date and time (`status__in=['pending', 'approved']`).
  3. System validates that the requested appointment date is not in the past.
  4. Appointment is created with status `pending`.
  5. Doctor logs in to the Doctor Portal and reviews incoming appointment requests.
  6. Doctor clicks **"Approve"** (or proposes an alternative date/time).
  7. Appointment status transitions to `approved`.
- **Alternate Flow (Conflict Detected)**:
  - If another booking exists for that doctor within the same time slot, the form raises a validation error: *"Doctor already has an appointment scheduled at this time. Please select another slot."*

```mermaid
stateDiagram-v2
    [*] --> Pending : Patient books appointment
    Pending --> Approved : Doctor approves appointment
    Pending --> Rejected : Doctor declines / slot unavailable
    Pending --> Cancelled : Patient cancels before consultation
    Approved --> Completed : Case consultation completed
    Approved --> Cancelled : Patient or Doctor cancels
    Completed --> [*]
    Rejected --> [*]
    Cancelled --> [*]
```

---

### Use Case UC-4: Comprehensive 9-Section Clinical Case Taking
- **Primary Actor**: Attending Doctor.
- **Preconditions**: Doctor is authenticated and approved; Patient has arrived for consultation.
- **Main Success Scenario**:
  1. Doctor searches for the patient by Name, ID, or Contact Number via the search console.
  2. Doctor clicks **"New Case Consultation"**.
  3. Doctor enters structured examination findings across the 9 clinical dimensions:
     - **Section 1**: Chief Complaints (Duration, Severity, Description).
     - **Section 2**: History of Present Illness (HPI).
     - **Section 3**: Vital Signs (BP Systolic/Diastolic, Pulse, Temp, SpO2, Resp Rate, Height, Weight, BMI).
     - **Section 4**: Past Medical History & Comorbidities.
     - **Section 5**: Family & Hereditary History.
     - **Section 6**: Personal History & Lifestyle Factors (Diet, Exercise, Sleep, Smoking, Alcohol).
     - **Section 7**: Known Allergies & Active Medications.
     - **Section 8**: Assessment & Clinical Diagnoses with ICD-10 Coding.
     - **Section 9**: Treatment Strategy & Management Plan.
  4. System generates an immutable, unique Case Number (e.g. `CASE-202611-0042`) and timestamp.
  5. Doctor saves the case. All past records are retained chronologically without overwriting previous history.

---

### Use Case UC-5: Electronic Prescription (e-Rx) Generation
- **Primary Actor**: Attending Doctor.
- **Preconditions**: An active or completed clinical case consultation exists.
- **Main Success Scenario**:
  1. At the conclusion of consultation, doctor launches the Prescription Generator.
  2. Doctor adds one or multiple medication rows using dynamic inline formsets:
     - Medicine Name (generic / brand)
     - Dosage (e.g. `500mg`, `1 tablet`)
     - Frequency (e.g. `Once Daily`, `TDS - 3 times a day`, `SOS - as needed`)
     - Duration (e.g. `5 days`, `2 weeks`)
     - Route (Oral, Topical, IV, Inhalation)
     - Special Instructions (e.g. `Take after food`, `Avoid driving after dose`)
  3. Doctor sets general lifestyle instructions and follow-up consultation date.
  4. System validates all medication lines and persists `Prescription` and `PrescriptionItem` objects within an atomic database transaction.
  5. Clean, professional printable digital prescription is instantly generated with hospital header, doctor license number, and signature block.

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    actor Doctor
    participant System as PatientCare System
    participant DB as PostgreSQL Database

    Patient->>System: 1. Request Appointment (Doctor, Date, Time)
    System->>DB: 2. Check for slot conflicts
    DB-->>System: 3. No conflict found
    System->>DB: 4. Save Appointment (status='pending')
    System-->>Patient: 5. Display booking confirmation
    
    Doctor->>System: 6. View Appointments Queue
    Doctor->>System: 7. Approve Appointment
    System->>DB: 8. Update status='approved'
    
    Doctor->>System: 9. Initiate 9-Section Clinical Case
    Doctor->>System: 10. Record Vitals, HPI, and ICD-10 Diagnoses
    Doctor->>System: 11. Compose e-Prescription (Medications Formset)
    System->>DB: 12. Save Case & Prescription in atomic transaction
    DB-->>System: 13. Transaction committed
    System-->>Doctor: 14. Render printable consultation summary
    
    Patient->>System: 15. Access Patient Portal
    System->>DB: 16. Fetch prescriptions & case history
    DB-->>System: 17. Return authorized records
    System-->>Patient: 18. Display printable e-Rx & records
```

---

## 6. Security & Data Protection Architecture

1. **Authentication & Password Hashing**: Passwords stored using PBKDF2 with SHA-256 and custom salt iterations.
2. **Cross-Site Request Forgery (CSRF)**: All POST/PUT requests protected via cryptographic CSRF tokens (`{% csrf_token %}`).
3. **Cross-Site Scripting (XSS) Prevention**: Django template auto-escaping enabled on all outputs; inputs sanitized via strict form validators.
4. **SQL Injection Defense**: 100% of database interactions execute through Django's parameterized Object Relational Mapper (ORM).
5. **Secure Headers & Cookies**:
   - `X-Frame-Options: DENY` (Clickjacking mitigation)
   - `X-Content-Type-Options: nosniff` (MIME sniffing defense)
   - `WhiteNoise` with immutable cache headers for static assets.
6. **Authorization Boundaries**: Custom decorators (`@login_required`, role-checking view helpers) verify user identity before serving any protected endpoint.

---

## 7. Automated Testing Suite

The repository includes a comprehensive automated test suite in `myproject/myapp/tests.py`:

```bash
python manage.py test myapp
```

**Results**: `13 tests run, 0 failures, 0 errors, 100% pass rate.`

| Test Case | Description | Scope |
| :--- | :--- | :--- |
| `test_homepage` | Public availability and routing verification | Public Views |
| `test_patient_registration` | User creation, validation, and profile linkage | Authentication |
| `test_login_and_logout` | Session creation, telemetry, and cache purge on logout | Session Lifecycle |
| `test_role_based_dashboard_access` | Strict access control preventing privilege escalation | Authorization |
| `test_patient_creation` | Clinical staff registering a patient profile | Clinical Records |
| `test_patient_profile_updates` | Self-service profile updates by patient | Patient Portal |
| `test_case_taking_form_submission` | 9-section case taking form, vitals, and complaints | OPD Workflows |
| `test_case_record_editing` | Editing consultation cases without history loss | Data Integrity |
| `test_appointment_booking` | Conflict detection and slot reservation | Scheduling |
| `test_appointment_approval_and_rejection` | Doctor review and status transition lifecycle | Scheduling |
| `test_diagnosis_creation` | Assessment recording with ICD-10 diagnostic codes | Clinical Assessment |
| `test_prescription_creation` | Digital prescription with multi-item medicines formset | e-Prescription |
| `test_patient_specific_record_access` | IDOR prevention; cross-patient data access blocked | Security & Privacy |

---

## 8. Deployment & Execution Guide

### Local Development Setup
```bash
# 1. Clone repository
git clone https://github.com/SHIVAMKESHARI23/Patient-Case-Taking-Software.git
cd Patient-Case-Taking-Software

# 2. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate   # Windows
# source venv/bin/activate # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply database migrations
cd myproject
python manage.py migrate

# 5. Seed demo accounts & clinical data
python manage.py load_project_data

# 6. Launch development server
python manage.py runserver
```

### Production Deployment on Render
The project contains an automated **Render Blueprint** (`render.yaml`):
1. Navigate to **[Render Blueprints](https://dashboard.render.com/blueprints)**.
2. Connect `SHIVAMKESHARI23/Patient-Case-Taking-Software`.
3. Render automatically provisions:
   - **`patientcare-db`**: Free Managed PostgreSQL Database
   - **`patientcare-mrcms`**: Python 3.12 Web Service running Gunicorn + WhiteNoise
4. The build script automatically runs `migrate` and `load_project_data` to feed all 57 clinical records into PostgreSQL.

---

## 9. Pre-Loaded Test Credentials

| Role | Username | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Hospital Administrator** | `admin` | `admin@123` | Doctor governance, approval/rejection, user audit logs, hospital telemetry |
| **Consultant Physician** | `dr_sharma` | `Doctor@123` | Patient lookup, 9-section case taking, appointment approvals, digital Rx |
| **Registered Patient** | `ramesh_k` | `Patient@123` | Appointment booking, self-service profile, prescription downloads, allergy tracking |
