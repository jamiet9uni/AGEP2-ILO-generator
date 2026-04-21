import argparse
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from repair_generic_quizzes import ROOT, make_quiz

DOC_PATH = Path(r"D:\Dnd\ILOs\ILOs agep 2.docx")
SUPPLEMENT_PATH = ROOT / "manual-ilos.txt"
TARGET_BANK_PATH = ROOT / "ilo-quiz-bank-targeted.json"
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

VERB_PREFIXES = [
    "Apply", "Appreciate", "Briefly describe", "Briefly explain", "Briefly state",
    "Be able to list", "Choose", "Compare", "Compare and contrast", "Complete",
    "Create", "Define", "Demonstrate", "Describe", "Discuss", "Explain",
    "Identify", "List", "Manipulate", "Name", "On a", "Outline", "Palpate",
    "Place", "Provide", "Recognise", "Select", "State", "Summarise", "Use",
    "With reference to",
]


def normalize_content_type(value: str) -> str:
    text = re.sub(r"\s+", " ", value or "").strip().lower()
    mapping = {
        "lecture": "Lecture",
        "practical": "Practical",
        "cbl": "CBL",
        "ccbl": "CCBL",
        "coursework": "Coursework",
        "seminar": "Seminar",
        "flipped classroom": "Flipped Classroom",
    }
    return mapping.get(text, "Unknown")


def clean_ilo_text(text: str) -> str:
    value = text or ""
    value = re.sub(r"^[^\w]+", "", value, flags=re.UNICODE)
    value = re.sub(r"^\d+\s*[-.)]\s*", "", value)
    value = re.sub(r"^[A-Za-z]\)\s*", "", value)
    value = re.sub(r"^[A-Za-z]\.\s*", "", value)
    value = re.sub(r"^\(\w+\)\s*", "", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def is_url_line(text: str) -> bool:
    return bool(re.match(r"^https?://", (text or "").strip()))


def is_known_content_type(text: str) -> bool:
    return normalize_content_type(text) != "Unknown"


def is_ilo_line(text: str) -> bool:
    value = clean_ilo_text(text)
    if not value:
        return False
    return any(value.lower().startswith(prefix.lower() + " ") for prefix in VERB_PREFIXES)


def is_subpoint_line(text: str) -> bool:
    return bool(re.match(r"^[A-Za-z][\).]\s+", (text or "").strip()))


def get_session_fallback_title(content_type: str) -> str:
    if content_type == "CCBL":
        return "Clinical Reasoning Case"
    if content_type == "CBL":
        return "Case-Based Learning Case"
    return f"{content_type} Session"


def read_docx_lines(path: Path) -> list[str]:
    lines: list[str] = []
    with zipfile.ZipFile(path) as archive:
        xml_text = archive.read("word/document.xml")
    xml = ET.fromstring(xml_text)
    for paragraph in xml.findall(f".//{W_NS}body//{W_NS}p"):
        parts: list[str] = []
        for node in paragraph.iter():
            if node.tag == f"{W_NS}t" and node.text:
                parts.append(node.text)
            elif node.tag in {f"{W_NS}tab", f"{W_NS}br"}:
                parts.append(" ")
        text = re.sub(r"\s+", " ", "".join(parts).replace("\xa0", " ")).strip()
        if text:
            lines.append(text)
    return lines


def read_text_lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def parse_sessions(lines: list[str]) -> list[dict]:
    sessions: list[dict] = []
    current_week = "Unassigned"
    i = 0
    while i < len(lines):
        line = lines[i]
        week_match = re.match(r"^Week\s+(.+?):?$", line)
        if week_match:
            current_week = f"Week {week_match.group(1).rstrip(':')}"
            i += 1
            continue
        if is_url_line(line):
            link = line
            raw_content_type = lines[i + 1] if i + 1 < len(lines) else ""
            raw_title = lines[i + 2] if i + 2 < len(lines) else ""
            content_type = normalize_content_type(raw_content_type)
            title = clean_ilo_text(raw_title) if raw_title else ""
            if content_type == "Unknown" and is_known_content_type(raw_title):
                content_type = normalize_content_type(raw_title)
                title = clean_ilo_text(raw_content_type)
            elif content_type == "Unknown" and is_ilo_line(raw_title):
                content_type = "Lecture"
                title = clean_ilo_text(raw_content_type)
            elif content_type == "Unknown":
                content_type = "Lecture"
            if is_url_line(raw_title):
                if "/outline/scorm/launchFrame" in link and "/outline/edit/document/" in raw_title:
                    link = raw_title.strip()
                title = ""
            if not title:
                title = get_session_fallback_title(content_type)
            cursor = i + 3
            ilos: list[str] = []
            while cursor < len(lines) and not is_url_line(lines[cursor]) and not re.match(r"^Week\s+", lines[cursor]):
                raw_line = lines[cursor]
                clean = clean_ilo_text(raw_line)
                if clean:
                    is_continuation = bool(ilos) and (is_subpoint_line(raw_line) or not is_ilo_line(raw_line))
                    if is_continuation:
                        ilos[-1] = ilos[-1].rstrip(".") + "; " + clean
                    else:
                        ilos.append(clean)
                cursor += 1
            sessions.append(
                {
                    "week": current_week,
                    "link": link,
                    "contentType": content_type,
                    "title": title,
                    "ilos": ilos,
                }
            )
            i = cursor
            continue
        i += 1
    return sessions


def quiz_key(entry: dict) -> tuple[str, str, str, str]:
    def norm(value: str) -> str:
        return re.sub(r"\s+", " ", value or "").strip().lower()
    return (
        norm(entry.get("week", "")),
        norm(entry.get("contentType", "")),
        norm(entry.get("title", "")),
        norm(entry.get("ilo", "")),
    )


def load_target_bank(path: Path) -> list[dict]:
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        return []
    return json.loads(raw)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", action="append", default=[], help="Exact session title to refresh. Repeatable.")
    parser.add_argument("--content-type", action="append", default=[], help="Canonical content type to refresh. Repeatable.")
    parser.add_argument("--include-url-title-fallback", action="store_true", help="Include sessions whose source title line was a URL and is now normalised.")
    args = parser.parse_args()

    selected_titles = {item.strip() for item in args.title if item.strip()}
    selected_types = {normalize_content_type(item) for item in args.content_type if item.strip()}
    include_url_fallback = args.include_url_title_fallback
    if not selected_titles and not selected_types and not include_url_fallback:
        raise SystemExit("Provide --title, --content-type, and/or --include-url-title-fallback.")

    lines = read_docx_lines(DOC_PATH) + read_text_lines(SUPPLEMENT_PATH)
    sessions = parse_sessions(lines)

    selected_entries: list[dict] = []
    for session in sessions:
        source_is_url_title_case = session["title"] == "Clinical Reasoning Case" and session["contentType"] == "CCBL"
        matches_title = bool(selected_titles) and session["title"] in selected_titles
        matches_type = bool(selected_types) and session["contentType"] in selected_types
        matches_fallback = include_url_fallback and source_is_url_title_case
        if not (matches_title or matches_type or matches_fallback):
            continue

        for ilo in session["ilos"]:
            entry = {
                "week": session["week"],
                "contentType": session["contentType"],
                "title": session["title"],
                "ilo": ilo,
            }
            entry["quiz"] = make_quiz(entry)
            selected_entries.append(entry)

    if not selected_entries:
        raise SystemExit("No matching sessions found in the current source material.")

    existing = load_target_bank(TARGET_BANK_PATH)
    merged: dict[tuple[str, str, str, str], dict] = {quiz_key(entry): entry for entry in existing}
    for entry in selected_entries:
        merged[quiz_key(entry)] = entry

    ordered = sorted(
        merged.values(),
        key=lambda entry: (
            entry.get("week", ""),
            entry.get("contentType", ""),
            entry.get("title", ""),
            entry.get("ilo", ""),
        ),
    )
    TARGET_BANK_PATH.write_text(json.dumps(ordered, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    print(f"Wrote {len(selected_entries)} refreshed entries to {TARGET_BANK_PATH.name}. Total targeted entries: {len(ordered)}")


if __name__ == "__main__":
    main()
