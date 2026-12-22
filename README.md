# Raha

Raha is a Persian, RTL-first mental wellness app built with Django, Bootstrap RTL, and Tailwind CSS 4.

## Local development

Requirements: Python 3.12+ and Node.js 20+.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install
cp .env.example .env
```

Set a unique, local-only `DJANGO_SECRET_KEY` in `.env` (a secret is already generated in your local `.env` file if you used the provided setup). The example config uses SQLite and Django's console email backend, so OTP messages appear in the runserver terminal.

```sh
npm run build:css
python3 manage.py migrate
python3 manage.py runserver
```

Open <http://127.0.0.1:8000/>. Rebuild styles after changing Tailwind utility classes with `npm run build:css`; use `npm run watch:css` during frontend development.

## Checks

```sh
python3 manage.py check
python3 manage.py makemigrations --check
python3 manage.py test
```
