# B1012 — Rank92/93/94 新原根靜態候選

B1011 [來源稽核 46719801464](https://github.com/tetracycline/poker-trainer/actions/runs/46719801464) 與 [完整稽核 46719801353](https://github.com/tetracycline/poker-trainer/actions/runs/46719801353) 皆 completed success。核對已完成 job 142901783206 的獨立重播、完整稽核、detached candidate 收據、單一 parent/tree、五個新增證據路徑及未變 registry blob；expected_sha 安全快轉至 972add17bbaee7327f046c0089df088e20ef8c01。Rank80 兩份原始 ZIP 確認負例，root gap 0.486911% / 0.473913%，不重跑。Rank83 現行 5% SPR gate 無合法 primary ingress；維持 APPROX，不改價格。

接續 B1000 凍結順序 rank92/93/94（同為 0.446055%/hand）。B970/B971 四個已歸檔 native 高牌 turn 對 rank92/93 各有48個 zero joint-reach 河牌記錄；rank94 0 extracted，不能當負例。B941 低牌 turn 與 B711/B844 六個既有原根不重解。B1012 僅以現行 renderer 及 SHA-pinned CO_BB 100bb 預設 CFR 翻前範圍研究新、未見保留來源提及的低牌 unpaired root；高牌6–9、rainbow/two-tone 各一格、最多八個 suit-isomorphic distinct flops，候選選定在手牌評估前。每個 rank 獨立檢查合法雙方實體底牌、flop/turn/river UI、精確線及 SPR，至多25,000次 river evaluation。靜態正例只表示必要條件可滿足，並非 GTO/NL2 共同可達或 native clearance；仍須獨立檢查歷史派發、原始證據與現有成功工作。若無正例不擴大此批，若有亦不得直接升級。

本批在提交前以全部392格 frozen rank 與 registry 逐項重新連接、計算：159 CERT / 233 APPROX，總權重1.5293188403，CERT權重1.2973752037，模型節點機會加權覆蓋率84.833533%，29個仍≥0.2%/hand；非獨立手牌覆蓋率。無正式新增認證、lock、非極化。B1012尚未驗收；沒有新 native dispatch，沒有改動 registry/模型/價格。PR #2 永遠 open draft，不 merge、不 force push、不等待或輪詢 Actions。
