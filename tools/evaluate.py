"""M6/M7 regression evaluator: run canonical cases through the language CLIs
(ts,py by default; Go joins every canonical scenario via --languages),
normalize the evidence, and compare it against the recorded goldens.

Fail-closed: a missing golden, a failed language run, a cross-language
divergence, or a golden divergence is a tooling error (exit 2). Goldens are
recorded only through --regenerate, which refuses to run on top of uncommitted
tracked changes and prints a review-visible diff.

Standalone tool: plain Python + PyYAML + jsonschema (raw-envelope
validation), no lesson imports.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.parity.normalize import validate_raw_events  # noqa: E402
SCENARIOS = ("support-triage", "order-investigation", "support-handoff",
             "order-brief", "order-brief-recovery", "order-closure")
GOLDEN_ROOT = ROOT / "fixtures/goldens"
# M7 three-language extension: --languages selects a subset of ts,py,go; Go
# covers the M0/M3 showcase pair, the M1 bounded-tool-loop lesson, the M2
# support-handoff lesson, the M4 order-brief-recovery lesson, and the M5
# order-closure lesson (every canonical scenario), and is a tooling error
# for scenarios outside the canonical set.
LANGUAGE_NAMES = {"ts": "typescript", "py": "python", "go": "go"}
LANGUAGE_ORDER = ("ts", "py", "go")
DEFAULT_LANGUAGES = ("ts", "py")
GO_SCENARIOS = ("support-triage", "order-brief", "order-investigation",
                "support-handoff", "order-brief-recovery", "order-closure")
GO_MODULE_ROOT = ROOT / "go"
GO_CLI_TARGETS = {"support-triage": "./internal/m0/cmd",
                  "order-brief": "./internal/m3/cmd",
                  "order-investigation": "./internal/m1/cmd",
                  "support-handoff": "./internal/m2/cmd",
                  "order-brief-recovery": "./internal/m4/cmd",
                  "order-closure": "./internal/m5/cmd"}
FLOW_KEYS = {"python": ("result", "events"),
             "typescript": ("ts_result", "ts_events"),
             "go": ("go_result", "go_events")}
PHASES_KEY = {"python": "phases", "typescript": "ts_phases", "go": "go_phases"}
_go_cli_cache: dict[str, Path] = {}
TS_ROOTS = {
    "support-triage": "lessons/00-workflow-or-agent/typescript",
    "order-investigation": "lessons/01-bounded-tool-loop/typescript",
    "support-handoff": "lessons/02-routing-handoff/typescript",
    "order-brief": "lessons/03-parallel-fanout-fanin/typescript",
    "order-brief-recovery": "lessons/04-durable-state-recovery/typescript",
    "order-closure": "lessons/05-side-effects-approval/typescript",
}
PY_MODULES = {
    "support-triage": "boundrelay_m0", "order-investigation": "boundrelay_m1",
    "support-handoff": "boundrelay_m2", "order-brief": "boundrelay_m3",
    "order-brief-recovery": "boundrelay_m4", "order-closure": "boundrelay_m5",
}
PY_SRC = [ROOT / f"lessons/{d}/python/src" for d in (
    "00-workflow-or-agent", "01-bounded-tool-loop", "02-routing-handoff",
    "03-parallel-fanout-fanin", "04-durable-state-recovery",
    "05-side-effects-approval")]


class ToolingError(RuntimeError):
    """Missing or divergent evidence: the evaluator fails closed."""


def scenario_cases(scenario_id: str) -> list[dict[str, str | None]]:
    """Discover the canonical case keys; M0 keys are '<case_id>@<mode>'."""
    path = ROOT / f"fixtures/scenarios/{scenario_id}.yaml"
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    specs: list[dict[str, str | None]] = []
    if scenario_id == "support-triage":
        for case in document["cases"]:
            if "expected_route" in case:
                for mode in ("deterministic", "model"):
                    specs.append({"key": f"{case['id']}@{mode}",
                                  "case_id": case["id"], "mode": mode})
            elif case.get("expected_failure_code") == "INVALID_ROUTE_DECISION":
                specs.append({"key": f"{case['id']}@model",
                              "case_id": case["id"], "mode": "model"})
            else:
                raise ToolingError(f"Unsupported M0 case expectation: {case}")
        if len(specs) != 7:
            raise ToolingError(f"M0 must expose seven canonical runs, got {len(specs)}")
        return specs
    key_field = "case_id" if scenario_id in ("order-brief", "order-brief-recovery",
                                             "order-closure") else "id"
    mode_field = {"order-investigation": "mode", "support-handoff": "router_mode",
                  "order-brief": "execution_mode"}.get(scenario_id)
    for case in document["cases"]:
        specs.append({"key": case[key_field], "case_id": case[key_field],
                      "mode": case.get(mode_field) if mode_field else None})
    return specs


def _spawn(command: list[str]) -> tuple[int, str, str]:
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    sources = os.pathsep.join(str(path) for path in PY_SRC)
    env["PYTHONPATH"] = sources + (os.pathsep + existing if existing else "")
    process = subprocess.run(command, cwd=str(ROOT), env=env, text=True, capture_output=True)
    return process.returncode, process.stdout, process.stderr


def parse_languages(raw: str | None) -> tuple[str, ...]:
    """A non-empty comma-separated subset of ts,py,go in canonical order."""
    if raw is None:
        return DEFAULT_LANGUAGES
    tokens = [token.strip() for token in raw.split(",") if token.strip()]
    unknown = [token for token in tokens if token not in LANGUAGE_NAMES]
    if not tokens or unknown:
        raise ToolingError(
            f"--languages must be a comma-separated subset of ts,py,go; "
            f"unknown tokens: {unknown}")
    return tuple(token for token in LANGUAGE_ORDER if token in tokens)


def _go_cli_exe(scenario_id: str) -> Path:
    """Build the scenario's Go CLI once per session into a session temp exe
    and reuse it: avoids `go run`'s exit-code wrapping and temp-exe AV
    flakiness on Windows."""
    exe = _go_cli_cache.get(scenario_id)
    if exe is not None:
        return exe
    target = GO_CLI_TARGETS[scenario_id]
    suffix = ".exe" if os.name == "nt" else ""
    exe = Path(tempfile.gettempdir()) / f"boundrelay-{scenario_id}-go-cli{suffix}"
    build = subprocess.run(["go", "build", "-o", str(exe), target],
                           cwd=str(GO_MODULE_ROOT), text=True, capture_output=True)
    if build.returncode != 0:
        raise ToolingError(
            f"go build failed for {target}: {build.stderr.strip()[:400]}")
    _go_cli_cache[scenario_id] = exe
    return exe


def _git_status() -> str:
    return subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=str(ROOT), text=True, capture_output=True).stdout


def _command(scenario_id: str, language: str, args: list[str]) -> list[str]:
    if language == "python":
        return [sys.executable, "-m", PY_MODULES[scenario_id], *args]
    if language == "go":
        return [str(_go_cli_exe(scenario_id)), *args]
    return [shutil.which("npm") or "npm", "--silent",
            "--prefix", str(ROOT / TS_ROOTS[scenario_id]), "run", "run", "--", *args]


def _cli_result(code: int, stdout: str, stderr: str, label: str) -> dict:
    if code != 0:
        raise ToolingError(f"{label} failed (exit {code}): {stderr.strip()[:400]}")
    lines = [line for line in stdout.splitlines() if line.strip()]
    if len(lines) != 1:
        raise ToolingError(f"{label} must print exactly one JSON result line")
    value = json.loads(lines[0])
    if not isinstance(value, dict):
        raise ToolingError(f"{label} result must be a JSON object")
    return value


def _read_trace(path: Path, label: str, expected_source: str | None = None) -> list[dict]:
    if not path.exists():
        raise ToolingError(f"{label}: trace file missing: {path}")
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        if not isinstance(event, dict):
            raise ToolingError(f"{label}: trace records must be objects")
        events.append(event)
    try:
        validate_raw_events(events, expected_source=expected_source, label=label)
    except ValueError as error:
        raise ToolingError(str(error)) from error
    return events


M4_PHASES = {
    "parallel-clean-complete": (("fresh", False),),
    "parallel-crash-resume": (("fresh", True), ("resume", False)),
    "parallel-crash-resume-partial": (("fresh", True), ("resume", False)),
    "parallel-cancel-resume": (("fresh", False), ("resume", False)),
    "parallel-replay-from-checkpoint": (("fresh", False), ("replay", False)),
    "parallel-corrupt-state": (("fresh", False), ("corrupt-resume", False)),
}
M5_PHASES = {
    "approval-granted-effect-once": (("fresh", False),),
    "approval-rejected-no-effect": (("fresh", False),),
    "retry-before-submit": (("fresh", True), ("resume", False)),
    "crash-submit-window-resolved": (("fresh", True), ("resume", False)),
    "sink-unavailable-unknown": (("fresh", True), ("resume", False)),
    "duplicate-key-suppressed": (("fresh", False), ("duplicate", False)),
}
PHASES = {"order-brief-recovery": M4_PHASES, "order-closure": M5_PHASES}


def _phased_language_flow(scenario_id: str, case_key: str, workdir: Path,
                          language: str) -> dict:
    state_dir = workdir / f"{case_key}.{language}.state"
    events: list[dict] = []
    phases: list[dict] = []
    result: dict | None = None
    run_id: str | None = None
    for kind, crash in PHASES[scenario_id][case_key]:
        trace = workdir / f"{case_key}.{language}.{kind}.jsonl"
        args = ["--case", case_key, "--trace", str(trace), "--state-dir", str(state_dir)]
        if kind == "resume":
            args.append("--resume")
        if kind == "replay":
            args += ["--replay-from", str(state_dir / run_id / "checkpoints" / "step-1.json")]
        label = f"{language} CLI {kind} phase for {scenario_id}/{case_key}"
        if kind == "corrupt-resume":
            code = _corrupt_resume_probe(scenario_id, case_key, workdir, language, state_dir)
            phases.append({"kind": kind, "exit_code": code, "crashed": False})
            continue
        code, stdout, stderr = _spawn(_command(scenario_id, language, args))
        phases.append({"kind": kind, "exit_code": code, "crashed": bool(crash)})
        if crash:
            if code != 2 or stdout.strip():
                raise ToolingError(f"{label} must exit 2 without a result line: {stderr.strip()[:200]}")
        else:
            result = _cli_result(code, stdout, stderr, label)
            run_id = result.get("run_id")
        if trace.exists():
            events += _read_trace(trace, label, expected_source=language)
    if result is None:
        raise ToolingError(f"{scenario_id}/{case_key}: no phase produced a result")
    return {"result": result, "events": events, "phases": phases}


def _corrupt_resume_probe(scenario_id: str, case_key: str, workdir: Path,
                          language: str, state_dir: Path) -> int:
    tampered = workdir / f"{case_key}.{language}.tampered"
    shutil.copytree(state_dir, tampered)
    state_path = next((entry / "state.json" for entry in sorted(tampered.iterdir())
                       if (entry / "state.json").is_file()), None)
    if state_path is None:
        raise ToolingError(f"{scenario_id}/{case_key}: no state document to tamper")
    document = json.loads(state_path.read_text(encoding="utf-8"))
    document["steps"][1]["output"]["payment_status"] = "UNPAID"
    state_path.write_text(json.dumps(document), encoding="utf-8")
    trace = workdir / f"{case_key}.{language}.corrupt-resume.jsonl"
    args = ["--case", case_key, "--trace", str(trace), "--state-dir", str(tampered), "--resume"]
    label = f"{language} CLI corrupt-resume phase for {scenario_id}/{case_key}"
    code, stdout, stderr = _spawn(_command(scenario_id, language, args))
    if code != 2 or stdout.strip():
        raise ToolingError(f"{label} must exit 2 without a result line: {stderr.strip()[:200]}")
    return code


def _run_language_flow(scenario_id: str, spec: dict, workdir: Path,
                       language: str) -> dict:
    label = f"{language} CLI for {scenario_id}/{spec['key']}"
    if scenario_id in PHASES:
        return _phased_language_flow(scenario_id, spec["key"], workdir, language)
    trace = workdir / f"{spec['key']}.{language}.jsonl"
    args = ["--case", str(spec["case_id"]), "--trace", str(trace)]
    if spec["mode"] is not None:
        args = ["--mode", str(spec["mode"]), *args]
    code, stdout, stderr = _spawn(_command(scenario_id, language, args))
    result = _cli_result(code, stdout, stderr, label)
    return {"result": result, "events": _read_trace(trace, label, expected_source=language)}


def run_flow(scenario_id: str, spec: dict, workdir: Path,
             languages: tuple[str, ...] = DEFAULT_LANGUAGES) -> dict:
    flow: dict = {"languages": [LANGUAGE_NAMES[token] for token in languages]}
    for token in languages:
        name = LANGUAGE_NAMES[token]
        language_flow = _run_language_flow(scenario_id, spec, workdir, name)
        result_key, events_key = FLOW_KEYS[name]
        flow[result_key] = language_flow["result"]
        flow[events_key] = language_flow["events"]
        if language_flow.get("phases") is not None:
            flow[PHASES_KEY[name]] = language_flow["phases"]
    return flow


def project_result(result: dict) -> dict:
    """The gate-style business projection: everything but volatile fields."""
    return {key: value for key, value in result.items()
            if key not in ("run_id", "trace_path", "state_dir")}


def event_sequence(events: list[dict]) -> list[dict]:
    """Ordered [{type, step_name}...]; union across phases (crash phases
    contribute their prefix and carry no terminal event).

    Concurrent worker-event windows are canonically reordered (per worker,
    started before terminal before checkpoint) so the golden sequence is
    language-agnostic: the TypeScript and Python executors admit queued
    workers at different points relative to a sibling's completion, and both
    orderings are valid schedules of the same run."""
    sequence = []
    for event in events:
        data = event.get("data") if isinstance(event.get("data"), dict) else {}
        sequence.append({"type": event["type"],
                         "step_name": data.get("step_name") or data.get("step")})
    return _canonical_worker_windows(sequence)


def _canonical_worker_windows(sequence: list[dict]) -> list[dict]:
    worker_ids = ("order-details", "payment-status", "delivery-status")
    result: list[dict] = []
    window: list[tuple[int, int, int, dict]] = []

    def flush() -> None:
        window.sort(key=lambda entry: entry[:3])
        result.extend(entry[3] for entry in window)
        window.clear()

    for entry in sequence:
        name = entry["step_name"] or ""
        if entry["type"] in ("step.started", "step.completed", "step.failed") \
                and name.startswith("worker."):
            worker = name[len("worker."):]
            if worker in worker_ids:
                rank = 0 if entry["type"] == "step.started" else 1
                window.append((worker_ids.index(worker), rank, 1, entry))
                continue
        if entry["type"] == "checkpoint.saved" and name in worker_ids:
            window.append((worker_ids.index(name), 2, 2, entry))
            continue
        flush()
        result.append(entry)
    flush()
    return result


def flow_evidence(flow: dict) -> dict:
    """Cross-language parity, then the normalized golden evidence. Every
    language the flow ran must agree on the result projection, the
    canonical event sequence, and the attribution."""
    languages = flow.get("languages") or ["typescript", "python"]
    result_keys = [FLOW_KEYS[name][0] for name in languages]
    events_keys = [FLOW_KEYS[name][1] for name in languages]
    # Raw-contract gate before any normalization/projection: a malformed
    # envelope or an unexpected source is a tooling error even if the
    # normalized projection would coincidentally match a golden.
    for name, events_key in zip(languages, events_keys):
        try:
            validate_raw_events(flow[events_key], expected_source=name,
                                label=f"{name} raw events")
        except ValueError as error:
            raise ToolingError(str(error)) from error
    projections = [project_result(flow[key]) for key in result_keys]
    sequences = [event_sequence(flow[key]) for key in events_keys]
    for index in range(1, len(languages)):
        if projections[index] != projections[0]:
            raise ToolingError(
                f"{languages[0]} and {languages[index]} result projections diverge: "
                f"{json.dumps(projections[index])[:300]} vs {json.dumps(projections[0])[:300]}")
        if sequences[index] != sequences[0]:
            raise ToolingError(
                f"{languages[0]} and {languages[index]} event sequences diverge: "
                f"{json.dumps(sequences[index])[:300]} vs {json.dumps(sequences[0])[:300]}")
        if flow[result_keys[index]].get("attribution") != flow[result_keys[0]].get("attribution"):
            raise ToolingError(
                f"{languages[0]} and {languages[index]} attributions diverge")
    return {"languages": list(languages),
            "result_projection": projections[0],
            "event_sequence": sequences[0],
            "attribution": flow[result_keys[0]]["attribution"]}


def _latency_table(scenario_id: str) -> dict:
    document = yaml.safe_load(
        (ROOT / f"fixtures/scenarios/{scenario_id}.yaml").read_text(encoding="utf-8"))
    return (document.get("attribution") or {}).get("latency_ms") or {}


def validate_attribution(scenario_id: str, attribution: object,
                         sequence: list[dict]) -> None:
    """Attribution completeness: present, totals equal the per-step sum,
    every executed step (event_sequence step names) attributed, and every
    attributed name drawn from the scenario's fixture table."""
    label = f"{scenario_id}: "
    if not isinstance(attribution, dict) or set(attribution) != {"steps", "totals"}:
        raise ToolingError(f"{label}result attribution block is missing or malformed")
    steps, totals = attribution["steps"], attribution["totals"]
    if not isinstance(steps, list) or not steps:
        raise ToolingError(f"{label}attribution.steps must be a non-empty list")
    latency_sum = cost_sum = attempts_sum = 0
    attributed: set[str] = set()
    for record in steps:
        if not isinstance(record, dict) or set(record) != {
                "step_name", "latency_ms", "cost_cents", "attempts"}:
            raise ToolingError(f"{label}malformed attribution step record: {record!r}")
        name = record["step_name"]
        if name in attributed:
            raise ToolingError(f"{label}duplicate attribution record for {name}")
        attributed.add(name)
        values = (record["latency_ms"], record["cost_cents"], record["attempts"])
        if (any(type(value) is not int for value in values)
                or values[0] < 0 or values[1] < 0 or values[2] < 1):
            raise ToolingError(f"{label}invalid attribution values for {name}")
        latency_sum += values[0]
        cost_sum += values[1]
        attempts_sum += values[2]
    if totals != {"latency_ms": latency_sum, "cost_cents": cost_sum,
                  "attempts": attempts_sum}:
        raise ToolingError(
            f"{label}attribution totals {totals} do not equal the per-step sum "
            f"(latency {latency_sum}, cost {cost_sum}, attempts {attempts_sum})")
    table = _latency_table(scenario_id)
    unknown = attributed - set(table)
    if unknown:
        raise ToolingError(f"{label}attribution names outside the scenario table: {sorted(unknown)}")
    executed = set()
    for entry in sequence:
        name = entry.get("step_name")
        if not name:
            continue
        # checkpoint.saved events carry the bare worker id; attribution names
        # live in the scenario table's namespace ('worker.<id>').
        if name not in table and f"worker.{name}" in table:
            name = f"worker.{name}"
        executed.add(name)
    missing = executed - attributed
    if missing:
        raise ToolingError(
            f"{label}executed steps missing from attribution: {sorted(missing)}")


def compare_with_golden(scenario_id: str, case_key: str, actual: dict) -> dict:
    path = GOLDEN_ROOT / scenario_id / f"{case_key}.json"
    if not path.exists():
        raise ToolingError(f"Missing golden for {scenario_id}/{case_key}: {path}")
    golden = json.loads(path.read_text(encoding="utf-8"))
    for field in ("result_projection", "event_sequence", "attribution"):
        if golden.get(field) != actual[field]:
            raise ToolingError(
                f"Golden divergence for {scenario_id}/{case_key} in {field}: "
                f"{json.dumps(actual[field])[:300]} vs {json.dumps(golden.get(field))[:300]}")
    return golden


BEHAVIOR_PATHS = ("fixtures/", "lessons/", "contracts/")


def _assert_clean_worktree() -> None:
    """Refuse regeneration when uncommitted tracked changes could alter the
    recorded behavior (fixtures, lesson sources, contracts). Harness-only
    edits (tools/) cannot change what the CLIs produce and are tolerated."""
    behavior = [line for line in _git_status().splitlines()
                if line.strip() and line[3:].startswith(BEHAVIOR_PATHS)]
    if behavior:
        raise ToolingError(
            "Golden regeneration requires committed behavior sources; "
            "uncommitted changes touch behavior-bearing paths:\n" + "\n".join(behavior))


def regenerate(scenario_id: str, case_key: str) -> str:
    """Record the current behavior as the golden (TS projection canonical;
    refuses to record diverging languages)."""
    _assert_clean_worktree()
    spec = next((entry for entry in scenario_cases(scenario_id)
                 if entry["key"] == case_key), None)
    if spec is None:
        raise ToolingError(f"Unknown case key {case_key} for {scenario_id}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        flow = run_flow(scenario_id, spec, Path(directory))
    actual = flow_evidence(flow)
    validate_attribution(scenario_id, actual["attribution"], actual["event_sequence"])
    golden = {"scenario_id": scenario_id, "case_key": case_key,
              "languages": ["typescript", "python"], **actual}
    path = GOLDEN_ROOT / scenario_id / f"{case_key}.json"
    diff = ""
    existed = path.exists()
    if existed:
        previous = path.read_text(encoding="utf-8")
        diff = "".join(difflib.unified_diff(
            previous.splitlines(True),
            (json.dumps(golden, indent=2) + "\n").splitlines(True),
            fromfile=f"golden/{scenario_id}/{case_key} (previous)",
            tofile=f"golden/{scenario_id}/{case_key} (regenerated)"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(golden, indent=2) + "\n", encoding="utf-8")
    if diff:
        return diff
    return f"No changes: {scenario_id}/{case_key} golden matches current behavior" if existed \
        else f"Golden written (new): {scenario_id}/{case_key}"


def scenario_languages(scenario_id: str,
                       languages: tuple[str, ...]) -> tuple[str, ...]:
    """The scenario's effective languages: the requested subset intersected
    with what the scenario can run. Since the M5 Go port every canonical
    scenario accepts all three languages; the guard below remains as the
    fail-closed defense for a requested language no scenario can run."""
    available = ("ts", "py", "go") if scenario_id in GO_SCENARIOS else ("ts", "py")
    effective = tuple(token for token in languages if token in available)
    if not effective:
        raise ToolingError(
            f"--languages {list(languages)} cannot run {scenario_id}: "
            f"available languages are {list(available)}")
    return effective


def evaluate(scenarios: list[str] | None = None, report_path: Path | None = None,
             only_case: str | None = None,
             languages: tuple[str, ...] = DEFAULT_LANGUAGES) -> dict:
    selected = [name for name in SCENARIOS
                if scenarios is None or name in scenarios]
    effective_languages = {name: scenario_languages(name, languages)
                           for name in selected}
    records = []
    for scenario_id in selected:
        scenario_language_set = effective_languages[scenario_id]
        for spec in scenario_cases(scenario_id):
            if only_case is not None and spec["key"] != only_case:
                continue
            record: dict = {"scenario_id": scenario_id, "case_key": spec["key"]}
            try:
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
                    flow = run_flow(scenario_id, spec, Path(directory),
                                    languages=scenario_language_set)
                actual = flow_evidence(flow)
                validate_attribution(scenario_id, actual["attribution"],
                                     actual["event_sequence"])
                compare_with_golden(scenario_id, spec["key"], actual)
                record.update({"status": "PASS", "languages": actual["languages"]})
            except ToolingError as error:
                record.update({"status": "FAIL", "error": str(error)})
            records.append(record)
    totals = {"passed": sum(1 for record in records if record["status"] == "PASS"),
              "failed": sum(1 for record in records if record["status"] == "FAIL")}
    report = {"schema_version": "1.0",
              "generated_at": datetime.now(timezone.utc).isoformat(
                  timespec="seconds").replace("+00:00", "Z"),
              "scope": selected, "cases": records, "totals": totals}
    if report_path is not None:
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--all", action="store_true", help="evaluate all 38 canonical cases")
    parser.add_argument("--scenario", action="append", default=[],
                        help="limit the scope (repeatable)")
    parser.add_argument("--case", help="single case key (requires exactly one --scenario)")
    parser.add_argument("--languages", default=None,
                        help="comma-separated subset of ts,py,go (default ts,py)")
    parser.add_argument("--regenerate", nargs=2, metavar=("SCENARIO", "CASE_KEY"),
                        help="record a golden for the case from current behavior")
    parser.add_argument("--report", type=Path, help="write evaluation-report.json here")
    options = parser.parse_args(argv)
    try:
        if options.regenerate:
            diff = regenerate(options.regenerate[0], options.regenerate[1])
            print(diff if diff else
                  f"Golden written (new): {options.regenerate[0]}/{options.regenerate[1]}")
            return 0
        languages = parse_languages(options.languages)
        if not options.all and not options.scenario:
            parser.error("one of --all, --scenario or --regenerate is required")
        if options.case and len(options.scenario) != 1:
            raise ToolingError("--case requires exactly one --scenario")
        report = evaluate(options.scenario or list(SCENARIOS),
                          report_path=options.report, only_case=options.case,
                          languages=languages)
    except ToolingError as error:
        print(f"tooling error: {error}", file=sys.stderr)
        return 2
    print(f"evaluated {report['totals']['passed'] + report['totals']['failed']} cases: "
          f"{report['totals']['passed']} PASS, {report['totals']['failed']} FAIL")
    return 0 if report["totals"]["failed"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())

