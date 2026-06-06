import json
import re
from pathlib import Path

try:
    import tomllib as _tomllib
except ImportError:
    try:
        import tomli as _tomllib
    except ImportError:
        _tomllib = None

_DIR = Path(__file__).parent

_JSON_OBJ_SUBS = {"yaml_to_json"}
_YAML_SUBS = {"csv_to_yaml", "json_to_yaml_v2"}
_XML_SUBS = {"json_to_xml", "yaml_to_xml", "text_to_svg"}
_TOML_SUBS = {"text_to_toml"}
_CSV_SUBS = {"yaml_to_csv"}
_JSON_ARR_SUBS = {"xml_to_json"}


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
    parts = re.split(r"\.(?![^\[]*\])", path)
    current = obj
    for part in parts:
        m_top = re.match(r"^\[(\d+)\]$", part)
        if m_top:
            idx = int(m_top.group(1))
            if not isinstance(current, list) or idx >= len(current):
                return False
            current = current[idx]
            continue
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
        if not isinstance(current, dict) or part not in current:
            return False
        current = current[part]
    return True


def grade(output, expected, sub_type=None):
    try:
        keywords = json.loads(expected.strip())
    except Exception:
        return output.strip().lower() == expected.strip().lower()

    if sub_type in _JSON_OBJ_SUBS:
        try:
            parsed = json.loads(output.strip())
            return all(_check_path(parsed, kw) for kw in keywords)
        except Exception:
            return False

    if sub_type in _JSON_ARR_SUBS:
        try:
            parsed = json.loads(output.strip())
            return all(_check_path(parsed, kw) for kw in keywords)
        except Exception:
            return False

    if sub_type in _YAML_SUBS:
        try:
            import yaml as _yaml
            parsed = _yaml.safe_load(output)
            return all(_check_path(parsed, kw) for kw in keywords)
        except Exception:
            return all(kw.split(".")[0] in output for kw in keywords)

    if sub_type in _TOML_SUBS:
        if _tomllib is not None:
            try:
                parsed = _tomllib.loads(output.strip())
                return all(_check_path(parsed, kw) for kw in keywords)
            except Exception:
                return False
        return all(kw.lower() in output.lower() for kw in keywords)

    if sub_type in _XML_SUBS:
        try:
            import xml.etree.ElementTree as ET
            ET.fromstring(output.strip())
        except Exception:
            return False
        return all(kw.lower() in output.lower() for kw in keywords)

    if sub_type in _CSV_SUBS:
        first_line = output.strip().split("\n")[0].lower()
        return all(kw.lower() in first_line for kw in keywords)

    return all(kw.lower() in output.lower() for kw in keywords)
