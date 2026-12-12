import {api} from './api.js';
import {esc,dash,usd,pct,yn,chip,tag,tags,kpi,empty,table,rows} from './ui.js';
export const setCase=id=>sessionStorage.setItem('pl.case',id);
const L=(a)=>a&&a.length?`<ul>${a.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:empty('Not provided.');
async function withCase(el,fn){
  const id=sessionStorage.getItem('pl.case');
  if(!id){const l=await api.decisions();el.innerHTML=`<div class="card"><h3>Pick a decision</h3>${l.length?l.map(x=>`<p><a href="#open/${encodeURIComponent(x.case_id)}">${esc(x.case_id)}</a> · ${esc(x.campaign)}</p>`).join(''):empty('No decisions yet.')}</div>`;return}
  const d=await api.decision(id);
  el.innerHTML=`<p class="mut">Case ${esc(d.summary?.case_id??id)} · ${esc(d.summary?.campaign??'')} ${chip(d.summary?.status)} · <a href="#history">change case</a></p>`+fn(d);
}
export async function dashboard(el){
  const d=await api.dashboard();const u=d.utilization_pct??(d.requested?d.allocated/d.requested*100:null);
  el.innerHTML=`<div class="grid">${kpi('Campaigns',dash(d.campaigns))+kpi('Decision requests',dash(d.requests))+kpi('Completed',dash(d.completed))+kpi('Pending',dash(d.pending))+kpi('Requested',usd(d.requested))+kpi('Allocated',usd(d.allocated))+kpi('Unallocated',usd(d.unallocated))+kpi('Utilization',pct(u))}</div><h3 style="margin:20px 0 8px">Recent decisions</h3>`+table(['Case','Campaign','Status','Date'],rows((d.recent||[]).map(r=>[`<a href="#open/${encodeURIComponent(r.case_id)}">${esc(r.case_id)}</a>`,dash(r.campaign),chip(r.status),dash(r.date)])));
}
export async function campaigns(el,id){
  if(id){const c=await api.campaign(id);
    el.innerHTML=`<p><a href="#campaigns">Back to campaigns</a></p><div class="card"><div class="k">${dash(c.client)} · ${dash(c.id)}</div><h2>${dash(c.name)}</h2><p>${dash(c.description)}</p><dl><dt>Objective</dt><dd>${dash(c.objective)}</dd><dt>Primary outcome</dt><dd>${dash(c.primary_outcome)}</dd><dt>Secondary metric</dt><dd>${dash(c.secondary_metric)}</dd><dt>Budget</dt><dd>${usd(c.budget)}</dd><dt>Status</dt><dd>${chip(c.status)}</dd><dt>Brief</dt><dd>${dash(c.brief)}</dd><dt>Ads</dt><dd>${(c.ads||[]).map(esc).join(', ')||dash(null)}</dd></dl><h3 style="margin-top:12px">Restrictions</h3>${L(c.restrictions)}</div>`;return}
  const all=await api.campaigns();
  el.innerHTML=`<div class="toolbar"><input id="q" placeholder="Search client, campaign, or ID" aria-label="Search campaigns"><select id="f" aria-label="Filter by status"><option value="">All statuses</option>${['confirmed','pending','partial_window','unavailable','projected'].map(s=>`<option>${s}</option>`).join('')}</select></div><p class="mut" id="n"></p><div class="two" id="cl"></div>`;
  const q=el.querySelector('#q'),f=el.querySelector('#f');
  const draw=()=>{const t=q.value.toLowerCase(),s=f.value;const r=all.filter(c=>(!s||c.status===s)&&[c.id,c.client,c.name].join(' ').toLowerCase().includes(t));
    el.querySelector('#n').textContent=`${r.length} of ${all.length} campaigns`;
    el.querySelector('#cl').innerHTML=r.length?r.map(c=>`<div class="card"><div class="k">${dash(c.client)} · ${dash(c.id)}</div><h3><a href="#campaigns/${encodeURIComponent(c.id)}">${dash(c.name)}</a></h3><p>${dash(c.objective)}</p><p>Primary: ${dash(c.primary_outcome)}<br>Secondary: ${dash(c.secondary_metric)}<br>Budget: ${usd(c.budget)}</p>${chip(c.status)}</div>`).join(''):empty('No campaigns match.')};
  q.oninput=f.onchange=draw;draw();
}
export async function decision(el){
  const cs=await api.campaigns();
  const F=[['campaign_id','Campaign',`<select name="campaign_id">${cs.map(c=>`<option value="${esc(c.id)}">${esc(c.client)} / ${esc(c.name)}</option>`).join('')}</select>`],['case_id','Case ID','<input name="case_id" placeholder="CASE-0142">'],['objective','Marketing objective','<input name="objective">'],['primary_outcome','Primary success event','<input name="primary_outcome">'],['secondary_metric','Secondary metric','<input name="secondary_metric">'],['secondary_operator','Operator','<select name="secondary_operator"><option>&gt;=</option><option>&lt;=</option><option>&gt;</option><option>&lt;</option><option>=</option></select>'],['secondary_limit','Secondary limit','<input name="secondary_limit" type="number" step="any">'],['budget_usd','Available budget (USD)','<input name="budget_usd" type="number" min="0" step="any">'],['evidence_cutoff','Evidence cutoff date','<input name="evidence_cutoff" type="date">'],['decision_deadline','Decision deadline','<input name="decision_deadline" type="date">']];
  el.innerHTML=`<form id="f" class="card" novalidate><div class="grid">${F.map(x=>`<div><label>${x[1]}</label>${x[2]}</div>`).join('')}</div><p class="errtxt" id="e" role="alert"></p><button>Review request</button></form><div id="o"></div>`;
  const f=el.querySelector('#f'),o=el.querySelector('#o'),e=el.querySelector('#e');
  const fill=()=>{const c=cs.find(x=>x.id===f.campaign_id.value);if(!c)return;f.objective.value=c.objective??'';f.primary_outcome.value=c.primary_outcome??'';f.secondary_metric.value=c.secondary_metric??''};
  f.campaign_id.onchange=fill;fill();
  f.onsubmit=ev=>{ev.preventDefault();e.textContent='';o.innerHTML='';
    const v=Object.fromEntries(new FormData(f));
    const miss=F.filter(x=>!String(v[x[0]]).trim()).map(x=>x[1]);
    if(miss.length)return e.textContent='Fill in: '+miss.join(', ');
    if(!(+v.budget_usd>0))return e.textContent='Enter a budget above 0.';
    if(!isFinite(+v.secondary_limit))return e.textContent='Enter a number for the secondary limit.';
    if(v.decision_deadline<v.evidence_cutoff)return e.textContent="The decision deadline can't be before the evidence cutoff.";
    v.budget_usd=+v.budget_usd;v.secondary_limit=+v.secondary_limit;
    o.innerHTML=`<div class="card" style="margin-top:14px"><h3>Review</h3><dl>${Object.entries(v).map(([k,x])=>`<dt>${esc(k)}</dt><dd>${esc(k==='budget_usd'?'$'+x.toLocaleString('en-US'):x)}</dd>`).join('')}</dl><p style="margin-top:12px"><button id="go">Confirm and submit</button></p><div id="r"></div></div>`;
    o.querySelector('#go').onclick=async b=>{const r=o.querySelector('#r');b.target.disabled=true;r.innerHTML=empty('Submitting…');
      try{const res=await api.submitDecision(v);setCase(res.case_id??v.case_id);r.innerHTML=`<p>${chip('confirmed')} ${esc(res.message??'Request accepted.')} <a href="#open/${encodeURIComponent(res.case_id??v.case_id)}">View decision results</a></p>`}catch(x){r.innerHTML=`<div class="errbox">${esc(x.message)}</div>`;b.target.disabled=false}};};
}
export const analysis=(el)=>withCase(el,d=>{const s=d.stages||[];const c={};s.forEach(x=>c[x.status]=(c[x.status]||0)+1);
  return `<p>${Object.entries(c).map(([k,n])=>`${chip(k)} ${n}`).join(' &nbsp; ')||''}</p><div class="card">${s.length?s.map(x=>`<div class="stage"><b>${esc(x.n)}</b><div>${esc(x.name)}<br><span class="mut">${dash(x.result)}</span> ${tags(x.evidence)}</div>${chip(x.status)}</div>`).join(''):empty('No stages reported yet.')}</div>`});
export const creative=(el)=>withCase(el,d=>{const c=d.creative||{};
  const media=a=>{const i=api.assetUrl(a.image),v=api.assetUrl(a.video);return (i?`<img class="m" src="${esc(i)}" alt="Creative for ${esc(a.id)}" onerror="this.outerHTML='<p class=\\'mut\\'>Image asset unavailable.</p>'">`:'')+(v?`<video class="m" controls src="${esc(v)}" onerror="this.outerHTML='<p class=\\'mut\\'>Video asset unavailable.</p>'"></video>`:'')||'<p class="mut">No media asset provided.</p>'};
  return `<h3>Advertisements</h3><div class="two">${(c.ads||[]).map(a=>`<div class="card"><div class="k">${esc(a.id)}</div><h3>${dash(a.headline)}</h3><p>${dash(a.copy)}</p><p>CTA: ${dash(a.cta)}</p>${media(a)}${(a.segments||[]).length?table(['Segment','Metric','Value'],rows(a.segments.map(s=>[dash(s.range),dash(s.metric),dash(s.value)]))):'<p class="mut">No video segment data.</p>'}</div>`).join('')||empty('No ads reported.')}</div><h3 style="margin:18px 0 8px">Recommendations</h3>`+table(['Ad','What should change','Why','Evidence'],rows((c.recommendations||[]).map(r=>[tag(r.ad)||dash(r.ad),dash(r.change),dash(r.why),tags(r.evidence)])))});
export const ab=(el)=>withCase(el,d=>{const e=d.experiments||{};
  return `<h3>Completed experiments</h3>`+table(['ID','Arms','Changed','Held constant','Spend per arm','Outcomes','Secondary','Finding','Evidence'],rows((e.completed||[]).map(x=>[esc(x.id),dash(x.arms),dash(x.changed),dash(x.constant),dash(x.spend),dash(x.outcomes),dash(x.secondary),dash(x.finding),tags(x.evidence)])))+`<h3 style="margin:18px 0 8px">Proposed experiments ${chip('projected')}</h3><div class="two">${(e.proposed||[]).map(x=>`<div class="card"><div class="k">proposed, not run</div><h3>${dash(x.objective)}</h3><p>Variants: ${dash(x.variants)}<br>Changes: ${dash(x.changes)}<br>Cost: ${usd(x.cost)} of ${usd(x.available)} available<br>Fits budget: ${yn(x.fits_budget)}<br>Finishes before deadline: ${yn(x.finishes_before_deadline)}<br>Expected information: ${dash(x.expected_information)}</p></div>`).join('')||empty('No proposals reported.')}</div>`});
export const allocation=(el)=>withCase(el,d=>{const a=d.allocation||{};const R=a.rows||[];
  const sum=R.reduce((t,r)=>t+(r.allocation||0),0),near=(x,y)=>Math.abs(x-y)<0.005;
  const ok=near(sum,a.allocated)&&near(a.allocated+a.unallocated,a.requested);
  const u=a.utilization_pct??(a.requested?a.allocated/a.requested*100:null);
  const bars=(t,l)=>`<div class="card"><h3>${t}</h3>${(l||[]).map(([k,v])=>`<p style="margin:8px 0 2px">${esc(k)} · ${usd(v)}</p><div class="bar"><i style="width:${a.requested?Math.min(100,v/a.requested*100):0}%"></i></div>`).join('')||empty('Not provided.')}</div>`;
  return `<div class="grid">${kpi('Requested',usd(a.requested))+kpi('Allocated',usd(a.allocated))+kpi('Unallocated',usd(a.unallocated))+kpi('Utilization',pct(u))}</div><p>${ok?chip('confirmed')+' Totals reconcile with the requested budget.':'<span class="stamp">Totals do not reconcile</span> Check the backend response.'}</p>`+table(['Ad','Campaign','Audience','Region','Platform','Channel','Placement','Allocation','Historical spend','Outcomes','Primary','Secondary','Capacity','Eligibility','Evidence'],R.map(r=>({c:[esc(r.ad),dash(r.campaign),dash(r.audience),dash(r.region),dash(r.platform),dash(r.channel),dash(r.placement),'<b>'+usd(r.allocation)+'</b>',usd(r.historical_spend),dash(r.outcomes),dash(r.primary_metric),dash(r.secondary_metric),r.capacity==null?'<span class="mut">not provided (not unlimited)</span>':usd(r.capacity),dash(r.eligibility),tags(r.evidence)]})))+`<div class="two" style="margin-top:16px">${bars('By advertisement',a.by_ad)+bars('By placement',a.by_placement)}<div class="card"><h3>Rejected</h3>${(a.rejected||[]).map(x=>`<p><b>${esc(x.ad)}</b>: ${dash(x.reason)} ${tags(x.evidence)}</p>`).join('')||empty('None reported.')}</div><div class="card"><h3>Why budget is left unallocated</h3>${L(a.unallocated_reasons)}<p class="mut">Spending the full budget is not required.</p></div></div>`});
export const evidence=(el,focus)=>withCase(el,d=>{const e=d.evidence||{};
  return `<h3>Source records</h3>`+table(['ID','Type','Ad or campaign','Metric','Details','Status','Why it matters'],(e.sources||[]).map(s=>({hl:s.id===focus,c:[`<span id="${esc(s.id)}" class="tag">${esc(s.id)}</span>`,dash(s.type),dash(s.ad),dash(s.metric),dash(s.detail),chip(s.status),dash(s.why)]})))+`<div class="two" style="margin-top:16px"><div class="card"><h3>Selected</h3>${(e.selected||[]).map(x=>`<p><b>${esc(x.ad)}</b>: ${dash(x.reason)} ${tags(x.evidence)}</p>`).join('')||empty('None reported.')}</div><div class="card"><h3>Rejected</h3>${((d.allocation||{}).rejected||[]).map(x=>`<p><b>${esc(x.ad)}</b>: ${dash(x.reason)} ${tags(x.evidence)}</p>`).join('')||empty('None reported.')}</div><div class="card"><h3>Constraints applied</h3>${L(e.constraints)}</div><div class="card"><h3>Secondary limits checked</h3>${L(e.secondary_checks)}</div><div class="card"><h3>Still pending</h3>${L(e.pending)}</div><div class="card"><h3>Could change the result</h3>${L(e.could_change)}</div></div>`});
export async function history(el){
  const h=await api.decisions();
  el.innerHTML=table(['Case','Campaign','Client','Requested','Allocated','Unallocated','Status','Date','Summary','Report'],rows(h.map(x=>[`<a href="#open/${encodeURIComponent(x.case_id)}">${esc(x.case_id)}</a>`,dash(x.campaign),dash(x.client),usd(x.requested),usd(x.allocated),usd(x.unallocated),chip(x.status),dash(x.date),dash(x.summary),x.report_url?`<a href="${esc(api.assetUrl(x.report_url))}">Download</a>`:'<span class="mut">not provided</span>'])));
}
