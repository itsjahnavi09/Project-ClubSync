# ClubSync – Smart Club Management System

ClubSync is a full-stack web application developed to streamline
the management of college clubs and student organizations.

Originally designed for μCR at Jaypee Institute of Information
Technology (JIIT), the platform centralizes member management,
event coordination, attendance tracking, project management,
equipment management, reporting, and security monitoring.

The system also integrates machine learning-based anomaly
detection to identify unusual user activity.

## Application Screenshots

### Coordinator Dashboard

![Coordinator Dashboard](screenshots/coordinator-dashboard.jpeg)

### Events and Attendance Management

![Event Management](screenshots/events-attendance.jpeg)

![Volunteer Attendance](screenshots/events-attendance1.jpeg)

### Projects and Tasks

![Project Management](screenshots/projects.jpeg)

![Project Details](screenshots/projects1.jpeg)

### Equipment and Inventory Management

![Equipment Inventory](screenshots/inventory.jpeg)

### Reports and Analytics

![Reports and Analytics](screenshots/reports.jpeg)

### ML-Based Security Monitoring

![Security Dashboard](screenshots/security.jpeg)

## Features

### Authentication and Access Control
- User registration and authentication
- Role-based access control
- Separate dashboards for administrators, coordinators, and members
- Permission-based access to modules

### Member Management
- Add and manage club members
- Maintain member profiles and enrollment details
- Department-wise member organization

### Event and Attendance Management
- Create and manage club events
- Event registration and volunteer management
- Day-wise attendance tracking for multi-day events
- PDF-based attendance extraction and member matching
- Attendance reports and CSV export

### Project and Task Management
- Create and manage club projects
- Assign tasks to members
- Track task status and project progress

### Equipment and Inventory Management
- Maintain equipment records
- Submit and manage equipment borrowing requests
- Track equipment availability
- Monitor low stock and overdue equipment

### Reports and Analytics
- Membership and event statistics
- Attendance summaries
- Project and task completion reports
- Equipment utilization and availability

### ML-Based Security Monitoring
- User activity logging
- Monitoring of successful and failed login attempts
- Unauthorized access monitoring
- Anomaly detection using the Isolation Forest algorithm
- Security alert generation and review
- Model training using simulated or eligible historical activity

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Machine Learning | Scikit-learn, Isolation Forest |
| Data Processing | NumPy |
| PDF Processing | PyPDF |
| Model Persistence | Joblib |
| Version Control | Git and GitHub |

## User Roles

| Role | Responsibilities |
|------|------------------|
| Administrator | User administration, security monitoring and reports |
| Coordinator | Event, attendance, project and equipment management |
| Member | Event registration, assigned tasks and equipment requests |

## Project Structure

```text
ClubSync/
├── accounts/       # Authentication and user roles
├── clubs/          # Club member management
├── config/         # Django project configuration
├── core/           # Dashboards and core functionality
├── events/         # Events and attendance management
├── inventory/      # Equipment and borrowing management
├── monitoring/     # Security monitoring and ML logic
├── projects/       # Project and task management
├── reports/        # Reports and analytics
├── templates/      # HTML templates
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/itsjahnavi09/Project-ClubSync.git
cd Project-ClubSync
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The project was developed using Python 3.14.

### 4. Configure the Django secret key

For macOS or Linux:

```bash
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
```

Configure this environment variable before running the application.
Use a securely stored, persistent key for deployment.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Train the anomaly detection model

```bash
python manage.py train_activity_model
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

Django administration panel:

http://127.0.0.1:8000/admin/

## Machine Learning Implementation

ClubSync uses the Isolation Forest algorithm to detect unusual
patterns in user activity.

The model analyzes features such as:

- Successful login attempts
- Failed login attempts
- Access denied events
- Other user actions

Detected anomalies are used to generate security alerts that
administrators can review through the security dashboard.

## Future Scope

- Email and in-app notifications
- QR code-based attendance
- Support for multiple clubs
- Integration with institutional authentication systems
- Cloud deployment and PostgreSQL integration
- Enhanced security analytics

## Security and Privacy

Sensitive credentials, local databases, virtual environments,
and generated ML models are excluded from version control.

The anomaly detection module is intended to assist administrators
in reviewing suspicious activity, rather than automatically
determining whether an activity is malicious.
