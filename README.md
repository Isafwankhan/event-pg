# Evently — Event Management System

A simple web app built with **Flask**, **PostgreSQL**, and **Jinja2 HTML templates**.

## Project Structure

```
event-pg/
├── app.py              # Flask routes (add, list, view, delete)
├── db.py               # PostgreSQL connection + table setup
├── templates/
│   ├── base.html       # Shared layout + design system
│   ├── index.html      # All events list
│   ├── add.html        # Add event form
│   └── view.html       # Single event detail
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Create a PostgreSQL database

```sql
CREATE DATABASE events_db;
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env:
# DATABASE_URL=postgresql://username:password@localhost:5432/events_db
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000)

## Features

| Feature | Route |
|---|---|
| View all events | `GET /` |
| Add new event | `GET /add` → `POST /add` |
| View event detail | `GET /event/<id>` |
| Delete event | `POST /delete/<id>` |

The table is created automatically on first run via `init_db()` in `db.py`.
