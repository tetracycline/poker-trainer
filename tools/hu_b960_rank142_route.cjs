// Read amounts from the same generated nodes the training interface uses.
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const app = {innerHTML: '', querySelectorAll: () => [], addEventListener() {}};
const context = {
  console, __LINES_QA: true, location: {hash: '#lines'}, scrollTo() {}, addEventListener() {},
  document: {querySelector: () => app, querySelectorAll: () => [], getElementById: () => null},
};
context.window = context;
vm.createContext(context);
for (const file of ['lines_data.js', 'nl2_rules.js', 'hwrange.js', 'nl2_reach.js', 'nl2_titles.js', 'nl2_hu_model.js', 'nl2.js']) {
  vm.runInContext(fs.readFileSync(file, 'utf8'), context, {filename: file});
}
context.__linesQA.render('iso');
const nodes = new Map(context.__HU_MODEL_LAST.nodes.map(node => [node.id, node]));
const first = 'ln-iso-iso_f_first-zd1by2';
const generated = 'ln-iso-iso_t_model-1x553s3';
const probe = 'ln-iso-iso_t_probe-1vfhv3';
const seatHistory = '翻前： 你 CO 溜入 ，BTN 加注隔離， 你 CO 跟';
const flopLine = '你過、對手過';
const turn = nodes.get(generated);
assert.deepEqual([turn.source, turn.pre, turn.key, turn.action], [first, seatHistory, flopLine + '|', 'check']);
// The pre-authored probe is the other route to the same unbet 9.5bb turn.
const marker = 'id="' + probe + '"';
const start = app.innerHTML.indexOf(marker);
assert.ok(start > 0);
const section = app.innerHTML.slice(start, app.innerHTML.indexOf('<div class="sec"', start));
const title = section.match(/<b class="ttl">([\s\S]*?)<\/b>/)[1].replace(/<[^>]+>/g, '');
assert.equal(title, '翻前：你 CO 溜入，BTN 加注隔離，你 CO 跟' + ' → 翻牌：你過、對手過 → 轉牌：你先行動，下注或過牌？');
assert.ok(section.includes('href="#' + first + '">↑ 上一步'));
assert.ok(section.includes('BTN 加注到 4bb') && section.includes('底池 9.5bb'));
// Live rendered route evidence, not native source authentication.
const rows = [
  [139,'ln-iso-iso_r_model-11rm8wu',generated,['low:1']],
  [142,'ln-iso-iso_r_model-szxrm3',probe,['mid_high:4','A_high:4','paired:0','paired:4']],
];
const result = [];
for (const [rank,id,parent,keys] of rows) {
  const n=nodes.get(id);
  assert.ok(n,id);
  assert.deepEqual([n.pre,n.source,n.action,n.key],[seatHistory,parent,'bet',flopLine+'|你下注、對手跟|']);
  assert.ok(Math.abs(n.size-1/3)<.004, String(n.size));
  assert.ok(Math.abs(n.facts.pot-15.833)<.02 && Math.abs(n.facts.stack-92.833)<.02);
  const allowed=Array.from(n.allowed).sort();
  assert.ok(keys.every(k=>allowed.includes(k)),JSON.stringify({rank,keys,allowed}));
  result.push({rank,model_id:id,source_table:parent,actual_size:n.size,pot:n.facts.pot,stack:n.facts.stack,
     expected_primary_ingress:keys,allowed_cells:allowed,source_native_authenticated:false});
}
assert.notEqual(result[0].source_table,result[1].source_table);
process.stdout.write(JSON.stringify({rows:result,native_solves:0,cert_promotions:0,formal_lock_additions:0,
 formal_nonpolarized_additions:0,scope:'Live rendered action/price/parent check only; no native ancestry or private-card inference.'}));
