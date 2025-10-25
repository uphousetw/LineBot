# Deployment Guide: LINE Bot 自動上傳 Dropbox 檔案工具（Render 版本）

## 🧩 專案簡介
此專案為一個整合 **LINE Messaging API** 與 **Dropbox API** 的 Node.js 應用。  
部署於 **Render** 平台後，能自動接收 LINE 使用者上傳的檔案並上傳至 Dropbox 共用資料夾。

---

## 🚀 部署流程總覽
1. Fork 專案或上傳至 GitHub  
2. 在 Render 建立新 Web Service  
3. 設定環境變數（LINE 與 Dropbox Tokens）  
4. 部署並測試 Webhook  
5. 綁定 LINE Messaging API webhook URL  

---

## ⚙️ 系統需求
- Node.js 版本：**v18+**
- Render 帳號（免費方案即可）
- Dropbox App Access Token
- LINE Messaging API Channel Token & Secret

---

## 🗂️ 專案結構建議
line-dropbox-bot/
├── src/
│ ├── index.js # 入口點
│ ├── lineHandler.js # LINE 事件處理
│ ├── dropboxService.js # 上傳邏輯
│ ├── conversationManager.js # 收集使用者輸入
│ └── utils/logger.js
├── .env.example
├── package.json
└── README.md

yaml
複製程式碼

---

## 🧰 建立 Render 專案步驟

### Step 1️⃣ — 新增 Web Service
1. 登入 [Render](https://render.com/)  
2. 點擊「New +」→ 選擇 **Web Service**  
3. 連結你的 GitHub 專案  
4. Render 會自動偵測 Node.js 專案  

---

### Step 2️⃣ — 設定環境變數
在 Render 專案頁面 → **Environment → Add Environment Variable**  
新增以下內容：

| Name | Value | 說明 |
|------|--------|------|
| `LINE_CHANNEL_SECRET` | 你的 LINE Channel Secret | 由 LINE Developer Console 提供 |
| `LINE_CHANNEL_ACCESS_TOKEN` | 你的 LINE Channel Access Token | 由 LINE Developer Console 提供 |
| `DROPBOX_ACCESS_TOKEN` | Dropbox Access Token | 由 Dropbox App Console 取得 |
| `DROPBOX_BASE_FOLDER` | `/TeamSharedUploads` | 上傳的根資料夾 |
| `PORT` | `10000`（Render 自動指定） | 不可硬編碼 |

---

### Step 3️⃣ — 指定啟動命令
Render 會自動讀取 `package.json` 中的啟動指令。  
請確認以下設定存在：

```json
{
  "scripts": {
    "start": "node src/index.js"
  }
}
Step 4️⃣ — 建立並部署
點選「Deploy Web Service」

Render 會自動安裝依賴並啟動伺服器

完成後會產生一個公開網址，例如：

arduino
複製程式碼
https://line-dropbox-bot.onrender.com
Step 5️⃣ — 綁定 LINE Webhook
前往 LINE Developers Console

開啟你的 Messaging API Channel

在「Webhook URL」輸入：

arduino
複製程式碼
https://line-dropbox-bot.onrender.com/webhook
點擊「Verify」確認成功。

✅ 測試流程
在 LINE 加入 Bot 帳號。

傳送檔案（圖片或文件）。

Bot 會依序詢問：

Project 名稱

Department 名稱

檔名

最後回傳 Dropbox 連結，例如：

ruby
複製程式碼
https://www.dropbox.com/s/xxxxx/2025-10-13_Marketing_WebRedesign_UI.pdf
🧠 錯誤排除
問題	原因	解法
Webhook 驗證失敗	URL 未公開或 PORT 錯誤	Render 需使用官方分配的公開 URL
無法上傳 Dropbox	Access Token 過期	重新產生 Token 並更新 Render 環境變數
Bot 無回應	LINE Channel Token 錯誤	確認是否使用「Messaging API Channel」的 Token
檔案命名錯誤	輸入變數未完整收集	確認 conversation-manager 流程是否正確

🔒 安全建議
不要將 .env 上傳到 GitHub。

使用 Render Secrets 取代硬編碼。

每 90 天更新 Dropbox Access Token。

限制 Dropbox App 權限為「App Folder」。

🔄 更新與維護
Render 每次 push 至 main 分支會自動觸發部署。
可在 Render 控制台中查看：

部署歷史

Logs

健康狀態

🧩 建議擴充
功能	描述
Google Sheet Log	上傳紀錄自動同步至雲端表單
LINE Flex Message	美化回覆訊息格式
檔案大小檢測	避免過大檔案上傳失敗
圖片預覽	上傳後顯示縮圖

Author: Winston（Architect）
Platform: Render
Version: v1.0
Date: 2025-10-13