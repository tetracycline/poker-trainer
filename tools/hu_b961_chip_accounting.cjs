'use strict';
// B961: read-only reproduction of rank148/152 chip-accounting discrepancy.
// Inject test exports into an in-memory VM only; do not change the live model.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const app={innerHTML:'',querySelectorAll:()=>[],addEventListener(){}};
const ctx={console,__LINES_QA:true,location:{hash:'#lines'},scrollTo(){},addEventListener(){},
 document:{querySelector:()=>app,querySelectorAll:()=>[],getElementById:()=>null}};
ctx.window=ctx;vm.createContext(ctx);
const files=['lines_data.js','nl2_rules.js','hwrange.js','nl2_reach.js','nl2_titles.js','nl2_hu_model.js','nl2.js'];
for(const file of files){
 let src=fs.readFileSync(file,'utf8');
 if(file==='nl2_hu_model.js'){
   const marker='root.NL2HUModel={repair,version:';
   assert.equal(src.split(marker).length,2);
   src=src.replace(marker,'root.__B961={walkActions,transition};'+marker);
 }
 vm.runInContext(src,ctx,{filename:file});
}
const {walkActions,transition}=ctx.__B961;
const near=(a,b,t=.002)=>assert.ok(Math.abs(a-b)<=t,JSON.stringify({a,b,t}));
const strip=s=>String(s).replace(/<[^>]*>/g,' ').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').trim();
function sectionEvidence(html,id){
 const sections=[...html.matchAll(/<div class="sec" data-node="([^"]+)" id="([^"]+)">/g)];
 const i=sections.findIndex(m=>m[2]===id);assert.ok(i>=0,id);
 const s=html.slice(sections[i].index,sections[i+1]?.index??html.length);
 const title=strip((s.match(/<b class="ttl">([\s\S]*?)<\/b>/)||[])[1]||'');
 const notes=[...s.matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/g)].map(m=>strip(m[1]));
 const inbound=[];
 for(let k=0;k<sections.length;k++){
  const part=html.slice(sections[k].index,sections[k+1]?.index??html.length);
  for(const a of part.matchAll(/<a\b[^>]*href="#([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)){
   if(a[1]===id||a[1].startsWith(id+'-'))inbound.push({source:sections[k][2],label:strip(a[2]),target:a[1]});
  }
 }
 return {id,title,notes,inbound};
}
const specs=[
 {rank:148,spot:'iso',id:'ln-iso-r_model-15ncuqc',source:'ln-iso-t_vs_barrel-16yo3b0',
  sourceKey:'對手下注、你跟|對手下注',st:1,action:'call',expected:[35.625,73.042],root:[9.5,96]},
 {rank:152,spot:'ipc',id:'ln-ipc-t_model-1jnj1k6',source:'ln-ipc-f_vs_cbet-1axpfmj',
  sourceKey:'對手下注',st:0,action:'raise',expected:[32,83],root:[6,97]}
];
const rows=[];
for(const spec of specs){
 ctx.__linesQA.render(spec.spot);
 const node=ctx.__HU_MODEL_LAST.nodes.find(n=>n.id===spec.id);
 assert.ok(node,spec.id);assert.equal(node.source,spec.source);assert.equal(node.action,spec.action);
 const facts=node.facts,root=facts.root;
 near(root.pot,spec.root[0]);near(root.stack,spec.root[1]);
 near(facts.pot,spec.expected[0]);near(facts.stack,spec.expected[1]);
 const before=walkActions({pre:node.pre,key:spec.sourceKey,st:spec.st});
 const generic=transition(before,node.action,node.size,spec.st);
 near(generic.pot,facts.pot);near(generic.stack,facts.stack);
 const paid=(facts.pot-root.pot)/2;
 const conservationStack=root.stack-paid;
 const source=sectionEvidence(app.innerHTML,spec.source);
 const target=sectionEvidence(app.innerHTML,spec.id);
 assert.ok(target.inbound.some(x=>x.source===spec.source));
 const scenarios=[];
 // Only demonstrate exact bookkeeping under the CURRENT generic assumptions.
 // The underlying source size must still be authenticated; these are not new trainer prices.
 if(spec.rank===148){
  const flopPaid=root.pot/3,turnBase=root.pot+2*flopPaid,turnBet=turnBase/2;
  near(before.pot,turnBase+turnBet);near(before.stack,root.stack-flopPaid-turnBet);
  const legacyCall=before.pot/2;
  near(facts.pot,before.pot+legacyCall);near(facts.stack,before.stack-legacyCall);
  scenarios.push({assumption:'generic 1/3 flop then 1/2 turn; settle only outstanding bet',
   flopPaid,turnBet,legacyCall,pot:turnBase+2*turnBet,stack:root.stack-flopPaid-turnBet});
 }else{
  const firstBet=root.pot/3;near(before.pot,root.pot+firstBet);near(before.stack,root.stack-firstBet);
  const genericRaiseTo=Math.min(before.stack,Math.max(1.5*before.pot,node.size*before.pot*2));
  near(genericRaiseTo,12);
  scenarios.push({assumption:'keep generic raise-to amount but settle both seats from pre-bet pot',
   firstBet,raiseTo:genericRaiseTo,pot:root.pot+2*genericRaiseTo,stack:root.stack-genericRaiseTo});
  scenarios.push({assumption:'illustrative 3x first bet only; not verified actual sizing',
   firstBet,raiseTo:3*firstBet,pot:root.pot+6*firstBet,stack:root.stack-3*firstBet});
 }
 for(const s of scenarios)near(s.stack,root.stack-(s.pot-root.pot)/2);
 rows.push({rank:spec.rank,model_id:node.id,source_table:node.source,source,target,live_facts:facts,
  generic_pre_action:before,generic_transition:generic,conservation_stack_at_displayed_pot:conservationStack,
  stack_drift:facts.stack-conservationStack,hypothetical_conserved_scenarios:scenarios,
  exact_source_size_authenticated:false,can_dispatch_native:false,cert_eligible:false});
}
near(rows[0].stack_drift,-9.8955);near(rows[1].stack_drift,-1);
const report={rows,native_solves:0,cert_promotions:0,formal_lock_additions:0,formal_nonpolarized_additions:0,
 scope:'Independent current live generic transition reproduction, not a trainer-price edit or original solver source. Actual authored size and native job identity must be verified before any price correction or solve.'};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
