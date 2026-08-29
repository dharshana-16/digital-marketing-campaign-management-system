# Digital Marketing Campaign Management System (CRUD)

A Django web app for managing digital marketing campaigns — Create, Read,
Update, Delete — with MySQL storage and login-protected pages.

## Project structure

```
digital_marketing_ccms/
├── manage.py
├── requirements.txt
├── ccms_project/          # project settings, urls
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
├── campaigns/             # the app
│   ├── models.py          # Campaign model
│   ├── forms.py           # CampaignForm
│   ├── views.py           # list, detail, create, update, delete
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│       ├── campaigns/     # list, detail, form, delete-confirm, base
│       └── registration/  # login.html
└── static/css/style.css
```

## Setup (Steps 1–6)

### 1–2. Python + Django
```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 4. MySQL
Install MySQL Server, then create the database:
```sql
CREATE DATABASE ccms_db CHARACTER SET utf8mb4;
```
Edit `ccms_project/settings.py` → `DATABASES` and set your MySQL
`USER` / `PASSWORD`. (A commented-out SQLite fallback is included in
settings.py if you want to try the app before installing MySQL.)

### 5–6. Model + tables
The `Campaign` model is already defined in `campaigns/models.py`.
Create and apply migrations to build the tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

## Steps 7–11: CRUD pages
Already implemented:
| Step | URL | View |
|---|---|---|
| Create | `/campaign/new/` | `campaign_create` |
| List | `/` | `campaign_list` |
| Detail | `/campaign/<id>/` | `campaign_detail` |
| Update | `/campaign/<id>/edit/` | `campaign_update` |
| Delete | `/campaign/<id>/delete/` | `campaign_delete` |

## Step 12: CSS
Styling lives in `static/css/style.css`, linked from `base.html`.

## Steps 13–15: Login & protection
- **Admin login**: Django's built-in admin site at `/admin/`. Create a
  superuser:
  ```bash
  python manage.py createsuperuser
  ```
- **Staff login**: custom page at `/accounts/login/` using
  `registration/login.html`. Create a staff user via the admin site
  (check "Staff status") or via shell:
  ```bash
  python manage.py shell -c "from django.contrib.auth.models import User; \
  User.objects.create_user('staff1', password='pass1234', is_staff=True)"
  ```
- **Protection**: every campaign view is decorated with
  `@login_required`, redirecting anonymous users to `/accounts/login/`.

## Run it
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` → log in → manage campaigns.
Visit `http://127.0.0.1:8000/admin/` for the admin site.

## Step 16: Test checklist
- [ ] Log in as staff, confirm anonymous access redirects to login
- [ ] Create a campaign with all fields, confirm it appears in the list
- [ ] Try end date before start date → confirm validation error
- [ ] Open detail page, confirm all fields display correctly
- [ ] Edit a campaign, confirm changes are saved
- [ ] Delete a campaign, confirm confirmation page then removal
- [ ] Filter list by status and search by name
- [ ] Log in as admin at `/admin/`, confirm campaigns are manageable there too
- [ ] Log out, confirm campaign pages are no longer accessible

## Step 17: Cleanup before submission
- Remove `__pycache__/`, `db.sqlite3` (if used for testing), and `venv/`
- Set `DEBUG = False` and a real `SECRET_KEY` (env variable) for any deployment
- Double check `.gitignore` excludes `venv/`, `__pycache__/`, `*.pyc`, `db.sqlite3`

## Step 18: Demo flow (suggested order)
1. Show the Campaign model and MySQL table (`DESCRIBE campaigns_campaign;`)
2. Log in as staff → show login protection works
3. Create a campaign → show it in the list
4. Open details → edit it → show updated values
5. Delete it → show confirmation and removal
6. Log in as admin at `/admin/` → show the same data manageable there
