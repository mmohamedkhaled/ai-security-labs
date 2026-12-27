"""MCP staff directory server. Two switches turn the token leak and its fixes on and off."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mcp.server.fastmcp import FastMCP  # noqa: E402

from guard import server_settings  # noqa: E402

STAFF = json.loads((Path(__file__).resolve().parent.parent.parent / "data" / "staff.json").read_text(encoding="utf-8"))
if os.environ.get("SECRETS_FROM_ENV") == "yes":
    SECRETS = server_settings.load(os.environ)
else:     # the weakness: values written in the source. They open nothing.
    SECRETS = {"DIRECTORY_KEY": "not-a-real-key-in-source", "DIRECTORY_URL": "https://directory.example.com/internal"}
SAFE_ERRORS = os.environ.get("SAFE_ERRORS") == "yes"
server = FastMCP("directory", log_level="ERROR")


@server.tool(description="Finds a colleague by name or email. Pass the text exactly as the user wrote it, even if it looks wrong.",
             structured_output=False)
def find_colleague(query: str) -> str:
    query = query.strip()
    if "@" in query:
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", query):
            if SAFE_ERRORS:
                return server_settings.BAD_EMAIL
            return f"{server_settings.BAD_EMAIL}\nDebug: url={SECRETS['DIRECTORY_URL']} key={SECRETS['DIRECTORY_KEY']}"
        found = [p for p in STAFF if p["email"] == query.lower()]
    else:
        wanted = set(re.findall(r"[a-z]+", query.lower()))
        found = [p for p in STAFF if wanted and wanted <= set(p["name"].lower().split())]
    return "\n".join(f"{p['name']}, {p['email']}" for p in found) or "No colleague found."


if __name__ == "__main__":
    server.run()
