import json
import re
from pathlib import Path

_DIR = Path(__file__).parent

_JSON_OUTPUT_SUBS = {"json_generation", "csv_to_json", "json_to_yaml"}
_ARRAY_OUTPUT_SUBS = {"csv_to_json"}
_YAML_OUTPUT_SUBS = {"yaml_generation"}
_XML_OUTPUT_SUBS = {"xml_generation"}
_CSV_HEADER_SUBS = {"csv_generation", "json_to_csv"}
_MD_HEADER_SUBS = {"markdown_table"}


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


def _check_path(obj, path):
    """Traverse a dot-path keyword into a nested JSON object.

    Handles: plain keys, key[N] (array index on dict value), [N] (top-level array index).
    """
    parts = re.split(r"\.(?![^\[]*\])", path)
    current = obj
    for part in parts:
        # Top-level array index: [N]
        m_top = re.match(r"^\[(\d+)\]$", part)
        if m_top:
            idx = int(m_top.group(1))
            if not isinstance(current, list) or idx >= len(current):
                return False
            current = current[idx]
            continue
        # Dict key with inline array index: key[N]
        m_idx = re.match(r"^(\w+)\[(\d+)\]$", part)
        if m_idx:
            key, idx = m_idx.group(1), int(m_idx.group(2))
            if not isinstance(current, dict) or key not in current:
                return False
            lst = current[key]
            if not isinstance(lst, list) or idx >= len(lst):
                return False
            current = lst[idx]
            continue
        # Plain dict key
        if not isinstance(current, dict) or part not in current:
            return False
        current = current[part]
    return True


def grade(output, expected, sub_type=None):
    if sub_type == "whitespace":
        nums = re.findall(r"\d+", output.replace(",", ""))
        if not nums:
            return False
        return int(nums[-1]) == int(expected.strip())

    try:
        keywords = json.loads(expected.strip())
    except Exception:
        return output.strip().lower() == expected.strip().lower()

    if sub_type in _JSON_OUTPUT_SUBS:
        try:
            parsed = json.loads(output.strip())
            return all(_check_path(parsed, kw) for kw in keywords)
        except Exception:
            return False

    if sub_type in _YAML_OUTPUT_SUBS:
        try:
            import yaml as _yaml
            parsed = _yaml.safe_load(output)
            return all(_check_path(parsed, kw) for kw in keywords)
        except Exception:
            # Fallback: check top-level key names appear literally in text
            return all(kw.split(".")[0] in output for kw in keywords)

    if sub_type in _XML_OUTPUT_SUBS:
        # Check tag names and attribute names appear in the XML text
        return all(kw.lower() in output.lower() for kw in keywords)

    if sub_type in _CSV_HEADER_SUBS:
        first_line = output.strip().split("\n")[0].lower()
        return all(kw.lower() in first_line for kw in keywords)

    if sub_type in _MD_HEADER_SUBS:
        for line in output.split("\n"):
            if "|" in line:
                return all(kw.lower() in line.lower() for kw in keywords)
        return False

    return output.strip().lower() == expected.strip().lower()
