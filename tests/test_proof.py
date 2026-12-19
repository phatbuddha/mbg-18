import copy
import json
from pathlib import Path
import unittest

import audit
import verify

ROOT = Path(__file__).resolve().parents[1]
CERT = json.loads((ROOT / "docs" / "proof.json").read_text())


class WitnessTests(unittest.TestCase):
    def test_witness(self):
        audit.check_upper(CERT["upper"])
        for s, rounds in enumerate(CERT["upper"]["schedules"]):
            verify.verify_certificate(CERT["upper"]["edges"], s, rounds)

    def test_invalid_nonedge(self):
        bad = copy.deepcopy(CERT["upper"])
        bad["schedules"][0][0] = [[0, 17]]
        with self.assertRaises(ValueError):
            audit.check_upper(bad)
        with self.assertRaises(ValueError):
            verify.verify_certificate(bad["edges"], 0, bad["schedules"][0])

    def test_same_round_relay(self):
        bad = copy.deepcopy(CERT["upper"])
        bad["schedules"][0][0].append([1, 3])
        with self.assertRaises(ValueError):
            audit.check_upper(bad)
        with self.assertRaises(ValueError):
            verify.verify_certificate(bad["edges"], 0, bad["schedules"][0])

    def test_duplicate_sender(self):
        bad = copy.deepcopy(CERT["upper"])
        bad["schedules"][0][0].append([0, 2])
        with self.assertRaises(ValueError):
            audit.check_upper(bad)

    def test_noninteger_call_labels(self):
        for label in (True, 1.0):
            bad = copy.deepcopy(CERT["upper"])
            bad["schedules"][0][0] = [[0, label]]
            with self.assertRaisesRegex(ValueError, "labels"):
                audit.check_upper(bad)
            with self.assertRaisesRegex(ValueError, "labels"):
                verify.verify_certificate(bad["edges"], 0, bad["schedules"][0])

    def test_incomplete(self):
        bad = copy.deepcopy(CERT["upper"])
        bad["schedules"][0][-1].pop()
        with self.assertRaises(ValueError):
            audit.check_upper(bad)


class LowerTests(unittest.TestCase):
    def test_groups(self):
        self.assertEqual(audit.required_degrees(), set(verify.DEGREE_LISTS))

    def test_failing_and_successful_sources(self):
        g = audit.graph(CERT["upper"]["edges"], 22)
        self.assertTrue(audit.can_broadcast(g, 0))
        self.assertFalse(audit.can_broadcast(g, 0, 4))
        for group in CERT["lower"]:
            for rep in group["kernels"]:
                for case in rep["cases"]:
                    if len(case) == 2:
                        g = audit.expand(rep["edges"], len(group["degrees"]), case[0])
                        self.assertFalse(audit.can_broadcast(g, case[1]))
                        return
        self.fail("no broadcast obstruction")

    def test_missing_case_is_rejected(self):
        bad = copy.deepcopy(CERT)
        rep = next(rep for rep in bad["lower"][0]["kernels"] if rep["cases"])
        rep["cases"].pop()
        with self.assertRaisesRegex(ValueError, "missing"):
            audit.audit(bad)

    def test_false_distance_record_is_rejected(self):
        bad = copy.deepcopy(CERT)
        for rep in bad["lower"][0]["kernels"]:
            for case in rep["cases"]:
                if len(case) == 3:
                    case[2] = case[1]
                    with self.assertRaisesRegex(ValueError, "false distance"):
                        audit.audit(bad)
                    return
        self.fail("no distance obstruction")


if __name__ == "__main__":
    unittest.main()
