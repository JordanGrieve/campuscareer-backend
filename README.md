# CampusCareer (backend)

The API behind CampusCareer, a dashboard where students keep track of job applications,
projects and to-dos, and ask each other questions on a message board.

**Status:** built in April 2025, and the code hasn't changed since. This repo is only the
API, with no front end.

## What it does

- **Accounts:** register and log in. Passwords are hashed with bcrypt.
- **Dashboard layout:** remembers which widgets each student shows.
- **Job tracking:** applications, whether the employer replied, and totals.
- **Projects:** members, due date, progress and status, with totals.
- **To-dos:** add, edit, finish and delete.
- **Message board:** posts and replies.

It isn't safe to put online as it is. Logging in returns a user ID, but no session or token,
so the other endpoints trust whatever user ID they're sent.

## Tech stack

Python, Flask 3, SQLAlchemy, Flask-Migrate and MySQL (through PyMySQL).

## Run it

You need Python and a database. I tested it with Python 3.12.

```bash
pip install -r requirements.txt
```

Set the database address. SQLite is the quickest way to try accounts, projects and the
message board:

```bash
export DATABASE_URL=sqlite:///campuscareer.db
```

Adding a job application or a to-do fails on SQLite, because the code sends dates as text.
For those, use MySQL: `mysql+pymysql://user:password@host/database`. Set `SECRET_KEY` too if you're
doing more than trying it out.

Start the API on http://localhost:5000. The tables are created on the first run:

```bash
python app.py
```

Browsers are only allowed to call it from the address set in `app.py`. Change that to your
own front end's address if you build one.

## Main endpoints

| Path | What it's for |
| --- | --- |
| `POST /register`, `POST /login` | Accounts |
| `POST /save_layout`, `GET /get_layout/<user_id>` | Dashboard layout |
| `/api/job_tracking` | Job applications |
| `/api/projects` | Projects |
| `/api/todos` | To-dos |
| `/api/posts`, `/api/posts/<id>/replies` | Message board |

[routes.py](routes.py) has the full list.
