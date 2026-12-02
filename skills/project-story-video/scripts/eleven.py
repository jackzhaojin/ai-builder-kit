#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Shared ElevenLabs helpers for vo.py and music.py.

The key is read from ELEVENLABS_API_KEY in the environment, else from a .env file in the film folder or in one of
the four folders above it. It is never printed.

  python3 eleven.py [--film DIR]       says where the key was found, and makes no call
"""
import json, os, pathlib, sys, urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

NAME = "ELEVENLABS_API_KEY"


def find_key(here=None):
    """(the key, where it was found), or (None, None)."""
    if os.environ.get(NAME):
        return os.environ[NAME], "the environment"
    here = here or film.film_dir()
    for folder in [here, *list(here.parents)[:4]]:
        env = folder / ".env"
        if not env.is_file():
            continue
        for l in env.read_text().splitlines():
            l = l.strip()
            if l.startswith("export "):
                l = l[7:].lstrip()
            if l.startswith(NAME + "="):
                value = l.split("=", 1)[1].strip().strip("\"'")
                if value:
                    return value, str(env)
    return None, None


def api_key(here=None):
    key, _ = find_key(here)
    return key or sys.exit(f"Set {NAME} in the environment, or in a .env file in the film folder or one of the four folders above it.")


def post(path, body, raw=False, timeout=300, here=None):
    req = urllib.request.Request(
        "https://api.elevenlabs.io" + path, data=json.dumps(body).encode(),
        headers={"xi-api-key": api_key(here), "Content-Type": "application/json", "User-Agent": "story-video-scripts/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if raw else json.loads(data)


if __name__ == "__main__":
    _, where = find_key()
    print(f"{NAME}: found in {where}" if where else f"{NAME}: not found")
