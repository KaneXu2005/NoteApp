"""The Wall: an anonymous confession wall. Day 0: one page, read only."""
import os
from contextlib import closing

import psycopg2
from flask import Flask, render_template

app = Flask(__name__)


def database():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def newest_confessions():
    with closing(database()) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT body, hearts FROM confessions ORDER BY posted_at DESC")
        return cursor.fetchall()


@app.route("/")
def wall():
    return render_template("wall.html", confessions=newest_confessions())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
