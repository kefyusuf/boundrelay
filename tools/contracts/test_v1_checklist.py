"""Executable linkage for docs/production-checklist.md.

Convention (also documented in the checklist): the Proof ids cell is a
comma-separated list of tokens `inv:<ID>`, `fail:<ID>` or
`probe:<dotted.path>`. Free-form prose and ranges are rejected. Every
token must resolve (invariant catalog, failure matrix, or an importable
unittest class/method), claim IDs must be unique, and the listed gate
must actually execute the proof: invariant owners are the lesson
milestone gates (covered transitively through the verify chain, whose
links are themselves text-checked), failure rows are owned by the M6
chaos replay, and probes by the gate that runs their module.
"""
import importlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECKLIST = ROOT / 'docs/production-checklist.md'
INVARIANT_FILES = {
    0: 'lessons/00-workflow-or-agent/invariants.yaml',
    1: 'lessons/01-bounded-tool-loop/invariants.yaml',
    2: 'lessons/02-routing-handoff/invariants.yaml',
    3: 'lessons/03-parallel-fanout-fanin/invariants.yaml',
    4: 'lessons/04-durable-state-recovery/invariants.yaml',
    5: 'lessons/05-side-effects-approval/invariants.yaml',
}
ROW = re.compile(
    r'^\| (V1-[SEORVCP][0-9]+) \| (.+?) \| '
    r'(scripts/verify_m\d+\.py|\.github/workflows/p5\.yml) \| (.+?) \|$', re.M)
TOKEN = re.compile(r'^(inv|fail|probe):(.+)$')
# Probe module -> gate that executes it. The linkage test additionally
# verifies the executing gate's text references the probe module.
PROBE_GATES = {
    'tools.contracts.test_m6_contracts': 'scripts/verify_m6.py',
    'tools.parity.test_m6_evaluation': 'scripts/verify_m6.py',
    'tools.parity.test_trace_contract': 'scripts/verify_m0.py',
    'tools.parity.test_v1_inspector': '.github/workflows/p5.yml',
}


def checklist_rows(text=None):
    rows = ROW.findall(CHECKLIST.read_text(encoding='utf-8') if text is None else text)
    assert rows, 'checklist rows must use the fixed five-column format'
    return rows


def invariant_ids():
    import yaml
    ids = set()
    for relative in INVARIANT_FILES.values():
        catalog = yaml.safe_load((ROOT / relative).read_text(encoding='utf-8'))
        ids.update(entry['id'] for entry in catalog['invariants'])
    return ids


def matrix_row_ids():
    import yaml
    document = yaml.safe_load((ROOT / 'fixtures/failure-matrix.yaml').read_text(encoding='utf-8'))
    return {row['failure_id'] for row in document['rows']}


def _gate_text(gate):
    texts = [(ROOT / gate).read_text(encoding='utf-8')]
    paired = re.fullmatch(r'scripts/(verify_m\d+)\.py', gate)
    if paired:
        module = ROOT / 'tools/parity' / f'{paired.group(1)}.py'
        if module.is_file():
            texts.append(module.read_text(encoding='utf-8'))
    return '\n'.join(texts)


def _milestone_index(gate):
    match = re.fullmatch(r'scripts/verify_m(\d+)\.py', gate)
    return int(match.group(1)) if match else None


def _chain_includes(gate, owner):
    gate_index, owner_index = _milestone_index(gate), _milestone_index(owner)
    if gate_index is None or owner_index is None:
        return gate == owner
    if gate_index < owner_index:
        return False
    # Each chain link is a real scripts/ invocation of the previous gate.
    for step in range(owner_index + 1, gate_index + 1):
        text = (ROOT / f'scripts/verify_m{step}.py').read_text(encoding='utf-8')
        if f'scripts/verify_m{step - 1}.py' not in text:
            return False
    return True


def _probe_module(dotted):
    parts = dotted.split('.')
    for cut in range(len(parts), 1, -1):
        candidate = '.'.join(parts[:cut])
        try:
            module = importlib.import_module(candidate)
        except ImportError:
            continue
        target = module
        for attribute in parts[cut:]:
            target = getattr(target, attribute, None)
            if target is None:
                return candidate, False
        return candidate, True
    return None, False


def linkage_errors(rows):
    """All linkage violations for parsed (id, claim, gate, proof) rows."""
    errors = []
    seen = set()
    invariants, failures = invariant_ids(), matrix_row_ids()
    for row_id, _claim, gate, proof in rows:
        if row_id in seen:
            errors.append(f'{row_id}: duplicate claim ID')
        seen.add(row_id)
        if not (ROOT / gate).is_file():
            errors.append(f'{row_id}: missing gate {gate}')
            continue
        tokens = [token.strip() for token in proof.split(',')]
        if not tokens or any(not token for token in tokens):
            errors.append(f'{row_id}: empty proof token')
            continue
        if len(tokens) != len(set(tokens)):
            errors.append(f'{row_id}: duplicate proof token')
        for token in tokens:
            match = TOKEN.match(token)
            if not match:
                errors.append(f'{row_id}: free-form or malformed proof reference {token!r}')
                continue
            kind, value = match.groups()
            if kind == 'inv':
                if value not in invariants:
                    errors.append(f'{row_id}: unresolved invariant {value}')
                    continue
                owner = f"scripts/verify_m{value.split('-')[0][1:]}.py"
                if not _chain_includes(gate, owner):
                    errors.append(f'{row_id}: invariant {value} is not executed by gate {gate}')
            elif kind == 'fail':
                if value not in failures:
                    errors.append(f'{row_id}: unresolved failure row {value}')
                    continue
                if not _chain_includes(gate, 'scripts/verify_m6.py'):
                    errors.append(f'{row_id}: failure row {value} is not executed by gate {gate}')
            else:
                module, resolved = _probe_module(value)
                if not resolved:
                    errors.append(f'{row_id}: unresolved probe {value}')
                    continue
                owner = PROBE_GATES.get(module)
                if owner is None:
                    errors.append(f'{row_id}: probe {value} has no owning gate')
                    continue
                gate_text = _gate_text(owner)
                if module not in gate_text and Path(module.replace('.', '/') + '.py').name not in gate_text:
                    errors.append(f'{row_id}: owning gate {owner} does not execute probe {value}')
                    continue
                if not _chain_includes(gate, owner):
                    errors.append(f'{row_id}: probe {value} is not executed by gate {gate}')
    return errors


class V1ChecklistTests(unittest.TestCase):
    def test_rows_parse_and_cover_the_seven_sections(self):
        rows = checklist_rows()
        self.assertGreaterEqual(len(rows), 20)
        sections = {'V1-S': 'State', 'V1-R': 'Recovery', 'V1-E': 'Side effects',
                    'V1-P': 'Permissions', 'V1-O': 'Observability',
                    'V1-V': 'Evaluation', 'V1-C': 'Cost controls'}
        for prefix in sections:
            self.assertTrue(any(row[0].startswith(prefix) for row in rows),
                            f'{sections[prefix]} section must have rows')

    def test_linkage_is_complete(self):
        self.assertEqual(linkage_errors(checklist_rows()), [])

    def test_no_placeholder_rows(self):
        for row_id, claim, _gate, proof in checklist_rows():
            self.assertGreater(len(claim.strip()), 30, f'{row_id}: claim too thin')
            self.assertTrue(proof.strip(), f'{row_id}: empty proof column')

    def test_residual_gaps_are_current(self):
        text = CHECKLIST.read_text(encoding='utf-8')
        self.assertIn('## Residual gaps', text)
        self.assertNotIn('Go ports beyond M0/M3', text,
                         'residual gaps must reflect D-020 full Go parity')

    def test_missing_gate_is_reported(self):
        rows = [('V1-S1', 'x' * 40, 'scripts/verify_m9.py', 'inv:M4-01')]
        self.assertTrue(any('missing gate' in error for error in linkage_errors(rows)))

    def test_unresolved_probe_is_reported(self):
        rows = [('V1-O1', 'x' * 40, 'scripts/verify_m6.py',
                 'probe:tools.contracts.test_m6_contracts.NoSuchClass')]
        self.assertTrue(any('unresolved probe' in error for error in linkage_errors(rows)))

    def test_valid_proof_on_wrong_gate_is_reported(self):
        rows = [('V1-P1', 'x' * 40, 'scripts/verify_m1.py', 'inv:M5-03')]
        self.assertTrue(any('not executed by gate' in error for error in linkage_errors(rows)))

    def test_free_form_and_range_references_are_reported(self):
        for proof in ('M5 audit invariants', 'M0-F1…M5-Fn', 'evaluator probes'):
            with self.subTest(proof=proof):
                rows = [('V1-V2', 'x' * 40, 'scripts/verify_m6.py', proof)]
                self.assertTrue(any('free-form' in error for error in linkage_errors(rows)))

    def test_duplicate_claim_id_is_reported(self):
        row = ('V1-S1', 'x' * 40, 'scripts/verify_m4.py', 'inv:M4-01')
        self.assertTrue(any('duplicate claim' in error for error in linkage_errors([row, row])))


if __name__ == '__main__':
    unittest.main()
