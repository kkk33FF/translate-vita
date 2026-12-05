# 離線翻譯 UI 優先開發計畫

> 歷史計畫（獨立離線 App 階段）。2026-12-06 完整十題訪談已將最終發佈方向改為統一 Vita Translate；當前需求及後續里程碑以 [INTEGRATION-REQUIREMENTS.md](INTEGRATION-REQUIREMENTS.md) 為準。以下保留作為實驗成果與 UI 重用參考，不再要求永久維持獨立 App。

使用者要求：先建立 UI，再逐步串接真實功能，避免最後整合 UI 才暴露架構問題。2026-12-06 明確改為獨立離線 App，不擴充既有 Vita Translate 管理 App。暫名 Vita Translate Offline，獨立 Title ID `VTDU00001`（沿用上一輪 UI Preview 身分）、獨立 VPK、資料根目錄 `ux0:data/VitaTranslateOffline/`。原 desktop App、原始預翻譯檔及已通過實機的 v4 hook 保留；目前同一開發分支內分離目錄，不假定使用者要求新 GitHub repo。

## 頁面與共用狀態

| 頁面 | 主要內容 | 這一輪狀態 |
|---|---|---|
| 我的遊戲（首頁） | 已安裝遊戲列表、Title ID、Hook 相容性 | 實際掃描，選擇後進入該遊戲管理 |
| 遊戲管理 | 已匯入的翻譯包、新增翻譯包、字幕設定 | 遊戲中心式入口，顯示實際包數與選擇狀態 |
| 已匯入的翻譯包 | 已發佈索引、來源名、筆數、選用 | 真實 catalog 與雙槽選擇持久化，待實機驗證 |
| 新增翻譯包 | 來源檔與匯入進度 | 真實匯入，64098 筆實機驗證通過 |
| 字幕 | 自動/手動/暫停、大小、預覽、位置 | 草稿觸發模式與 16–36 px 靜態字樣預覽；正式 CJK overlay 待做 |

原生 960×544，沿用不透明 bitmap、既有 font renderer、touch 及系統確認鍵；方向鍵移動，L/R 分頁，確認選擇，返回上一層，僅首頁返回退出，觸控等價。畫面只在輸入或狀態變更時重繪。選用資料集與實際啟用遊戲翻譯必須分離。所有尚未驗證的功能顯示待接入，不使用假的資料庫筆數或成功提示。

## 實作順序（每階段形成可操作垂直切片）

1. UI-1：四頁、空白/錯誤、遊戲及來源檔選擇、字幕草稿；read-only 獨立 App Title ID VTDU00001，先確認實際閱讀與操作。主程式 `translation-plugin/offline-manager/main.c`，無 desktop API 或 taiHEN 依賴；原 manager 已還原。
2. UI-2：管理 App 真實匯入工作執行緒，建立目錄及 staging index、進度/取消/錯誤/空間不足、來源保留、格式辨識（flat JSON、Luna rengong、普通 SQLite 欄位映射）。驗證 PSV SQLite sysmodule ABI、I/O、原始 hash、64,098 rows，完成後才顯示已匯入。統一索引；來源不修改。不要堵塞 render/input loop。
3. UI-3：資料集清單、Title ID 綁定、記住選擇、每遊戲多份切換，保存/套用與回退。用實際 index 查詢提供可驗證的匯入結果；未接入 runtime 之前不更動 taiHEN。
4. UI-4：本機查詢 transport 與現有 Hook worker 接入；選擇最低必要權限方案，檢查遊戲程序檔案限制，不先增加 kernel plugin。使用 epoch/sequence 防止過期字幕；失敗/歧義/未收錄有明確提示。只在服務可用後啟用。
5. UI-5：遊戲内原生 CJK 字幕，沿用安全顯示路徑、拖曳/縮放/自動/手動/暫停；新文字才生成 glyph/bitmap，有限快取，按鈕與管理 App 設定一致。先真實預翻譯端到端，再移除開發診斷面板。
6. M1：實機關 Wi-Fi、關電腦、PSV 本機匯入/查詢/顯示，完整台詞與退出。測實際精確匹配率、延遲、RAM、FPS；不以 M3 數據替代實機。
7. Hook Beta：保守 fuzzy（實際缺失樣本後決定）、長時間/休眠/多遊戲回歸、獨立離線 VPK 整合自身必要元件，原 desktop App 仍獨立保留；啟用/停用時須檢查同遊戲的原擷取插件衝突，只在使用者確認後交易式處理，禁止雙重載入。OCR 待 Hook Beta 後，使用同一離線 App 的資料庫及 UI。

每一階段的實機測試只安排能驗證新功能的完整版本；預覽 VPK 不變更現有插件或 taiHEN，不把第三方譯文隨 VPK 或 repo 發佈。
