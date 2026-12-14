# IC 載板產業情報 Dashboard

手機與電腦通用的新聞儀表板。每日 07:00 台灣時間由 GitHub Actions 嘗試更新 Google News RSS，首頁顯示最新 20 則新聞，分類包括載板市場、同業、客戶、國際、技術與商機。

## 部署
1. 建立 GitHub 公開 Repository，將此資料夾所有檔案（含 `.github/workflows/news.yml`）上傳到儲存庫根目錄。
2. Repository → Settings → Actions → General：確認 Actions 可執行，且 Workflow permissions 允許 Read and write permissions（若有需要）。
3. Actions → Update substrate news → Run workflow，第一次手動產生 `news.json`。確認執行成功。
4. Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)` → Save。
5. 開啟 Pages 網址；iPhone Safari 分享 → 加入主畫面。

## AI 摘要（選用）
Settings → Secrets and variables → Actions → New repository secret，名稱 `OPENAI_API_KEY`，填入自行取得的 OpenAI API 金鑰。更新程序會對前 20 則新聞嘗試產生 80 字以內的繁體中文摘要。**此功能可能產生 API 費用。** 未設定或失敗時使用 RSS 來源摘錄，會標示「來源摘錄」，不冒稱 AI 摘要。

## 注意
- Google News RSS 可能調整格式、限流或部分查詢沒有結果；排程執行時間不保證精準，且可能延遲。
- GitHub Pages 是公開網站，**不要把 API 金鑰放進 HTML 或提交到儲存庫**。
- 筆記只保存在單一瀏覽器，不會跨裝置同步。
- 原文可能受付費牆限制。新聞來源摘錄可能含 HTML 片段，程式會去除標籤。
- 初次部署之前，網頁不會自動有新聞。可在本機執行 `python update.py` 測試，但需要網路連線。
