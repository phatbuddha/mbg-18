/* Standalone browser checks. Also importable in Node for regression testing. */
(function(root) {
  "use strict";
  const N = 18, T = 5, FULL = (1 << N) - 1;
  const fail = msg => { throw new Error(msg); };
  function graph(edges, count) {
    if (edges.length !== count) fail("Incorrect number of edges");
    const g = Array.from({length:N}, () => new Set());
    for (const [u,v] of edges) {
      if (!Number.isInteger(u) || !Number.isInteger(v) || u<0 || v<0 ||
          u>=N || v>=N || u===v || g[u].has(v)) fail("Not a simple graph");
      g[u].add(v); g[v].add(u);
    }
    return g;
  }
  function checkUpper(upper, source) {
    if (!Number.isInteger(source) || source<0 || source>=N) fail("Invalid source");
    const g = graph(upper.edges, 22), rounds = upper.schedules[source];
    if (upper.schedules.length !== N || rounds.length !== T) fail("Wrong schedule size");
    const informed = new Set([source]), history = [[source]];
    for (const calls of rounds) {
      const used = new Set(), newNodes = [];
      for (const [u,v] of calls) {
        if (!g[u]?.has(v) || !informed.has(u) || informed.has(v) ||
            used.has(u) || used.has(v)) fail("Illegal call in schedule");
        used.add(u); used.add(v); newNodes.push(v);
      }
      newNodes.forEach(v=>informed.add(v)); history.push([...informed]);
    }
    if (informed.size !== N) fail("Schedule is incomplete");
    return history;
  }
  function expand(kernel, h, code) {
    if (code.length !== kernel.length || !/^[012]+$/.test(code)) fail("Invalid expansion code");
    let next = h, edges = [];
    kernel.forEach(([a,b],i)=>{
      let path = [a];
      for (let j=0;j<Number(code[i]);j++) path.push(next++);
      path.push(b);
      for (let j=1;j<path.length;j++) edges.push([path[j-1],path[j]]);
    });
    if (next!==N) fail("Wrong expanded order");
    graph(edges,21);
    return edges;
  }
  function distance(g,s,t) {
    const d = Array(N).fill(Infinity), q=[s]; d[s]=0;
    for(let i=0;i<q.length;i++) for(const v of g[q[i]]) if(d[v]===Infinity) {
      d[v]=d[q[i]]+1; q.push(v);
    }
    return d[t];
  }
  const pop = m => {let n=0;while(m){m&=m-1;n++;}return n;};
  const bits = m => {const a=[];while(m){const l=m&-m;a.push(31-Math.clz32(l));m^=l;}return a;};
  function canBroadcast(g,source,rounds=T) {
    const adj=g.map(ns=>[...ns].reduce((m,v)=>m|(1<<v),0));
    const memo=new Map(); let states=0;
    function visit(s,r) {
      if(s===FULL) return true;
      if(r===0 || pop(s)*(1<<r)<N) return false;
      const key=s*8+r;
      if(memo.has(key)) return memo.get(key);
      states++;
      // Enumerate receiver sets matchable from the informed senders.
      // DP over senders: reachable receiver masks after one call or idling.
      let reachable=new Set([0]);
      for(const u of bits(s)) {
        const next=new Set(reachable);
        for(const v of bits(adj[u]&~s)) for(const m of reachable)
          if(!(m&(1<<v))) next.add(m|(1<<v));
        reachable=next;
      }
      const minimum=Math.max(1,Math.ceil(N/(1<<(r-1)))-pop(s));
      const options=[...reachable].filter(m=>pop(m)>=minimum).sort((a,b)=>pop(b)-pop(a));
      for(const m of options) if(visit(s|m,r-1)) {memo.set(key,true);return true;}
      memo.set(key,false);return false;
    }
    return {possible:visit(1<<source,rounds),states};
  }
  function checkCase(kernel,h,record) {
    const [code,s,t]=record;
    if (![2,3].includes(record.length) || !Number.isInteger(s) || s<0 || s>=N ||
        (record.length===3 && (!Number.isInteger(t) || t<0 || t>=N))) fail("Invalid rejection record");
    const edges=expand(kernel,h,code), g=graph(edges,21);
    if(record.length===3) {
      const d=distance(g,s,t);
      return {pass:d>T,kind:"distance",distance:d};
    }
    const result=canBroadcast(g,s);
    return {pass:!result.possible,kind:"broadcast",states:result.states};
  }
  const api={graph, checkUpper, expand, distance, canBroadcast, checkCase};
  if(typeof module!=="undefined" && module.exports) module.exports=api;
  else root.ProofChecker=api;
})(typeof window!=="undefined"?window:globalThis);
