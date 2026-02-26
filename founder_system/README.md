# Founder Control System — Setup Guide

## Quick Start

### 1. Create & Activate Virtual Environment
```bash
python -m venv venv
source venv/bin/activate          # Linux/Mac
venv\Scripts\activate             # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create MySQL Database
```sql
CREATE DATABASE founder_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'founder_user'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON founder_db.* TO 'founder_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
# Edit .env with your actual values
```

`.env` file should look like:
```
SECRET_KEY=your-very-long-random-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=founder_db
DB_USER=founder_user
DB_PASSWORD=yourpassword
DB_HOST=localhost
DB_PORT=3306
```

### 5. Run Migrations
```bash
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Run Development Server
```bash
python manage.py runserver
```

Visit: http://localhost:8000

Admin panel: http://localhost:8000/admin/

---

## Project Structure

```
founder_system/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── founder_system/      # Main Django config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── projects/            # Project & Task management
│   ├── models.py        # Project, Task, Milestone, RevenueLog
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── habits/              # Habit tracker
│   ├── models.py        # HabitLog
│   ├── views.py
│   ├── forms.py
│   └── urls.py
├── reviews/             # Weekly reviews
│   ├── models.py        # WeeklyReview
│   ├── views.py
│   └── urls.py
├── planner/             # AI Daily Planner
│   ├── views.py
│   └── urls.py
├── templates/           # All HTML templates
│   ├── base.html        # Main layout
│   ├── dashboard.html
│   ├── auth/
│   ├── projects/
│   ├── tasks/
│   ├── habits/
│   ├── reviews/
│   └── planner/
└── static/              # CSS, JS, images
```

## URL Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | Dashboard | Main overview |
| `/login/` | Login | Authentication |
| `/projects/` | ProjectListView | All projects |
| `/projects/new/` | ProjectCreateView | Create project |
| `/projects/<pk>/` | ProjectDetailView | Project detail |
| `/projects/tasks/` | TaskListView | All tasks |
| `/habits/` | HabitListView | Habit history |
| `/habits/today/` | TodayHabitView | Log today |
| `/reviews/` | WeeklyReviewListView | All reviews |
| `/planner/` | PlannerView | AI day planner |

## Features
- **Dark SaaS Dashboard** — Neon-accented, professional dark theme
- **Project Management** — Full CRUD with milestones and revenue tracking  
- **Task Management** — Filter/sort, toggle completion via AJAX, effort estimates
- **Habit Tracker** — Gym, reading, deep work streaks with distraction-free score
- **Weekly Reviews** — Auto-calculated weekly stats with reflection notes
- **AI Planner** — Smart task scheduling based on priority × urgency algorithm
