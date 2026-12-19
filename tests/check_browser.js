"use strict";
// Browser decision logic, exercised without a browser or external dependencies.
const assert = require("node:assert/strict");
const P = require("../docs/proof.json");
const C = require("../docs/checker.js");
P.upper.schedules.forEach((_, s) => C.checkUpper(P.upper, s));
const bad = JSON.parse(JSON.stringify(P.upper));
bad.schedules[0][0] = [[0, 17]];
assert.throws(() => C.checkUpper(bad, 0), /Illegal call/);
const first = P.lower[0].kernels.find(k => k.cases.length);
assert.throws(() => C.checkCase(first.edges, P.lower[0].degrees.length,
  [first.cases[0][0], 18]), /Invalid rejection record/);
let checked=0;
for (const group of P.lower) for (const kernel of group.kernels) for (const record of kernel.cases) {
  assert(C.checkCase(kernel.edges,group.degrees.length,record).pass);
  checked++;
}
assert.equal(checked, P.lower.reduce((n,g)=>n+g.counts.expansions,0));
console.log("Browser checking logic: 18 upper schedules and "+checked+" lower rejections verified.");
