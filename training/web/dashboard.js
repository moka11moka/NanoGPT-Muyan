"use strict";
const $ = id => document.getElementById(id);
const colors = ["#ffa462", "#77baff"];
const statusNames = {running:"训练中", completed:"已完成", interrupted:"已中断", failed:"运行失败"};
const escapeText = text => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const num = (n, digits=0) => n == null ? "—" : n.toLocaleString("en-US", {maximumFractionDigits: digits});
const pct = n => n == null ? "—" : num(n * 100, 1) + "%";
const last = list => list[list.length - 1];
const latest = (r, group) => last(r.rows.filter(row => row[group]));
const dot = i => `<i class="dot" style="--color:${colors[i]}"></i>`;
const timeLabel = epoch => new Date(epoch * 1000).toLocaleString("zh-CN", {hour12:false});
const pass = sample => sample && sample.correct && sample.format_ok;
const option = (label,value) => new Option(label, value);
const state = {tab:"overview", axis:"step", filter:"all", position:null, page:0};
let runs = [], active = [], lastUpdate, lastSignature;
const metrics = {
  "val.joint_acc": ["验证通过率", "%"], "val.answer_acc":["数值正确率","%"],
  "val.format_acc":["格式正确率","%"], "val.token_acc":["Token 准确率","%"],
  "val.loss":["验证损失","CE"], "val.ppl":["困惑度","PPL"],
  "train.loss":["训练损失","CE"], "train.grad_norm":["梯度范数","L2"],
  "train.lr":["学习率",""], "train.step_ms":["单步用时","ms"],
  "train.train_tps":["训练吞吐","tok/s"],
  "bench.ttft_ms":["首 token 耗时 · P50","ms"], "bench.latency_ms":["推理耗时 · P50","ms"],
  "bench.p95_ms":["推理耗时 · P95","ms"], "bench.decode_tps":["解码吞吐","tok/s"]
};
const groups = {
  overview:["val.joint_acc","val.loss","train.train_tps","bench.latency_ms"],
  val:["val.joint_acc","val.token_acc","val.answer_acc","val.format_acc","val.loss","val.ppl"],
  train:["train.loss","train.grad_norm","train.lr","train.step_ms","train.train_tps","val.loss"],
  bench:["bench.ttft_ms","bench.decode_tps","bench.latency_ms","bench.p95_ms"]
};
function value(label, text, unit="") {
  return `<div><div class="sub">${label}</div><div class="value">${text} <span class="unit">${unit}</span></div></div>`;
}
function showRun(r, i) {
  const row = last(r.rows), step = row?.step ?? 0, val = latest(r,"val"), bench = latest(r,"bench")?.bench;
  const label = {running:"ok", failed:"bad", interrupted:"bad"}[r.status] || "";
  const status = snapshot && r.status === "running" ? "导出时训练中" : statusNames[r.status];
  return `<div class="run" style="--color:${colors[i]}">
    <div><div class="run-name">${dot(i)}${escapeText(r.name)}</div>
      <div class="status"><span class="${label}">${status}</span> · ${escapeText(r.config.device.toUpperCase())}</div></div>
    <div><div class="nums">${num(step)} / ${num(r.config.steps)} <span class="muted">步</span></div>
      <div class="track"><i style="width:${Math.min(100,100*step/r.config.steps)}%"></i></div>
      <div class="sub" style="margin-top:5px">${num(row?.tokens ?? 0)} tokens</div></div>
    ${value("验证通过率", pct(val?.val.joint_acc),val ? "@" + num(val.step) : "")}
    ${value("训练吞吐", num(latest(r,"train")?.train.train_tps),"tok/s")}
    ${value("推理 P50",num(bench?.latency_ms,3),"ms")}
    <div class="secondary">${value("解码吞吐",num(bench?.decode_tps),"tok/s")}</div>
  </div>`;
}
function details(r,i) {
  const c = r.config;
  const best = r.rows.filter(row => row.val).reduce((b,row) => !b || row.val.loss < b.val.loss ? row : b, null);
  const test = last(r.tests);
  const fields = {
    "模型参数":num(c.parameters), "层数 / 头数 / 宽度":`${c.layers} / ${c.heads} / ${c.width}`, "词表 / 上下文":`${c.vocab_size} / ${c.block_size}`,
    "设备 / PyTorch":`${c.device} / ${c.torch_version}`, "峰值学习率":c.lr, "Batch size":c.batch_size, "随机种子":c.seed,
    "训练 / 验证 / 测试":`${c.train_size} / ${c.val_size} / ${c.test_size}`, "数据版本":c.data_version,
    "最低验证损失":best ? num(best.val.loss,5) + " @" + best.step : "—",
    "独立测试通过率":test ? pct(test.test.joint_acc) + " @" + test.step : "未评测",
    "验证间隔":c.eval_every + " 步"
  };
  const history = r.resumes.map(e => `${timeLabel(e.time)} 从第 ${num(e.step)} 步继续`);
  if (r.status !== "running") history.push(timeLabel(r.updated) + " " + statusNames[r.status]);
  return `<div class="details"><h3>${dot(i)}${escapeText(r.name)}</h3>
    <div class="detail-grid">${Object.entries(fields).map(([k,v]) => `<div>${k}<b>${escapeText(v)}</b></div>`).join("")}</div>
    <p class="note">${timeLabel(r.started)} 开始训练　${history.join("　")}</p>
    ${r.error ? `<p class="bad">${escapeText(r.error)}</p>` : ""}</div>`;
}
function selectRuns(reset=false, compare=$("compare").value) {
  const first = runs.find(r => r.name === $("primary").value) || runs[0];
  const second = runs.find(r => r.name === compare && r !== first);
  active = second ? [first,second] : [first];
  const inspect = $("inspect").value;
  $("compare").replaceChildren(option("不对比",""), ...runs.filter(r => r !== first).map(r => option(r.name,r.name)));
  $("compare").value = second?.name || "";
  $("inspect").replaceChildren(...active.map(r => option(r.name,r.name)));
  if (!reset && active.some(r => r.name === inspect)) $("inspect").value = inspect;
  if (reset) { resetReview(); $("split").value="val"; }
  $("overview").innerHTML = active.map(showRun).join("");
  $("details").innerHTML = active.map(details).join("");
  drawCharts();
  review();
}
function toggle(id,key) {
  for (const btn of $(id).querySelectorAll("button")) btn.setAttribute("aria-pressed",btn.dataset.key === key);
}
function metricLabel(n, key, axis=false) {
  if (n == null) return "—";
  if (metrics[key][1] === "%") return pct(n);
  if (axis && n >= 1000) return num(n/1000,1) + "k";
  if (key === "train.lr") return n === 0 ? "0" : n.toExponential(1);
  return num(n, key.endsWith("_tps") ? 0 : (axis ? 3 : 4));
}
function drawCharts() {
  toggle("tabs",state.tab);
  toggle("axis",state.axis);
  $("tooltip").hidden = true;
  const bench = latest(active[0],"bench")?.bench;
  const notes = {
    overview:"通过率要求数值和格式都正确。点击曲线可回看对应步数附近的验证题。",
    val:"每题只生成一次。Token 准确率与损失使用正确前缀，整题通过率看模型独立生成的答案。困惑度为验证损失的指数。",
    train:"按日志区间统计。训练吞吐包含输入和补齐位置，不计评测和存盘时间。梯度范数在裁剪前记录。",
    bench:bench ? `单请求，输入 ${num(bench.input_tokens)} 个 token，固定输出 ${num(bench.output_tokens)} 个。预热 3 次后测 ${num(bench.repeats)} 次，不含分词和网络时间。解码吞吐不计首 token。` : "等待推理计时结果。"
  };
  const mismatch = active.length === 2 && active[0].config.data_version !== active[1].config.data_version;
  $("note").textContent = (mismatch ? "两次实验数据版本不同，分数不可直接比较。" : "") + notes[state.tab];
  $("plots").replaceChildren();
  const maxX = Math.max(1, ...active.map(r => last(r.rows)?.[state.axis] ?? 0));
  for (const key of groups[state.tab]) {
    const [group,name] = key.split("."), [title,unit] = metrics[key];
    const curves = active.map(r => r.rows.filter(row => Number.isFinite(row[group]?.[name]))
      .map(row => ({x:row[state.axis], y:row[group][name], step:row.step, tokens:row.tokens})));
    const box = document.createElement("article");
    box.className = "plot";
    const legend = curves.map((points,i) => `<span>${dot(i)}${metricLabel(last(points)?.y,key)}</span>`).join("");
    box.innerHTML = `<div class="line1"><h3>${title} <span class="unit">${unit === "%" ? "" : unit}</span></h3><div class="legend mono">${legend}</div></div>
      <svg class="chart" role="img" aria-label="${title}"></svg>`;
    $("plots").append(box);
    chart(box.querySelector("svg"),key,curves,maxX);
  }
}
function chart(svg,key,curves,maxX) {
  const W = svg.clientWidth, H = svg.clientHeight, L = key === "train.lr" ? 60 : 46, R = W-16, B = H-29, T = 12;
  let high = -Infinity, low = Infinity;
  for (const line of curves) for (const point of line) {
    high = Math.max(high,point.y);
    low = Math.min(low,point.y);
  }
  if (!Number.isFinite(high)) {
    svg.innerHTML = '<text x="50%" y="50%" text-anchor="middle">等待数据</text>';
    return;
  }
  if (metrics[key][1] === "%") { low=0; high=1; }
  else {
    const pad = (high-low || high || 1)*.1;
    low = Math.max(0,low-pad);
    high += pad;
  }
  const x = n => L + n/maxX * (R-L);
  const y = n => B - (n-low)/(high-low) * (B-T);
  let html = "";
  for (let i=0;i<=4;i++) {
    const n=low+(high-low)*i/4;
    html += `<line class="grid" x1="${L}" x2="${R}" y1="${y(n)}" y2="${y(n)}"/>
      <text x="${L-9}" y="${y(n)+4}" text-anchor="end">${metricLabel(n,key,true)}</text>`;
  }
  const ticks = Math.min(maxX,W<360 ? 4 : 6);
  for (let i=0;i<=ticks;i++) {
    const n = Math.round(maxX*i/ticks);
    const tick = n>=1000 ? num(n/1000,1)+"k" : num(n);
    html += `<text x="${x(n)}" y="${B+20}" text-anchor="middle">${tick}</text>`;
  }
  for (let i=curves.length-1;i>=0;i--) {
    const points=curves[i], p=last(points);
    if (!p) continue;
    const path=points.map(pt => x(pt.x).toFixed(2)+","+y(pt.y).toFixed(2)).join(" ");
    html += `<polyline points="${path}" stroke="${colors[i]}" stroke-width="2.1" fill="none" stroke-linejoin="round"/>`;
    if (points.length <= 40) html += points.map(pt=>`<circle cx="${x(pt.x)}" cy="${y(pt.y)}" r="2.2" fill="${colors[i]}"/>`).join("");
    html += `<circle cx="${x(p.x)}" cy="${y(p.y)}" r="4" fill="${colors[i]}" stroke="#17191c" stroke-width="1.3"/>`;
  }
  svg.innerHTML = html + '<g></g>';
  const markers = svg.querySelector("g");
  function nearest(e) {
    const px=e.clientX-svg.getBoundingClientRect().left;
    return curves.map(line=>line.reduce((best,p)=>!best || Math.abs(x(p.x)-px)<Math.abs(x(best.x)-px) ? p : best,null));
  }
  svg.onpointermove = e => {
    const points = nearest(e);
    const tip = $("tooltip");
    markers.innerHTML = points.map((p,i)=>p?`<circle cx="${x(p.x)}" cy="${y(p.y)}" r="5" fill="${colors[i]}" stroke="#17191c"/>`:"").join("");
    tip.innerHTML = metrics[key][0] + points.map((p,i)=>p?`<div>${dot(i)}${escapeText(active[i].name)} · 第 ${num(p.step)} 步 · ${num(p.tokens)} tokens　<b class="mono">${metricLabel(p.y,key)}</b></div>`:"").join("");
    tip.hidden = false;
    tip.style.left = Math.max(4,Math.min(innerWidth-tip.offsetWidth-8,e.clientX+14))+"px";
    tip.style.top = Math.max(5,e.clientY-tip.offsetHeight-10)+"px";
  };
  svg.onpointerleave = () => { markers.innerHTML=""; $("tooltip").hidden=true; };
  svg.onclick = e => {
    const py=e.clientY-svg.getBoundingClientRect().top, px=e.clientX-svg.getBoundingClientRect().left;
    const distance=p=>p?Math.hypot(y(p.y)-py,x(p.x)-px):Infinity;
    const hits=nearest(e);
    const i=distance(hits[0])<=distance(hits[1]) ? 0 : 1;
    const evals=active[i].rows.filter(row=>row.val);
    if (!evals.length) return;
    $("inspect").value=active[i].name;
    $("split").value="val";
    resetReview();
    state.position=evals.reduce((best,row,j)=>Math.abs(row.step-hits[i].step)<Math.abs(evals[best].step-hits[i].step) ? j : best,0);
    review();
    $("tooltip").hidden=true;
    $("review").scrollIntoView({block:"start"});
  };
}
function resetReview() {
  state.position=null;
  state.page=0;
  state.filter="all";
  $("search").value="";
}
function review() {
  const run=active.find(r=>r.name===$("inspect").value) || active[0];
  const split=$("split").value;
  const points=split==="val" ? run.rows.filter(row=>row.val) : run.tests;
  $("review").style.setProperty("--color",colors[active.indexOf(run)]);
  $("samples").hidden=!points.length;
  if (!points.length) {
    $("scores").innerHTML=split==="val" ? "还没有验证结果。" :
      `暂无独立测试结果。选定模型后，在训练使用的目录运行 <code>python -m training.train --name ${escapeText(run.name)} --test best</code>。`;
    return;
  }
  const index=Math.min(state.position ?? points.length-1,points.length-1);
  const row=points[index], result=row[split];
  const previous=points[index-1];
  const old=new Map(previous?.[split].samples.map(s=>[s.prompt,s]));
  $("scores").innerHTML=`<div class="scores">
    ${value("整题通过",num(result.samples.filter(pass).length)," / "+num(result.count))}
    ${value("数值正确率",pct(result.answer_acc))}${value("格式正确率",pct(result.format_acc))}
    ${value("Token 准确率",pct(result.token_acc))}${value("损失",num(result.loss,4))}${value("困惑度",num(result.ppl,3))}</div>`;
  $("slider").max=points.length-1;
  $("slider").value=index;
  $("slider").disabled=points.length===1;
  $("stepLabel").textContent="第 "+num(row.step)+" 步";
  $("latest").disabled=state.position===null;
  const query=$("search").value.replace(/\s/g,"");
  const filtered=result.samples.filter(s=>{
    if (!s.prompt.includes(query)) return false;
    if (state.filter==="regressed") return pass(old.get(s.prompt)) && !pass(s);
    return state.filter==="all" || !pass(s);
  });
  toggle("filter",state.filter);
  const limit=8;
  state.page=Math.min(state.page,Math.max(0,Math.ceil(filtered.length/limit)-1));
  const start=limit*state.page, end=Math.min(start+limit,filtered.length);
  const score=ok=>ok?'<td class="ok">正确</td>':'<td class="bad">错误</td>';
  const output=s=>s ? escapeText(s.prediction || "空") : "—";
  $("answers").innerHTML=filtered.slice(start,end).map(s=>
    `<tr><td>${escapeText(s.prompt)}</td><td>${escapeText(s.answer)}</td><td>${output(old.get(s.prompt))}</td>
    <td class="${pass(s)?"":"bad"}">${output(s)}</td>${score(s.correct)}${score(s.format_ok)}</tr>`
  ).join("") || '<tr><td colspan="6" class="muted">没有符合条件的题目</td></tr>';
  $("prev").disabled=start===0;
  $("next").disabled=end===filtered.length;
  $("range").textContent=(filtered.length ? `${start+1}–${end} / ${filtered.length} 题` : "0 题") +
    (previous ? "　上次为第 "+num(previous.step)+" 步" : "　首次评测");
}
$("primary").onchange=()=>{
  const swapping = $("primary").value === $("compare").value;
  selectRuns(true, swapping ? active[0].name : $("compare").value);
};
$("compare").onchange=()=>selectRuns(true);
for (const [id,field] of [["tabs","tab"],["axis","axis"],["filter","filter"]]) {
  $(id).onclick=e=>{
    if (!e.target.dataset.key) return;
    state[field]=e.target.dataset.key;
    if (id==="filter") { state.page=0; review(); }
    else drawCharts();
  };
}
$("inspect").onchange=$("split").onchange=()=>{ resetReview(); review(); };
$("slider").oninput=()=>{ state.position=Number($("slider").value); state.page=0; review(); };
$("search").oninput=()=>{ state.page=0; review(); };
$("latest").onclick=()=>{ state.position=null; state.page=0; review(); };
$("prev").onclick=()=>{ state.page--; review(); };
$("next").onclick=()=>{ state.page++; review(); };
window.onresize=()=>{ if (active.length) drawCharts(); };

function syncStatus() {
  const stale=!snapshot && (!lastUpdate || Date.now()/1000-lastUpdate>9);
  $("sync").style.setProperty("--color",snapshot?"var(--blue)":stale?"var(--red)":"var(--green)");
  $("sync").textContent=snapshot?"离线快照":stale?"刷新已停止":"实时更新";
}
function receive(data) {
  lastUpdate=data.heartbeat;
  syncStatus();
  $("warnings").textContent=data.warnings.join("\n");
  const signature=JSON.stringify(data.runs.map(r=>[r.name,r.status,r.rows.length,r.updated,last(r.tests)?.time]));
  if (lastSignature===signature) return;
  lastSignature=signature;
  const changed=data.runs[0]?.name!==runs[0]?.name;
  const primary=$("primary").value, compare=$("compare").value;
  runs=data.runs;
  $("empty").hidden=!!runs.length;
  $("content").hidden=!runs.length;
  $("primary").replaceChildren(...runs.map(r=>option(r.name,r.name)));
  $("primary").disabled=$("compare").disabled=!runs.length;
  if (!runs.length) { active=[]; $("compare").replaceChildren(); return; }
  if (!changed && runs.some(r=>r.name===primary)) $("primary").value=primary;
  if (changed && runs.length>1) {
    const other=runs.find(r=>r.name===primary) || runs[1];
    selectRuns(true,other.name);
  } else selectRuns(changed,compare);
}
if (snapshot) receive(snapshot);
else {
  function refresh() {
    const feed=document.createElement("script");
    feed.src="dashboard-data.js?t="+Date.now();
    feed.onload=feed.onerror=()=>{ feed.remove(); syncStatus(); setTimeout(refresh,1000); };
    document.head.appendChild(feed);
  }
  refresh();
}
