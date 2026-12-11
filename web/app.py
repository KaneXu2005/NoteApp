"""The Wall: an anonymous confession wall."""
import hmac
import os
import re
import secrets
import sys
from collections import Counter, deque
from contextlib import closing
from datetime import timedelta
from threading import Lock
from time import monotonic

import psycopg2
from flask import Flask, abort, redirect, render_template, request, url_for
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.serving import WSGIRequestHandler

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

CONFESSION_LIMIT = 280
POST_LIMIT = 12
WINDOW_SECONDS = 60
HEART_RETENTION = timedelta(hours=24)
VISITOR_KEY = secrets.token_bytes(32)
CONFESSION_ID = re.compile(r"[0-9]{1,10}")
post_times = deque()
posts_by_visitor = Counter()
post_lock = Lock()


def database():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def prepare_database():
    with closing(database()) as connection, connection, connection.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS heart_memory (
                confession_id INTEGER NOT NULL REFERENCES confessions (id) ON DELETE CASCADE,
                visitor TEXT NOT NULL,
                given_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                PRIMARY KEY (confession_id, visitor)
            )
        """)
        forget_old_hearts(cursor)


def forget_old_hearts(cursor):
    cursor.execute(
        "DELETE FROM heart_memory WHERE given_at <= now() - %s", (HEART_RETENTION,)
    )


def visitor_fingerprint():
    address = request.remote_addr or ""
    return hmac.digest(VISITOR_KEY, address.encode("ascii"), "sha256").hex()


def newest_confessions():
    with closing(database()) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT id, body, hearts FROM confessions ORDER BY posted_at DESC, id DESC")
        return cursor.fetchall()


def reserve_post(visitor):
    # Expire old entries and reserve a slot under the same lock for all threads.
    with post_lock:
        now = monotonic()
        while post_times and post_times[0][0] <= now - WINDOW_SECONDS:
            _, expired_visitor = post_times.popleft()
            posts_by_visitor[expired_visitor] -= 1
            if posts_by_visitor[expired_visitor] == 0:
                del posts_by_visitor[expired_visitor]

        if posts_by_visitor[visitor] >= POST_LIMIT:
            return False
        post_times.append((now, visitor))
        posts_by_visitor[visitor] += 1
        return True


def render_wall(error=None):
    return render_template(
        "wall.html", confessions=newest_confessions(), limit=CONFESSION_LIMIT, error=error
    )


@app.get("/")
def wall():
    return render_wall()


@app.errorhandler(400)
def invalid_confession(error):
    return render_wall(error.description), 400


@app.post("/confess")
def confess():
    try:
        body = request.form.get("body", "").strip()
    except RequestEntityTooLarge:
        abort(400, f"Keep your confession to {CONFESSION_LIMIT} characters or fewer.")

    if not 1 <= len(body) <= CONFESSION_LIMIT or "\x00" in body:
        abort(400, f"Enter between 1 and {CONFESSION_LIMIT} characters.")
    lowered_body = body.lower()
    if "http://" in lowered_body or "https://" in lowered_body:
        abort(400, "Remove web links from your confession before posting.")
    if not reserve_post(visitor_fingerprint()):
        return render_wall("Posting limit reached. Try again in a minute."), 429

    with closing(database()) as connection, connection, connection.cursor() as cursor:
        cursor.execute("INSERT INTO confessions (body) VALUES (%s)", (body,))

    return redirect(url_for("wall"), code=303)


@app.post("/heart/<confession_id>")
def give_heart(confession_id):
    if not CONFESSION_ID.fullmatch(confession_id) or not 1 <= int(confession_id) <= 2**31 - 1:
        abort(404)
    confession_id = int(confession_id)

    with closing(database()) as connection, connection, connection.cursor() as cursor:
        forget_old_hearts(cursor)
        cursor.execute(
            "SELECT id FROM confessions WHERE id = %s FOR NO KEY UPDATE", (confession_id,)
        )
        if cursor.fetchone() is None:
            abort(404)

        cursor.execute("""
            INSERT INTO heart_memory (confession_id, visitor) VALUES (%s, %s)
            ON CONFLICT (confession_id, visitor) DO NOTHING
        """, (confession_id, visitor_fingerprint()))
        if cursor.rowcount:
            cursor.execute(
                "UPDATE confessions SET hearts = hearts + 1 WHERE id = %s", (confession_id,)
            )

    return redirect(url_for("wall"), code=303)


class PrivateRequestHandler(WSGIRequestHandler):
    def log_request(self, code="-", size="-"):
        method = self.command if self.command in {"GET", "HEAD", "POST", "OPTIONS"} else "OTHER"
        path = getattr(self, "path", "").partition("?")[0]
        if path not in {"/", "/confess"} and not re.fullmatch(r"/heart/[0-9]{1,10}", path):
            path = "[unmatched]"
        sys.stderr.write(f"[{self.log_date_time_string()}] {method} {path} {code}\n")

    def log(self, type, message, *args):
        # Malformed requests can contain raw request text in Werkzeug's diagnostics.
        sys.stderr.write(f"[{self.log_date_time_string()}] HTTP request handling error\n")


if __name__ == "__main__":
    prepare_database()
    app.run(host="0.0.0.0", port=5000, debug=False, request_handler=PrivateRequestHandler)
