# B1038 — Rank106/107 最後兩個 B1015 凍結 two-tone 原根

B1037 歸檔已入庫 d53ed3734c1a8c246ff21a31100ba6188d8fb925，該 head 完整稽核 [46978942888](https://github.com/tetracycline/poker-trainer/actions/runs/46978942888) completed success。Rank157 四個固定候選結案，不再擴大其負例掃描。

回到仍有既有未測靜態正例的較高頻 rank106/107（各0.383122%/手）。B1015 frozen inventory 最後兩個 two-tone strata 為 4c3c2h、Tc3c2h，各固定 Ad turn。沿用 B1018 原生 BTN_BB IP b33 c/x b75 或 b50 c/x 的 100bb geometry、原始 solver pins、相同兩席實體手牌 GTO/NL2 共同可達及 b50 gate，至多12河牌/rank，每 job 29 分鐘。不是新增廣泛掃描，也不是重解 B1016 paired 或 B1018 rainbow roots。僅在歷史 archive job、舊來源收據、完整 artifact 名稱、歷史路徑與 commit 去重通過後才能執行 driver。B1016/B1018 的 SELECTED 靜態目錄提及不等於派發；只容許兩個 pinned commit 中完全一致的靜態宣告差異，其他任何歷史碰撞即 fail closed。未知或已消失歷史來源仍無法排除。兩個原根互異且先前 B1015 靜態必要條件正例，不是原生可達證據。

由正式 registry blob d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0 與 392 frozen weights 重算：159 CERT/233 APPROX、29 高頻 APPROX，模型節點機會加權覆蓋率 84.83353304177562%，非獨立實測手牌覆蓋率。新增正式 CERT/lock/非極化均0。此批 native clearance、原生與完整稽核尚待驗收，不修改 registry。不 merge、不 force push、不輪詢；PR #2 保持 open draft。
