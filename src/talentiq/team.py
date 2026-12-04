"""Team details for generated documents (from 00_Project_Management/team.json). Pending fields stay visibly pending."""
import json
from .config import ROOT

PENDING = "background to be confirmed"


def load() -> dict:
    return json.loads((ROOT / "00_Project_Management/team.json").read_text(encoding="utf-8"))


def names() -> list[str]:
    return [m["name"] for m in load()["members"]]


def names_text() -> str:
    n = names()
    return ", ".join(n[:-1]) + " and " + n[-1]


def _label(m: dict) -> str:
    if not m["background_confirmed"]:
        return PENDING
    return m["background"] + (" (focus of project contributions)" if m.get("basis") == "contributions" else "")


def with_backgrounds() -> str:
    return "; ".join(f"{m['name']} ({_label(m)})" for m in load()["members"])


def motivation() -> str:
    confirmed = [m for m in load()["members"] if m["background_confirmed"]]
    pending = [m["name"] for m in load()["members"] if not m["background_confirmed"]]
    parts = "; ".join(f"{m['name']} brings {m['background']}, the focus of her technical contributions to TalentIQ" if m.get("basis") == "contributions"
                      else f"{m['name']} works in {m['background']}" for m in confirmed)
    text = (f"Employee attrition prediction is a commonly explored topic. We chose it deliberately because it brings together the professional "
            f"interests and technical perspectives of our team: {parts}")
    if pending:
        text += f"; {', '.join(pending)}'s professional perspective is to be confirmed"
    text += (". We wanted to combine these perspectives, strengthen our professional portfolios, and learn how data engineering, machine "
             "learning and AI can address practical workforce challenges.")
    return text
