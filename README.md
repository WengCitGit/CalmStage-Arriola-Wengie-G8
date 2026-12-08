# CalmStage — Academic Presentation Anxiety Coping Platform

CalmStage is a full-stack Django web application built with PostgreSQL (Supabase) to help university students manage academic presentation anxiety through evidence-based cognitive reframing, guided self-talk cards, and role-based academic readiness support.

## Features Implemented
- **Account & Role-Based Access (`accounts`):** Registration (Student / Teacher), session authentication, role-isolated dashboards (Student, Teacher, Wellness Admin), and user profile editing with photo uploads.
- **Guided Self-Talk & Coping Card Library (`coping`):**
  - Browse, search, and filter categorized coping cards (`Reframing`, `Grounding`, `Confidence`, `Custom`).
  - Bookmark up to 20 favorite coping cards per student (`UserFavoriteCard`).
  - Full CRUD for Student custom self-talk cards (250-character limit) and Wellness Admin default card curation.

## Local Setup Instructions
1. Clone the repository:
   ```bash
   git clone [https://github.com/WengCitGit/CalmStage-Arriola-Wengie-G8.git](https://github.com/WengCitGit/CalmStage-Arriola-Wengie-G8.git)
   cd CalmStage-Arriola-Wengie-G8

## Running Automated Tests
Run the Django automated test suite (10 test cases covering validation, role-based access control, ownership isolation, and business rules):
```bash
python manage.py test

## Live Deployment Link
https://calmstage.onrender.com

Test Accounts: WengieStudent1 / Wengiearriola1 (Student), 
                WengieTeacher / Wengiearriola1 (Teacher), 
                WengieAdmin / admin_test123 (Wellness Admin)

Deployment Steps: 
              Supabase PostgreSQL & Storage setup, environment variables (SECRET_KEY, DEBUG=False, DATABASE_URL, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_STORAGE_BUCKET, GEMINI_API_KEY), 
              build command (pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate), and Gunicorn start command (gunicorn calmstage_core.wsgi:application).