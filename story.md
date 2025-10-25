# Story: LINE Bot 自動上傳 Dropbox 檔案工具

## Epic
團隊檔案自動化管理

## Story
作為公司內部員工，  
我想要能在 LINE Bot 傳送檔案時自動上傳至共用 Dropbox 資料夾，  
以便團隊能快速集中檔案並依專案與部門規範化分類管理。

---

## Acceptance Criteria
1. Bot 能接收使用者傳送的檔案（圖片、文件、PDF、ZIP 等）。  
2. 上傳檔案前，Bot 會要求使用者輸入：
   - Project 名稱  
   - Department 名稱  
   - 檔案自定義名稱（可簡短）
3. Bot 會自動將檔案上傳至共用 Dropbox 資料夾中，命名格式如下：  
{YYYY-MM-DD}{Department}{Project}_{filename}.{ext}
4. 上傳成功後，Bot 回覆 Dropbox 檔案連結。  
5. 若使用者輸入格式錯誤或未輸入完整資訊，Bot 會提示重新輸入。  
6. 所有上傳事件都會被記錄（日期、使用者、檔案名稱、完整路徑）。  
7. 系統支援 Node.js 執行環境，整合 LINE Messaging API + Dropbox SDK。

---

## Tasks / Subtasks
### 1. 建置 LINE Messaging API Bot
- 設定 webhook URL  
- 接收使用者訊息與檔案事件  

### 2. 使用者資料收集流程
- 上傳前請求輸入 Project、Department、Filename  
- 驗證格式（不允許空值）  

### 3. 整合 Dropbox 上傳
- 呼叫 Dropbox SDK 上傳檔案  
- 自動命名為 `{YYYY-MM-DD}_{Department}_{Project}_{filename}.{ext}`  
- 回傳 Dropbox 檔案連結  

### 4. 訊息回覆邏輯
- 成功：提供檔案連結  
- 失敗：提供錯誤提示  

### 5. 紀錄上傳 Log
- 寫入 JSON / CSV 或雲端資料表  

### 6. 測試與驗證
- 單元測試 + 模擬 LINE Bot 上傳事件  

---

## Technical Notes
- Bot Token 與 Dropbox Access Token 存放於環境變數中（避免硬編碼）。  
- Dropbox 使用單一共用帳號與資料夾（權限控管由 Dropbox 端負責）。  
- 未來可加入 Google Sheet 紀錄上傳歷史。  

---

## Suggested Tech Stack
- **Language:** Node.js (v18+)  
- **Libraries:**  
- `@line/bot-sdk`  
- `dropbox` (Dropbox SDK v10+)  
- `dotenv` (環境變數管理)  
- **Hosting:** Render / Railway / Cloud Run / AWS Lambda  

---

## Example Flow
使用者：
> 上傳檔案 → Bot：請輸入 Project 名稱  
> → Bot：請輸入 Department 名稱  
> → Bot：請輸入檔名  
> → Bot：「上傳成功！Dropbox 連結如下：…」

---

## Status
Draft

## Owner
Bob（Scrum Master）

## Notes
此故事將交由 **Dev Agent（James）** 依規格實作，並由 **QA Agent（Quinn）** 驗證。
