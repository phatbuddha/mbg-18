# A short proof that B(18) = 22

**Theorem.** Under the standard synchronous telephone-broadcast model,
the minimum number of edges in a broadcast graph on 18 vertices is 22.

In each round, a matching of edges connects previously informed vertices
to previously uninformed vertices; calls are optional. Initially only the
source is informed. We require every source to finish within five rounds,
which is optimal since four rounds reach at most 16 vertices.

## Upper bound: four schedules

Use the following simple graph on vertices 0 through 17:

```text
0-1 0-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12
5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15
```

It has 22 edges. The following three permutations (written as disjoint
transpositions; omitted vertices are fixed) preserve its edge set.

```text
(0 1)(2 3)(4 5)(6 7)(8 9)(10 11)(12 13)(14 15)(16 17)
(4 6)(8 14)(12 17)(13 9)(16 15)
(0 10)(1 11)
```

Their generated group has four vertex orbits:
{0,1,10,11}, {2,3}, {4,5,6,7}, and {8,9,12,13,14,15,16,17}.
Thus it suffices to check these four schedules. Each line starts with
the source, `u>v` denotes a call from u to v, and bars separate rounds.

```text
0: 0>1 | 0>2 1>3 | 2>4 3>5 | 2>6 3>7 4>8 5>9 | 2>10 3>11 4>12 5>13 8>16 9>17 6>14 7>15
2: 2>0 | 0>1 2>4 | 1>3 2>6 4>8 | 2>10 4>12 8>16 6>14 3>5 | 6>17 10>11 12>13 14>15 16>7 5>9
4: 4>2 | 4>8 2>0 | 0>1 4>12 8>16 2>6 | 1>3 2>10 12>13 16>7 6>17 | 6>14 7>15 10>11 13>5 17>9
8: 8>4 | 8>16 4>2 | 4>12 16>7 2>6 | 12>13 2>0 6>17 7>3 | 0>1 2>10 6>14 7>15 13>5 17>9 3>11
```

Every call uses an edge, has an informed sender and a new receiver, and
has disjoint endpoints from other calls in its round. Every schedule
informs all 18 vertices. Relabeling by an automorphism preserves these
properties. Hence B(18) ≤ 22.

## Lower bound: no enumeration required

Suppose G were an 18-vertex broadcast graph with at most 21 edges.
Adding edges preserves all broadcasts, so assume exactly 21 edges.

The calls that first inform each vertex form a rooted spanning tree.
A vertex informed in round r can have at most 2^(5-r) descendants,
counting itself; a nonroot vertex has at most deg(v)-1 children.

**Reduction.** G is connected and has minimum degree at least 2:
a leaf source could reach at most 1+2^4=17 vertices. Nor can a
degree-2 vertex x have two degree-2 neighbors. From x, the two
possible exits from this triple occur no earlier than rounds 2 and 3;
the two external descendant subtrees give at most 3+2^3+2^2=15
vertices in total. If the neighbors are adjacent, the triple is an
isolated component instead.

Let h be the number of vertices of degree at least 3. Since
the total degree excess above 2 is 2·21−2·18=6, we have h≤6.
Suppress all maximal paths of degree-2 vertices to obtain a kernel
with h vertices and h+3 edges, allowing loops and parallel edges.
Each kernel edge has zero, one or two internal degree-2 vertices.
Let d, p, q count paths of these three types, respectively.
Then

- d+p+q = h+3;
- p+2q = 18−h;
- q−d = 15−2h.

In particular 18−h≤2(h+3), so h≥4.
Call a path with two internal vertices a **double-subdivided path**,
and a path with none a **direct edge**. An incidence of a loop counts twice.

**Lemma 1.** A degree-3 vertex with no direct edge can have at most
one incident double-subdivided path (counting incidences).

*Proof.* Take that vertex as source. All three of its neighbors
have degree 2. A child informed in round r has at most one child
of its own; its descendant subtree therefore has at most
1+2^(4-r) vertices for r=1,2,3. Even granting unrestricted
branching further away, the best possible sizes are 9, 5 and 3,
so the source must call all three neighbors in rounds 1, 2 and 3
to reach 1+9+5+3=18 vertices. If an incident path has two internal
degree-2 vertices, the first two vertices on that branch each
have at most one child, reducing the corresponding bounds to
2+2^(3-r), namely 6, 4 and 3. Two such paths force at least one
of these strict losses in round 1 or 2. This would give fewer than
18 vertices. ∎

**Case h=4.** The equation q−d=7 and the total of seven kernel edges
force all seven paths to be double-subdivided. There is a degree-3
vertex (otherwise the degree excess is at least eight). It violates
Lemma 1.

**Case h=5.** The high-degree vertices consist of four of degree 3
and one of degree 4. For a degree-3 vertex with k incident direct
edges, the number of double-subdivided incidences is at most 1+k:
Lemma 1 handles k=0, and otherwise 3−k≤1+k.
The degree-4 vertex contributes at most four incidences.
Summing gives at most 4+4+2d=8+2d double-subdivided incidences.
But there are exactly 2q=10+2d such incidences, a contradiction.

**Case h=6.** All high-degree vertices have degree 3. In a graph of
maximum degree 3, a nonroot vertex having t rounds left can generate
a descendant subtree of size at most F(t), where
F(0)=1, F(1)=2 and F(t)=1+F(t−1)+F(t−2) for t≥2:
its first two child calls can occur no earlier than the next two rounds.
Thus F(2)=4, F(3)=7, F(4)=12.

Consider a double-subdivided path u−x−y−v, where u,v have degree 3
(and could initially be the same kernel vertex). Start at x.
If x makes only one call, at most 1+F(4)=13 vertices can be reached,
so x must call both its neighbors. If x calls y before u, then at most 1+(1+F(3))+F(3)=16 vertices
can be reached. If x calls u first, the bound is
1+F(4)+(1+F(2))=18, so equality is necessary.
In particular u must attain F(4)=12, calling its other two neighbors
in rounds 2 and 3, with descendant subtrees of sizes F(3)=7 and F(2)=4.
Both neighbors must have degree 3: a degree-2 nonroot can achieve
at most 1+F(2)=5 or 1+F(1)=3, respectively.
The same reasoning from y applies to v.

Consequently each end of a double-subdivided path is incident to
two direct edges, and no high-degree vertex can be incident to two
double-subdivided paths. (A double-subdivided loop is also excluded.)
Hence q≤3. But q=3+d, so q=3 and d=0. This contradicts the necessity
of direct edges at the ends of those paths.

All possibilities for h are impossible. Thus no 21-edge graph can
broadcast from every source in five rounds, and adding edges excludes
every smaller edge count. Combining the bounds gives **B(18)=22**. ∎

## Corollary: B(17) ≤ 21

In the 22-edge witness above, vertex 0 has exactly two neighbors, 1
and 2, which are not adjacent. Delete 0 and its two incident edges,
and add the edge 1–2. The resulting graph H has 17 vertices and 21
edges.

For any source other than 0, take a valid five-round schedule in the
original graph. Suppose u informs 0 in round t. If 0 subsequently
informs its other neighbor w, replace u→0 by u→w in round t and delete
0→w. This replacement uses the new edge and preserves the matching
condition: w first received the message at a later round in the
original schedule, so it was neither a sender nor a receiver in round
t. All retained calls remain valid because w is now informed earlier.
If 0 makes no outgoing call, simply delete the incoming call.

Therefore every vertex of H can broadcast within five rounds. Since
four rounds cannot reach 17 vertices, H is a broadcast graph, and
**B(17) ≤ 21**. We do not claim B(17)=21; no matching lower bound at
order 17 is established here.

## Verification and provenance

The proof of B(18)=22 above is independent of every previously
reported value of B(n) and does not rely on computer search.
The optional `check_short.py` script checks the four explicit
schedules and the three automorphisms directly from this document.
The standalone `verify_17_18.py` checker validates the schedules
for all 18 sources and their transformations for all 17 remaining
sources (run with ordinary Python 3, without `-O`). The original
exhaustive proof and independent auditor are retained as a separate
corroborating route; see [PROOF.md](../PROOF.md). None of these
checks replaces human review of the analytic lower-bound argument.

The published values B(17)=22 and B(18)=23, both recorded in
[OEIS A007192](https://oeis.org/A007192), are refuted by these
constructions. In particular, Theorem 2 (p. 100) of J.-C. Bermond,
P. Hell, A. L. Liestman and J. G. Peters,
[*Sparse broadcast graphs*](https://doi.org/10.1016/0166-218X(92)90226-Z),
Discrete Applied Mathematics 36(2) (1992), 97–130, obtains its
lower bound for B(18) from B(17)=22 and the valid degree-two
special case of its Lemma 1. The very same suppression argument,
applied to the new 18-vertex witness, yields the counterexample at
order 17.

The result B(17)=22 is attributed to Sandra Mitchell and Stephen
Hedetniemi, *A census of minimum broadcast graphs*, Journal of
Combinatorics, Information and System Sciences 5(2) (1980), 141–151
([Zbl 0449.05034](https://zbmath.org/0449.05034)). The contemporary
review and bibliographic record have been located, but the original
article's full text has not yet been inspected. The precise origin
of the error and historical priority therefore remain undetermined.
