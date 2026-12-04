#!/bin/sh
# Run the public-test cleanup queue.  The OAuth token is read from an env file
# outside the repository so it never lands in git or the launchd plist.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
ENV_FILE="${YUGONG_ENV_FILE:-$HOME/.config/yugong/oauth.env}"
if [ -f "$ENV_FILE" ]; then
  . "$ENV_FILE"
fi

export YUGONG_SETTINGS="$ROOT/profiles/cleanup.toml"
cd "$ROOT"
exec .venv/bin/python main.py
