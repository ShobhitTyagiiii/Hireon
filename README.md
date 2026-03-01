# 🎯 Hireon — AI-Powered Interview Platform

A full-stack Django web application that lets students and job seekers practice professional interviews with AI interviewers tailored to specific companies, roles, and hiring stages.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install Django>=4.2 anthropic Pillow reportlab python-dotenv whitenoise gunicorn
```

### 2. Configure Your Anthropic API Key
Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Or set it as an environment variable:
```bash
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 3. Initialize the Database
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py setup_hireon   # Creates admin user
```

### 4. Run the Server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🔑 Default Admin Credentials
- **Email:** `admin@hireon.com`
- **Password:** `admin123`
- **Admin Panel:** http://127.0.0.1:8000/admin-panel/

---

## 📁 Project Structure

```
hireon/
├── hireon/              # Django project settings & URLs
│   ├── settings.py
│   └── urls.py
├── users/               # User auth & profiles
│   ├── models.py        # CustomUser model
│   ├── views.py         # Login, signup, profile
│   ├── forms.py
│   └── urls.py
├── interviews/          # Core interview functionality
│   ├── models.py        # Interview & InterviewMessage
│   ├── views.py         # Dashboard, setup, room, report
│   ├── ai_service.py    # Anthropic Claude integration
│   ├── pdf_service.py   # ReportLab PDF generation
│   └── urls.py
├── admin_panel/         # Admin dashboard
│   ├── views.py
│   └── urls.py
├── templates/           # HTML templates (Tailwind CSS)
│   ├── base.html
│   ├── users/
│   ├── interviews/
│   ├── admin_panel/
│   └── components/
├── static/              # CSS, JS, images
├── manage.py
└── requirements.txt
```

---

## ✨ Features

### For Users
- 🔐 **Auth** — Signup/login with email & password
- 📊 **Dashboard** — Interview history, scores, performance trends
- 🎯 **Interview Setup** — Choose company, role, stage, difficulty
- 🤖 **AI Interviewer** — Realistic company-specific interview experience
- 📈 **Detailed Reports** — Scores, strengths, weaknesses, Q&A feedback
- 📄 **PDF Download** — Professional report download
- 👤 **Profile** — Education, skills, experience management

### Interview Companies
Amazon · Google · Microsoft · Meta · Apple · Netflix · Uber · Infosys · TCS · Wipro · Accenture · IBM · Startup · Custom

### Interview Stages
Screening · Technical · Managerial · HR · Behavioral

### For Admins
- 👥 **User Management** — View all registered users
- 📊 **Analytics** — Platform usage, score distributions, company trends
- 🗂️ **Interview Log** — All interviews across the platform

---

## 🔧 Configuration

### settings.py Key Settings
```python
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
AUTH_USER_MODEL = 'users.CustomUser'
```

### Without API Key
The platform works in **demo mode** with mock AI responses — perfect for testing the UI and flow without burning API credits.

---

## 🚢 Production Deployment

```bash
# Install production dependencies
pip install gunicorn whitenoise

# Collect static files
python manage.py collectstatic

# Run with Gunicorn
gunicorn hireon.wsgi:application --bind 0.0.0.0:8000
```

**Important:** In production, set `DEBUG=False` and update `SECRET_KEY` and `ALLOWED_HOSTS` in settings.

---

## 🧪 Tech Stack
- **Backend:** Django 4.2+
- **AI:** Anthropic Claude (claude-opus-4-6)
- **Frontend:** Tailwind CSS (CDN), Vanilla JS
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **PDF:** ReportLab
- **Auth:** Django built-in authentication
# Hireon
