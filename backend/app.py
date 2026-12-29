import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from postgrest import APIError
from supabase import Client, create_client

load_dotenv()

app = Flask(__name__)

supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")
if not supabase_url or not supabase_key:
    raise RuntimeError("SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY must be configured")

supabase: Client = create_client(supabase_url, supabase_key)


@app.after_request
def add_cors_headers(response):
    """Allow browser clients from any origin to call this public API."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def database_error(error):
    return jsonify({"error": "Database request failed", "details": error.message}), 500


@app.get("/")
def index():
    return jsonify({"service": "CampusConnect API", "endpoints": [
        "GET /api/events",
        "GET /api/events/<id>",
        "POST /api/registrations",
        "GET /api/me/registrations?user_id=<id>",
        "GET /api/events/<id>/registrations?user_id=<id>",
    ]})


@app.get("/api/events")
def list_events():
    try:
        response = supabase.table("events").select("*").execute()
        return jsonify(response.data), 200
    except APIError as error:
        return database_error(error)


@app.get("/api/events/<event_id>")
def get_event(event_id):
    try:
        response = (
            supabase.table("events")
            .select("*")
            .eq("id", event_id)
            .maybe_single()
            .execute()
        )
        if not response.data:
            return jsonify({"error": "Event not found"}), 404
        return jsonify(response.data), 200
    except APIError as error:
        return database_error(error)


@app.post("/api/registrations")
def create_registration():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    event_id = payload.get("event_id")
    user_id = payload.get("user_id")
    if not event_id or not user_id:
        return jsonify({"error": "event_id and user_id are required"}), 400

    # Use an explicit allowlist so clients cannot set database-owned fields.
    registration = {"event_id": event_id, "user_id": user_id}
    try:
        response = (
            supabase.table("registrations")
            .insert(registration)
            .execute()
        )
        created = response.data[0] if response.data else registration
        return jsonify(created), 201
    except APIError as error:
        if error.code == "23505":
            return jsonify({"error": "User is already registered for this event"}), 409
        if error.code == "23503":
            return jsonify({"error": "Event or user does not exist"}), 400
        return database_error(error)


@app.get("/api/me/registrations")
def current_user_registrations():
    # There is no authentication in this application; the client supplies its user_id.
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id query parameter is required"}), 400
    try:
        response = (
            supabase.table("registrations")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )
        return jsonify(response.data), 200
    except APIError as error:
        return database_error(error)


@app.get("/api/events/<event_id>/registrations")
def event_registrations(event_id):
    # Public endpoint by request: no organizer ownership check is applied.
    try:
        response = (
            supabase.table("registrations")
            .select("*")
            .eq("event_id", event_id)
            .execute()
        )
        return jsonify(response.data), 200
    except APIError as error:
        return database_error(error)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
    )
