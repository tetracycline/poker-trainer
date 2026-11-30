// B983: exact primary cell links, not a table-level backlink or nav link.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const first='ln-iso-iso_f_first-zd1by2',probe='ln-iso-iso_t_probe-1vfhv3',river='ln-iso-iso_r_model-szxrm3';
const app={innerHTML:'',querySelectorAll:()=>[],addEventListener(){}};
const c={console,__LINES_QA:true,location:{hash:'#lines'},scrollTo(){},addEventListener(){},document:{querySelector:()=>app,querySelectorAll:()=>[],getElementById:()=>null}};
c.window=c;vm.createContext(c);
const source_sha256={};
for(const f of ['lines_data.js','nl2_rules.js','hwrange.js','nl2_reach.js','nl2_titles.js','nl2_hu_model.js','nl2.js']){
  const b=fs.readFileSync(f);source_sha256[f]=crypto.createHash('sha256').update(b).digest('hex');vm.runInContext(b.toString('utf8'),c,{filename:f});
}
c.__linesQA.render('iso');
const tags=[...app.innerHTML.matchAll(/<div class="sec" data-node="[^"]+" id="([^"]+)">/g)];
const sections=new Map(tags.map((m,i)=>[m[1],app.innerHTML.slice(m.index,tags[i+1]?.index??app.innerHTML.length)]));
const tx=['low','mid_high','KQ_high','A_high','paired','mono'];
const clean=s=>s.trim().replace(/≈$/,'').trim();
function rows(id){
  assert(sections.has(id),id);
  const out={};
  for(const m of sections.get(id).matchAll(/<tr\b([^>]*)>([\s\S]*?)<\/tr>/g)){
    const rid=(m[1].match(/\bid="([^"]+)"/)||[])[1];
    if(!rid||!tx.some(t=>rid===id+'-'+t))continue;
    const t=rid.slice(id.length+1),cells=[...m[2].matchAll(/<td\b[^>]*>([\s\S]*?)<\/td>/g)];
    assert.equal(cells.length,5,rid);
    for(const [i,cell] of cells.entries()){
      const raw=cell[1],primary=[...raw.matchAll(/<a class="jmp" href="#([^"]+)">([^<]*)<\/a>/g)];
      assert(primary.length<=1,rid);
      const label=primary.length?clean(primary[0][2]):clean(raw.split(/<small\b/)[0]);
      const key=t+':'+i;
      assert(!(key in out),key);
      out[key]={label,primary_href:primary[0]?.[1]??null,raw};
    }
  }
  assert(Object.keys(out).length>0,id);
  return out;
}
const n=c.__HU_MODEL_LAST.nodes.find(n=>n.id===river);
assert(n && n.source===probe && n.action==='bet');
assert.equal(n.key,'你過、對手過|你下注、對手跟|');
assert(Math.abs(n.size-1/3)<.004 && n.facts.root.pot===9.5 && n.facts.root.stack===96);
assert(Math.abs(n.facts.pot-15.833)<.02 && Math.abs(n.facts.stack-92.833)<.02);
const r={first,probe,river,source_sha256,root:n.facts.root,pot:n.facts.pot,stack:n.facts.stack,allowed:n.allowed,flop_cells:rows(first),turn_cells:rows(probe),river_cells:rows(river)};
fs.writeFileSync(process.argv[2],JSON.stringify(r,null,2)+'\n');
console.log('B983 exact forward-link cells',Object.keys(r.flop_cells).length,Object.keys(r.turn_cells).length,Object.keys(r.river_cells).length);
