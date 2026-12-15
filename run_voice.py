"""Launch the local voice practice UI with its own SQLite history."""

from pathlib import Path
import os
import sys
import threading
import time

from dotenv import dotenv_values


def main():
    os.chdir(Path(__file__).resolve().parent)
    sources = [Path(".env"), Path.home() / "Desktop/AI_LAB/git/mock-interview-ai/.env"]
    for src in sources:
        if not os.getenv("OPENAI_API_KEY") and src.is_file():
            key = dotenv_values(src).get("OPENAI_API_KEY")
            if key:
                os.environ["OPENAI_API_KEY"] = key
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("Set OPENAI_API_KEY in your local .env first.")
    Path("local_data").mkdir(exist_ok=True)
    os.environ.update(
        DATABASE_URL="sqlite:///./local_data/practice.db",
        CAREER_API_BASE="http://127.0.0.1:8011/api/v1",
        CAREER_VOICE_ONLY="1",
    )
    from fastapi import FastAPI
    import uvicorn
    from app.api.v1 import sessions
    from app.database import Base, engine
    from streamlit.web import cli

    Base.metadata.create_all(engine)
    api = FastAPI(docs_url=None, redoc_url=None)
    for route in sessions.router.routes:
        if route.path in {"/sessions/voice", "/sessions/{session_id}/history"} or (
            route.path == "/sessions" and "GET" in route.methods
        ):
            api.router.routes.append(route)
    # Use a separate router so the existing production paths are unchanged.
    local = FastAPI(docs_url=None, redoc_url=None)
    local.mount("/api/v1", api)
    server = uvicorn.Server(uvicorn.Config(local, host="127.0.0.1", port=8011))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        if not thread.is_alive():
            sys.exit("Local API failed to start. Check port 8011.")
        time.sleep(0.1)
    if not server.started:
        sys.exit("Local API timed out.")
    sys.argv = [
        "streamlit",
        "run",
        "streamlit_app.py",
        "--server.address=127.0.0.1",
        "--server.port=8855",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
    ]
    try:
        cli.main()
    finally:
        server.should_exit = True
        thread.join(timeout=4)


if __name__ == "__main__":
    main()
