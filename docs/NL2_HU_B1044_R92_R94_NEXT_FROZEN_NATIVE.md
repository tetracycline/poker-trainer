# B1044 — Rank92/93/94 下一組凍結原根

B1043 [獨立歸檔](https://github.com/tetracycline/poker-trainer/actions/runs/47038932260) 與 [完整稽核](https://github.com/tetracycline/poker-trainer/actions/runs/47038932090) completed success。原始 ZIP、分類、scope、收據五個檔案經單一 parent/tree/compare 確認後 expected_sha 安全快轉至 36c5412fe221b151f75f822951fd5430c8148369。Rank80 六個凍結靜態正例全為原生負例；不重跑，不主張全域窮盡。

依 B1000 頻率排序，Rank83 目前靜態 primary ingress 無 5% SPR 合格來源（B1011）；Rank92/93/94 各 0.446055%/手。B1012 八個凍結靜態正例中，B1013 只原生派發前兩個 6c3d2h、6c3c2h，B1014 已獨立歸檔負例。沿用同一凍結 cohort artifact 15531114975 及原 B711 worker，選下一對 7c3d2h、7c3c2h，不新增參數掃描。原始 bytes/歷史 archive/工作紀錄/全祖先及 artifact 去重 fail closed；僅允許 B1013 原 SELECTED 靜態宣告精確文字碰撞。未清除的歷史命中即不解算。只允許已固定 contents:read 的上一 head 完整稽核並行，其他並發作業阻擋。每 job ≤29 min，不重跑、無 driver 重播，保留原始 SHA、actor、100bb pot/SPR、雙策略可達及 b50 評估；正式升級另須獨立同一實體兩手 gate 與 3–5 互異原生 flop。剩餘四個凍結原根暫不派發；此為候選，尚未驗收。

現行 registry 392 格獨立加總：159 CERT / 233 APPROX，1.2973752037 / 1.5293188403 = 84.833533% 模型節點機會覆蓋率（非獨立手牌），29 格 ≥0.2%/手。新增正式 CERT/lock/非極化 0/0/0。PR #2 永遠 open draft，no merge、no force push、不輪詢。
