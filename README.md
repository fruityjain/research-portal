# Research Paper Submission Portal

**Reg. No:** 2648068 · **Topic:** Research Paper Submission Portal  
Django + SQLite + Bootstrap 5 full-stack application.

## Purpose
Authors submit research papers (PDF + metadata); admins manage categories, review papers and
accept/reject them. Accepted papers become visible to all logged-in users.

## Key features
| Requirement | Implementation |
|---|---|
| Home / navigation | Dashboard with status counts, recent papers, quick links, role-aware navbar |
| Project structure | `config` (project) + apps `accounts` and `papers`, separate URL files |
| Authentication | Register / Login / Logout (Django auth) |
| Roles | `Profile.role` = Admin or User; `is_admin()` + `@admin_required` in `accounts/utils.py` |
| Models | `Profile`, `Category`, `Paper` (FK Category, FK User), `Review` (FK Paper, FK User) |
| Forms & validation | `PaperForm` (title ≥5, abstract ≥50, PDF only ≤5 MB), `CategoryForm`, `ReviewForm`, `RegisterForm` |
| CRUD | Papers (owner while *Submitted*, or Admin), Categories (Admin only), Reviews (Admin) |
| Templates | `base.html` inheritance, reusable `_paper_table.html`, all data dynamic |
| Search & filter | Keyword search, category, status, sorting on *Browse Papers* |
| Security | Login required everywhere, 403 page for direct-URL access, POST-only deletes/reviews, PDFs served only to logged-in users, CSRF |

## Roles
- **User (Author):** submit papers, edit/delete own papers until reviewed, view own + accepted papers.
- **Admin:** see all papers, review & change status, manage categories, manage user roles, edit/delete any paper.

## Run locally
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # prints generated admin / author1 passwords
python manage.py runserver
```
Open http://127.0.0.1:8000/ . To choose your own passwords:  
`ADMIN_PASSWORD=... DEMO_PASSWORD=... python manage.py seed`

Run tests: `python manage.py test`

## Deploy (Render, free tier)
1. Push this folder to a GitHub repo.
2. On render.com → New → Blueprint → select the repo (uses `render.yaml`).
3. Set `ADMIN_PASSWORD` and `DEMO_PASSWORD` in the dashboard (never commit them).
4. Submit the generated `https://....onrender.com` URL and share examiner credentials privately.

Note: SQLite and uploaded files reset on each Render redeploy (free tier); `seed` recreates demo data.

## Individual modification
See `MODIFICATION_NOTE.md`.
