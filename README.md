
# AquaMonitor – Water Meter Reading & Leak Response Manager

## Project Description

AquaMonitor is a web-based application designed to manage water meter readings, monitor water consumption, detect possible water leaks, and handle maintenance complaints.

The system helps building administrators monitor water usage and manage water-related issues efficiently.

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript

## Main Features

1. Dashboard
2. Building Management
3. Unit and Resident Management
4. Water Meter Management
5. Water Reading Management
6. Leak Detection and Alerts
7. Complaint and Ticket Management
8. Reports and Analysis

## Project Structure

```text
AquaMonitor/
├── app.py
├── .env
├── .gitignore
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Installation and Setup

1. Clone the repository.
2. Install the required packages:

   pip install -r requirements.txt

3. Create the MySQL database named aquamonitor.
4. Configure your database credentials in a `.env` file.
5. Run the Flask application:

   python app.py

6. Open the application in your browser:

   http://127.0.0.1:5000

## Database

The project uses MySQL to store:

- Buildings
- Units
- Water meters
- Water readings
- Leak alerts
- Complaint tickets

## Project Status

Under Development.
Will be developed soon
