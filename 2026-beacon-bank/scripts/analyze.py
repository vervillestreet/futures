"""Put OSFI's published targets on the calendar for Beacon.

Reads data/inputs.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
"""
from datetime import date, timedelta
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "inputs.json"
RESULTS = ROOT / "data" / "results.json"


def add_months(day, months):
    years, month = divmod(day.month - 1 + months, 12)
    return day.replace(year=day.year + years, month=month + 1)


def months_between(start, end):
    return round((end - start).days / 30.4375, 1)


def analyze(data):
    """Earliest dates: a complete application right after the last notice, and no time at the Minister's step."""
    notice, target = data["beacon"], data["targets"]
    last_notice = date.fromisoformat(notice["first_notice"]) + timedelta(weeks=notice["weekly_notices"] - 1)
    decision = add_months(last_notice, target["phase_2_months"])
    opening = add_months(decision, target["phase_3_months"])
    questrade = data["earlier_applicants"][0]
    return {
        "last_notice": last_notice.isoformat(),
        "objections_close": (last_notice + timedelta(days=target["objection_days"])).isoformat(),
        "phase_2_ends": decision.isoformat(),
        "earliest_opening": opening.isoformat(),
        "months_from_framework": months_between(date.fromisoformat(data["framework_opened"]), opening),
        "months_from_report": months_between(date.fromisoformat(data["as_of"]), opening),
        "questrade_last_stage_months": months_between(
            date.fromisoformat(questrade["stage"]), date.fromisoformat(questrade["end"])),
    }


if __name__ == "__main__":
    RESULTS.write_text(json.dumps(analyze(json.loads(DATA.read_text())), indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {RESULTS.relative_to(ROOT)}")
