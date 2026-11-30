# PatientCare – Clinical Case Taking and Medical Record Management System

PatientCare is a role-based clinical case taking and medical record management web application built with Django and Bootstrap 5.

## Features
- **Admin Dashboard**: Manage doctor registration approvals with automated 5-day retention cookie policies for rejected accounts, schedule oversight, and hospital metrics.
- **Doctor Portal**: Structured 9-section clinical case taking, smart patient search, electronic prescription generation, and printable Rx layouts.
- **Patient Portal**: Online appointment booking, personal consultation history, and allergy management.

## Default Credentials
- **Admin**: `admin` / `admin@123`
- **Doctor**: `dr_sharma` / `Doctor@123`
- **Patient**: `ramesh_k` / `Patient@123`

## Local Setup Instructions
1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations and seed sample data:
   ```bash
   cd myproject
   python manage.py migrate
   python manage.py seed_data
   ```
4. Start development server:
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000 in your browser.

## Running Tests
Run the automated test suite:
```bash
cd myproject
python manage.py test myapp
```

## Deployment Notes
A `Procfile`, `render.yaml`, and `requirements.txt` are included for deployment on platforms like Render or Railway. Static files are served using WhiteNoise.
