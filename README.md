# Mini Store

A small Flask e-commerce demo: product catalog, session-based cart,
mock checkout.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Visit http://127.0.0.1:5000

## Run tests

```bash
pytest test_app.py -v
```

## Deploy (Render)

1. Push this folder to a GitHub repo.
2. On [render.com](https://render.com): New -> Web Service -> connect
   the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add an environment variable `SECRET_KEY` set to a random string.
6. Deploy. Render gives you a live URL.

## Deploy (Railway)

1. Push this folder to a GitHub repo.
2. On [railway.app](https://railway.app): New Project -> Deploy from
   GitHub -> select the repo.
3. Railway auto-detects the Procfile. Add a `SECRET_KEY` environment
   variable in the project settings.
4. Deploy.

## Note on the database

SQLite (`store.db`) is created automatically on first run. Free tiers
on most hosts use an ephemeral filesystem, so the database resets on
redeploy/restart. Fine for a demo; for anything persistent, swap in
a hosted Postgres database (both Render and Railway offer a free
Postgres add-on).
