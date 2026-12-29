# CampusConnect API

A Flask API backed by Supabase for browsing events and managing event registrations.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/events` | List events |
| GET | `/api/events/<id>` | Get one event |
| POST | `/api/registrations` | Register a user for an event; sends `201` when created and `409` for a duplicate |
| GET | `/api/me/registrations?user_id=<id>` | List registrations for the supplied user ID |
| GET | `/api/events/<id>/registrations` | List registrations for an event |

Registration requests use JSON with `event_id` and `user_id`, for example:

```json
{
  "event_id": "event-uuid",
  "user_id": "user-uuid"
}
```

The application has no authentication or authorization. CORS permits every origin, and the attendee list endpoint is public.

## Run locally

Use Python 3.13 and create a virtual environment inside `backend`:

```bash
cd backend
python -m venv venv
```

Activate the environment, install dependencies, and create `backend/.env` using `backend/.env.example`:

```bash
pip install -r requirements.txt
python app.py
```

The API is available at `http://localhost:5000` by default.

## Deploy to Render

The root `render.yaml` configures a Python web service with `backend` as its root directory. In Render, create a Blueprint from this repository and set the `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` environment variables when prompted. Their values are not stored in the repository.

Render installs `backend/requirements.txt` and starts the app with Gunicorn. The service health check uses `/`.

## Supabase schema expectations

The API expects an `events` table with an `id` column and a `registrations` table with `event_id` and `user_id` columns. The registration table should enforce the uniqueness rule that defines a duplicate registration if the API should return `409` for repeats.
