# Architecture: LINE Bot 自動上傳 Dropbox 檔案工具

## Overview
本系統為一個整合 **LINE Messaging API** 與 **Dropbox API** 的自動化檔案上傳工具。  
目的為讓公司內部員工能直接透過 LINE Bot 傳送檔案，並由系統自動上傳至共用的 Dropbox 資料夾。  
此解決方案支援即時互動、標準化命名、自動分類與日誌紀錄。

---

## Goals
- ✅ 讓使用者可直接在 LINE 上傳檔案至 Dropbox。  
- ✅ 透過自動化命名 `{YYYY-MM-DD}_{Department}_{Project}_{filename}.{ext}` 保持一致性。  
- ✅ 集中公司內部文件至共用 Dropbox 資料夾，便於團隊協作。  
- ✅ 確保過程中安全、可追蹤且易於維護。  

---

## High-Level Architecture
系統採用 **Node.js (v18+)** 為後端執行環境，並透過 **LINE Messaging API Webhook** 處理用戶端互動事件。

### 系統組成模組
| 模組 | 功能 |
|------|------|
| `line-webhook` | 接收 LINE Bot 的訊息與檔案事件，觸發業務邏輯。 |
| `conversation-manager` | 負責管理使用者輸入（Project、Department、Filename）的互動狀態。 |
| `dropbox-service` | 負責檔案命名、分類與上傳至 Dropbox。 |
| `logger` | 寫入上傳紀錄（使用者、日期、檔案名稱、路徑）。 |
| `config` | 管理環境變數（Tokens、路徑設定）。 |

---

## Data Flow
[User uploads file via LINE]
↓
[LINE Messaging API Webhook (line-webhook.js)]
↓
[conversation-manager.js]
├─ 要求輸入 Project → Department → Filename
└─ 收集完成後觸發上傳
↓
[dropbox-service.js]
├─ 呼叫 Dropbox SDK
├─ 上傳檔案至 /TeamSharedUploads/
├─ 命名格式: {YYYY-MM-DD}{Department}{Project}_{filename}.{ext}
└─ 回傳 Dropbox 下載連結
↓
[logger.js]
├─ 記錄上傳資訊 (JSON / CSV)
└─ 紀錄 userId, timestamp, filePath
↓
[LINE Bot 回覆使用者成功訊息與連結]

yaml
複製程式碼

---

## API Integration Details

### LINE Messaging API
- **Webhook Endpoint**: `/webhook`
- **主要事件類型**：
  - `message` → 判斷檔案上傳或文字輸入
  - `postback` → 互動式輸入收集
- **SDK**: `@line/bot-sdk`

### Dropbox API
- **SDK**: `dropbox`
- **主要使用方法**：
  - `filesUpload({ path, contents })`
  - `sharingCreateSharedLinkWithSettings({ path })`
- **Base Path**: `/TeamSharedUploads/`

---

## Security Considerations
| 項目 | 說明 |
|------|------|
| Access Tokens | 使用 `.env` 管理，不應硬編碼。 |
| HTTPS | Webhook 需部署於 HTTPS 環境。 |
| Input Validation | 避免惡意輸入或檔案路徑注入。 |
| Rate Limiting | 建議限制每位使用者的每日上傳次數。 |
| Dropbox 權限 | 使用最低必要權限 (App Folder / Scoped Access)。 |

---

## Deployment
### 適用平台
- Render  
- Railway  
- Cloud Run  
- AWS Lambda + API Gateway

### CI/CD 建議
1. GitHub Actions 自動部署  
2. Lint + Unit Tests  
3. 自動健康檢查（Webhook 回應 200 OK）  

---

## Logging & Monitoring
- 上傳紀錄檔 (`upload_log.json` / Google Sheet)
- 例外事件自動通知 Slack / Email
- 可考慮整合 Cloud Logging 或 Datadog

---

## Scalability & Future Enhancements
| 未來擴充項目 | 說明 |
|----------------|------|
| 使用者身份驗證 | 僅允許公司員工上傳（OAuth / LINE ID 白名單） |
| Google Sheet 整合 | 紀錄所有上傳事件以利追蹤 |
| 多資料夾策略 | 根據部門自動切換 Dropbox 目錄 |
| 上傳進度回報 | 顯示上傳進度百分比至使用者端 |
| 自動壓縮功能 | 多檔上傳時自動 zip |

---

## System Diagram (文字描述版)
┌─────────────────────────────┐
│ LINE User │
│ (上傳檔案 + 輸入資料) │
└────────────┬────────────────┘
│
▼
┌─────────────────────────────┐
│ LINE Messaging API │
│ (Webhook → POST JSON event) │
└────────────┬────────────────┘
│
▼
┌─────────────────────────────┐
│ Node.js Application │
│ line-webhook.js │
│ conversation-manager.js │
│ dropbox-service.js │
└────────────┬────────────────┘
│
▼
┌─────────────────────────────┐
│ Dropbox API │
│ (Upload + Share Link) │
└────────────┬────────────────┘
│
▼
┌─────────────────────────────┐
│ Log Storage (JSON / Sheet) │
└─────────────────────────────┘

yaml
複製程式碼

---

## Summary
此架構具備：
- 清晰的模組責任分工  
- 安全的授權與資料流程  
- 容易擴展的模組化設計  
- 適合雲端部署與低維護成本  

---

**Architect:** Winston 🏗️  
**Version:** v1.0  
**Date:** 2025-10-13  