# Repository Guidelines

## Project Structure

Kararsızım is a server-rendered Django polling app. Read `docs/KARARSIZIM.md` for product rules and phase scope. `manage.py` is the entry point, and `config/` holds settings, URL routing, and deployment entry points. `accounts/` owns the custom user model and authentication. `polls/` owns the feed, poll creation, voting, and results. Each app keeps its migrations and `tests.py` alongside its code. Shared and page-specific templates live in `templates/`. CSS and vanilla JavaScript live in `polls/static/kararsizim/`.

## Local Development

Use Python 3.14. Run these commands from the project root with your virtual environment active. Create one with `python3.14 -m venv .venv` and activate it with `source .venv/bin/activate`.

- `python -m pip install -r requirements.txt` installs pinned dependencies.
- `python manage.py migrate` initializes or updates local SQLite.
- `python manage.py runserver` serves the app at `http://127.0.0.1:8000/`.
- `python manage.py check` checks Django configuration.
- `python manage.py makemigrations --check --dry-run` detects missing migrations.
- `python manage.py collectstatic --noinput` collects deployment assets into `staticfiles/`.

## Coding Style

Use four-space indentation, `snake_case` for Python functions and modules, and `PascalCase` for classes. Keep user-facing text in Turkish. Use Django forms for server-side validation and CSRF-protected POST requests for writes. Preserve form submission without JavaScript. Keep e-mail addresses out of public pages and keep secrets in environment variables. No formatter or linter is configured.

## Testing

Run `python manage.py test` for the full Django suite or `python manage.py test polls` for one app. Name methods `test_<expected_behavior>`. Cover changed behavior at the view or form boundary, including guest access, option validation, and duplicate voting when relevant. SQLite is the local default. Verify PostgreSQL-specific concurrency separately when a test database is available. No numeric coverage threshold is configured.

## Commits and Pull Requests

Use concise imperative commit subjects. In pull requests, summarize the behavior change, list verification commands, and link related issues when available. Include mobile and desktop screenshots for visible changes and call out migrations or environment changes.
