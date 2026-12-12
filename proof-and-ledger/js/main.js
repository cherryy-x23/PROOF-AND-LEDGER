import {CONFIG} from './config.js';
import {esc,empty} from './ui.js';
import {NotConfigured} from './api.js';
import * as V from './views.js';
const N=[['dashboard','Dashboard'],['campaigns','Campaigns'],['decision','New decision'],['analysis','AI analysis'],['creative','Creative'],['ab','A/B testing'],['allocation','Budget allocation'],['evidence','Evidence'],['history','History']];
const nav=document.getElementById('nav'),main=document.getElementById('main');
const set=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
async function go(){
  const [k0,arg]=location.hash.slice(1).split('/').map(decodeURIComponent);
  if(k0==='open'){V.setCase(arg);location.hash='allocation';return}
  const k=N.some(n=>n[0]===k0)?k0:'dashboard';
  nav.innerHTML=`<a class="logo" href="index.html" style="display:block;color:inherit;text-decoration:none">Proof &amp; Ledger</a>`+N.map(n=>`<a href="#${n[0]}" class="${n[0]===k?'on':''}">${n[1]}</a>`).join('')+`<div class="set"><label><input type="checkbox" id="m" ${CONFIG.USE_MOCK?'checked':''} style="width:auto"> Mock mode</label><button id="s" style="padding:4px 10px;margin-top:4px">Save</button></div>`;
  nav.querySelector('#s').onclick=()=>{set('pl.mock',nav.querySelector('#m').checked?'1':'0');location.reload()};
  main.innerHTML=`<div class="mast"><h1>${N.find(n=>n[0]===k)[1]}</h1><span>Proof &amp; Ledger</span></div>${CONFIG.USE_MOCK?'<div class="note">Mock mode is on. Every value is a placeholder, not a real campaign result.</div>':''}<div id="v">${empty('Loading…')}</div>`;
  const el=main.querySelector('#v');
  try{await V[k](el,arg)}catch(e){el.innerHTML=`<div class="errbox" role="alert">${esc(e instanceof NotConfigured?e.message:'Something went wrong: '+e.message)}</div>`;console.error(e)}
}
addEventListener('hashchange',go);go();
