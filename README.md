# 台灣公司債與金融債：發行與承銷

每天的新發行、即將發行、主辦承銷商排名（只看件數）、發行人排名，以及各評等、年期的票面利率。

- 資料：櫃買中心 OpenAPI `bond_ISSBD3_data`（金融債）、`bond_ISSBD4_data`（公司債），GitHub Actions 每天抓兩次。不抓網站上的日報檔
- `index.html` 與 `data/` 由程式產生，不要手動改；版面改 `tools/template.html`
- 承銷商登記寫法很亂，對照表在 `tools/build.py`。出現新寫法時，執行結果會列在「沒認得的承銷商」
- 本機重做：`python tools/snapshot_openapi.py`，再 `python tools/build.py`；測試 `python tools/test_build.py`

統計與分類為自行計算，非官方數字。僅供參考，不是投資建議。
