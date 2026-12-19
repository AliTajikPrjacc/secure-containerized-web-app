import os

import redis
from flask import Flask, render_template

app = Flask(__name__)


def read_secret(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read().strip()
    except OSError:
        return None


app_secret = read_secret("/run/secrets/app_secret")
if app_secret:
    app.secret_key = app_secret
elif os.getenv("REQUIRE_APP_SECRET") == "true":
    # Fail closed in Docker: never run with a missing application secret.
    raise RuntimeError("Required application secret is unavailable")
else:
    # Local development only.
    app.secret_key = os.urandom(32)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    password=read_secret("/run/secrets/redis_password"),
    decode_responses=True,
)


@app.route("/health")
def health():
    try:
        redis_client.ping()
        return {"status": "healthy", "redis": "connected"}, 200
    except Exception:
        return {"status": "unhealthy", "redis": "disconnected"}, 503


@app.route("/")
def home():
    visits = redis_client.incr("visits")
    return render_template("index.html", visits=visits)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
