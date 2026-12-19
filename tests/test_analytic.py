"""Cross-check the new structural obstruction against the old exact solver."""
import json
from pathlib import Path
import unittest

import audit

CERT = json.loads((Path(__file__).resolve().parents[1] / "docs" / "proof.json").read_text())


def obstruction(g, h):
    if h in (4, 5):
        # Lemma 1: a cubic vertex has no direct edge and >=2 double
        # subdivisions incident to it.
        for v in range(h):
            if (len(g[v]) == 3 and all(len(g[u]) == 2 for u in g[v])
                and sum(any(len(g[w]) == 2 for w in g[u] - {v}) for u in g[v]) >= 2):
                return v
    else:
        # Cubic case: a degree-2 source on a double subdivision whose
        # degree-3 neighbor has another degree-2 neighbor.
        for x in range(h, 18):
            if (len(g[x]) == 2 and any(len(g[y]) == 2 for y in g[x])
                and any(len(g[u]) == 3 and any(len(g[v]) == 2 for v in g[u] - {x})
                        for u in g[x])):
                return x
    return None


class AnalyticCrossCheck(unittest.TestCase):
    def test_structural_obstructions_agree_with_exact_solver(self):
        for group in CERT["lower"]:
            h = len(group["degrees"])
            for kernel in group["kernels"]:
                for record in kernel["cases"]:
                    g = audit.expand(kernel["edges"], h, record[0])
                    source = obstruction(g, h)
                    self.assertIsNotNone(source, (group["degrees"], kernel["edges"], record))
                    self.assertFalse(audit.can_broadcast(g, source),
                                     (group["degrees"], kernel["edges"], record, source))


if __name__ == "__main__":
    unittest.main()
