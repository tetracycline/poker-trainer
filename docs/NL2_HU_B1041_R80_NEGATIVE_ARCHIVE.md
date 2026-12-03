# B1041 — rank80 B1040 非成對單色原生負例獨立歸檔

B1040 head e5c2f6af7b35f5820660c1c4bac9950db65e8f16，原生 [47016417941](https://github.com/tetracycline/poker-trainer/actions/runs/47016417941) 和完整稽核 [47016417816](https://github.com/tetracycline/poker-trainer/actions/runs/47016417816) 已完成 success。兩個 job 的原生及無 driver 重播各輸出 candidate_boards=0、cert_promotions=0。原始 artifact 15677031790（114421 bytes，SHA-256 a24e2c6e88c8d8533b602bbe4f978b576c2bcf86cdaaaf0e8a9e24c5d856938d）與 15677391081（115394 bytes，SHA-256 93a47ac68158f59c3b66b03f698e9c1051faa27f5b9fab6d762b11c10b34cac1）metadata 和上傳日誌一致。尚未獨立解封驗證。

沿用 B1011 已入庫的獨立驗證與 detached candidate 流程，固定 B1040 job/run、原始 ZIP、worker SHA、cohort ingress、歷史去重收據、逐檔 SHA、CO-IP 100bb LMP pot/SPR 與來源重播，完全不使用 native driver。驗證成功且完整模型／連結／牌面稽核通過後才建立 detached evidence commit，再另行 expected_sha 安全快轉。B1010 已驗證成對負例 2c2d3c、2c2d5h，加上本次 2c3c4c、2c3c5c，若驗證成功即四個 distinct scoped negatives。仍有兩個既有靜態正例 2c2d6c、2c2d6h 尚未派發；不能稱原生負例或全域窮盡。其餘兩個無靜態 witness 原根亦不冒稱 native negatives。不得重解任何已成功 native root。

目前 registry 159 CERT / 233 APPROX（EST=0），獨立核對 392 個 frozen weights，總和 1.5293188403，CERT 權重 1.2973752037，模型節點機會加權覆蓋率 84.83353304177561%（非實測獨立手牌覆蓋率），29 格高頻 APPROX。Registry blob d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0 不變。本批正式 CERT／lock／非極化新增 0／0／0；不派發原生；PR #2 保持 open draft，不 merge、不 force push、不輪詢 Actions。B1041 尚未驗收。
