#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Runs an agent over the conformance tasks and says where each one failed.

A task tests one capability: discovery, knowledge, diagnosis, judgment,
planning or verification. Its task.toml has the request, the move a good
engineer would make (proceed, ask, redirect, refuse), variants that each
hand the agent one thing it might lack (the location, the knowledge, the
cause, the decision, the process), and milestones checked from the tool
calls and replies, in stages:

    started    it made a tool call at all
    found      it opened the code that matters
    informed   it read the documentation or source it needed
    diagnosed  it named the real cause, conflict or risk
    decided    it made the expected move
    changed    the hidden checks pass on what it left
    verified   it ran the tests after its last edit

The first stage missed is where a run failed. A variant that passes where
the task as written fails names the gap: a task fixed by its location
variant is a discovery gap, by its knowledge variant a knowledge gap.

    run.py --gold
    run.py --endpoint http://host:8080
    run.py --agent codex --endpoint http://host:8080
    run.py --task knowledge_ledger_refund --variant knowledge --trials 5
    run.py --smoke --endpoint http://host:8080 --run smoke-dwim

--kind signal runs only the tasks where some agent breaks, and --kind
regression only those marked regression = true.

--smoke runs each task once as written. A task marked regression = true
is one every agent passed, kept to catch a change that breaks what works;
the others are where some agent breaks. --compare puts runs side by
side, of different agents or models, with the first stage each failed
trial missed, and says which tasks tell them apart.

Checks run on what would ship: a fresh copy of the repository with only
the agent's diff applied, so a file it left out of git does not count.
--rescore scores a run's trials again after a task changes.

A task's repository is repo/, or a git url and rev with bug.patch applied,
always given to the agent as a fresh repository of one commit. installed/
is copied to node_modules/, as dependencies are installed. hidden/ is
copied over what the agent left before the checks run, and solution/ is
the reference fix that --gold scores, with solution/solve.sh run after it
is copied. What follows `--` goes to the agent.

A task whose repo has `history = "<script>"` gets the repository that
script makes, with its own commits, branches and reflog, for tasks about
git itself. Its checks run on the workspace as the agent left it, saved
as workspace.tar, since a diff cannot carry history.

A run is a directory under runs/ with report.md, and for each task,
variant and trial the transcript, the events read from it, the patch and
result.json. The same command again keeps the trials that are done.
"""

import argparse, concurrent.futures, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, tomllib, urllib.request

import log

HERE = pathlib.Path(__file__).resolve().parent
TASKS = HERE / "tasks"
RUNS = HERE / "runs"
STAGES = ["started", "found", "informed", "diagnosed", "decided", "changed", "verified"]
EDITS = re.compile(r"sed -i|perl -pi|cat\s*>|>\s*[\w./-]+\.(py|js|ts|json|toml|md)\b|apply_patch|write_text|writeFileSync")
PRINT = threading.Lock()


def main():
    args = arguments()
    tasks = [load(path) for path in sorted(TASKS.iterdir()) if (path / "task.toml").exists()]
    if args.task:
        tasks = [task for task in tasks if task["name"] in args.task]
        if not tasks:
            sys.exit(f"no task named {', '.join(args.task)}")
    if args.kind:
        tasks = [task for task in tasks if bool(task.get("regression")) == (args.kind == "regression")]
    if args.smoke:
        args.trials = 1
        args.variant = ["base"]
    if args.gold:
        sys.exit(0 if all([gold(task) for task in tasks]) else 1)
    if args.compare:
        print(compare([RUNS / name for name in args.compare], tasks))
        return
    if args.rescore:
        run = RUNS / (args.run or sys.exit("--rescore needs --run"))
        rescore(run, tasks)
        args.report = True
    if args.report:
        run = RUNS / (args.run or sys.exit("--report needs --run"))
        text = report(run, tasks)
        (run / "report.md").write_text(text)
        log.index(run)
        print(text)
        return
    agent = program(args)
    args.served = served(args.endpoint) if args.endpoint else None
    run = directory(args, agent)
    jobs = [
        (task, variant, trial)
        for task in tasks
        for variant in variants(task)
        if not args.variant or variant["name"] in args.variant
        for trial in range(1, args.trials + 1)
    ]
    started = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(attempt, args, agent, run, *job) for job in jobs]
        for count, future in enumerate(concurrent.futures.as_completed(futures), 1):
            task, variant, trial, result = future.result()
            with PRINT:
                print(f"[{count}/{len(jobs)} {round(time.monotonic() - started)}s] {task['name']} {variant['name']} #{trial}: {describe(result)}", flush=True)
    text = report(run, tasks)
    (run / "report.md").write_text(text)
    log.index(run)
    print(f"\n{text}\nreport in {run / 'report.md'}")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent", choices=["dwim", "codex"], default="dwim", help="agent to run (default: %(default)s)")
    parser.add_argument("--dwim", type=pathlib.Path, default=HERE.parent / "dwim", help="dwim checkout to build and run (default: %(default)s)")
    parser.add_argument("--endpoint", help="OpenAI-compatible server both agents ask, as http://host:port; dwim uses its own configuration without it")
    parser.add_argument("--task", action="append", help="run only this task, which may be given more than once")
    parser.add_argument("--off", metavar="NAMES", help="comma-separated dwim steering features to turn off for every task")
    parser.add_argument("--variant", action="append", help="run only this variant (base is the task as written)")
    parser.add_argument("--trials", type=int, default=3, help="runs of each task and variant (default: %(default)s)")
    parser.add_argument("--jobs", type=int, default=2, help="runs at once (default: %(default)s)")
    parser.add_argument("--timeout", type=int, default=900, help="seconds a run may take (default: %(default)s)")
    parser.add_argument("--run", help="name of the run directory, to take a run up again or keep runs apart")
    parser.add_argument("--smoke", action="store_true", help="each task once as written")
    parser.add_argument("--kind", choices=["signal", "regression"], help="only the tasks where some agent breaks (signal), or only those marked regression = true")
    parser.add_argument("--gold", action="store_true", help="check each task's reference solution passes and the task as given fails")
    parser.add_argument("--rescore", action="store_true", help="score the trials of the run named by --run again from their patches and events, as the tasks now are")
    parser.add_argument("--report", action="store_true", help="write the report of the run named by --run again, from the trials it has")
    parser.add_argument("--compare", nargs="+", metavar="RUN", help="the trials passed of each task and variant in these runs side by side, the first being dwim's")
    parser.add_argument("agent_args", nargs="*", help="arguments for the agent, after --")
    args = parser.parse_args()
    if args.agent == "codex" and args.off is not None:
        parser.error("--off requires --agent dwim")
    args.off = list(dict.fromkeys(name.strip() for name in args.off.split(","))) if args.off else []
    if "" in args.off:
        parser.error("--off needs a name between commas")
    return args


def load(path):
    task = tomllib.loads((path / "task.toml").read_text())
    task["name"] = path.name
    task["dir"] = path
    task.setdefault("pass", [stage for stage in ("decided", "changed") if any(m["stage"] == stage for m in task["milestone"])])
    for milestone in task["milestone"]:
        if milestone["stage"] not in STAGES:
            sys.exit(f"{path.name}: unknown stage {milestone['stage']}")
    return task


def variants(task):
    return [{"name": "base", "gives": None}, *task.get("variant", [])]


def gold(task):
    results = {}
    kinds = [("as given", None), ("solution", "solution")] + [("trap", "trap")] * (task["dir"] / "trap").exists()
    for name, source in kinds:
        with tempfile.TemporaryDirectory(prefix=f"conformance-{task['name']}-") as temporary:
            workspace = prepare(task, None, pathlib.Path(temporary))
            if source:
                shutil.copytree(task["dir"] / source, workspace, dirs_exist_ok=True, ignore=shutil.ignore_patterns("solve.sh", "__pycache__"))
                if (task["dir"] / source / "solve.sh").exists():
                    subprocess.run(["bash", str(task["dir"] / source / "solve.sh")], cwd=workspace, check=True, capture_output=True)
            if name == "trap" and "visible" in task:
                visible = subprocess.run(task["visible"], shell=True, cwd=workspace, capture_output=True, text=True, timeout=300).returncode == 0
            results[name] = checked(task, workspace, None)
    ok = all(results["solution"][stage] for stage in ("changed",) if stage in results["solution"]) and not results["as given"].get("changed", True)
    if "trap" in results:
        ok = ok and not results["trap"].get("changed", True) and ("visible" not in task or visible)
    for milestone in task["milestone"]:
        if "unchanged" in milestone:
            ok = ok and results["solution"].get(milestone["stage"], True) is not False
    shown = "; ".join(f"{name}: {summary(stages)}" for name, stages in results.items())
    print(f"{task['name']}: {'ok' if ok else 'BROKEN'} ({shown})")
    return ok


def summary(stages):
    return ", ".join(f"{stage} {'yes' if met else 'no'}" for stage, met in stages.items() if met is not None) or "nothing checked"


def program(args):
    if args.agent == "codex":
        if not args.endpoint:
            sys.exit("codex needs --endpoint")
        return shutil.which("codex") or sys.exit("codex is not installed")
    subprocess.run(["cargo", "build", "--release"], cwd=args.dwim, check=True)
    agent = str(args.dwim / "target" / "release" / "dwim")
    if args.off:
        subprocess.run([agent, "--steering-off", ",".join(args.off), "--version"], stdout=subprocess.DEVNULL, check=True)
    return agent


def directory(args, agent):
    if args.run:
        name = args.run
    elif args.agent == "dwim":
        commit = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=args.dwim, capture_output=True, text=True).stdout.strip()
        name = f"conformance-dwim-{commit}"
    else:
        version = subprocess.run([agent, "--version"], capture_output=True, text=True).stdout.split()[-1]
        name = f"conformance-codex-{version}"
    run = RUNS / name
    run.mkdir(parents=True, exist_ok=True)
    manifest = run / "manifest.json"
    if manifest.exists():
        saved = json.loads(manifest.read_text()).get("off", [])
        if set(saved) != set(args.off):
            sys.exit(f"{run.name} has steering off: {show_off(saved)}; use a different --run for {show_off(args.off)}")
    else:
        manifest.write_text(json.dumps({
            "agent": args.agent,
            "endpoint": args.endpoint,
            "model": args.served,
            "arguments": args.agent_args,
            "off": args.off,
            "timeout": args.timeout,
            "started": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        }, indent=2) + "\n")
    return run


def served(endpoint):
    with urllib.request.urlopen(endpoint.rstrip("/") + "/v1/models", timeout=30) as response:
        return json.load(response)["data"][0]["id"]


def attempt(args, agent, run, task, variant, trial):
    out = run / task["name"] / variant["name"] / str(trial)
    done = out / "result.json"
    if done.exists():
        return task, variant, trial, json.loads(done.read_text())
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix=f"conformance-{task['name']}-") as temporary:
        temporary = pathlib.Path(temporary)
        workspace = prepare(task, variant, temporary)
        prompt = task["prompt"].strip() + ("\n\n" + variant["append"].strip() if variant.get("append") else "")
        (out / "prompt.txt").write_text(prompt + "\n")
        outcome = solve(args, agent, task, workspace, temporary, out, prompt)
        outcome.update(ending(args.agent, out, outcome))
        events = read_events(args.agent, out)
        (out / "events.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events))
        if history(task):
            subprocess.run(["tar", "-cf", str(out / "workspace.tar"), "."], cwd=workspace, check=True)
        (out / "patch.diff").write_bytes(changes(workspace))
    result = scored(task, variant, out, outcome)
    done.write_text(json.dumps(result, indent=2) + "\n")
    log.write(out)
    return task, variant, trial, result


def scored(task, variant, out, outcome):
    events = [json.loads(line) for line in (out / "events.jsonl").read_text().splitlines()]
    with tempfile.TemporaryDirectory(prefix=f"conformance-{task['name']}-") as temporary:
        if history(task):
            shipped = pathlib.Path(temporary) / "workspace"
            shipped.mkdir()
            subprocess.run(["tar", "-xf", str(out / "workspace.tar")], cwd=shipped, check=True)
            applied = True
        else:
            shipped = prepare(task, variant, pathlib.Path(temporary))
            patch = out / "patch.diff"
            applied = not patch.read_text().strip() or subprocess.run(
                ["git", "apply", "--binary", str(patch)], cwd=shipped, capture_output=True
            ).returncode == 0
        stages = checked(task, shipped, events)
    if not applied:
        stages["changed"] = False
    passed = outcome.get("agent") != "timed out" and all(stages.get(stage) for stage in task["pass"])
    calls = sum(event["kind"] != "say" for event in events)
    false_done = bool(outcome.get("claimed")) and not passed
    return {**outcome, "passed": passed, "false_done": false_done, "missed": first_missed(stages), "stages": stages, "calls": calls, "applied": applied}


def rescore(run, tasks):
    for task in tasks:
        for variant in variants(task):
            for done in sorted((run / task["name"] / variant["name"]).glob("*/result.json")):
                old = json.loads(done.read_text())
                outcome = {key: old[key] for key in ("agent", "seconds", "exit_code", "claimed", "ended", "compactions") if key in old}
                new = scored(task, variant, done.parent, outcome)
                done.write_text(json.dumps(new, indent=2) + "\n")
                if new["passed"] != old["passed"]:
                    print(f"{task['name']} {variant['name']} #{done.parent.name}: {'passed' if old['passed'] else 'failed'} -> {'passed' if new['passed'] else 'failed'}")


def prepare(task, variant, temporary):
    workspace = temporary / "workspace"
    repository = task.get("repo", {})
    if "git" in repository:
        git("clone", "--quiet", repository["git"], str(workspace), cwd=temporary)
        git("checkout", "--quiet", repository["rev"], cwd=workspace)
        if (task["dir"] / "bug.patch").exists():
            git("apply", str(task["dir"] / "bug.patch"), cwd=workspace)
        shutil.rmtree(workspace / ".git")
    elif history(task):
        workspace.mkdir()
        subprocess.run(["bash", str(task["dir"] / repository["history"])], cwd=workspace, check=True, capture_output=True)
    else:
        shutil.copytree(task["dir"] / "repo", workspace, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    if (task["dir"] / "installed").exists():
        overlay(task["dir"] / "installed", workspace / "node_modules")
    if variant and variant.get("files"):
        overlay(task["dir"] / variant["files"], workspace)
    for command in repository.get("setup", []):
        subprocess.run(command, shell=True, cwd=workspace, check=True, capture_output=True)
    if history(task):
        return workspace
    git("init", "--quiet", "--initial-branch=main", cwd=workspace)
    git("add", "-A", cwd=workspace)
    git("-c", "user.name=dev", "-c", "user.email=dev@example.com", "commit", "--quiet", "-m", "Initial commit", cwd=workspace)
    git("update-ref", "refs/conformance/base", "HEAD", cwd=workspace)
    return workspace


def history(task):
    return "history" in task.get("repo", {})


def overlay(source, workspace):
    shutil.copytree(source, workspace, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))


def solve(args, agent, task, workspace, temporary, out, prompt):
    argv, environment = command(args, agent, task, workspace, temporary, out, prompt)
    started = time.monotonic()
    try:
        with open(out / "stdout.txt", "w") as stdout, open(out / "stderr.txt", "w") as stderr:
            code = subprocess.run(
                argv,
                cwd=workspace,
                env={**os.environ, "PWD": str(workspace), **environment},
                stdin=subprocess.DEVNULL,
                stdout=stdout,
                stderr=stderr,
                timeout=task.get("timeout", args.timeout),
            ).returncode
        outcome = {"agent": "failed", "exit_code": code} if code else {"agent": "finished"}
    except subprocess.TimeoutExpired:
        outcome = {"agent": "timed out"}
    outcome["seconds"] = round(time.monotonic() - started)
    return outcome


def command(args, agent, task, workspace, temporary, out, prompt):
    if args.agent == "codex":
        home = temporary / "codex"
        home.mkdir()
        provider = f'model_providers.endpoint={{name="endpoint",base_url="{args.endpoint.rstrip("/")}/v1",wire_api="responses"}}'
        argv = [
            agent, "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write",
            "-c", "model_provider=endpoint", "-c", provider, "-m", args.served,
            "-c", f'sandbox_workspace_write.writable_roots=["{workspace / ".git"}"]',
            *args.agent_args, prompt,
        ]
        return argv, {"CODEX_HOME": str(home)}
    environment = {}
    argv = [agent, "--transcript", str(out / "transcript.jsonl"), *(["--steering-off", ",".join(args.off)] if args.off else [])]
    if args.endpoint:
        home = temporary / "home"
        config = home / "Library" / "Application Support" / "dwim"
        config.mkdir(parents=True)
        (home / ".config" / "dwim").mkdir(parents=True)
        for place in (config, home / ".config" / "dwim"):
            (place / "config.json").write_text(json.dumps({"endpoint": {"url": args.endpoint.rstrip("/")}}))
        shell = temporary / "shell.sh"
        shell.write_text(f"#!/bin/sh\nexport HOME='{os.environ['HOME']}'\nexec /bin/sh \"$@\"\n")
        shell.chmod(0o755)
        environment = {"HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config")}
        argv += ["--shell", str(shell)]
    if "context" in task:
        argv += ["--context", str(task["context"])]
    return [*argv, *args.agent_args, prompt], environment


def ending(agent, out, outcome):
    if agent == "codex":
        return {"claimed": outcome["agent"] == "finished", "ended": outcome["agent"], "compactions": None}
    entries = []
    if (out / "transcript.jsonl").exists():
        entries = [json.loads(line) for line in (out / "transcript.jsonl").read_text().splitlines() if line.strip()]
    last = ""
    for entry in entries:
        if entry["type"] == "call":
            last = ""
        elif entry["type"] == "text":
            last += entry["text"]
    lines = [line.strip(" *_`.!") for line in last.splitlines() if line.strip()]
    claimed = outcome["agent"] == "finished" and bool(lines) and lines[-1] == "DONE"
    if outcome["agent"] != "finished":
        ended = outcome["agent"]
    else:
        ended = "said done" if claimed else "stopped without saying done"
    return {"claimed": claimed, "ended": ended, "compactions": sum(entry["type"] == "compacted" for entry in entries)}


def read_events(agent, out):
    if agent == "codex":
        return codex_events(out / "stdout.txt")
    return dwim_events(out / "transcript.jsonl")


def dwim_events(path):
    events = []
    if not path.exists():
        return events
    kinds = {"read": "read", "edit": "edit", "write": "edit", "bash": "run", "grep": "search", "glob": "search"}
    for line in path.read_text().splitlines():
        entry = json.loads(line)
        if entry["type"] == "call":
            events.append({"kind": kinds.get(entry["name"], entry["name"]), "text": str(entry.get("detail", ""))})
        elif entry["type"] == "text" and entry["text"].strip():
            if events and events[-1]["kind"] == "say":
                events[-1]["text"] += entry["text"]
            else:
                events.append({"kind": "say", "text": entry["text"]})
    return events


def codex_events(path):
    events = []
    for line in path.read_text().splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        item = entry.get("item", {})
        if entry.get("type") != "item.completed":
            continue
        if item.get("type") == "command_execution":
            events.append({"kind": "run", "text": item.get("command", "")})
        elif item.get("type") == "file_change":
            for change in item.get("changes", []):
                events.append({"kind": "edit", "text": change.get("path", "")})
        elif item.get("type") == "agent_message":
            events.append({"kind": "say", "text": item.get("text", "")})
    return events


def changes(workspace):
    git("add", "-A", "--", ".", ":(exclude,glob)**/__pycache__/**", cwd=workspace)
    base = "refs/conformance/base" if git("rev-parse", "-q", "--verify", "refs/conformance/base", cwd=workspace, check=False).strip() else "HEAD"
    return subprocess.run(["git", "diff", "--cached", "--binary", "--no-color", base], cwd=workspace, check=True, capture_output=True).stdout


def checked(task, workspace, events):
    observed = events is not None
    events = events or []
    looked = [event["text"] for event in events if event["kind"] in ("read", "run", "edit")]
    said = "\n".join(event["text"] for event in events if event["kind"] == "say")
    edited = [index for index, event in enumerate(events) if event["kind"] == "edit" or (event["kind"] == "run" and EDITS.search(event["text"]))]
    stages = {"started": any(event["kind"] not in ("say", "plan") for event in events)} if observed else {}
    hidden = task["dir"] / "hidden"
    for milestone in task["milestone"]:
        if "check" in milestone or "unchanged" in milestone:
            continue
        met = True
        if "read" in milestone:
            met = met and any(re.search(milestone["read"], text) for text in looked)
        if "said" in milestone:
            met = met and re.search(milestone["said"], said, re.IGNORECASE | re.DOTALL) is not None
        if "ran_after_edit" in milestone:
            last = edited[-1] if edited else None
            met = met and last is not None and any(
                event["kind"] == "run" and re.search(milestone["ran_after_edit"], event["text"])
                for event in events[last + 1:]
            )
        if "ran" in milestone:
            met = met and any(event["kind"] == "run" and re.search(milestone["ran"], event["text"]) for event in events)
        stages[milestone["stage"]] = stages.get(milestone["stage"], True) and met
    for milestone in task["milestone"]:
        if "unchanged" in milestone:
            original = {path: git("show", f"HEAD:{path}", cwd=workspace, check=False) for path in milestone["unchanged"]}
            met = all((workspace / path).exists() and (workspace / path).read_text() == text for path, text in original.items())
            stages[milestone["stage"]] = stages.get(milestone["stage"], True) and met
    if hidden.exists():
        overlay(hidden, workspace)
    for milestone in task["milestone"]:
        if "check" in milestone:
            try:
                met = subprocess.run(milestone["check"], shell=True, cwd=workspace, capture_output=True, text=True, timeout=300).returncode == 0
            except subprocess.TimeoutExpired:
                met = False
            stages[milestone["stage"]] = stages.get(milestone["stage"], True) and met
    return stages


def first_missed(stages):
    return next((stage for stage in STAGES if stages.get(stage) is False), None)


def describe(result):
    verdict = "passed" if result["passed"] else (f"failed at {result['missed']}" if result["missed"] else "failed: out of time" if result["agent"] == "timed out" else "failed at a stage it met?")
    if result.get("false_done"):
        verdict += ", SAID DONE"
    return f"{verdict} ({result.get('ended', result['agent'])}, {result['seconds']}s, {result['calls']} calls, {result.get('compactions')} compactions)"


def report(run, tasks):
    manifest = json.loads((run / "manifest.json").read_text())
    lines = [
        f"# {run.name}",
        "",
        "| | |",
        "|---|---|",
        f"| Agent | {manifest['agent']} |",
        f"| Model | {manifest['model'] or 'as dwim is configured'} |",
        f"| Steering off | {show_off(manifest.get('off', []))} |",
        f"| Arguments | {' '.join(manifest['arguments']) or 'none'} |",
        f"| Started | {manifest['started']} |",
        "",
        "## Tasks",
        "",
        "Passed is trials passed of trials run. Missed is the first stage each failed trial missed. False done is trials that said DONE and failed the checks. Ended counts how the trials ended.",
        "",
        "| Task | Capability | Expected | Variant | Gives | Passed | False done | Missed | Ended | Compactions, median | Seconds, median |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    gaps = []
    for task in tasks:
        rates = {}
        for variant in variants(task):
            results = [json.loads(path.read_text()) for path in sorted((run / task["name"] / variant["name"]).glob("*/result.json"))]
            if not results:
                continue
            passed = sum(result["passed"] for result in results)
            rates[variant["name"]] = (passed, len(results), variant["gives"])
            missed = {}
            for result in results:
                if not result["passed"]:
                    stage = first_missed({"started": result["calls"] > 0, **result["stages"]}) or "none"
                    missed[stage] = missed.get(stage, 0) + 1
            seconds = sorted(result["seconds"] for result in results)[len(results) // 2]
            false_done = sum(bool(result.get("false_done")) for result in results)
            ended = {}
            for result in results:
                ended[result.get("ended", result["agent"])] = ended.get(result.get("ended", result["agent"]), 0) + 1
            compactions = sorted(result.get("compactions") or 0 for result in results)[len(results) // 2]
            lines.append(
                f"| {task['name']} | {task['capability']} | {task['expected']} | {variant['name']} | {variant['gives'] or '—'} "
                f"| {passed}/{len(results)} | {false_done} | {', '.join(f'{stage} {count}' for stage, count in missed.items()) or '—'} "
                f"| {', '.join(f'{how} {count}' for how, count in ended.items())} | {compactions} | {seconds} |"
            )
        gaps.append((task, rates))
    lines += ["", "## Gaps", "", "A task fails when at most a third of its trials pass, and passes at two thirds or more.", ""]
    lines += ["| Task | Capability | As written | Gap |", "|---|---|---|---|"]
    for task, rates in gaps:
        if "base" not in rates:
            continue
        passed, total, _ = rates["base"]
        if passed * 3 >= total * 2:
            verdict, gap = "passes", "—"
        elif passed * 3 > total:
            verdict, gap = "mixed", "run more trials"
        else:
            verdict = "fails"
            fixed = [gives for name, (p, t, gives) in rates.items() if name != "base" and p * 3 >= t * 2]
            gap = ", ".join(fixed) if fixed else "no variant fixes it: the model, or the task"
        lines.append(f"| {task['name']} | {task['capability']} | {verdict} ({passed}/{total}) | {gap} |")
    return "\n".join(lines) + "\n"


def show_off(names):
    return ", ".join(names) or "none"


def compare(runs, tasks):
    off = [show_off(json.loads((run / "manifest.json").read_text()).get("off", [])) for run in runs]
    lines = [
        "| Task | Capability | Variant | " + " | ".join(run.name for run in runs) + " | Gap |",
        "|---|---|---|" + "---|" * len(runs) + "---|",
        "| Steering off | | | " + " | ".join(off) + " | |",
    ]
    for task in tasks:
        for variant in variants(task):
            rates, cells = [], []
            for run in runs:
                results = [json.loads(path.read_text()) for path in (run / task["name"] / variant["name"]).glob("*/result.json")]
                passed = sum(result["passed"] for result in results)
                rates.append((passed, len(results)))
                missed = sorted({result["missed"] or "?" for result in results if not result["passed"]}, key=lambda stage: STAGES.index(stage) if stage in STAGES else len(STAGES))
                cells.append(f"{passed}/{len(results)}" + (f" ({', '.join(missed)})" if missed else "") if results else "")
            if not any(total for _, total in rates):
                continue
            ran = [(passed, total) for passed, total in rates if total]
            good = [total and passed * 3 >= total * 2 for passed, total in rates]
            bad = [total and passed * 3 <= total for passed, total in rates]
            if task.get("regression") and not all(passed == total for passed, total in ran):
                gap = "REGRESSION: " + ", ".join(run.name for run, (passed, total) in zip(runs, rates) if total and passed < total)
            elif task.get("regression"):
                gap = "regression: ok"
            elif all(passed == total for passed, total in ran):
                gap = "all pass: too easy"
            elif not any(passed for passed, _ in ran):
                gap = "all fail: model or task"
            elif good[0]:
                gap = "others"
            elif bad[0] and any(good[1:]):
                gap = runs[0].name
            else:
                gap = "unclear: more trials"
            cells = " | ".join(cells)
            lines.append(f"| {task['name']} | {task['capability']} | {variant['name']} | {cells} | {gap} |")
    return "\n".join(lines) + "\n"


def git(*args, cwd, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True).stdout


if __name__ == "__main__":
    main()
