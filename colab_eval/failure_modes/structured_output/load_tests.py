import json
from pathlib import Path

_DIR = Path(__file__).parent

_HTML_SUBS = {"html_generation", "html_conversion"}
_ANGULAR_SUBS = {"angular_template"}


def load_tests():
    shots = json.loads((_DIR / "shots.json").read_text())
    tests = []
    for p in sorted((_DIR / "prompts").glob("*.json")):
        t = json.loads(p.read_text())
        sub = t.get("sub_type", "")
        t["shots"] = shots.get(sub, {}).get("shots", [])
        tests.append(t)
    return tests


def build_prompt(test, n_shots=None):
    _shots = test["shots"][:n_shots] if n_shots is not None else test["shots"]
    lines = [f"Q: {s['q']}\nA: {s['a']}" for s in _shots]
    lines.append(f"Q: {test['query']}\nA:")
    return "\n\n".join(lines)


def grade(output, expected, sub_type=None):
    try:
        keywords = json.loads(expected.strip())
    except Exception:
        return output.strip().lower() == expected.strip().lower()
    return all(kw.lower() in output.lower() for kw in keywords)
