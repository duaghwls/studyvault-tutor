#!/usr/bin/env python3
"""Manage the canonical quiz log and its derived Obsidian dashboard."""

import argparse
from contextlib import contextmanager
from datetime import date
import hashlib
from html import escape
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from urllib.parse import quote


STATE_FILE = Path("_studyvault/progress.json")
DASHBOARD_FILE = Path("00-Dashboard/Learning-Progress.md")
CONCEPT_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MODES = {"diagnostic", "drill", "section", "hard-review"}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_nonfinite(value):
    raise ValueError(f"Invalid JSON literal: {value}")


def read_json(path):
    with path.open(encoding="utf-8-sig") as handle:
        return json.load(handle, object_pairs_hook=unique_keys, parse_constant=reject_nonfinite)


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def validate_round(record, concepts):
    if not isinstance(record, dict) or set(record) != {"round_id", "date", "mode", "entries"}:
        raise ValueError("Each round requires round_id, date, mode and entries")
    if not nonblank(record["round_id"]):
        raise ValueError("round_id must be a nonempty string")
    day = record["date"]
    if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
        raise ValueError("Round date must use YYYY-MM-DD")
    mode = record["mode"]
    if not isinstance(mode, str) or mode not in MODES:
        raise ValueError(f"Invalid round mode: {mode!r}")
    if not isinstance(record["entries"], list) or len(record["entries"]) != 4:
        raise ValueError("A graded round must contain exactly four entries")
    for entry in record["entries"]:
        if not isinstance(entry, dict) or not set(entry) <= {"concept_id", "correct", "error"}:
            raise ValueError("Invalid round entry")
        concept_id = entry.get("concept_id")
        if not isinstance(concept_id, str) or concept_id not in concepts:
            raise ValueError(f"Unknown concept: {concept_id!r}")
        if type(entry.get("correct")) is not bool:
            raise ValueError("correct must be a JSON boolean")
        if "error" in entry and (entry["correct"] or not nonblank(entry["error"])):
            raise ValueError("Only a wrong answer may have a nonempty error note")


def validate_state(state):
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int:
        raise ValueError("Missing integer schema_version")
    if state["schema_version"] != 1:
        raise ValueError(f"Unsupported progress schema: {state['schema_version']}")
    if not nonblank(state.get("vault_id")):
        raise ValueError("vault_id must be a nonempty string")
    if "language" in state and not nonblank(state["language"]):
        raise ValueError("language must be a nonempty string")
    concepts = state.get("concepts")
    if not isinstance(concepts, dict) or not concepts:
        raise ValueError("The vault needs at least one indexed concept")
    for key, item in concepts.items():
        if not CONCEPT_ID.fullmatch(key) or not isinstance(item, dict) or not nonblank(item.get("title")):
            raise ValueError(f"Invalid concept entry: {key!r}")
        note = item.get("note")
        if (
            not nonblank(note)
            or any(char in note for char in '\\:<>"|?*')
            or any(ord(char) < 32 for char in note)
            or any(part in {"", ".", ".."} or part.endswith((".", " ")) for part in note.split("/"))
            or not note.endswith(".md")
        ):
            raise ValueError(f"Invalid relative Markdown path for {key!r}: {note!r}")
        if "area" in item and not nonblank(item["area"]):
            raise ValueError(f"area must be a nonempty string for {key!r}")
    rounds = state.get("rounds")
    if not isinstance(rounds, list):
        raise ValueError("rounds must be an array")
    round_ids = set()
    for record in rounds:
        validate_round(record, concepts)
        if record["round_id"] in round_ids:
            raise ValueError(f"Duplicate round_id: {record['round_id']}")
        round_ids.add(record["round_id"])
    return state


def with_proficiency(tally):
    attempts, correct = tally["attempts"], tally["correct"]
    rate = 100 * correct // attempts if attempts else None
    badge = "⬜"
    if rate is not None:
        for cutoff, badge in ((90, "🟦"), (70, "🟩"), (40, "🟨"), (0, "🟥")):
            if rate >= cutoff:
                break
    return {**tally, "rate": rate, "badge": badge}


def summarize(state):
    concepts = {}
    areas = {}
    total = {"attempts": 0, "correct": 0}
    for key, source in sorted(state["concepts"].items()):
        area = source.get("area") or PurePosixPath(source["note"]).parent.name or "General"
        concepts[key] = {
            **source, "area": area, "attempts": 0, "correct": 0, "last_tested": None,
            "status": "unmeasured", "last_error": None,
        }
        areas.setdefault(area, {"attempts": 0, "correct": 0})
    for record in sorted(state["rounds"], key=lambda item: item["date"]):
        for entry in record["entries"]:
            concept = concepts[entry["concept_id"]]
            for tally in (concept, areas[concept["area"]], total):
                tally["attempts"] += 1
                tally["correct"] += int(entry["correct"])
            concept["last_tested"] = record["date"]
            concept["status"] = "resolved" if entry["correct"] else "unresolved"
            if "error" in entry:
                concept["last_error"] = entry["error"]
    return {
        "vault_id": state["vault_id"],
        "rounds": len(state["rounds"]),
        "total": with_proficiency(total),
        "areas": {name: with_proficiency(areas[name]) for name in sorted(areas)},
        "concepts": {key: with_proficiency(tally) for key, tally in concepts.items()},
    }


def markdown_text(value):
    return re.sub(r"([\\|!*_`\[\]~])", r"\\\1", escape(" ".join(value.split())))


def cells(values):
    return "| " + " | ".join(map(str, values)) + " |"


def dashboard(state, summary, root):
    korean = state.get("language", "en").lower().split("-")[0] == "ko"
    if korean:
        title, area, concept, correct, attempts, rate, status, tested, total, error = (
            "학습 진도", "영역", "개념", "정답", "시도", "정답률", "상태", "마지막 응시", "전체", "오답 메모",
        )
        badges = {"unmeasured": "⬜ 미측정", "resolved": "🟢 해결", "unresolved": "🔴 복습 필요"}
        legend = "⬜ 미측정 · 🟥 0–39% · 🟨 40–69% · 🟩 70–89% · 🟦 90–100%"
        navigation = {"Study-Map.md": "학습 지도", "Exam-Traps.md": "자주 틀리는 유형"}
    else:
        title, area, concept, correct, attempts, rate, status, tested, total, error = (
            "Learning Progress", "Area", "Concept", "Correct", "Attempts", "Rate", "Status", "Last tested", "Total", "Error notes",
        )
        badges = {"unmeasured": "⬜ Unmeasured", "resolved": "🟢 Resolved", "unresolved": "🔴 Needs review"}
        legend = "⬜ Unmeasured · 🟥 0–39% · 🟨 40–69% · 🟩 70–89% · 🟦 90–100%"
        navigation = {"Study-Map.md": "Study map", "Exam-Traps.md": "Exam traps"}
    lines = [f"# {title}", ""]
    links = [f"[{label}]({name})" for name, label in navigation.items() if (root / DASHBOARD_FILE.parent / name).is_file()]
    if links:
        lines.extend((" · ".join(links), ""))
    lines.extend((legend, "", f"## {area}", ""))
    lines.extend((cells([area, correct, attempts, rate, status]), cells(["---"] * 5)))
    for label, tally in [*summary["areas"].items(), (total, summary["total"])]:
        percentage = "—" if tally["rate"] is None else f"{tally['rate']}%"
        lines.append(cells([markdown_text(label), tally["correct"], tally["attempts"], percentage, tally["badge"]]))
    lines.extend(("", f"## {concept}", "", cells([concept, area, correct, attempts, tested, status]), cells(["---"] * 6)))
    notes = []
    for tally in summary["concepts"].values():
        label = markdown_text(tally["title"])
        path = quote(tally["note"], safe="/")
        lines.append(cells([
            f"[{label}](../{path})", markdown_text(tally["area"]), tally["correct"], tally["attempts"],
            tally["last_tested"] or "—", badges[tally["status"]],
        ]))
        if tally["last_error"]:
            notes.append(f"- **{label}** · {markdown_text(tally['last_error'])}")
    if notes:
        lines.extend(("", f"## {error}", "", *notes))
    return "\n".join(lines) + "\n"


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


@contextmanager
def vault_lock(root):
    # Keep the operating-system lock outside the vault and its downloadable ZIP.
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()
    path = Path(tempfile.gettempdir()) / f"studyvault-progress-{key}.lock"
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        yield


def run(args):
    root = args.vault.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("VAULT must be the StudyVault directory")
    state_path, dashboard_path = root / STATE_FILE, root / DASHBOARD_FILE
    if any(root not in path.resolve().parents for path in (state_path, dashboard_path)):
        raise ValueError("Progress files must stay inside the vault")

    with vault_lock(root):
        if args.command == "init":
            state = validate_state(read_json(args.manifest))
            if state["rounds"]:
                raise ValueError("An initialization manifest must have no graded rounds")
            if not state_path.exists():
                write_atomic(state_path, json_text(state))
            elif validate_state(read_json(state_path)) != state:
                raise ValueError("Vault already has a different progress file")
        else:
            state = validate_state(read_json(state_path))

        if args.command == "record":
            record = read_json(args.round)
            validate_round(record, state["concepts"])
            existing = next((item for item in state["rounds"] if item["round_id"] == record["round_id"]), None)
            if existing is None:
                state["rounds"].append(record)
                write_atomic(state_path, json_text(state))
            elif existing != record:
                raise ValueError(f"Conflicting replay of round {record['round_id']!r}")

        summary = summarize(state)
        if args.command != "show":
            write_atomic(dashboard_path, dashboard(state, summary, root))
        return summary


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("init", "initialize a new vault from an empty v1 manifest"),
        ("show", "print the validated progress summary as JSON"),
        ("record", "record a complete graded round and update the dashboard"),
        ("render", "regenerate the dashboard from canonical state"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("vault", type=Path)
        if name == "init":
            command.add_argument("manifest", type=Path)
        if name == "record":
            command.add_argument("round", type=Path)
    try:
        summary = run(parser.parse_args())
    except (OSError, ValueError) as error:
        print(f"progress: {error}", file=sys.stderr)
        return 1
    print(json_text(summary), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
