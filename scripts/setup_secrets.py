"""Prepare private local secrets and apply the configured password to an existing DB."""

import argparse
import base64
import fcntl
import json
import os
from pathlib import Path
import secrets
import subprocess


ROOT = Path(__file__).resolve().parents[1]
SECRET_NAMES = (
    "COMMENT_KEY_B64",
    "EXPORT_HMAC_KEY_B64",
    "JWT_SECRET",
    "SECRET_KEY",
    "POSTGRES_PASSWORD",
)


def prepare_env():
    fd = os.open(ROOT / ".env", os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a+") as env_file:
        fcntl.flock(env_file, fcntl.LOCK_EX)
        os.fchmod(env_file.fileno(), 0o600)
        env_file.seek(0)
        existing = env_file.read()
        values = {}
        for line in existing.splitlines():
            name, separator, value = line.partition("=")
            if separator and name.strip() in SECRET_NAMES:
                values[name.strip()] = value.strip()

        additions = []
        for name in SECRET_NAMES:
            if not values.get(name):
                values[name] = base64.b64encode(secrets.token_bytes(32)).decode("ascii")
                additions.append(f"{name}={values[name]}\n")
        if additions:
            if existing and not existing.endswith("\n"):
                additions.insert(0, "\n")
            env_file.write("".join(additions))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply-db-password", action="store_true",
                        help="set the running PostgreSQL role password from .env")
    parser.add_argument("--project-name", help="Compose project for the running database")
    args = parser.parse_args()
    prepare_env()
    print("Local .env ready (mode 0600). Existing secrets preserved.", flush=True)
    if args.apply_db_password:
        compose = ["docker", "compose"]
        if args.project_name:
            compose.extend(["--project-name", args.project_name])
        config = subprocess.check_output([*compose, "config", "--format", "json"],
                                         cwd=ROOT, text=True)
        password = json.loads(config)["services"]["db"]["environment"]["POSTGRES_PASSWORD"]
        if "\n" in password or "\r" in password:
            parser.error("POSTGRES_PASSWORD must be a single line")
        # psql hashes the password client-side and reads it through stdin.
        subprocess.run(
            [*compose, "exec", "-T", "--user", "postgres", "db", "psql", "-X",
             "--set=ON_ERROR_STOP=1", "--username=notesapp", "--dbname=notesapp",
             "--command=\\password notesapp"],
            input=f"{password}\n{password}\n", text=True, cwd=ROOT, check=True,
        )
        print("PostgreSQL role password updated.")


if __name__ == "__main__":
    main()
