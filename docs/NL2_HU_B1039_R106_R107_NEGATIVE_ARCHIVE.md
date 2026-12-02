# B1039 — Rank106/107 B1038 原始負例獨立歸檔

B1038 head f5ca284800aa0567f9f0d3be7852f1c159bf5119；原生 [46990279173](https://github.com/tetracycline/poker-trainer/actions/runs/46990279173) 與完整稽核 [46990279042](https://github.com/tetracycline/poker-trainer/actions/runs/46990279042) completed success。4c3c2h/Ad、Tc3c2h/Ad 各自原生與無 driver 重播輸出 rank106=0、107=0；artifact ID、bytes、SHA-256 metadata 與各 job 上傳日誌一致。尚未獨立解封驗證，不能先宣告歸檔 PASS。

沿用 B1019 已驗證的獨立 archive 流程，固定兩個原始 ZIP、B1038 code blob、cohort ingress、job/receipt、歷史去重、逐檔 SHA、正確 BTN IP pot/SPR、共同可達性與 b50 proof，無 driver 重播要求 proof bytes 完全一致。再跑完整模型/連結/牌面稽核，僅產生 detached evidence candidate，不移動 ref，正式入庫須另行 expected_sha 安全快轉。若驗證成功，B1015 的四個 rank106/107 靜態正例原根全部已有 scoped native negative；其餘兩個無靜態 witness 的原根不冒稱 native negative。不得重解，不等於全域不可能。

正式 registry blob d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0：159 CERT / 233 APPROX、29 高頻 APPROX、模型節點機會加權覆蓋率 84.83353304177562%（非獨立實測手牌覆蓋率）。新增正式 CERT/lock/非極化 0/0/0。本批不派發新原生，保持 PR #2 open draft，不 merge、不 force push、不輪詢。
