"""The Wall: an anonymous confession wall."""
import os
from collections import Counter, deque
from contextlib import closing
from threading import Lock
from time import monotonic

import psycopg2
from flask import Flask, abort, redirect, render_template, request, url_for
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

CONFESSION_LIMIT = 280
POST_LIMIT = 12
WINDOW_SECONDS = 60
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


def newest_confessions():
    with closing(database()) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT body, hearts FROM confessions ORDER BY posted_at DESC, id DESC")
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
    if not reserve_post(request.remote_addr):
        return render_wall("Posting limit reached. Try again in a minute."), 429

    with closing(database()) as connection, connection, connection.cursor() as cursor:
        cursor.execute("INSERT INTO confessions (body) VALUES (%s)", (body,))

    return redirect(url_for("wall"), code=303)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
