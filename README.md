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