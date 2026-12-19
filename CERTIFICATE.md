# Certificate format: broadcast18-proof-v1

`docs/proof.json` is canonical compact JSON (sorted object keys, ASCII,
no insignificant whitespace except for the final LF). It is designed to
be audited independently of the generator. All vertex labels, group
indices, kernel indices, and case indices are zero-based.

## Top level

- `schema`: literal `broadcast18-proof-v1`
- `n`: 18, `rounds`: 5
- `upper.edges`: 22 undirected endpoint pairs on labels 0…17.
- `upper.schedules[s][r]`: a list of directed `[sender,receiver]` calls
  in round r+1 starting from source s; exactly 18 schedules, each of
  five rounds.
- `lower`: array of the four degree groups.

## Lower group

Each group has:

- `degrees`: ordered degree sequence of kernel vertices 0…h-1.
- `kernels`: list of kernel representatives.
- `counts`: derived counters for `kernels`, `expansions`,
  `diameter_pass`, and `broadcast_pass`. Not trusted by the auditor.

A kernel record has:

- `edges`: sorted list of endpoint pairs with u≤v, allowing loops
  and repeats. Loop degree contribution is two.
- `cases`: array of compact rejection records.

A case has one of two formats:

- `[code,s,t]`: the expanded graph has no path of length at most
  five from source s to target t.
- `[code,s]`: the expanded graph passes the all-pairs diameter check
  but exhaustive search fails to broadcast in at most five rounds
  from source s.

`code` is a string with one digit per kernel edge, in listed order.
Digit k means insert k fresh internal degree-2 vertices on that edge.
The new labels are allocated consecutively starting at h, traversing
kernel edges in order. A kernel edge (u,v) with k=2, for example,
expands to (u,h), (h,h+1), (h+1,v) if it is the first edge.
Every expansion has 18 vertices and 21 edges. The proof reduction
explains why this enumeration covers all relevant simple graphs.

Example: `["2002121",4]` **would** encode a failing-source record
for a seven-edge kernel (illustration only, not a claimed case).
Each stored case's validity and coverage are checked by audit.py.

The explorer loads an exact JavaScript copy of the JSON (`proof-data.js`)
to work even when opened directly on disk without a server; the
generator's --check mode verifies both against the regenerated proof.
Browser rechecking of an individual rejection is not global coverage
verification. Run audit.py for the full check.
