# B1011｜Rank80 原始負例獨立重播／Rank83 價格範圍

B1010 [native](https://github.com/tetracycline/poker-trainer/actions/runs/46709198730) 與 [完整稽核](https://github.com/tetracycline/poker-trainer/actions/runs/46709198693) 皆 completed success。兩個新原根 2c2d3c、2c2d5h 的原生與無 driver 重播日誌皆為 candidate_boards=0，不能升 CERT。已核對兩個 job ID、原始 artifact ID、size、GitHub SHA-256 metadata；B1011 才獨立下載 bytes、驗證 ZIP、重建 frozen turn/預檢收據、原始 job/result SHA、逐 turn replay 與不修改來源 bytes。不得重解任何原根，也不推論未測 turn 或全體牌面。

B1011 同時唯讀重播 rank83（0.507599%/手）既有現行 UI primary ingress/100bb SPR gate，避免盲派發原生；若現行價格檢查仍失敗則維持 APPROX，不改模型價格或認證門檻。下一個可行高頻來源應依序研究 rank92 等既有歷史範圍。

本批無正式新增 CERT、lock、50%pot 評估。獨立重算 159 CERT / 233 APPROX、84.833533% 模型節點機會加權覆蓋率、29 高頻 APPROX。B1011 尚未驗收，候選只能在其完整稽核成功後由外部 expected_sha 快轉入庫。PR #2 open draft，永不 merge／force push。
