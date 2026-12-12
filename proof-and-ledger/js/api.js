import {CONFIG} from './config.js';
import * as M from './mock.js';

export class NotConfigured extends Error{}

const HIST_KEY='pl.history.v1';
function loadHistory(){
  try{return JSON.parse(sessionStorage.getItem(HIST_KEY)||'{}')}catch{return {}}
}
function saveHistory(caseId,entry){
  try{
    const h=loadHistory();
    h[caseId]=entry;
    sessionStorage.setItem(HIST_KEY,JSON.stringify(h));
  }catch{}
}

async function http(key,{params={},query={},method='GET',body}={}){
  const p=CONFIG.ENDPOINTS[key];
  if(!p) throw new NotConfigured(`The "${key}" endpoint isn't configured.`);
  const path=p.replace(/\{(\w+)\}/g,(_,k)=>encodeURIComponent(params[k]??''));
  const url=new URL(path,CONFIG.API_BASE_URL);
  Object.entries(query).forEach(([k,v])=>{if(v!=null&&v!=='')url.searchParams.set(k,String(v))});
  let r;
  try{
    r=await fetch(url,{
      method,
      headers:body!==undefined?{'Content-Type':'application/json'}:undefined,
      body:body!==undefined?JSON.stringify(body):undefined
    });
  }catch(err){
    throw new Error(`Cannot reach backend service (${err.message}).`);
  }
  if(!r.ok){
    let detail=`${r.status} ${r.statusText}`;
    try{const j=await r.json();if(j?.detail)detail=typeof j.detail==='string'?j.detail:JSON.stringify(j.detail)}catch{}
    throw new Error(`Backend error: ${detail}`);
  }
  return r.json();
}

function parseBriefField(content,label){
  const re=new RegExp(`\\*\\*${label}\\*\\*\\s*([^\\n]+)`,'i');
  const m=String(content||'').match(re);
  return m?m[1].trim():null;
}

function mapCampaignSummary(brief,reqsForCampaign=[]){
  const firstReq=reqsForCampaign[0];
  const obj=firstReq?.objective??parseBriefField(brief.content,'Primary metric');
  const prim=firstReq?.success_event??parseBriefField(brief.content,'Qualifying outcome');
  const sec=firstReq?.secondary_metric??null;
  const budgetMatch=String(brief.content||'').match(/Total budget\*\*\s*USD\s*([\d,]+(?:\.\d+)?)/i);
  const budget=budgetMatch?Number(budgetMatch[1].replace(/,/g,'')):(firstReq?.budget_usd??null);
  const firstPara=(String(brief.content||'').split(/\n## /)[1]||'').replace(/^[^\n]+\n+/,'').trim();
  return {
    id:brief.campaign_id,
    client:brief.brand,
    name:`${brief.brand} (${brief.campaign_id})`,
    objective:obj,
    description:firstPara||null,
    primary_outcome:prim,
    secondary_metric:sec,
    budget,
    status:reqsForCampaign.length?'confirmed':'unavailable',
    restrictions:[],
    brief:brief.content,
    ads:[]
  };
}

function mapDecisionViewModel(ev,res){
  const req=ev.request;
  const out=res.output;
  const brief=ev.campaign_brief;
  const scopesById=Object.fromEntries((ev.scopes||[]).map(s=>[s.scope_id,s]));
  const adsById=Object.fromEntries([...(ev.campaign_ads||[]),...(ev.peer_ads||[])].map(a=>[a.ad_id,a]));
  const limitsByPair={};
  for(const l of (ev.ad_limits||[])){limitsByPair[`${l.ad_id}::${l.scope_id}`]=l}

  const delivsByPair={};
  for(const d of (ev.deliveries||[])){
    const k=`${d.ad_id}::${d.scope_id}`;
    (delivsByPair[k]=delivsByPair[k]||[]).push(d);
  }
  const outcomesByDeliv={};
  for(const o of (ev.outcome_reports||[])){
    (outcomesByDeliv[o.delivery_id]=outcomesByDeliv[o.delivery_id]||[]).push(o);
  }

  const metricsByPair=Object.fromEntries((out.decision_metrics_json||[]).map(m=>[`${m.ad_variant_id}::${m.scope.scope_id}`,m]));
  const allocByPair=Object.fromEntries((out.allocations_json||[]).map(a=>[`${a.ad_variant_id}::${a.scope.scope_id}`,a.allocation_usd]));
  const candsByPair=Object.fromEntries((res.candidate_decisions||[]).map(c=>[`${c.ad_id}::${c.scope_id}`,c]));

  const allocatedTotal=(out.allocations_json||[]).reduce((s,a)=>s+a.allocation_usd,0);

  // Build allocation rows
  const allocRows=(out.allocations_json||[]).map(a=>{
    const key=`${a.ad_variant_id}::${a.scope.scope_id}`;
    const sc=scopesById[a.scope.scope_id]||{};
    const m=metricsByPair[key];
    const delivs=delivsByPair[key]||[];
    const histSpend=delivs.reduce((s,d)=>s+d.spend_usd,0);
    const qualCounts=delivs.flatMap(d=>(outcomesByDeliv[d.delivery_id]||[]).filter(o=>o.is_qualifying_outcome&&o.status==='confirmed'&&o.count!=null).map(o=>o.count));
    const outcomesTotal=qualCounts.length?qualCounts.reduce((s,n)=>s+n,0):null;
    const lim=limitsByPair[key];
    const cap=lim?.remaining_capacity!=null?lim.remaining_capacity:null;
    const pTxt=m?.primary?`${m.primary.name}: ${m.primary.value??'unavailable'} ${m.primary.unit} (${m.primary.status})`:null;
    const sTxt=m?.secondary?`${m.secondary.name}: ${m.secondary.value!=null?m.secondary.value+'%':'unavailable'} (${m.secondary.status}, ${m.secondary.operator} ${m.secondary.limit}%)`:null;
    const evIds=[...(ev.outcome_reports||[]).filter(o=>delivs.some(d=>d.delivery_id===o.delivery_id)&&o.is_qualifying_outcome).map(o=>o.report_id),...(lim?[lim.limit_id]:[])];
    return {
      ad:a.ad_variant_id,
      campaign:req.campaign_id,
      audience:sc.audience??null,
      region:sc.region??sc.country??null,
      platform:sc.platform??null,
      channel:sc.channel??null,
      placement:a.scope.scope_id,
      allocation:a.allocation_usd,
      historical_spend:delivs.length?histSpend:null,
      outcomes:outcomesTotal,
      primary_metric:pTxt,
      secondary_metric:sTxt,
      capacity:cap,
      eligibility:sc.eligibility_note??null,
      evidence:evIds
    };
  });

  const byAdMap={};
  const byPlaceMap={};
  for(const a of (out.allocations_json||[])){
    byAdMap[a.ad_variant_id]=(byAdMap[a.ad_variant_id]||0)+a.allocation_usd;
    byPlaceMap[a.scope.scope_id]=(byPlaceMap[a.scope.scope_id]||0)+a.allocation_usd;
  }

  const rejected=(res.candidate_decisions||[]).filter(c=>!c.eligible_for_funding).map(c=>({
    ad:`${c.ad_id} (${c.scope_id})`,
    reason:c.rejection_reasons.join('; '),
    evidence:[]
  }));

  // Also include ineligible scopes with no deliveries
  for(const sc of (ev.scopes||[])){
    if(!sc.is_eligible){
      rejected.push({ad:`Scope ${sc.scope_id}`,reason:sc.eligibility_note,evidence:[]});
    }
  }

  // Creative ads + segments
  const segsByAd={};
  const delivToAd=Object.fromEntries((ev.deliveries||[]).map(d=>[d.delivery_id,d.ad_id]));
  for(const seg of (ev.video_segments||[])){
    const adId=delivToAd[seg.delivery_id];
    if(!adId) continue;
    (segsByAd[adId]=segsByAd[adId]||[]).push({
      range:seg.timestamp_label,
      metric:`${seg.playbacks_at_start}->${seg.playbacks_at_end} playbacks`,
      value:seg.cta_clicks!=null?`${seg.cta_clicks} CTA clicks (${seg.segment_report_id})`:`(${seg.segment_report_id})`
    });
  }

  const creativeAds=[...(ev.campaign_ads||[]),...(ev.peer_ads||[])].map(a=>{
    const hasAsset=a.media_asset?.exists;
    const mtype=a.media_asset?.media_type;
    return {
      id:`${a.ad_id} (${a.ad_source==='peer'?'peer inspiration: '+a.brand:'campaign'})`,
      headline:a.ad_source==='peer'?`Peer Inspiration — ${a.brand}`:`${a.brand} Campaign Ad`,
      copy:a.ad_copy,
      cta:a.cta,
      image:hasAsset&&mtype==='image'?a.media_path:null,
      video:hasAsset&&mtype==='video'?a.media_path:null,
      segments:segsByAd[a.ad_id]||[]
    };
  });

  const creativeRecs=(out.creative_recommendations_json||[]).map(r=>({
    ad:r.ad_variant_id??'New / Peer-inspired',
    change:`[${r.element}${r.reference?' @ '+r.reference:''}] ${r.proposed_change}`,
    why:r.reason??null,
    evidence:r.source_id?[r.source_id]:[]
  }));

  // Experiments (completed vs proposed)
  const completedExps=(out.comparisons_json||[]).filter(c=>c.status==='analyzed').map(c=>({
    id:c.comparison_id,
    arms:(c.arms||[]).join(', '),
    changed:(c.varied||[]).join('; '),
    constant:(c.held_fixed||[]).join('; '),
    spend:null,
    outcomes:null,
    secondary:null,
    finding:c.finding,
    evidence:c.comparison_id?[c.comparison_id]:[]
  }));

  const proposedExps=(out.comparisons_json||[]).filter(c=>c.status==='proposed').map(c=>({
    id:'proposed',
    objective:req.objective,
    variants:(c.arms||[]).join(' vs '),
    changes:(c.varied||[]).join('; '),
    cost:c.estimated_cost_usd??null,
    available:c.available_for_test_usd??out.unallocated_budget_usd,
    fits_budget:c.fits_budget??null,
    finishes_before_deadline:c.fits_deadline??null,
    expected_information:c.decision_rule
  }));

  // Evidence sources & checks
  const sources=(out.evidence_refs_json||[]).map(ref=>({
    id:ref.source_id,
    type:ref.source_id.split('_')[0],
    ad:null,
    metric:req.objective,
    detail:ref.detail,
    status:'confirmed',
    why:ref.detail
  }));

  const selected=(out.allocations_json||[]).map(a=>{
    const c=candsByPair[`${a.ad_variant_id}::${a.scope.scope_id}`];
    return {
      ad:`${a.ad_variant_id} in ${a.scope.scope_id} ($${a.allocation_usd})`,
      reason:(c?.notes?.length?c.notes.join('; '):`Selected for ${req.objective} within eligible scope and secondary constraints.`),
      evidence:[]
    };
  });

  const stages=[
    {n:1,name:'Request & Cutoff',status:'confirmed',result:`${req.case_id} · as_of=${req.as_of}, deadline=${req.decision_deadline}`,evidence:[req.case_id]},
    {n:2,name:'Campaign Brief & Ads',status:brief?'confirmed':'unavailable',result:`${brief?.brand??req.campaign_id} · ${(ev.campaign_ads||[]).length} campaign ads, ${(ev.peer_ads||[]).length} peer ads`,evidence:[]},
    {n:3,name:'Scope Eligibility',status:(ev.eligible_scope_ids||[]).length?'confirmed':'unavailable',result:`${(ev.eligible_scope_ids||[]).length} eligible, ${(ev.ineligible_scope_ids||[]).length} ineligible`,evidence:ev.eligible_scope_ids||[]},
    {n:4,name:'Outcome & Secondary Metrics',status:(res.uncertainties||[]).some(u=>u.includes('pending'))?'pending':'confirmed',result:`${(out.decision_metrics_json||[]).length} (ad, scope) pairs evaluated`,evidence:[]},
    {n:5,name:'Budget Allocation',status:allocatedTotal>0?'confirmed':'unavailable',result:`Allocated $${allocatedTotal} of $${req.budget_usd} USD ($${out.unallocated_budget_usd} unallocated)`,evidence:[]},
    {n:6,name:'Creative & A/B Analysis',status:'confirmed',result:`${creativeRecs.length} creative recommendations, ${completedExps.length} analyzed & ${proposedExps.length} proposed tests`,evidence:[]}
  ];

  return {
    summary:{
      case_id:req.case_id,
      campaign:brief?`${brief.brand} (${req.campaign_id})`:req.campaign_id,
      client:brief?.brand??req.campaign_id,
      status:allocatedTotal>0?'confirmed':((res.uncertainties||[]).length?'pending':'unavailable')
    },
    stages,
    allocation:{
      requested:req.budget_usd,
      allocated:allocatedTotal,
      unallocated:out.unallocated_budget_usd,
      utilization_pct:req.budget_usd>0?(allocatedTotal/req.budget_usd*100):0,
      rows:allocRows,
      by_ad:Object.entries(byAdMap),
      by_placement:Object.entries(byPlaceMap),
      rejected,
      unallocated_reasons:out.unallocated_budget_usd>0?[out.rationale]:[]
    },
    creative:{ads:creativeAds,recommendations:creativeRecs},
    experiments:{completed:completedExps,proposed:proposedExps},
    evidence:{
      sources,
      selected,
      constraints:ev.integrity_notes||[],
      secondary_checks:(out.decision_metrics_json||[]).filter(m=>m.secondary).map(m=>`${m.ad_variant_id} (${m.scope.scope_id}): ${m.secondary.name}=${m.secondary.value??'null'}% (${m.secondary.status}, ${m.secondary.operator} ${m.secondary.limit}%, meets_limit=${m.secondary.meets_limit})`),
      pending:res.uncertainties||[],
      could_change:proposedExps.map(p=>p.expected_information).filter(Boolean)
    }
  };
}

async function fetchRealDecision(caseId,dataset='scored'){
  const h=loadHistory();
  if(h[caseId]?.viewModel) return h[caseId].viewModel;
  let ds=dataset;
  let ev;
  try{
    ev=await http('evidence',{params:{id:caseId},query:{dataset:ds}});
  }catch(e){
    if(ds==='scored'){
      ds='sample';
      ev=await http('evidence',{params:{id:caseId},query:{dataset:ds}});
    }else{throw e}
  }
  const res=await http('decide',{params:{id:caseId},query:{dataset:ds},method:'POST'});
  const vm=mapDecisionViewModel(ev,res);
  saveHistory(caseId,{
    case_id:caseId,
    campaign:vm.summary.campaign,
    client:vm.summary.client,
    requested:vm.allocation.requested,
    allocated:vm.allocation.allocated,
    unallocated:vm.allocation.unallocated,
    status:vm.summary.status,
    date:ev.request.as_of,
    summary:res.output.rationale,
    viewModel:vm
  });
  return vm;
}

export const api={
  async dashboard(){
    if(CONFIG.USE_MOCK) return M.dashboard();
    const [health,reqs]=await Promise.all([
      http('health'),
      http('requests',{query:{limit:500}})
    ]);
    const hist=Object.values(loadHistory());
    const completed=hist.filter(x=>x.status==='confirmed').length;
    const pending=hist.filter(x=>x.status==='pending').length;
    const requested=reqs.reduce((s,r)=>s+(r.budget_usd||0),0);
    const allocated=hist.reduce((s,x)=>s+(x.allocated||0),0);
    const unallocated=hist.reduce((s,x)=>s+(x.unallocated||0),0);
    const recent=hist.length?hist.slice(-10).reverse():reqs.slice(0,10).map(r=>({
      case_id:r.case_id,campaign:r.campaign_id,status:'pending',date:r.as_of
    }));
    return {
      campaigns:health.counts?.campaign_briefs??30,
      requests:health.counts?.scored_requests??reqs.length,
      completed,
      pending,
      requested,
      allocated,
      unallocated,
      utilization_pct:hist.length&&hist.reduce((s,x)=>s+(x.requested||0),0)>0
        ?(allocated/hist.reduce((s,x)=>s+(x.requested||0),0)*100)
        :null,
      recent
    };
  },

  async campaigns(){
    if(CONFIG.USE_MOCK) return M.campaigns();
    const [briefs,reqs]=await Promise.all([
      http('campaigns'),
      http('requests',{query:{limit:500}})
    ]);
    const byCamp={};
    for(const r of reqs){(byCamp[r.campaign_id]=byCamp[r.campaign_id]||[]).push(r)}
    return briefs.map(b=>mapCampaignSummary(b,byCamp[b.campaign_id]||[]));
  },

  async campaign(id){
    if(CONFIG.USE_MOCK) return M.campaign(id);
    const [data,reqs]=await Promise.all([
      http('campaign',{params:{id}}),
      http('requests',{query:{campaign_id:id,limit:100}})
    ]);
    const summary=mapCampaignSummary(data.brief,reqs);
    summary.ads=[...(data.campaign_ads||[]),...(data.peer_ads||[])].map(a=>`${a.ad_id} (${a.ad_source}, ${a.cta||'no CTA'})`);
    return summary;
  },

  async decisions(){
    if(CONFIG.USE_MOCK) return M.decisions();
    const reqs=await http('requests',{query:{limit:100}});
    const hist=loadHistory();
    return reqs.map(r=>{
      const saved=hist[r.case_id];
      if(saved) return saved;
      return {
        case_id:r.case_id,
        campaign:r.campaign_id,
        client:null,
        requested:r.budget_usd,
        allocated:null,
        unallocated:null,
        status:'pending',
        date:r.as_of,
        summary:r.question,
        report_url:null
      };
    });
  },

  async decision(id){
    if(CONFIG.USE_MOCK) return M.decision(id);
    return fetchRealDecision(id,'scored');
  },

  async submitDecision(body){
    if(CONFIG.USE_MOCK) return M.submitDecision(body);
    const caseId=String(body?.case_id||'').trim();
    if(!caseId) throw new Error('Please provide a valid case_id (e.g., case_36 or case_01).');
    const vm=await fetchRealDecision(caseId,'scored');
    return {
      case_id:caseId,
      message:`Decision generated for ${caseId}: allocated $${vm.allocation.allocated} of $${vm.allocation.requested} USD.`
    };
  },

  assetUrl(p){
    if(!p) return null;
    if(/^(https?:|data:)/.test(p)) return p;
    const clean=String(p).replace(/^\/+/,'');
    const path=clean.startsWith('media/')?`/${clean}`:`/media/${clean}`;
    return new URL(path,CONFIG.API_BASE_URL).href;
  }
};
