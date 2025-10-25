# Dev Notes: LINE Bot 自動上傳 Dropbox 檔案工具

## Story Reference
Story: LINE Bot 自動上傳 Dropbox 檔案工具  
Epic: 團隊檔案自動化管理  
Story File: story.md  

---

## Implementation Overview
- Node.js 專案，整合 LINE Messaging API 與 Dropbox SDK。
- 功能目標：允許使用者上傳檔案 → 收集輸入（Project / Department / Filename） → 自動上傳至 Dropbox 共用資料夾。
- 命名格式：
{YYYY-MM-DD}{Department}{Project}_{filename}.{ext}

---

## File Structure (預期)
/src
├── index.js # 主程式入口（Webhook）
├── lineHandler.js # LINE Bot 事件處理
├── dropboxService.js # Dropbox 上傳邏輯
├── validation.js # 輸入驗證
└── utils/
└── logger.js # 上傳紀錄
/tests
├── lineHandler.test.js
├── dropboxService.test.js
.env.example # 範例環境變數

yaml
複製程式碼

---

## Environment Variables
LINE_CHANNEL_SECRET=xxxxxxxxxxxx
LINE_CHANNEL_ACCESS_TOKEN=xxxxxxxxxxxx
DROPBOX_ACCESS_TOKEN=xxxxxxxxxxxx
DROPBOX_BASE_FOLDER=/TeamSharedUploads


## Development Steps
1. 建立 LINE Messaging API Webhook → 設定接收檔案事件。
2. 收集 Project、Department、Filename 三項輸入（以 session 狀態記錄）。
3. 下載使用者上傳檔案的二進位資料。
4. 呼叫 Dropbox SDK 上傳檔案：
   ```js
   await dropbox.filesUpload({
     path: `/${date}_${department}_${project}_${filename}.${ext}`,
     contents: fileBuffer
   });
回覆使用者上傳成功訊息與 Dropbox 檔案連結。

記錄上傳 Log（含 userId、timestamp、path）。

Validation Checklist
 檢查三個輸入欄位是否皆非空值

 驗證檔案大小與格式（<= 50MB, 常見副檔名）

 確保 Dropbox SDK 上傳成功後才回覆訊息

 錯誤處理完善（TOKEN 遺失、API 失敗、無法寫入檔案）

Known Constraints
Dropbox 免費帳號 API 有上傳頻率限制。

LINE Bot 單檔案大小上限需依官方文件確認（通常 50MB）。

Ready for Review Conditions
 所有功能完成並通過單元測試

 Log 記錄正確

 自動命名符合 {YYYY-MM-DD}_{Department}_{Project}_{filename}.{ext}

 所有 AC 條件符合

 QA Agent（Quinn）驗證通過

yaml
複製程式碼

---

## 🧪 `qa-results.md`
```markdown
# QA Results: LINE Bot 自動上傳 Dropbox 檔案工具

## Story Reference
Story: LINE Bot 自動上傳 Dropbox 檔案工具  
Epic: 團隊檔案自動化管理  
Story File: story.md  
QA Owner: Quinn（Test Architect）

---

## QA Scope
針對 LINE Bot 上傳至 Dropbox 流程進行功能測試與風險分析。

---

## Test Coverage
| 測試項目 | 結果 | 備註 |
|-----------|--------|------|
| 檔案上傳成功流程 | ✅ Pass | 符合命名規範 |
| 使用者輸入完整度驗證 | ✅ Pass | 缺欄位會提示 |
| 錯誤輸入重試邏輯 | ✅ Pass | 重試 2 次後放棄 |
| Dropbox 檔案連結回傳 | ✅ Pass | URL 正確可下載 |
| 錯誤處理（API 失敗） | ⚠️ Partial | 需增加 Retry 機制 |
| Log 記錄完整性 | ✅ Pass | 寫入正確 |

---

## Risk Profile
| 風險 | 等級 | 緩解措施 |
|------|------|-----------|
| LINE API 變更導致事件結構錯誤 | 中 | 監控 API 更新 |
| Dropbox Access Token 過期 | 高 | 定期更新 Token |
| 共用資料夾誤刪檔案 | 中 | 建立備份機制 |
| 未處理大型檔案上傳失敗 | 低 | 限制檔案大小並提示 |

---

## NFR Check
- 性能：上傳延遲 < 3 秒 ✅  
- 安全性：Token 不出現在日誌中 ✅  
- 可維護性：模組結構清晰 ✅  
- 可測性：單元測試覆蓋率 > 80% ✅  

---

## QA Decision
✅ **PASS** — 可進入正式部署階段。  
（建議於下版本改善 API Retry 機制與上傳錯誤提示文字）

---

## Reviewer
Quinn（Test Architect & Quality Advisor）