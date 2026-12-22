"""Audit recorded LLM benchmark results and validate structured support tickets offline."""
import argparse
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
CATEGORIES = frozenset(("card_problem", "transfer", "top_up", "pin_and_identity", "fees"))
URGENCIES = frozenset(("low", "medium", "high"))
EXPECTED_KEYS = {"category", "summary", "urgency"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def parse_json(text):
    try:
        return True, json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except (ValueError, TypeError):
        return False, None


def strip_json_fence(text):
    match = re.fullmatch(r"\s*```(?:json)?\s*\n(.*?)\n```\s*", text, flags=re.I | re.S)
    return match.group(1).strip() if match else text.strip()


def validate_ticket(text, expected_category=None):
    raw_ok, _ = parse_json(text)
    cleaned_ok, data = parse_json(strip_json_fence(text))
    keys_match = cleaned_ok and isinstance(data, dict) and set(data) == EXPECTED_KEYS
    allowed = (keys_match and isinstance(data["category"], str) and data["category"] in CATEGORIES
               and isinstance(data["urgency"], str) and data["urgency"] in URGENCIES)
    summary_ok = keys_match and isinstance(data["summary"], str) and bool(data["summary"].strip())
    schema_ok = allowed and summary_ok
    category_match = None if expected_category is None else bool(schema_ok and data["category"] == expected_category)
    return {"raw_json_valid": raw_ok, "cleaned_json_valid": cleaned_ok,
            "exact_keys": bool(keys_match), "allowed_values": bool(allowed),
            "nonempty_summary": bool(summary_ok), "schema_valid": bool(schema_ok),
            "category_matches_reference": category_match}


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def audit_tickets(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if not isinstance(record.get("response"), str):
            raise ValueError("Every ticket record requires a string response.")
        reference = record.get("expected_category")
        if reference is not None and reference not in CATEGORIES:
            raise ValueError("Unexpected reference category.")
        rows.append({"id": record.get("id", str(len(rows) + 1)),
                     **validate_ticket(record["response"], reference)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tickets", type=Path, default=ROOT / "records" / "recorded_ticket.jsonl",
                        help="Optional JSONL file of model responses and expected categories")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from collections import Counter
    args.output.mkdir(parents=True, exist_ok=True)
    intent = read_csv(ROOT / "records" / "intent_results.csv")
    math = read_csv(ROOT / "records" / "math_results.csv")
    policy = read_csv(ROOT / "records" / "recorded_policy_audit.csv")
    original_checks = read_csv(ROOT / "records" / "ticket_checks.csv")
    for row in intent:
        if abs(int(row["correct"])/int(row["total"]) - float(row["accuracy_rounded"])) > .001:
            raise ValueError("Recorded intent accuracy is inconsistent with counts.")
    tickets = audit_tickets(args.tickets)
    write_csv(args.output / "ticket_validation.csv", tickets)
    summary = []
    for mode in ("off", "on"):
        group = [row for row in policy if row["abstention_rule"] == mode]
        status_counts = Counter(row["review_outcome"] for row in group)
        summary.append({"abstention_rule": mode, "cases": len(group),
                        "correct_answerable": status_counts["correct"],
                        "incorrect_answerable": status_counts["incorrect"],
                        "grounded_uncertainty": status_counts["grounded_uncertainty"],
                        "explicit_abstentions": status_counts["abstained"],
                        "unsupported_claims": status_counts["unsupported_claim"]})
    write_csv(args.output / "policy_summary.csv", summary)
    report = {"source": "Recorded coursework benchmark; no live inference",
              "intent_prompt_results": intent, "math_prompt_results": math,
              "recorded_ticket_checks": original_checks, "policy_review": summary,
              "audited_ticket_count": len(tickets),
              "valid_schema_count": sum(row["schema_valid"] for row in tickets),
              "known_reference_count": sum(row["category_matches_reference"] is not None for row in tickets),
              "matching_category_count": sum(row["category_matches_reference"] is True for row in tickets)}
    (args.output / "audit_summary.json").write_text(json.dumps(report, indent=2) + "\n")
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    names = [r["method"] for r in intent]
    values = [100*int(r["correct"])/int(r["total"]) for r in intent]
    bars = ax.barh(names, values, color=["#345f87", "#879caa", "#76334c"])
    ax.invert_yaxis()
    ax.set(xlim=(0, 105), xlabel="Accuracy (%)", title="BANKING77 | recorded prompt comparison (30 messages)")
    for bar, val, row in zip(bars, values, intent):
        ax.text(val - 2, bar.get_y()+bar.get_height()/2, f"{row['correct']}/30", ha="right", va="center", color="white", weight="bold")
    fig.tight_layout()
    fig.savefig(args.output / "intent_accuracy.png", dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    vals = [int(r["correct"]) for r in math]
    labels = ["Zero-shot", "Few-shot"]
    axes[0].bar(labels, vals, color=["#345f87", "#76334c"])
    axes[0].set(ylim=(0,5), ylabel="Correct answers out of 5", title="Recorded math answers")
    axes[1].bar(labels, [int(r["reply_tokens"]) for r in math], color=["#345f87", "#76334c"])
    axes[1].set(ylabel="Total reply tokens", title="Recorded response length")
    fig.tight_layout()
    fig.savefig(args.output / "math_tradeoff.png", dpi=180)
    plt.close(fig)
    print(json.dumps(report, indent=2))
    print(f"Complete. Offline audit saved to {args.output}", flush=True)


if __name__ == "__main__":
    main()
