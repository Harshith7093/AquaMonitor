# AquaMonitor – Smart Water Monitoring and Leak Detection System

## 1. Project Overview

AquaMonitor is a web-based water monitoring and leak detection system designed for residential communities and apartments.

The system helps community administrators manage buildings, residential units, water meters, meter readings, water consumption, leak alerts, and maintenance tickets. Residents can access their individual dashboards, monitor their water usage, and submit leak or maintenance requests.

AquaMonitor uses Python and Flask for backend processing, MySQL for data storage, and HTML, CSS, and JavaScript for the user interface.

## 2. Problem Statement

In many residential communities, water meter readings and maintenance complaints are managed manually. This can make it difficult to monitor water consumption, identify abnormal usage, and respond to possible leaks on time.

AquaMonitor provides a centralized system to manage water-related information, identify unusually high consumption, and coordinate maintenance activities.

## 3. Objectives

- Manage residential communities, buildings, and units.
- Register and manage water meters.
- Record and monitor water meter readings.
- Calculate water consumption between consecutive readings.
- Detect unusually high consumption using configurable thresholds.
- Generate leak alerts when consumption exceeds the permitted limit.
- Manage maintenance tickets and their status.
- Provide separate access for administrators and residents.
- Allow residents to submit and track leak requests.
- Store application data in a MySQL database.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Relational database |
| MySQL Connector | Python–MySQL connection |
| HTML | Web page structure |
| CSS | Web page styling |
| JavaScript | Frontend interactions |
| Jinja2 | Dynamic HTML rendering |
| Werkzeug Security | Password hashing |
| python-dotenv | Loading environment variables |

## 5. System Architecture

AquaMonitor follows a three-tier architecture.

### Presentation Layer
HTML, CSS, and JavaScript provide the user interface for administrators and residents.

### Application Layer
Python and Flask handle authentication, database operations, data validation, water consumption calculations, leak detection, and application logic.

### Database Layer
MySQL stores community details, buildings, units, meters, readings, alerts, tickets, users, settings, leak requests, and audit logs.

## 6. Main Features

### Administrator Features

- Administrator registration and login.
- Community-specific dashboard access.
- Building and residential unit management.
- Water meter registration and management.
- Recording and managing meter readings.
- Configurable water consumption threshold.
- Automatic leak alert generation.
- Maintenance ticket creation and management.
- Separate Active Tickets and Resolved Tickets sections.
- Resident account approval and management.
- Leak request management.
- Logout functionality.

### Resident Features

- Resident registration and login.
- Individual resident dashboard.
- View personal meter information and reading history.
- Monitor water consumption.
- View leak alerts.
- Submit leak or maintenance requests.
- Track submitted request status.

### Security Features

- Passwords are stored as hashes rather than plain text.
- Flask sessions manage authenticated users.
- Role-based access distinguishes administrators and residents.
- Community-based access restrictions protect administrator data.
- Resident access is restricted to their own information.
- Pending resident accounts require administrator approval.

## 7. Database Design

The project uses a MySQL database named `aquamonitor`.

The database contains the following 11 tables:

1. `communities` – Stores residential community information.
2. `buildings` – Stores buildings belonging to communities.
3. `units` – Stores apartment and resident information.
4. `meters` – Stores water meter details.
5. `readings` – Stores recorded meter readings.
6. `leak_alerts` – Stores automatically generated leak alerts.
7. `tickets` – Stores maintenance tickets.
8. `settings` – Stores community-specific consumption thresholds.
9. `users` – Stores administrator and resident account information.
10. `leak_requests` – Stores requests submitted by residents.
11. `audit_logs` – Stores application activity records.

## 8. Project Folder Structure

```text
AquaMonitor/
│
├── app.py
├── README.md
├── .env
├── .gitignore
│
├── database/
│   └── aquamonitor.sql
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin_register.html
│   ├── user_dashboard.html
│   ├── manage_residents.html
│   └── manage_leak_requests.html
│
└── static/
    ├── style.css
    └── script.js
```

## 9. Installation and Setup

Follow these steps to run AquaMonitor on your local system.

### Prerequisites

Install the following software:

- Python
- MySQL Server
- MySQL Workbench
- Visual Studio Code
- Git (optional, for version control)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Harshith7093/AquaMonitor.git
```

Navigate into the project folder:

```bash
cd AquaMonitor-Project
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Create the MySQL Database

Open MySQL Workbench and connect to your MySQL Server.

Import the database structure from:

```text
database/aquamonitor.sql
```

In MySQL Workbench, use **Server → Data Import**, select **Import from Self-Contained File**, choose `aquamonitor.sql`, and start the import.

If the export does not create the database schema automatically, create the database first:

```sql
CREATE DATABASE aquamonitor;
```

Then select `aquamonitor` as the default target schema before importing.
The SQL file contains the database structure only. Sample records are not included.

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration, replacing the placeholder values with your own local settings:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=aquamonitor

SECRET_KEY=your_secret_key
ADMIN_SETUP_CODE=your_admin_setup_code
```

Do not upload your actual `.env` file or database credentials to GitHub.

### Step 5: Run the Application

Start the Flask application:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 10. Water Consumption and Leak Detection

AquaMonitor calculates consumption using the difference between consecutive meter readings.

The system compares the calculated consumption with the permitted usage limit.

The permitted usage limit is calculated using the normal usage and the community's configured threshold percentage.

When the recorded consumption exceeds this limit, the system generates a leak alert.

This approach helps identify unusually high water consumption between readings.

## 11. Future Enhancements

- Integration with IoT-based smart water meters.
- Real-time water consumption monitoring.
- SMS and email notifications for leak alerts.
- Advanced consumption analytics and visual reports.
- Mobile application support.
- Predictive analysis for identifying possible leaks.

## 12. Repository

GitHub Repository:

https://github.com/Harshith7093/AquaMonitor

---

**Project Name:** AquaMonitor  
**Domain:** Web Development and Water Management  
**Backend:** Python Flask  
**Database:** MySQL  
**Frontend:** HTML, CSS, JavaScript