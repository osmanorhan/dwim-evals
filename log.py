#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Writes what happened in each trial of a run as log.md, to read.

    uv run log.py runs/<run> [...]

Each trial's log.md has the verdict and the stage it broke at, the
request, every thought, tool call, output and harness nudge in order,
the final answer, and the diff it left. index.md in the run links them.
"""

import json
import pathlib
import sys
import tomllib

TASKS = pathlib.Path(__file__).resolve().parent / "tasks"
STAGES = ["started", "found", "informed", "diagnosed", "decided", "changed", "verified"]
LINES = 40


def main():
    for run in sys.argv[1:]:
        index(pathlib.Path(run))


def index(run):
    rows = []
    for result in sorted(run.glob("*/*/*/result.json")):
        out = result.parent
        write(out)
        verdict = json.loads(result.read_text())
        task, variant, trial = out.relative_to(run).parts
        missed = "" if verdict["passed"] else verdict.get("missed") or "?"
        rows.append(f"| {task} | {variant} | [{trial}]({task}/{variant}/{trial}/log.md) | {'pass' if verdict['passed'] else 'FAIL'} | {missed} | {verdict.get('calls', '')} | {verdict.get('seconds', '')} |")
    text = "\n".join([
        f"# {run.name}", "",
        "| Task | Variant | Trial | Verdict | Missed | Calls | Seconds |",
        "|---|---|---|---|---|---|---|",
        *rows, "",
    ])
    (run / "index.md").write_text(text)
    print(run / "index.md")


def write(out):
    task_name = out.parent.parent.name
    task = tomllib.loads((TASKS / task_name / "task.toml").read_text()) if (TASKS / task_name / "task.toml").exists() else {}
    result = json.loads((out / "result.json").read_text())
    parts = [f"# {task_name} / {out.parent.name} / {out.name}", ""]
    verdict = "PASS" if result["passed"] else f"FAIL at {result.get('missed') or '?'}"
    parts += [f"**{verdict}** · {result.get('calls', '?')} calls · {result.get('seconds', '?')} s · agent {result.get('agent', '?')}", ""]
    stages = result.get("stages", {})
    parts += [
        "| " + " | ".join(stage for stage in STAGES if stage in stages) + " |",
        "|" + "---|" * sum(stage in stages for stage in STAGES),
        "| " + " | ".join("✓" if stages[stage] else "✗" for stage in STAGES if stage in stages) + " |",
        "",
    ]
    if task:
        parts += [f"**Expected:** {task.get('expected', '?')}. {task.get('summary', '')}", ""]
    parts += ["## Request", "", quoted((out / "prompt.txt").read_text().strip()), ""]
    parts += ["## Session", ""]
    if (out / "transcript.jsonl").exists():
        parts += dwim(out / "transcript.jsonl")
    elif (out / "stdout.txt").exists():
        parts += codex(out / "stdout.txt")
    diff = (out / "patch.diff").read_text() if (out / "patch.diff").exists() else ""
    parts += ["## Diff it left", "", fenced(diff, "diff", limit=None) if diff.strip() else "_none_", ""]
    (out / "log.md").write_text("\n".join(parts))


def dwim(path):
    parts = []
    step = 0
    for line in path.read_text().splitlines():
        event = json.loads(line)
        kind = event["type"]
        at = f"`{float(event.get('time', 0)):.0f}s`"
        if kind == "nudge":
            parts += [f"> **harness** {at}: {event['text'].strip()}", ""]
        elif kind == "user" and step:
            parts += [f"> **harness → model** {at}: {event['text'].strip()}", ""]
        elif kind == "thought" and event["text"].strip():
            parts += [f"<details><summary>thought {at}</summary>", "", event["text"].strip(), "", "</details>", ""]
        elif kind == "reply":
            for call in event.get("calls", []):
                step += 1
                call = json.loads(call) if isinstance(call, str) else call
                parts += [f"**{step}. {call.get('name')}** {at}", "", described(call.get("name"), call.get("arguments", {})), ""]
        elif kind == "output":
            parts += [fenced(event.get("text", ""), ""), ""]
        elif kind == "text" and event["text"].strip():
            parts += [f"**says** {at}:", "", quoted(event["text"].strip()), ""]
        elif kind == "end":
            parts += [f"_ended: {event.get('calls')} calls, {event.get('tokens')} tokens_", ""]
    return parts


def codex(path):
    parts = []
    step = 0
    for line in path.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        item = event.get("item") or {}
        if event.get("type") != "item.completed":
            continue
        kind = item.get("type")
        if kind == "command_execution":
            step += 1
            parts += [f"**{step}. shell** (exit {item.get('exit_code')})", "", fenced(item.get("command", ""), "sh"), "", fenced(item.get("aggregated_output", ""), ""), ""]
        elif kind == "file_change":
            step += 1
            files = ", ".join(f"{change.get('kind')} {change.get('path')}" for change in item.get("changes", []))
            parts += [f"**{step}. file change**: {files}", ""]
        elif kind == "agent_message":
            parts += ["**says**:", "", quoted(item.get("text", "").strip()), ""]
        elif kind == "reasoning" and item.get("text", "").strip():
            parts += ["<details><summary>thought</summary>", "", item["text"].strip(), "", "</details>", ""]
        elif kind == "error":
            parts += [f"_error: {item.get('message')}_", ""]
    return parts


def described(name, arguments):
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return fenced(arguments, "")
    if name == "bash":
        return fenced(arguments.get("command", ""), "sh")
    if name == "edit":
        path = arguments.get("path", "")
        old = arguments.get("old", arguments.get("old_string", arguments.get("old_str", "")))
        new = arguments.get("new", arguments.get("new_string", arguments.get("new_str", arguments.get("content", ""))))
        removed = "\n".join("-" + line for line in str(old).splitlines())
        added = "\n".join("+" + line for line in str(new).splitlines())
        return f"`{path}`\n\n" + fenced("\n".join(part for part in (removed, added) if part), "diff", limit=None)
    if set(arguments) <= {"path", "start", "end", "offset", "limit"}:
        return " ".join(f"`{value}`" for value in arguments.values())
    return fenced(json.dumps(arguments, indent=2, ensure_ascii=False), "json")


def fenced(text, language, limit=LINES):
    lines = str(text).rstrip("\n").splitlines()
    if limit and len(lines) > limit:
        lines = lines[: limit // 2] + [f"… {len(lines) - limit} lines left out …"] + lines[-limit // 2:]
    body = "\n".join(lines).replace("```", "ʼʼʼ")
    return f"```{language}\n{body}\n```"


def quoted(text):
    return "\n".join("> " + line if line else ">" for line in text.splitlines())


if __name__ == "__main__":
    main()
