# A finite computational proof that B(18) = 22

For a short proof that requires no exhaustive search, see
[SHORT_PROOF.md](docs/SHORT_PROOF.md). This document retains the
independent computational proof and audit as corroboration.

## 1. Definition

A graph is finite, undirected and simple. Initially exactly one vertex
(the source) is informed. In a synchronous round, a matching of graph
edges carries messages from vertices already informed at the start of
that round to previously uninformed vertices. Each endpoint participates
in at most one call per round. A recipient cannot transmit until the next
round. Calls are optional. Let b(G,s) be the minimum number of rounds to
inform every vertex from s, and let b(G) = max_s b(G,s).

Define B(n) as the minimum edge count of a simple n-vertex graph G
with b(G) = ceil(log2 n). At most twice as many vertices can be informed
after one round, so 18 vertices require at least five rounds. Thus it
suffices to prove that a 22-edge graph broadcasts in at most five rounds
from every source and that no such graph with 21 edges exists.

## 2. Upper bound: an explicit witness

Vertices are numbered 0 through 17. The edges are:

```text
0-1 0-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12
5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15
```

The file [docs/proof.json](docs/proof.json) contains 18 directed call
schedules (one per source). For example, from source 0:

| Round | Calls | Informed after round |
|---|---|---:|
| 1 | 0→1 | 2 |
| 2 | 0→2, 1→3 | 4 |
| 3 | 2→4, 3→5 | 6 |
| 4 | 2→6, 3→7, 4→8, 5→9 | 10 |
| 5 | 2→10, 3→11, 4→12, 5→13, 8→16, 9→17, 6→14, 7→15 | 18 |

Both Python programs independently validate the edge list, each call's
edge, its sender's prior informed status, the recipient's uninformed
status, disjoint endpoints within a round, and the final informed set.
No schedule search is necessary to validate the upper-bound certificate.

This proves B(18) ≤ 22.

## 3. Lower bound: reduction to finitely many kernels

Suppose G were an 18-vertex graph with at most 21 edges and b(G) ≤ 5.
Adding unused edges cannot invalidate an existing schedule. There are
153 possible edges, so we may add edges until G has exactly 21 edges.
We now rule out all such graphs.

### Lemma 1: G is connected and has minimum degree at least 2.

Connectivity is necessary for any broadcast. If a leaf is the source,
only its unique neighbor can be its direct recipient. Even if that
neighbor is informed in round 1, at most 2^4 = 16 vertices other than
the leaf can be informed by the end of round 5: each must descend from
that first call in the transmission tree. Counting the leaf gives at
most 17. An isolated vertex is already impossible by connectivity.

### Lemma 2: No degree-2 vertex has two degree-2 neighbors.

Assume that a degree-2 vertex x has degree-2 neighbors a and b. Start
the broadcast at x. If a and b are adjacent, the triple forms a separate
component, contradicting connectivity. Otherwise each of a and b has
exactly one edge out of the triple. The first call from x must inform
one of them; the other cannot be informed earlier than round 2. Therefore,
the earliest two transmissions out of the triple are in rounds 2 and 3.
If an outside vertex is informed in round r, its entire external
descendant tree has at most 2^(5-r) vertices by the doubling bound.
Every outside vertex has an information-transfer ancestor that was
first informed by one of the at most two exits. Even granting unrestricted
branching and all three vertices of the triple, the total is at most
3 + 2^3 + 2^2 = 15, fewer than 18. Hence such a triple is impossible.

### Lemma 3: The kernel has one of four degree sequences.

Let h be the number of vertices of degree at least 3. The handshake
identity gives

```text
sum_v (deg(v) - 2) = 2*21 - 2*18 = 6.
```

By Lemma 1 the terms are nonnegative, and each of the h terms at
higher-degree vertices is positive, so h ≤ 6. In particular at least
one higher-degree vertex exists.

Suppress every maximal path of degree-2 vertices to a single edge
between higher-degree endpoints. A path returning to its starting
higher-degree vertex becomes a loop, and distinct paths can give
parallel edges. Connectivity and the existence of higher-degree
vertices rule out a component consisting solely of degree-2 vertices.
Each suppressed vertex reduces both vertex and edge counts by one.
The kernel therefore has h vertices and 21 - (18-h) = h+3 edges;
loops contribute twice to degrees. Degrees of higher-degree vertices
are unchanged.

By Lemma 2, any maximal degree-2 path contains at most two internal
vertices. Consequently 18-h ≤ 2(h+3), implying h ≥ 4.
The positive degree excesses sum to 6. The partitions of 6 into
4, 5 or 6 positive parts yield exactly:

- (5, 3, 3, 3)
- (4, 4, 3, 3)
- (4, 3, 3, 3, 3)
- (3, 3, 3, 3, 3, 3)

### Lemma 4: Every surviving 21-edge graph appears in the enumeration.

For each degree sequence, label the h kernel vertices in that degree
order. A labeled multigraph is specified by nonnegative integer edge
multiplicities for all pairs (u,v) with u ≤ v, including loops.
The generator enumerates each multiplicity from zero to the available
degree capacity (a loop consumes two). It retains exactly those with
the specified degrees. Degree-preserving permutations enumerate the
full isomorphism orbit: retaining one representative per orbit does
not lose any graph.

For every kernel edge, choose a number of internal vertices in {0,1,2}.
Their sum must be 18-h. A loop needs exactly two internal vertices to
expand into a simple cycle. Among parallel nonloop edges, at most one
may have zero internal vertices (otherwise there is a repeated direct
edge). Their internal-vertex counts can be sorted because the edges
are interchangeable. Use fresh internal labels on each path. This
generates every possible simple expansion up to relabeling, including
possible duplicates across symmetries of a kernel. The enumeration
may include disconnected kernels or graphs; those are rejected, not
assumed absent. No other restrictions are used.

The independent auditor does not trust the generator's orbit or
subdivision coverage: it enumerates all labeled kernels by exhausting
one vertex at a time with choices of loops and neighbor multisets, then
checks that the presented orbits cover them exactly once. It checks all
subdivision vectors using the full Cartesian product and elementary
simplicity conditions. The expansion counts are **records**, not
necessarily numbers of pairwise nonisomorphic original graphs.

## 4. Decision procedure and exact rejection

A graph of diameter greater than five (including a disconnected graph)
cannot broadcast in five rounds: information can traverse at most one
edge per round. The generator provides an ordered pair at distance
greater than five; the independent checker verifies it by breadth-first
search.

For remaining graphs, it suffices to find one source for which no
five-round schedule exists.

Let S be the informed set at the start of a round. A legal next set
is S ∪ R, where R is matched to distinct senders in S along graph
edges. Knowledge of S is sufficient: previous calls place no
restrictions on future calls other than the informed set. The generator
searches recursively over every sender, choosing an unused neighboring
recipient outside S or choosing to idle. The sender set is frozen at
the start of the round. Thus every legal matching is considered, before
recursing on the new informed set.

The only early rejections are sound:

- If |S|·2^r < 18 with r rounds remaining, even doubling cannot finish.
- In constructing a round, if the number already reached plus the
  number of unprocessed senders is less than ceil(18/2^(r-1)), the
  next informed set cannot be large enough, even with subsequent
  doubling.
- Empty rounds may be removed from any schedule and cannot improve
  a decision about finishing in at most five rounds.

Returning failure therefore means no legal schedule exists. Cache
keys are exactly the informed set and remaining round count.

The independent auditor instead enumerates subsets of the uninformed
frontier in decreasing cardinality, with only the doubling bound and
the trivial sender-count limit. It decides whether each subset can be
informed simultaneously with a bipartite augmenting-path matching. A
full matching exists if and only if all recipients can be assigned
distinct adjacent senders. It then recurses on their union with S
using a frozenset cache. It never imports the generator's solver.

## 5. Exhaustive results

| Kernel degree list | Kernel representatives | Expansion records | Diameter ≤ 5 | Broadcast survivors |
|---|---:|---:|---:|---:|
| (5,3,3,3) | 18 | 18 | 1 | 0 |
| (4,4,3,3) | 33 | 33 | 1 | 0 |
| (4,3,3,3,3) | 48 | 1,570 | 57 | 0 |
| (3,3,3,3,3,3) | 31 | 10,709 | 1,300 | 0 |
| **Total** | **130** | **12,330** | **1,359** | **0** |

Each expansion record contains either a distance-obstruction pair
(10,971 records) or a failing source (1,359 records). The latter is
a reproducible exhaustive-search claim, not a short standalone
impossibility witness. Run the independent auditor to check them all.

The reduction proves any hypothetical 21-edge broadcast graph would
be represented. Every represented expansion is rejected by a valid
obstruction. Thus B(18) ≥ 22, and the explicit witness gives
**B(18) = 22**.

## 6. Trust boundary

This is a computer-assisted proof, with a human-checkable mathematical
reduction and two transparent standard-library implementations of the
finite checks. The independent program checks coverage and rejection
records as well as schedules. This is stronger than matching summary
counts alone, but is not a proof formalized in a theorem prover or an
externally peer-reviewed result. A hash fixes the artifact bytes; it
does not establish the theorem. Check the arguments above and run both
implementations; the browser is an inspection aid, not a substitute
for the full audit. No claim of historical priority is made.
