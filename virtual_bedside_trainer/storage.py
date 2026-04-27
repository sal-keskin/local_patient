import json
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
import streamlit as st

SESSIONS_DIR = "sessions"

def init_storage():
    """Ensure the sessions directory exists."""
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    # create a .gitkeep to ensure folder is tracked if pushed to git
    with open(os.path.join(SESSIONS_DIR, ".gitkeep"), "w") as f:
        pass

def generate_session_id() -> str:
    return str(uuid.uuid4())

def get_session_filename(session_id: str, case_id: str, started_at: str, is_report: bool = False) -> str:
    """Generates the filename for a session."""
    # format: YYYYMMDD_HHMMSS_caseid_sessionid.json
    dt = datetime.fromisoformat(started_at)
    date_str = dt.strftime("%Y%m%d_%H%M%S")
    ext = ".md" if is_report else ".json"
    suffix = "_report" if is_report else ""
    return os.path.join(SESSIONS_DIR, f"{date_str}_{case_id}_{session_id}{suffix}{ext}")

def save_session(session_data: Dict[str, Any]):
    """Saves the session state to a local JSON file."""
    if not st.session_state.get("auto_save_enabled", True):
        return

    session_id = session_data.get("session_id")
    case_id = session_data.get("case_id")
    started_at = session_data.get("started_at")

    if not session_id or not case_id or not started_at:
        print("Cannot save session: missing ID, case_id, or started_at")
        return

    session_data["updated_at"] = datetime.now().isoformat()
    filename = get_session_filename(session_id, case_id, started_at)

    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=4)
    except Exception as e:
        print(f"Error saving session: {e}")

def save_final_report_md(session_data: Dict[str, Any], report_content: str):
    """Saves the final report as a Markdown file."""
    if not st.session_state.get("auto_save_enabled", True):
        return

    session_id = session_data.get("session_id")
    case_id = session_data.get("case_id")
    started_at = session_data.get("started_at")

    if not session_id or not case_id or not started_at:
        return

    filename = get_session_filename(session_id, case_id, started_at, is_report=True)

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report_content)
    except Exception as e:
        print(f"Error saving final report: {e}")

def list_sessions() -> List[Dict[str, Any]]:
    """Lists all saved sessions."""
    init_storage()
    sessions_list = []

    for filename in os.listdir(SESSIONS_DIR):
        if filename.endswith(".json") and not filename.endswith("_report.json"):
            filepath = os.path.join(SESSIONS_DIR, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)

                    # Extract summary info
                    summary = {
                        "filename": filename,
                        "filepath": filepath,
                        "session_id": data.get("session_id"),
                        "case_id": data.get("case_id"),
                        "case_title": data.get("case_info", {}).get("title", "Unknown Case"),
                        "started_at": data.get("started_at"),
                        "updated_at": data.get("updated_at"),
                        "stage": data.get("stage", "unknown"),
                        "turns": len(data.get("transcript", [])) // 2,
                        "score": data.get("final_report", {}).get("final_score_percent", None)
                    }
                    sessions_list.append(summary)
            except Exception as e:
                print(f"Error loading session {filename}: {e}")

    # Sort by started_at descending
    sessions_list.sort(key=lambda x: x.get("started_at", ""), reverse=True)
    return sessions_list

def load_session(filepath: str) -> Optional[Dict[str, Any]]:
    """Loads a full session from a file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading session: {e}")
        return None

def delete_session(filepath: str):
    """Deletes a session file and its corresponding report if it exists."""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)

        # Try to remove corresponding report
        report_filepath = filepath.replace(".json", "_report.md")
        if os.path.exists(report_filepath):
            os.remove(report_filepath)

    except Exception as e:
        print(f"Error deleting session: {e}")
