# HackMD CLI 相容性和驗證紀錄

查核日期為 2026-12-18。基準為[@hackmd/hackmd-cli 2.6.0](https://www.npmjs.com/package/@hackmd/hackmd-cli/v/2.6.0) 的發行檔、[對應原始碼](https://github.com/hackmdio/hackmd-cli/tree/v2.6.0) 及 HackMD 當日公開載入的網站程式。未執行官方 CLI 的遠端操作，也未使用官方 Public API 或 MCP。網站私有協定可能隨時變動。

## 功能對照

| 官方介面 | hackmd-rt 3.0 | 差異或限制 |
| --- | --- | --- |
| login、logout、config、whoami | Cookie 匯入、移除本機登入、列印路徑、讀取 /me 的有限欄位 | 不管理官方 token，固定 hackmd.io |
| teams、history | 清單、過濾、排序、限制筆數 | history 是瀏覽歷史 |
| notes、export | list、get、search、tags、原文匯出、--noteId | 搜尋依總覽，不取代全站全文檢索 |
| notes create、update、delete | 即時 OT、讀回、刪除後確認清單、標題、描述、標籤、永久連結、權限、移動、編輯器 | 多階段操作不具跨請求交易性。更新既有筆記需在總覽內解析 |
| team-notes | 同上，指定 --teamPath | 需實際成員權限 |
| folders、team-folders | 清單、建立、改名、描述、圖示、色彩、移動、垃圾桶和排序 | 排序走網站偏好設定，其他功能用本機 Chromium 與網站同步程式 |
| table flags | --columns、--filter、--sort、--limit、--output、--json、--csv | 預設筆記表格沿用簡潔 TSV，其他表格可用 --no-header。預設不截斷 |
| autocomplete、help、version | Bash、Zsh、Fish 頂層命令提示及使用說明 | 不相依 oclif |
| api call、api describe、api operations | 未提供官方通用 API 轉送 | 避免以任意操作繞回計費 API。沒有承諾支援每個 OpenAPI operation |

## 網站協定觀察

- [公開教學頁](https://hackmd.io/@docs/sync-a-note-with-github) 會提供 `window.NOTE_ID`。可經 `/NOTE_ID` 打開編輯器。當日編輯器提供 `realtime-register-serverurl`，須同站解析註冊服務，再以 `query.noteId` 連到 HTTPS Socket.IO。只允許 hackmd.io 及其子網域的即時伺服器，網站 HTTP 要求拒絕跨來源重導。
- `doc {str, revision, clients}` 是完整文件，`refresh` 另含權限等欄位。網站送出 `operation(revision, ops, null)`，接收 `ack(nextRevision)`。使用 [HackMD OT](https://github.com/hackmdio/ot.js) 的 UTF-16 偏移量。更新後重連逐字比對，ack 遺失會先讀回再判斷。`delete` 後需重新列出同工作區核對。一般建立沿用 `/new` 的 CSRF 表單。
- 當日 `Input-tEDnIJhn.js` 中個人與團隊清單分別為 `/api/overview` 和 `/api/overview/team/<path>`。帶 `includeFolder` 讀取分類。另有 `/me` 和 `/api/_/history`。總覽的 `content` 是摘錄，不用於備份正文。
- `auth-C2yQPu9x.js` 會從 `meta[name=csrf-token]` 設定 `X-XSRF-Token`。`hooks-B03BghTW.js` 的指定資料夾或團隊建立流程使用 `/api/_/notes/new`、`folderId` 和 `teamPath`。標題與描述使用 `/api/_/noteMetadata/<id>`。標籤使用 `/api/_/noteMetadata/tags/<id>`，讀回可能為含 `name` 的物件。`frontend-CRdL00Sn.js` 顯示永久連結以表單送往筆記下的 `permalink` 路徑。
- 個人權限的 read/write 組合依序為 `owner/owner`、`signed_in/owner`、`signed_in/signed_in`、`guest/owner`、`guest/signed_in`、`guest/guest`，對應 `private`、`protected`、`limited`、`locked`、`editable`、`freely`。`permission` 等待相符的廣播。留言使用 `comments:permission` 及 `events:pong`，可指定 `disabled`、`forbidden`、`owners`、`signed_in_users`、`everyone`，仍受網站權限與方案約束。兩者都要求重連讀回。
- 資料夾使用 Yjs。CLI 從網站已載入的 hooks 模組識別同步中的 folder store，核對 userId、teamId、連線與可寫狀態後呼叫網站資料夾程式。寫入後使用獨立瀏覽器上下文重查。筆記移動須將 22 字元 ID 還原為 UUID。`appState-DEVF8SI3.js` 的資料夾排序偏好以 workspaceId 區分。打包檔雜湊僅用作本次查核紀錄，程式未固定雜湊。
- 備份只讀清單與即時文件，無須啟動瀏覽器或處理資料夾寫入。沒有自動雙向合併、GitHub webhook 回寫或 HackMD 內建版本發布操作。還原見[維運說明](backup.md)。

## 本次驗證範圍

| 測試 | 結果 |
| --- | --- |
| 原版與相依套件 | 原版 18 項通過。更新 socket.io-client 至 4.8.4 並更新 lockfile，npm audit 從 2 項 high 降為 0 |
| Node 22.24.0、24.24.0 | 34 項測試通過。含 OT、遺失確認、修訂衝突、Cookie、查詢、網站請求及資料夾模擬 |
| 真實公開 HackMD | 未登入總覽回應 401。確認 /new 表單格式、公開教學頁連結解析、標籤與即時讀取。查核時 revision 3、UTF-8 8,939 bytes。本機 Git 寫入後逐字相同，第二次沒有新提交 |
| Chromium | 在公開編輯器確認可找到網站資料夾 store。管理站 1200 及 375 px 檢查，模擬同步測試儲存、重載、手動觸發、紀錄及憑證不回填 |
| 真實本機 Git | 暫存 bare repository 驗證新分支、保留同分支其他檔案、增量、輪替、鏡像、拒絕帳號變更及不完整批次。GitHub 可見性以模擬回應測試 |
| Docker Compose | 實際建置、健康檢查、非 root、唯讀根檔案系統、寫入測試設定、重啟還原、容器內 Git 和公開原文匯出通過 |
| 登入後唯讀驗證 | Firefox JSON 成功匯入並通過登入確認。讀取個人與團隊總覽、團隊清單、瀏覽歷史、個人與團隊資料夾清單、資料夾排序和即時 Markdown。未將帳號識別資料、清單或正文寫入專案 |
| 加密設定和本機備份 | 在拋棄式容器的 tmpfs 存入設定、重開解密、選取一篇有標籤的筆記，使用暫存 Git 倉庫驗證原文和標籤。第二輪增量重用原版本，無多餘提交 |
| 尚未實機驗證 | 未操作真實帳號的寫入、刪除、權限調整或資料夾變動。未執行整個帳號的批量備份，亦未將私人內容推送至 GitHub |

## 3.0.1 實測修正

- Firefox 匯出的 Host raw 可以是含協定、前導點與尾端斜線的網址。匯入時只接受完整符合 HackMD 主機的格式，並依 This domain only raw 保留作用域。測試資料使用合成值。
- 網站的 history 回應將清單包在 history 欄位。CLI 同時接受陣列，並在本機再次套用筆數上限，避免伺服器多回傳一筆。輸出只含中繼資料與造訪時間。
- 資料夾網頁模組載入和工作區同步的完成時間不同。先匯入模組，再同步輪詢正確帳號與團隊的連線狀態，避免在 store 就緒前讀取清單。

重現時請在獨立容器安裝 Node、Git、Chromium、中文字型和 CA 憑證，執行 README 的驗證命令。若需人工測試寫入，使用明確指定的拋棄式筆記與測試工作區，先確認標題、ID、權限和內容，再逐步核對每個變更。不要以正式筆記測試刪除。請勿把實際筆記、網站程式包、個人識別資料或登入憑證當作 fixture。
