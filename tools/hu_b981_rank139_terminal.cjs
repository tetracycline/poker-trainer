// B981: read the actual terminal cell, including unlinked action text.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const id='ln-iso-iso_r_model-11rm8wu';
const app={innerHTML:'',querySelectorAll:()=>[],addEventListener(){}};
const c={console,__LINES_QA:true,location:{hash:'#lines'},scrollTo(){},addEventListener(){},document:{querySelector:()=>app,querySelectorAll:()=>[],getElementById:()=>null}};
c.window=c;vm.createContext(c);
const source_sha256={};
for(const file of ['lines_data.js','nl2_rules.js','hwrange.js','nl2_reach.js','nl2_titles.js','nl2_hu_model.js','nl2.js']){
  const b=fs.readFileSync(file);source_sha256[file]=crypto.createHash('sha256').update(b).digest('hex');
  vm.runInContext(b.toString('utf8'),c,{filename:file});
}
c.__linesQA.render('iso');
const n=c.__HU_MODEL_LAST.nodes.find(n=>n.id===id);
assert(n && n.allowed.includes('low:1'));
const headers=[...app.innerHTML.matchAll(/<div class="sec" data-node="[^"]+" id="([^"]+)">/g)];
const sections=new Map(headers.map((h,i)=>[h[1],app.innerHTML.slice(h.index,headers[i+1]?.index??app.innerHTML.length)]));
function cell(model){
  assert(sections.has(model),model);
  const row=sections.get(model).match(new RegExp('<tr[^>]+id="'+model+'-low">([\\s\\S]*?)</tr>'));
  assert(row,model);
  const cells=[...row[1].matchAll(/<td\b[^>]*>([\s\S]*?)<\/td>/g)].map(m=>m[1]);
  assert(cells.length>=5);
  return cells[1];
}
const terminal=cell(id), parent=cell(n.source);
const main=terminal.split(/<small\b/)[0].trim();
assert(main && !/<[a-z]/i.test(main) && main!=='—', 'Expected unlinked river action');
const label=main.replace(/≈$/,'').trim();
const entry=[...parent.matchAll(/<a\b[^>]*href="#([^"]+)"[^>]*>([^<]*)<\/a>/g)].filter(m=>m[1]===id+'-low').map(m=>m[2].replace(/≈$/,'').trim());
assert(entry.includes('下注 ⅓'));
assert(n.facts.root.pot===9.5 && n.facts.root.stack===96);
assert(Math.abs(n.facts.pot-15.84)<.02 && Math.abs(n.facts.stack-92.83)<.02);
fs.writeFileSync(process.argv[2],JSON.stringify({id,source:n.source,source_sha256,cell:'low:1',label,raw_terminal_cell:terminal,entry,root:n.facts.root,pot:n.facts.pot,stack:n.facts.stack,pre:n.pre},null,2)+'\n');
console.log('B981 rendered terminal:',label);
