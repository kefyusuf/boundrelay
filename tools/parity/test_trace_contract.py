from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import tools.parity.verify_m0 as verifier
from tools.parity.normalize import read_jsonl, validate_raw_events

ROOT = Path(__file__).resolve().parents[2]


def raw_event(source: str = "go") -> dict[str, object]:
    return {
        "schema_version": "1.0", "event_id": "evt-1", "run_id": "run-1",
        "sequence": 1, "type": "run.created",
        "timestamp": "2026-09-30T00:00:00Z", "source": source, "data": {},
    }


def event(event_type: str, data: dict[str, object] | None = None) -> dict[str, object]:
    return {"type": event_type, "data": data or {}}


class TraceContractTests(unittest.TestCase):
    def require_helper(self, name: str):
        helper = getattr(verifier, name, None)
        if not callable(helper):
            self.fail(f"verify_m0 must expose {name}")
        return helper

    def test_requires_the_canonical_lifecycle_sequence_for_each_m0_path(self) -> None:
        assert_sequence = self.require_helper("_assert_lifecycle_sequence")
        canonical = {
            ("deterministic", "SUCCEEDED"): [
                "run.created",
                "run.started",
                "step.started",
                "route.selected",
                "step.completed",
                "step.started",
                "step.completed",
                "run.completed",
            ],
            ("model", "SUCCEEDED"): [
                "run.created",
                "run.started",
                "step.started",
                "model.requested",
                "model.completed",
                "route.selected",
                "step.completed",
                "step.started",
                "step.completed",
                "run.completed",
            ],
            ("model", "FAILED"): [
                "run.created",
                "run.started",
                "step.started",
                "model.requested",
                "model.completed",
                "route.rejected",
                "step.failed",
                "run.failed",
            ],
        }

        for (mode, status), event_types in canonical.items():
            with self.subTest(mode=mode, status=status):
                assert_sequence(
                    [event(event_type) for event_type in event_types],
                    mode=mode,
                    expected_status=status,
                    label=f"{mode}/{status}",
                )

        incomplete = [event(event_type) for event_type in canonical[("model", "SUCCEEDED")]]
        del incomplete[1]
        with self.assertRaisesRegex(AssertionError, "event sequence"):
            assert_sequence(
                incomplete,
                mode="model",
                expected_status="SUCCEEDED",
                label="model/SUCCEEDED",
            )

    def test_binds_lifecycle_context_and_classify_steps_to_the_requested_case(self) -> None:
        assert_context = self.require_helper("_assert_trace_context")
        valid = [
            event("run.created", {
                "scenario_id": "support-triage",
                "case_id": "billing-duplicate-charge",
                "mode": "model",
            }),
            event("run.started", {
                "case_id": "billing-duplicate-charge",
                "mode": "model",
            }),
            event("step.started", {"step": "classify"}),
            event("model.requested", {"case_id": "billing-duplicate-charge"}),
            event("model.completed", {
                "case_id": "billing-duplicate-charge",
                "decision": {"route": "billing", "confidence": 0.98},
            }),
            event("step.completed", {"step": "classify", "route": "billing"}),
        ]

        assert_context(
            valid,
            expected_case_id="billing-duplicate-charge",
            expected_mode="model",
            label="Python billing/model",
        )

        for field in ("scenario_id", "case_id", "mode"):
            with self.subTest(event="run.created", field=field):
                invalid = deepcopy(valid)
                invalid[0]["data"][field] = "wrong"
                with self.assertRaisesRegex(AssertionError, "run.created"):
                    assert_context(
                        invalid,
                        expected_case_id="billing-duplicate-charge",
                        expected_mode="model",
                        label="Python billing/model",
                    )

        for field in ("case_id", "mode"):
            with self.subTest(event="run.started", field=field):
                invalid = deepcopy(valid)
                invalid[1]["data"][field] = "wrong"
                with self.assertRaisesRegex(AssertionError, "run.started"):
                    assert_context(
                        invalid,
                        expected_case_id="billing-duplicate-charge",
                        expected_mode="model",
                        label="Python billing/model",
                    )

        for index in (2, 5):
            with self.subTest(classify_event=index):
                invalid = deepcopy(valid)
                invalid[index]["data"]["step"] = "specialist.billing"
                with self.assertRaisesRegex(AssertionError, "classify"):
                    assert_context(
                        invalid,
                        expected_case_id="billing-duplicate-charge",
                        expected_mode="model",
                        label="Python billing/model",
                    )

        for index in (3, 4):
            with self.subTest(model_event=index):
                invalid = deepcopy(valid)
                invalid[index]["data"]["case_id"] = "wrong-case"
                with self.assertRaisesRegex(AssertionError, "wrong case_id"):
                    assert_context(
                        invalid,
                        expected_case_id="billing-duplicate-charge",
                        expected_mode="model",
                        label="Python billing/model",
                    )

    def test_success_classify_completion_route_must_match_the_result(self) -> None:
        with self.assertRaisesRegex(AssertionError, "classify"):
            verifier._assert_expected_behavior(
                case={"expected_route": "billing"},
                result={
                    "status": "SUCCEEDED",
                    "selected_route": "billing",
                    "specialist_invoked": True,
                    "failure_code": None,
                },
                events=[
                    event("model.completed", {"decision": {"route": "billing", "confidence": 0.98}}),
                    event("route.selected", {"route": "billing", "confidence": 0.98}),
                    event("step.completed", {"step": "classify", "route": "general"}),
                    event("step.started", {"step": "specialist.billing"}),
                ],
                label="TypeScript billing/model",
            )

    def test_model_completed_route_must_match_the_selected_outcome(self) -> None:
        with self.assertRaisesRegex(AssertionError, "model.completed"):
            verifier._assert_expected_behavior(
                case={"expected_route": "billing"},
                result={
                    "status": "SUCCEEDED",
                    "selected_route": "billing",
                    "specialist_invoked": True,
                    "failure_code": None,
                },
                events=[
                    event("model.completed", {"decision": {"route": "general", "confidence": 0.98}}),
                    event("route.selected", {"route": "billing", "confidence": 0.98}),
                    event("step.completed", {"step": "classify", "route": "billing"}),
                    event("step.started", {"step": "specialist.billing"}),
                ],
                label="TypeScript billing/model",
            )

    def test_terminal_payload_fields_must_match_the_result(self) -> None:
        result = {
            "status": "SUCCEEDED",
            "selected_route": "billing",
            "failure_code": None,
        }
        with self.assertRaisesRegex(AssertionError, "terminal payload"):
            verifier._assert_terminal_status(
                [event("run.completed", {"status": "FAILED", "route": "general"})],
                expected_status="SUCCEEDED",
                result=result,
                label="TypeScript billing/model",
            )

    def test_scenario_requires_exactly_one_success_case_per_route(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            scenario_path = Path(directory) / "support-triage.yaml"
            scenario_path.write_text(
                """schema_version: \"1.0\"
scenario_id: support-triage
routes: [billing, technical, general]
cases:
  - id: billing-a
    request: A
    expected_route: billing
  - id: billing-b
    request: B
    expected_route: billing
  - id: general-a
    request: C
    expected_route: general
  - id: invalid-model-route
    request: D
    expected_failure_code: INVALID_ROUTE_DECISION
""",
                encoding="utf-8",
            )
            with patch.object(verifier, "SCENARIO_PATH", scenario_path):
                with self.assertRaisesRegex(AssertionError, "one success case per route"):
                    verifier._scenario_cases()


class RawEventSchemaTests(unittest.TestCase):
    """Issue #46: the canonical schema must admit every supported emitter
    (typescript/python/go) and raw validation must run before normalization."""

    def test_source_enum_admits_all_supported_languages(self) -> None:
        schema = json.loads(
            (ROOT / "contracts/events/run-event.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["source"]["enum"],
                         ["typescript", "python", "go"])
        self.assertEqual(schema["properties"]["schema_version"]["const"], "1.0")

    def test_raw_events_pass_for_each_supported_source(self) -> None:
        for source in ("typescript", "python", "go"):
            with self.subTest(source=source):
                validate_raw_events([raw_event(source)], expected_source=source,
                                    label=f"{source} raw")

    def test_raw_validation_rejects_contract_violations(self) -> None:
        cases = {}
        unknown_source = raw_event(); unknown_source["source"] = "rust"
        cases["unknown source"] = unknown_source
        missing = raw_event(); del missing["run_id"]
        cases["missing required field"] = missing
        bad_timestamp = raw_event(); bad_timestamp["timestamp"] = "not-a-timestamp"
        cases["invalid timestamp format"] = bad_timestamp
        extra = raw_event(); extra["surprise"] = True
        cases["additional property"] = extra
        bad_sequence = raw_event(); bad_sequence["sequence"] = "1"
        cases["sequence wrong type"] = bad_sequence
        unknown_type = raw_event(); unknown_type["type"] = "run.exploded"
        cases["unknown event type"] = unknown_type
        for name, event in cases.items():
            with self.subTest(case=name):
                with self.assertRaisesRegex(ValueError, "canonical event schema"):
                    validate_raw_events([event], label="test trace")

    def test_raw_validation_rejects_source_mismatch(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not match expected source"):
            validate_raw_events([raw_event("python")], expected_source="go",
                                label="go raw")

    @unittest.skipUnless(shutil.which("go"), "Go toolchain not available")
    def test_actual_go_trace_satisfies_canonical_schema(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
            trace = Path(directory) / "go.jsonl"
            completed = subprocess.run(
                ["go", "run", "./internal/m0/cmd", "--mode", "deterministic",
                 "--case", "billing-duplicate-charge", "--trace", str(trace)],
                cwd=str(ROOT / "go"), text=True, capture_output=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            events = read_jsonl(trace)
            self.assertTrue(all(event["source"] == "go" for event in events))
            validate_raw_events(events, expected_source="go", label="real Go trace")


if __name__ == "__main__":
    unittest.main()
