# College Management System

A web-based College Management System designed to manage essential college operations through a centralized dashboard.

## Project Overview

The College Management System provides an interface for managing student records, faculty information, courses, departments, attendance, examinations, and examination results.

The application uses React for the frontend, FastAPI for the backend, and SQLite for database management.

## Features

- **Dashboard:** View college management statistics and access different modules.
- **Student Management:** Add, view, search, edit, and delete student records.
- **Faculty Management:** Maintain faculty details and records.
- **Course Management:** Manage courses and course information.
- **Department Management:** Maintain department records.
- **Attendance Management:** Record and manage student attendance.
- **Examination Management:** Create and maintain examination records.
- **Results Management:** Store examination marks and calculate percentages and grades.
- **Automatic ID Generation:** Generate IDs for students, faculty, courses, departments, and examinations.
- **Search:** Find records within management modules.

## Technologies Used

### Frontend
- React.js
- JavaScript
- HTML5
- CSS3
- Vite

### Backend
- Python
- FastAPI
- Uvicorn
- Pydantic

### Database
- SQLite

## Project Structure

```text
College Management System/
│
├── backend/
│   ├── .venv/
│   ├── database.py
│   ├── main.py
│   └── README.md
│
├── database/
│   └── college.db
│
├── frontend/
│
├── public/
├── src/
├── index.html
├── package.json
├── package-lock.json
├── vite.config.js
├── eslint.config.js
├── .gitignore
└── README.md
```

## Installation and Setup

### Requirements

- Python 3
- Node.js and npm
- Visual Studio Code
- Web browser

### 1. Clone the Repository

```bash
git clone https://github.com/krish2006-ops/College-Management-System.git
```

Open the project folder in Visual Studio Code.

### 2. Install Frontend Dependencies

Open CMD in the project root directory:

```bash
npm install
```

### 3. Install Backend Dependencies

Open another CMD window:

```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install fastapi "uvicorn[standard]" "pydantic[email]"
```

### 4. Start the Backend

From the backend directory, run:

```cmd
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

### 5. Start the Frontend

Open another CMD window in the project root directory:

```bash
npm run dev
```

Open the local development URL displayed by Vite in your browser.

## API Documentation

FastAPI provides interactive API documentation through Swagger UI.

After starting the backend, visit:

http://127.0.0.1:8000/docs

You can explore and test the available API endpoints there.

## Database

The application uses SQLite to store management records.

The database file is located in:

`database/college.db`

The backend creates the required management tables using its database setup functionality.

## Future Improvements

Potential future enhancements include:

- Admin, faculty, and student login.
- Role-based access control.
- Student and faculty profiles.
- PDF report generation.
- Attendance analytics.
- Dashboard charts and statistics.
- Improved security and validation.

## Author

**Kritika Gupta**

GitHub: https://github.com/krish2006-ops

---

*College Management System — A full-stack web development project.*
