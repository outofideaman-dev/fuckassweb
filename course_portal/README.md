# Course Portal

A small Flask + SQLite web app for managing and searching course information.

## Stack

- Flask
- Flask-SQLAlchemy
- SQLite
- Jinja2 templates
- Vanilla CSS / JavaScript

## Features in the current scaffold

### Public side
- Navbar with placeholder menu items
- Search icon that opens a dropdown
- Autocomplete suggestions from `/api/courses/suggest`
- Advanced search page at `/courses`
- Course detail page at `/courses/<course_code>`

### Admin side
- Dashboard at `/admin`
- Course list / create / edit / delete
- Lecturer list
- Department list

## Project structure

```text
course_portal/
├─ app/
├─ scripts/
│  ├─ init_db.py
│  └─ seed_db.py
├─ requirements.txt
├─ run.py
├─ .env
├─ .gitignore
└─ README.md
```

## Setup

### 1) Create a virtual environment

#### Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Initialize the database

```bash
python scripts/init_db.py
```

If you want to recreate the schema from scratch:

```bash
python scripts/init_db.py --drop
```

### 4) Seed sample data

```bash
python scripts/seed_db.py
```

If you want a full reset + fresh sample data:

```bash
python scripts/seed_db.py --reset
```

### 5) Run the app

```bash
python run.py
```

Then open:

- `http://127.0.0.1:5000/health`
- `http://127.0.0.1:5000/courses`
- `http://127.0.0.1:5000/admin`
- `http://127.0.0.1:5000/api/courses/suggest?q=cntt`

## Notes

- If `DATABASE_URL` is not set, the app uses the default SQLite file at `instance/app.db`.
- The current seed data intentionally keeps values simple so you can test search, detail pages, and admin CRUD quickly.
- The project already has a structure that is ready for later additions such as auth, version compare, and richer validation.

## Next recommended steps

- Add WTForms or custom validation for admin forms
- Improve course detail rendering section by section
- Add pagination for `/courses`
- Add lecturer/department create-edit pages
- Add course version management UI
