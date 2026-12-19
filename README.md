# B(18) = 22

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25426149.svg)](https://doi.org/10.5281/zenodo.25426149)

**A minimum broadcast graph on 18 vertices has exactly 22 edges, not 23 as previously published. As a corollary, B(17) ≤ 21, not 22.**

Bermond, Hell, Liestman and Peters (1992) gave B(18) = 23, deriving the lower bound from the reported value B(17) = 22. We give an explicit 22-edge broadcast graph on 18 vertices, which refutes both values, and an elementary proof that no 21-edge broadcast graph on 18 vertices exists. Both halves can be checked by hand. A separate exhaustive computational proof, with an independent auditor, corroborates the lower bound.

| | Result | Evidence |
|---|---|---|
| Upper bound | B(18) ≤ 22 (new; published value 23) | An explicit graph with three automorphisms and four 5-round schedules, which together cover all 18 sources |
| Lower bound | B(18) ≥ 22 | A one-page elementary proof, with no computer search; corroborated by an exhaustive enumeration of 130 kernels and 12,330 expansions, checked by two independent programs |
| Corollary | B(17) ≤ 21 (new; published value 22) | Suppressing a degree-2 vertex of the 18-vertex graph |

The published lower-bound argument for B(18) is valid apart from its premise B(17) = 22, which our 17-vertex graph shows to be false. The exact value of B(17) is not established here. See [Relation to previous work](#relation-to-previous-work).

This work has not yet been peer reviewed. See [Status](#status).

---

## The problem

Let G be a simple graph on n vertices. Broadcasting from a source s happens in synchronous rounds. In each round, the calls form a matching between vertices informed before the round and vertices not yet informed; calls are optional. G is a *broadcast graph* if, from every source, all vertices can be informed within T = ⌈log₂ n⌉ rounds. The broadcast function B(n) is the minimum number of edges of a broadcast graph on n vertices.

For n = 18 and n = 17, T = 5.

---

## Quick verification

From the repository root, with Python 3.10 or later and only the standard library:

```sh
python3 check_short.py
python3 verify_17_18.py
python3 verify.py --check docs
python3 audit.py
python3 -m unittest discover -s tests -v
```

| Command | What it checks | Expected final output |
|---|---|---|
| `check_short.py` | The four schedules and three automorphisms, read directly from [`docs/SHORT_PROOF.md`](docs/SHORT_PROOF.md) | `Four explicit schedules and three automorphisms certify B(18) <= 22.` |
| `verify_17_18.py` | Explicit schedules from all 18 sources of G, and their transformation to all 17 sources of H | `Verified all 17 sources on suppressed graph with 21 edges.` |
| `verify.py --check docs` | Regenerates the computational proof and compares it byte-for-byte with the committed files | `All committed artifacts reproduce byte-for-byte.` |
| `audit.py` | Independently re-checks schedules, enumeration coverage and every lower-bound rejection | `Both bounds verified. B(18) = 22.` |

Run `verify_17_18.py` without `-O`, since it uses assertions. The other three verifiers exit nonzero on any failed check, including under `-O`. The GitHub Actions workflow runs all of these, the browser-logic check and the checksum check on Python 3.10, 3.12 and 3.13 for every push and pull request.

---

## Upper bound: B(18) ≤ 22

The graph G has vertices 0–17 and the following 22 edges:

```text
0-1 0-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12
5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15
```

The following permutations preserve the edge set (omitted vertices are fixed):

```text
(0 1)(2 3)(4 5)(6 7)(8 9)(10 11)(12 13)(14 15)(16 17)
(4 6)(8 14)(12 17)(13 9)(16 15)
(0 10)(1 11)
```

The group they generate has four vertex orbits: {0, 1, 10, 11}, {2, 3}, {4, 5, 6, 7} and {8, 9, 12, 13, 14, 15, 16, 17}. It therefore suffices to give a 5-round schedule from one source in each orbit. Here `u>v` is a call from u to v, and bars separate rounds:

```text
0: 0>1 | 0>2 1>3 | 2>4 3>5 | 2>6 3>7 4>8 5>9 | 2>10 3>11 4>12 5>13 8>16 9>17 6>14 7>15
2: 2>0 | 0>1 2>4 | 1>3 2>6 4>8 | 2>10 4>12 8>16 6>14 3>5 | 6>17 10>11 12>13 14>15 16>7 5>9
4: 4>2 | 4>8 2>0 | 0>1 4>12 8>16 2>6 | 1>3 2>10 12>13 16>7 6>17 | 6>14 7>15 10>11 13>5 17>9
8: 8>4 | 8>16 4>2 | 4>12 16>7 2>6 | 12>13 2>0 6>17 7>3 | 0>1 2>10 6>14 7>15 13>5 17>9 3>11
```

Each call uses an edge, has an informed sender and an uninformed receiver, and shares no endpoint with another call in its round. Each schedule informs all 18 vertices. Applying an automorphism gives a schedule from every other source. `docs/proof.json` also lists explicit schedules for all 18 sources, so the bound can be checked without the automorphisms.

---

## Lower bound: no 21-edge broadcast graph on 18 vertices

The full proof is in [`docs/SHORT_PROOF.md`](docs/SHORT_PROOF.md) (two pages). Its structure is as follows.

Adding an edge preserves the broadcast property, so it suffices to exclude graphs with exactly 21 edges. The calls that first inform each vertex form a rooted spanning tree. A vertex informed in round r has at most 2^(5−r) descendants, counting itself, and a non-root vertex v has at most deg(v) − 1 children.

### Reduction to a kernel

Every vertex has degree at least 2, since a leaf source reaches at most 1 + 2⁴ = 17 vertices. No degree-2 vertex has two degree-2 neighbours: from such a source the triple's two exits occur no earlier than rounds 2 and 3, giving at most 3 + 2³ + 2² = 15 vertices. If the two neighbours are adjacent, the triple is a whole component.

Let h be the number of vertices of degree at least 3. The degree excess above 2 is 2·21 − 2·18 = 6, so h ≤ 6. Suppressing the maximal paths of degree-2 vertices gives a kernel multigraph with h vertices and h + 3 edges, possibly with loops and parallel edges. Each kernel edge carries zero, one or two internal degree-2 vertices. Call these a *direct edge*, a *singly subdivided path* and a *double-subdivided path*, and let d, p and q be their numbers. Then

- d + p + q = h + 3;
- p + 2q = 18 − h;
- q − d = 15 − 2h.

In particular 18 − h ≤ 2(h + 3), so h ≥ 4. A loop counts as two incidences at its vertex.

### Lemma 1

*A degree-3 vertex with no incident direct edge is incident to at most one double-subdivided path.*

Take the vertex as source. Its three neighbours have degree 2, so a neighbour informed in round r has a subtree of at most 1 + 2^(4−r) vertices: 9, 5 and 3 for rounds 1, 2 and 3. Reaching 1 + 9 + 5 + 3 = 18 vertices requires all three bounds to be attained. On a double-subdivided path the bounds drop to 6, 4 and 3, so two such paths force a strict loss in round 1 or 2.

### The three cases

**h = 4.** There are seven kernel edges, and q − d = 7 forces all of them to be double-subdivided. The kernel has a vertex of degree 3 (otherwise the excess would be at least 8), contradicting Lemma 1.

**h = 5.** The kernel degrees are 4, 3, 3, 3, 3. A degree-3 vertex with k incident direct edges has at most 1 + k double-subdivided incidences, by Lemma 1 if k = 0 and since 3 − k ≤ 1 + k otherwise. The degree-4 vertex has at most four. Summing gives at most 8 + 2d incidences, but there are exactly 2q = 10 + 2d.

**h = 6.** All kernel vertices have degree 3, so G has maximum degree 3. A non-root vertex with t rounds left then has a subtree of at most F(t) vertices, where F(0) = 1, F(1) = 2 and F(t) = 1 + F(t−1) + F(t−2); thus F(2) = 4, F(3) = 7 and F(4) = 12. Let u−x−y−v be a double-subdivided path and take x as source:
- if x makes only one call, at most 1 + F(4) = 13 vertices are reached;
- if x calls y first, at most 1 + (1 + F(3)) + F(3) = 16;
- if x calls u first, at most 1 + F(4) + (1 + F(2)) = 18.

So equality must hold in the last case. Then u attains F(4) by calling its other two neighbours in rounds 2 and 3, with subtrees of 7 and 4 vertices. A degree-2 vertex could give at most 5 or 3, so both neighbours have degree 3. By symmetry the same holds at v. Hence each end of a double-subdivided path carries two direct edges, no kernel vertex meets two double-subdivided paths, and a double-subdivided loop is impossible. So q ≤ 3. But q = 3 + d forces q = 3 and d = 0, contradicting the direct edges just found.

Every value of h is impossible, so B(18) ≥ 22. ∎

This argument uses no computer search and no previously reported value of B(n). `check_short.py` verifies only the upper-bound data. The lower bound must be checked by reading.

---

## Independent computational proof

[`PROOF.md`](PROOF.md) gives an earlier, exhaustive proof of the lower bound. It uses the same kernel reduction, but instead of Lemma 1 and the case analysis it enumerates every possible kernel and all of its simple expansions. The excess of 6 leaves four kernel degree lists.

- **`verify.py`** enumerates the kernel multigraphs with each degree list, up to degree-preserving relabelling, and subdivides each kernel edge zero, one or two times, subject to the vertex count and simplicity. An expansion is rejected either by two vertices at distance greater than 5 from each other, or by an exhaustive broadcast search from a named source, using bit masks and recursive sender–receiver matching. Running it with `--write docs` produces `docs/proof.json`, deterministically.
- **`audit.py`** shares no code with `verify.py`. It enumerates the labelled kernels itself and checks that the certificate covers every kernel orbit and subdivision pattern. It confirms the distance obstructions by breadth-first search. It re-decides each broadcast rejection with a different method: enumerating receiver subsets and testing each with bipartite augmenting-path matching.

| Kernel degrees | Kernels | Expansions | Diameter ≤ 5 | Broadcast survivors |
|---|---:|---:|---:|---:|
| 5, 3, 3, 3 | 18 | 18 | 1 | 0 |
| 4, 4, 3, 3 | 33 | 33 | 1 | 0 |
| 4, 3, 3, 3, 3 | 48 | 1,570 | 57 | 0 |
| 3, 3, 3, 3, 3, 3 | 31 | 10,709 | 1,300 | 0 |
| **Total** | **130** | **12,330** | **1,359** | **0** |

The 12,330 expansions are not necessarily pairwise non-isomorphic. Of these, 10,971 are rejected by a distance obstruction, which is a short certificate. The remaining 1,359 are rejected by exhaustive search from a recorded source; these rejections are reproducible but are not short standalone certificates. The format is documented in [`CERTIFICATE.md`](CERTIFICATE.md).

To regenerate the certificate and audit it:

```sh
python3 verify.py --write docs
python3 audit.py docs/proof.json
(cd docs && sha256sum -c SHA256SUMS)
```

The checksum guards integrity only. `verify.py --check docs` performs the same byte-for-byte comparison without `sha256sum`. Keep `proof.json`, `proof-data.js` and `SHA256SUMS` together, and audit any regenerated certificate afresh.

**Certificate explorer.** [`docs/index.html`](docs/index.html) displays the schedules and lower-bound records and recomputes any rejection in the browser, offline, with no external assets. It can be served through GitHub Pages from `docs/`. Its decision logic is checked on every record by `node tests/check_browser.js` (Node.js 18 or later). The explorer is an inspection aid, not a substitute for the audit.

---

## Corollary: B(17) ≤ 21

In G, vertex 0 has exactly two neighbours, 1 and 2, and they are not adjacent. Delete vertex 0 and its two edges, and add the edge 1–2. The resulting graph H has 17 vertices and 21 edges:

```text
1-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12
5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15
```

Take any source other than 0 and a 5-round schedule for it in G. Suppose u informs 0 in round t:
- If 0 later calls its other neighbour w, replace u→0 by u→w in round t, and delete 0→w. The edge u–w exists in H, and w takes part in no other call in round t, because in G it was first informed later. Every retained call stays valid, since w is now informed earlier.
- If 0 makes no call, delete u→0.

This gives a 5-round schedule in H from every source, and four rounds cannot reach 17 vertices, so H is a broadcast graph and B(17) ≤ 21. This is the degree-2 case of Lemma 1 of Bermond et al. (1992, pp. 99–100). `verify_17_18.py` applies the transformation to the 18 explicit schedules and checks all 17 results.

---

## What you have to trust

- **For B(18) = 22:** the elementary argument in `docs/SHORT_PROOF.md`, read by hand, and the upper-bound data, which `check_short.py` and `verify_17_18.py` check mechanically.
- **For the computational corroboration:** the kernel reduction in `PROOF.md`, and agreement between `verify.py` and `audit.py`, which use separate enumeration and decision procedures. This is independent corroboration, not formal verification in a proof assistant.
- **For B(17) ≤ 21:** the schedule transformation above, checked by `verify_17_18.py`.

---

## Relation to previous work

**The published argument.** Bermond, Hell, Liestman and Peters (1992, Theorem 2, p. 100) give a 23-edge construction for order 18. Their lower bound assumes an 18-vertex broadcast graph with at most 22 edges. Such a graph has average degree below 3, so it has a degree-2 vertex (a leaf is impossible). Suppressing that vertex gives a 17-vertex broadcast graph with at most 21 edges, which contradicts B(17) = 22. The suppression step is valid. The premise is not: G and H above are exactly the configuration the argument excludes.

**Our proofs do not depend on order 17.** Neither the elementary nor the computational lower bound uses any previously reported value of B(n).

**Where the values appear.** B(17) = 22 and B(18) = 23 are both recorded in [OEIS A007192](https://oeis.org/A007192) (examined December 2026) and in Fakharan's 2025 Concordia thesis (§1.3, p. 20). Bermond et al. attribute the value at order 17 to Mitchell and Hedetniemi (1980), and their order-18 result and Lemma 1 to an unpublished 1986 manuscript of X. Wang (their reference [10]). OEIS attributes orders 18 and 19 to Xiao and Wang (1988). We have located the review and bibliographic record of the 1980 census paper but have not examined its full text, nor that of Xiao and Wang (1988). We therefore do not determine where the error originated, and claim no historical priority beyond the results themselves.

**Other orders.** These findings do not contradict the monotonicity theorem of Harutyunyan and Liestman (2003). Its earlier use with B(17) = 22 as an alternative lower bound for B(18) is invalid, because that premise is false. We draw no conclusion about B(19) or any other reported value without further examination. The companion repository [phatbuddha/mbg-23](https://github.com/phatbuddha/mbg-23) settles B(23) = 33.

### References

- J.-C. Bermond, P. Hell, A. L. Liestman and J. G. Peters, *Sparse broadcast graphs*, Discrete Applied Mathematics 36(2) (1992), 97–130. [doi:10.1016/0166-218X(92)90226-Z](https://doi.org/10.1016/0166-218X(92)90226-Z)
- M. Fakharan, *Dimensional Broadcast Schemes and Their Applications in Broadcast Graphs*, PhD thesis, Concordia University, 2025. [Spectrum record](https://spectrum.library.concordia.ca/id/eprint/996508/)
- H. A. Harutyunyan and A. L. Liestman, *On the monotonicity of the broadcast function*, Discrete Mathematics 262 (2003), 149–157. [doi:10.1016/S0012-365X(02)00495-8](https://doi.org/10.1016/S0012-365X(02)00495-8)
- S. Mitchell and S. Hedetniemi, *A census of minimum broadcast graphs*, Journal of Combinatorics, Information and System Sciences 5(2) (1980), 141–151. [Zbl 0449.05034](https://zbmath.org/0449.05034)
- J. Xiao and X. Wang, *A research on minimum broadcast graphs*, Chinese Journal of Computers 11 (1988), 99–105.
- OEIS Foundation, [A007192: Number of edges in minimal broadcast graph with n nodes](https://oeis.org/A007192), examined December 2026.

---

## Status

- **Peer review.** This work has not yet been peer reviewed. Corrections and questions are welcome as GitHub issues.
- **AI assistance.** Substantial parts of the code, its review and this document were prepared with the assistance of AI tools. The authors take full responsibility for the content.

---

## Repository layout

| Path | Contents |
|---|---|
| `docs/SHORT_PROOF.md`, `check_short.py` | Elementary proof of B(18) = 22 and B(17) ≤ 21, and a checker for its explicit data. `SHORT_PROOF.md` at the root is an identical copy. |
| `verify_17_18.py` | Standalone checker for the 18-vertex schedules and their order-17 transformations |
| `PROOF.md`, `verify.py`, `audit.py` | Computational proof, deterministic generator and independent auditor |
| `docs/proof.json`, `docs/proof-data.js`, `docs/SHA256SUMS` | Schedules, lower-bound records and checksums |
| `CERTIFICATE.md` | Certificate format and indexing conventions |
| `docs/index.html`, `docs/app.js`, `docs/checker.js`, `docs/style.css` | Browser-based certificate explorer |
| `tests/`, `.github/workflows/verify.yml` | Regression tests and continuous verification |

---

## Citing

Please cite a specific release, or its archived DOI, rather than the moving default branch.

## License

MIT. See `LICENSE`.
