"""
app.py — FastAPI event management app with PostgreSQL + Jinja2 templates
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from urllib.parse import urlencode
import psycopg2.extras
from db import get_connection, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown
    pass


app = FastAPI(lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


# ── List all events ──────────────────────────────
@app.get("/", response_class=HTMLResponse)
def index(request: Request, msg: str = "", msg_type: str = ""):
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM events ORDER BY date ASC")
            events = cur.fetchall()
        conn.close()
    except Exception as e:
        events = []
        msg = f"Database error: {e}"
        msg_type = "error"

    return templates.TemplateResponse("index.html", {
        "request": request,
        "events": events,
        "msg": msg,
        "msg_type": msg_type,
    })


# ── Add event form ───────────────────────────────
@app.get("/add", response_class=HTMLResponse)
def add_event_form(request: Request, error: str = ""):
    return templates.TemplateResponse("add.html", {"request": request, "error": error})


# ── Add event POST ───────────────────────────────
@app.post("/add")
def add_event(
    name:        str = Form(...),
    description: str = Form(""),
    date:        str = Form(...),
    location:    str = Form(""),
    category:    str = Form(""),
):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO events (name, description, date, location, category) VALUES (%s,%s,%s,%s,%s)",
                (name.strip(), description.strip(), date, location.strip(), category.strip()),
            )
        conn.commit()
        conn.close()
        params = urlencode({"msg": f"{name} added successfully.", "msg_type": "success"})
        return RedirectResponse(f"/?{params}", status_code=303)
    except Exception as e:
        params = urlencode({"msg": f"Error adding event: {e}", "msg_type": "error"})
        return RedirectResponse(f"/?{params}", status_code=303)


# ── View single event ────────────────────────────
@app.get("/event/{event_id}", response_class=HTMLResponse)
def view_event(request: Request, event_id: int):
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM events WHERE id = %s", (event_id,))
            event = cur.fetchone()
        conn.close()
    except Exception as e:
        params = urlencode({"msg": f"Database error: {e}", "msg_type": "error"})
        return RedirectResponse(f"/?{params}", status_code=303)

    if not event:
        params = urlencode({"msg": "Event not found.", "msg_type": "error"})
        return RedirectResponse(f"/?{params}", status_code=303)
    return templates.TemplateResponse("view.html", {"request": request, "event": event})


# ── Delete event ─────────────────────────────────
@app.post("/delete/{event_id}")
def delete_event(event_id: int):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM events WHERE id = %s RETURNING name", (event_id,))
            row = cur.fetchone()
        conn.commit()
        conn.close()
        if row:
            params = urlencode({"msg": f"{row[0]} deleted.", "msg_type": "success"})
            return RedirectResponse(f"/?{params}", status_code=303)
        params = urlencode({"msg": "Event not found.", "msg_type": "error"})
        return RedirectResponse(f"/?{params}", status_code=303)
    except Exception as e:
        params = urlencode({"msg": f"Error deleting event: {e}", "msg_type": "error"})
        return RedirectResponse(f"/?{params}", status_code=303)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
