"""Canadian and American support per quantum company, in Canadian dollars.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def analyze(inputs):
    fx = inputs["exchange_rate"]["cad_per_usd"]
    canada = inputs["canada_cad_m"]
    darpa = inputs["darpa_usd_m"]
    phase_two = canada["phase_two_total"] / canada["companies"]
    stage_c = darpa["stage_c"] * fx
    canada_path = canada["phase_one_per_company"] + phase_two
    darpa_path = (darpa["stage_a"] + darpa["stage_b"] + darpa["stage_c"]) * fx
    return {
        "phase_two_average_per_company_cad_m": phase_two,
        "phase_two_if_one_company_drops_out_cad_m": round(canada["phase_two_total"] / (canada["companies"] - 1), 0),
        "stage_a_cad_m": round(darpa["stage_a"] * fx, 1),
        "stage_b_cad_m": round(darpa["stage_b"] * fx, 1),
        "stage_c_cad_m": round(stage_c, 0),
        "stage_c_to_phase_two": round(stage_c / phase_two, 1),
        "canada_both_phases_cad_m": canada_path,
        "darpa_all_stages_cad_m": round(darpa_path, 0),
        "diraq_first_award_cad_m": round(inputs["diraq_first_award_usd_m"]["value"] * fx, 0),
        "phase_two_total_to_xanadu_factory": round(canada["phase_two_total"] / inputs["xanadu_factory_cad_m"]["value"], 2),
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
