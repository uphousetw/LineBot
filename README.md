# LINE Bot Dropbox 自動儲存系統 - 設定指南

## 功能說明
這個 LINE Bot 可以接收使用者在 LINE 上傳的檔案（圖片、影片、音訊、文件），並自動儲存到您的 Dropbox 帳號中。

## 支援的檔案類型
- 📷 圖片 (JPG, PNG, GIF)
- 🎥 影片 (MP4, MOV)
- 🎵 音訊 (M4A, MP3)
- 📄 文件 (PDF, DOC, XLS, etc.)

## 設定步驟

### 步驟 1: 建立 LINE Bot

1. 前往 [LINE Developers Console](https://developers.line.biz/console/)
2. 登入您的 LINE 帳號
3. 建立新的 Provider（如果還沒有）
4. 建立新的 Messaging API Channel
5. 在 Channel 設定中取得：
   - **Channel Access Token** (長期有效版本)
   - **Channel Secret**
6. 設定 Webhook URL：`https://your-app-url.com/callback`
7. 啟用 Webhook 並關閉自動回應訊息

### 步驟 2: 取得 Dropbox Token

1. 前往 [Dropbox App Console](https://www.dropbox.com/developers/apps)
2. 點擊 "Create App"
3. 選擇設定：
   - Choose an API: **Scoped access**
   - Choose the type of access: **Full Dropbox**
   - Name your app: 輸入應用程式名稱
4. 建立後，前往 Settings 頁面
5. 在 OAuth 2 區塊，點擊 "Generate" 取得 Access Token

### 步驟 3: 部署應用程式

#### 選項 A: 部署到 Render (推薦)

1. Fork 或上傳程式碼到 GitHub
2. 前往 [Render](https://render.com/)
3. 建立新的 Web Service
4. 連接您的 GitHub repository
5. 設定環境變數：
   - `LINE_CHANNEL_ACCESS_TOKEN`
   - `LINE_CHANNEL_SECRET`
   - `DROPBOX_ACCESS_TOKEN`
   - `DROPBOX_FOLDER` (預設: /LineBot_Files)
6. 部署應用程式

#### 選項 B: 部署到 Heroku

1. 安裝 Heroku CLI
2. 建立 Procfile：
```
web: gunicorn linebot_dropbox:app
```
3. 部署指令：
```bash
heroku create your-app-name
heroku config:set LINE_CHANNEL_ACCESS_TOKEN=your_token
heroku config:set LINE_CHANNEL_SECRET=your_secret
heroku config:set DROPBOX_ACCESS_TOKEN=your_dropbox_token
git push heroku main
```

#### 選項 C: 本地測試

1. 安裝相依套件：
```bash
pip install -r requirements.txt
```

2. 建立 `.env` 檔案並填入您的憑證：
```bash
cp .env.example .env
# 編輯 .env 檔案，填入您的 Token
```

3. 使用 ngrok 建立臨時公開 URL：
```bash
ngrok http 5000
```

4. 執行應用程式：
```bash
python linebot_dropbox.py
```

### 步驟 4: 設定 LINE Bot Webhook

1. 回到 LINE Developers Console
2. 在 Messaging API 設定中
3. 將 Webhook URL 設定為：`https://your-app-url.com/callback`
4. 點擊 "Verify" 確認連線
5. 啟用 "Use webhook"

## 使用方式

### 加入 Bot 好友
1. 在 LINE Developers Console 中找到 QR Code
2. 使用 LINE 掃描 QR Code 加入好友

### 傳送檔案
直接在 LINE 聊天室中傳送檔案給 Bot：
- 傳送圖片、影片、音訊或文件
- Bot 會自動儲存到 Dropbox
- 收到確認訊息和分享連結

### 可用指令
- `help` 或 `幫助` - 顯示使用說明
- `list` 或 `列表` - 查看最近上傳的檔案
- `status` 或 `狀態` - 檢查系統狀態

## 檔案儲存結構

```
/LineBot_Files/
├── user_id_1/
│   ├── 20240115_143022_image.jpg
│   ├── 20240115_145533_document.pdf
│   └── 20240115_150122_video.mp4
└── user_id_2/
    └── 20240115_160455_file.docx
```

每個使用者都有專屬的資料夾，檔案名稱包含時間戳記以避免重複。

## 安全建議

1. **保護您的 Token**
   - 不要將 Token 提交到公開的 Git repository
   - 使用環境變數儲存敏感資訊

2. **Dropbox 權限**
   - 考慮建立專用的 Dropbox App 資料夾
   - 定期檢查並更新 Access Token

3. **LINE Bot 設定**
   - 只允許特定 IP 存取（如果可能）
   - 定期檢查 Bot 的使用記錄

## 進階設定

### 自訂檔案儲存路徑
修改 `DROPBOX_FOLDER` 環境變數來改變儲存位置。

### 檔案大小限制
LINE 平台限制：
- 圖片：最大 10MB
- 影片：最大 200MB
- 音訊：最大 200MB
- 檔案：最大 100MB

### 增加功能
您可以修改程式碼來增加：
- 檔案分類（依類型分資料夾）
- 自動壓縮大檔案
- 定期清理舊檔案
- 發送每日/每週報告

## 疑難排解

### Bot 沒有回應
1. 檢查 Webhook URL 是否正確
2. 確認環境變數都已設定
3. 查看應用程式日誌

### 無法上傳到 Dropbox
1. 檢查 Dropbox Token 是否有效
2. 確認有足夠的儲存空間
3. 檢查網路連線

### 檔案遺失
1. 檢查 Dropbox 資料夾路徑
2. 確認使用者 ID 對應的資料夾
3. 查看錯誤日誌

## 支援

如有問題，請檢查：
1. 應用程式日誌
2. LINE Developers Console 的錯誤訊息
3. Dropbox API 回應

## 授權

MIT License
