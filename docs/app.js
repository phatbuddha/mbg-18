"use strict";
(() => {
  const P=window.BROADCAST18_PROOF, C=window.ProofChecker;
  const $=id=>document.getElementById(id);
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const fmt=n=>n.toLocaleString("en-US");
  if(!P||!C) { $("upper-total").textContent="Certificate data not loaded"; return; }
  const witnessCoords=[[2.241,1.2963],[1.9267,2.2265],[2.9541,2.1537],[2.5786,3.0517],[3.5654,.97281],[3.8955,3.73],[2.2061,3.6629],[1.2063,2.3482],[2.4615,.25],[3.7699,4.8933],[4.0657,2.0993],[3.6796,2.9717],[4.8231,1.4615],[4.9907,2.8409],[.95943,4.0124],[.31594,3.1185],[1.2624,.93576],[2.6627,4.8754]];
  const scale=coords=>{
    const xs=coords.map(p=>p[0]),ys=coords.map(p=>p[1]),minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
    const k=Math.min(465/Math.max(.01,maxX-minX),412/Math.max(.01,maxY-minY)),cx=(minX+maxX)/2,cy=(minY+maxY)/2;
    return coords.map(([x,y])=>[275+(x-cx)*k,245+(y-cy)*k]);
  };
  const upperPos=scale(witnessCoords.map(([x,y])=>[x,-y]));
  function forceLayout(edges) {
    // Deterministic layout only; positions are not proof data.
    const n=18, p=Array.from({length:n},(_,i)=>[Math.cos(2*Math.PI*i/n)*185,Math.sin(2*Math.PI*i/n)*185]);
    for(let k=0;k<200;k++){
      const d=Array.from({length:n},()=>[0,0]);
      for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
        const dx=p[i][0]-p[j][0],dy=p[i][1]-p[j][1],r=Math.max(2,Math.hypot(dx,dy)),f=3800/(r*r);
        d[i][0]+=dx/r*f;d[i][1]+=dy/r*f;d[j][0]-=dx/r*f;d[j][1]-=dy/r*f;
      }
      for(const [u,v] of edges){
        const dx=p[v][0]-p[u][0],dy=p[v][1]-p[u][1],r=Math.max(2,Math.hypot(dx,dy)),f=(r-75)*.035;
        d[u][0]+=dx/r*f;d[u][1]+=dy/r*f;d[v][0]-=dx/r*f;d[v][1]-=dy/r*f;
      }
      for(let i=0;i<n;i++){p[i][0]+=Math.max(-8,Math.min(8,d[i][0]-p[i][0]*.004));p[i][1]+=Math.max(-8,Math.min(8,d[i][1]-p[i][1]*.004));}
    }
    return scale(p);
  }
  function draw(svg,edges,positions,{source, informed=[],fresh=[],calls=[],target=-1}){
    const active=new Map(calls.map(([u,v])=>[[Math.min(u,v),Math.max(u,v)].join("-"),[u,v]]));
    const arc=(a,b,color,width,arrow=false)=>{
      let [x1,y1]=positions[a], [x2,y2]=positions[b];
      if(arrow){const d=Math.hypot(x2-x1,y2-y1),dx=(x2-x1)/d,dy=(y2-y1)/d;x1+=dx*18;y1+=dy*18;x2-=dx*21;y2-=dy*21;}
      return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" stroke-linecap="round"${arrow?' marker-end="url(#arrow-'+svg.id+')"':""}/>`;
    };
    let html=`<defs><marker id="arrow-${svg.id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#198f74"/></marker></defs>`;
    for(const [a,b] of edges){if(!active.has([Math.min(a,b),Math.max(a,b)].join("-")))html+=arc(a,b,"#aebdcd",2);}
    for(const [u,v] of calls)html+=arc(u,v,"#198f74",3.6,true);
    positions.forEach(([x,y],v)=>{
      let fill="#fff",stroke="#9caec2",txt="#334d68";
      if(informed.includes(v)){fill="#dbe8fd";stroke="#698dc1"}
      if(fresh.includes(v)){fill="#198f74";stroke="#10745d";txt="#fff"}
      if(v===source){fill="#183c70";stroke="#183c70";txt="#fff"}
      if(v===target){fill="#fbe2c4";stroke="#b66c20";txt="#814810"}
      html+=`<g><circle cx="${x}" cy="${y}" r="16" stroke="${stroke}" stroke-width="2" fill="${fill}"/><text x="${x}" y="${y+.5}" fill="${txt}" font-family="system-ui,sans-serif" font-size="12.5" font-weight="700" text-anchor="middle" dominant-baseline="central">${v}</text><title>Vertex ${v}</title></g>`;
    });
    svg.innerHTML=html;
  }
  function option(select,value,label){const opt=document.createElement("option");opt.value=value;opt.textContent=label;select.append(opt);}
  function copy(text,button){
    const done=()=>{const old=button.textContent;button.textContent="Copied";setTimeout(()=>button.textContent=old,1400)};
    if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(text).then(done).catch(()=>fallback());
    else fallback();
    function fallback(){const ta=document.createElement("textarea");ta.value=text;ta.style.position="fixed";ta.style.opacity="0";document.body.append(ta);ta.select();const ok=document.execCommand("copy");ta.remove();if(ok)done();else button.textContent="Copy unavailable";}
  }
  let source=0, round=0, timer=null, histories=[];
  try {
    histories=P.upper.schedules.map((_,s)=>C.checkUpper(P.upper,s));
    $("upper-total").textContent="✓ 18 / 18 schedules checked";
  }catch(e){$("upper-total").textContent="Certificate failed";$("upper-total").classList.remove("success");throw e;}
  for(let s=0;s<18;s++)option($("source"),s,"Vertex "+s);
  function stop(){if(timer){clearInterval(timer);timer=null;}$("play").textContent="▶ Play";}
  function renderUpper(){
    const history=histories[source], informed=history[round], fresh=round?informed.filter(v=>!history[round-1].includes(v)):[];
    draw($("witness-graph"),P.upper.edges,upperPos,{source,informed,fresh,calls:round?P.upper.schedules[source][round-1]:[]});
    $("round").value=round;$("round-label").textContent=round+" / 5";
    $("prev").disabled=round===0;$("next").disabled=round===5;
    $("schedule-subtitle").textContent="From vertex "+source;$("informed-count").textContent=informed.length+" / 18";$("progress-bar").style.width=(informed.length/18*100)+"%";
    $("schedule-list").innerHTML=P.upper.schedules[source].map((calls,i)=>`<button class="round-card ${round===i+1?"active":""}" data-round="${i+1}" aria-pressed="${round===i+1}"><span class="r-label">Round ${i+1}</span><span class="calls">${calls.map(([u,v])=>`<span class="call">${u}→${v}</span>`).join("")}</span><span class="r-count">${history[i+1].length}/18</span></button>`).join("");
    $("upper-result").textContent=round===5?"✓ Broadcast complete — all 18 vertices informed.":"✓ Entire five-round schedule independently checked in this browser.";
  }
  $("source").onchange=e=>{stop();source=Number(e.target.value);round=0;renderUpper()};
  $("round").oninput=e=>{stop();round=Number(e.target.value);renderUpper()};
  $("prev").onclick=()=>{stop();round=Math.max(0,round-1);renderUpper()};
  $("next").onclick=()=>{stop();round=Math.min(5,round+1);renderUpper()};
  $("play").onclick=()=>{if(timer){stop();return;}if(round===5){round=0;renderUpper()}$("play").textContent="❚❚ Pause";timer=setInterval(()=>{round++;renderUpper();if(round===5)stop()},850)};
  $("schedule-list").onclick=e=>{const b=e.target.closest("[data-round]");if(b){stop();round=Number(b.dataset.round);renderUpper()}};
  $("copy-upper").onclick=()=>copy(JSON.stringify({source,rounds:P.upper.schedules[source]},null,2),$("copy-upper"));
  renderUpper();
  const keys=["kernels","expansions","diameter_pass","broadcast_pass"];
  const total=Object.fromEntries(keys.map(k=>[k,P.lower.reduce((acc,g)=>acc+g.counts[k],0)]));
  $("results-table").innerHTML=P.lower.map(g=>`<tr><td class="mono">(${g.degrees.join(", ")})</td>${keys.map(k=>`<td>${fmt(g.counts[k])}</td>`).join("")}</tr>`).join("")+`<tr class="total-row"><td>Total</td>${keys.map(k=>`<td>${fmt(total[k])}</td>`).join("")}</tr>`;
  P.lower.forEach((g,i)=>option($("group"),i,"("+g.degrees.join(", ")+")"));
  let chosen=null;
  const matches=(record)=>$("kind").value==="all"||($("kind").value==="broadcast"?record.length===2:record.length===3);
  function renderKernels(){
    const group=P.lower[Number($("group").value)];$("kernel").innerHTML="";
    group.kernels.forEach((k,i)=>{const count=k.cases.filter(matches).length;if(count)option($("kernel"),i,`Kernel ${i} · ${fmt(count)} cases`)});
    renderCases();
  }
  function renderCases(){
    $("case").innerHTML="";
    if(!$("kernel").options.length){chosen=null;$("case-title").textContent="No matching records";$("case-description").textContent="Choose another group or rejection type.";$("case-type").textContent="";["kernel-edges","case-code","case-edges","case-id"].forEach(x=>$(x).textContent="");$("lower-graph").innerHTML="";$("check-case").disabled=true;$("case-prev").disabled=true;$("case-next").disabled=true;return;}
    const g=P.lower[Number($("group").value)],k=g.kernels[Number($("kernel").value)];
    k.cases.forEach((r,i)=>{if(matches(r))option($("case"),i,`Case ${i} · ${r[0]}`)});
    renderCase();
  }
  function renderCase(){
    const gi=Number($("group").value),ki=Number($("kernel").value),ci=Number($("case").value);
    const g=P.lower[gi], k=g.kernels[ki], record=k.cases[ci], [code,s,t]=record;
    const edges=C.expand(k.edges,g.degrees.length,code);
    chosen={g,k,record,edges};const dist=record.length===3;
    $("case-id").textContent=`group ${gi} / kernel ${ki} / case ${ci}`;
    $("case-type").textContent=dist?"DISTANCE OBSTRUCTION":"BROADCAST OBSTRUCTION";
    $("case-title").textContent=dist?`Vertices ${s} and ${t} are too far apart.`:`Source ${s} cannot finish in five rounds.`;
    $("case-description").textContent=dist?"The stored certificate claims that no path of length at most five exists between these vertices.":"This candidate passes the diameter filter. The recorded source has no legal five-round broadcast schedule.";
    const edgeText=e=>e.map(([u,v])=>u+"–"+v).join("  ");
    $("kernel-edges").textContent=edgeText(k.edges);$("case-code").textContent=code;$("case-edges").textContent=edgeText(edges);
    $("case-result").className="verification neutral";$("case-result").textContent="Ready to recompute the selected record.";
    $("check-case").disabled=false;$("case-prev").disabled=$("case").selectedIndex===0;$("case-next").disabled=$("case").selectedIndex===$("case").options.length-1;
    draw($("lower-graph"),edges,forceLayout(edges),{source:s,target:dist?t:-1});
  }
  $("group").onchange=$("kind").onchange=renderKernels;$("kernel").onchange=renderCases;$("case").onchange=renderCase;
  $("case-prev").onclick=()=>{$("case").selectedIndex--;renderCase()};$("case-next").onclick=()=>{$("case").selectedIndex++;renderCase()};
  $("check-case").onclick=()=>{
    if(!chosen)return;const snapshot=chosen;$("case-result").className="verification neutral";$("case-result").textContent="Recomputing…";$("check-case").disabled=true;
    setTimeout(()=>{
      if(chosen!==snapshot)return;
      try{
        const result=C.checkCase(snapshot.k.edges,snapshot.g.degrees.length,snapshot.record);
        $("case-result").className="verification "+(result.pass?"":"error");
        $("case-result").textContent=result.pass?(result.kind==="distance"?`✓ Verified: distance is ${Number.isFinite(result.distance)?result.distance:"infinite (disconnected)"} > 5.`:`✓ Verified: no legal five-round schedule. ${fmt(result.states)} nonterminal states explored.`):"✗ This record did not verify.";
      }catch(e){$("case-result").className="verification error";$("case-result").textContent="Error: "+e.message;}
      $("check-case").disabled=false;
    },30);
  };
  // Start with a substantive (non-diameter) rejection.
  $("kind").value="broadcast";renderKernels();
  $("copy-commands").onclick=()=>copy("python3 check_short.py\npython3 verify.py --check docs\npython3 audit.py\npython3 -m unittest discover -s tests -v",$("copy-commands"));
})();
