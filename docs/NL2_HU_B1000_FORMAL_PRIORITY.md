# B1000 — rank158 正式入庫後的剩餘機會頻率排序

B999 detached candidate [完整稽核](https://github.com/tetracycline/poker-trainer/actions/runs/46593389558) 及 [原分支稽核](https://github.com/tetracycline/poker-trainer/actions/runs/46593389499) 均完成 success。正式 registry commit 82171d8ed217dbbcfe453083f3d0d84c5ec25e26 已以 expected_sha da5baa0a2055839e5a5fd5259be197a13df6b137、force=false 快轉。三個原生雙策略牌面 Ac8d3h、As9d4c、Ac4d2h，合法共同實體牌組 19、13、11。新增 3 局部鎖頻來源；三牌面均評估 b50，新增可採用的非極化研究候選 0。未重新解算。注意原始半池不可達仍非推薦。B999 修復確認為翻牌序列化差異，不改 turn/river 或行動大小。

本批依 B838 完整 frozen 392 weights 及已驗收的唯一 rank158 registry 差異重算 233 APPROX 的排序、累計理論值。159 CERT / 233 APPROX / 0 EST；模型節點機會加權覆蓋率 84.833533%（不是不重複實戰手牌覆蓋率）。剩餘 29 格 >=0.2%/手、204 格低於門檻。理論前 15 格全部認證才達 90.081748%，不是已認證結果。

此 snapshot 的獨立 registry 全量交叉驗證已加入 read-only workflow，本提交尚未驗收；不更動 B838 歷史基準或正式 registry。下一輪仍按原 rank29、57、75、76、80、83…順序，只在有新原始可行來源時派發；不因 rank158 成功而重跑已封存負例，不宣稱其他 29 格已窮盡。B991 已停放 rank142 的重複歷史掃描，不能以重掃代替新證據。PR #2 永遠保持 open draft。
