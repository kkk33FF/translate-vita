# Vita Translate 整合版 — 正式需求與開發基準

2026-12-06，依使用者第 1–10 題訪談最終回答定版。此文件為當前需求的唯一優先來源，取代過去「永久維持獨立離線 App」的決策；未被覆蓋的離線需求仍保留。若要修改以下決策，須記錄使用者的新要求，不得自行反轉。

## 1. 十題訪談決策（全部必須保留）

| 題號 | 使用者回答 | 正式需求 |
|---|---|---|
| 1 | B | 統一遊戲管理：每款遊戲個別設定；支援 Hook 且已有選用翻譯包時預設可自動本機查詢，AI 同時可用。 |
| 2 | D（補充） | AI 一律手動觸發，禁止自動 AI 補譯；Hook 可自動、手動或獨立關閉，關閉後只保留 AI。 |
| 3 | A（2026-12-06 更新） | 原決策雙浮動按鈕改為保留 AI 翻譯按鈕及既有齒輪；齒輪首頁直接顯示本機翻譯「自動：開／關」與「翻譯目前畫面」，無須進入子頁；關閉自動仍可手動查詢最新擷取台詞。後續包切換等設定留在遊戲內設定，不再顯示獨立本機浮動按鈕。 |
| 4 | A | 共用單一字幕框、位置、尺寸、拖曳縮放及關閉操作；不得兩個顯示 hook 各自畫框。 |
| 5 | A | 最新完成的有效譯文優先，AI/Hook 無固定優先權。 |
| 6 | B（重新提問） | 內建 Hook 規則＋外部規則匯入，須檢查遊戲版本、指令與安全性。 |
| 7 | C | 精確→正規化→保守模糊匹配；模糊可關閉，歧義拒絕。 |
| 8 | B | PSV、電腦皆可匯入 JSON/SQLite 並建立索引；電腦可加速及傳送，PSV 不依賴電腦。 |
| 9 | C | 遊戲內可切換自動/手動/暫停、翻譯包，記住每款遊戲設定。管理 App 可完全關閉 Hook。 |
| 10 | A | 單一完整 VPK 安裝所有必要元件及核心橋接服務，不是按需安裝或兩個發佈版；不需要另裝測試 loader。 |

補充：使用者第 1 題原話「可不可以hook到，而且也設定預翻譯檔案的，就自動先走離線翻譯。這期間，ai翻譯也可以隨時使用。」第 2 題原話「AI翻譯一率都是手動的，hook到的可以自動，也可以手動。 然後hook可以單獨關閉，只留ＡＩ翻譯」。明確選擇「最新有效譯文優先」，不可擅自給 AI 鎖定畫面或固定優先權。

## 2. 行為規格

- 2026-12-07 使用者確認優先完成四項 Hook 必要功能：完整同步 Rubi profile archive、實際遊戲身分/版本辨識、自動選擇安全規則、匯入外部規則。通用遊戲端與 broker 不再以 PCSG01157 固定資料路徑；首款舊成功版仍作回歸基準。內建 archive 與 engine revision 綁定，匯入自訂規則必須核對 Title ID、版本、模組 NID、16-byte 指令簽名及 placement。上游候選/verified 字樣不等於本項目實機驗證；特殊字元表的再散布另行稽核。操作及限制見 `HOOK-PROFILES.md`。

- 2026-12-06 使用者追加 Skip 壓力情境：高速台詞切換只保留最新觀察，不排隊逐句查詢、不在遊戲 hook callback 等待、過期結果不得提交、不觸發 AI。自動查詢採短暫穩定窗口（原型 90 ms，可依實機效能調整），手動查詢不必等待此窗口；暫停/停止後不追補已跳過台詞。驗收需實機連續 Skip、停止後恢復顯示最新可用譯文、測量 FPS/延遲、錯誤和記憶體，並與 AI 手動並行測試。

- 2026-12-06 使用者追加 AI 框選需求：全畫面與框選是獨立使用模式，切換全畫面不能清除先前框選座標。已有框選時直接切回使用；另設重新框選操作，取消重新框選保留原範圍。每款遊戲的最後有效框選位置須持久化；整合版最終須支援離線設定保存。現階段使用既有 VTS3 保存座標，暫不修改 desktop 協議，當次遊戲中的選用模式獨立保存於記憶體，重啟時有已保存座標則預設框選。

- Hook 支援且選用有效包、沒有明確停用偏好時，預設自動本機查詢。使用者停用偏好不能被重新匯入、重啟、升級或自動偵測覆蓋。無相容規則或無有效包時提供 AI 手動及清楚原因，不做假成功；可先匯入翻譯包。
- 自動模式新台詞觸發查詢；齒輪首頁「自動：開／關」切換 AUTO/MANUAL，關閉自動仍持續擷取最新台詞但不自動查詢；「翻譯目前畫面」在兩種模式皆可手動查詢最新有效台詞（Hook，非 OCR），無台詞或核心不可用時停用。暫停自動即手動模式；完整暫停及完全關閉的控制留待管理整合，完全關閉須停用 Hook、不停止 AI。遊戲內設定後續可切換既有包，同時保留管理 App 設定。
- AI 與 Hook 的工作者獨立，AI 網路阻塞、限額、未連線或取消不得停止 Hook。AI 截圖仍排除自有 UI；不因 Hook miss 自動發送任何文字、圖片或 API。原連線、內外網、供應商、Key、推理設定、手動 AI 截圖、取消等行為保持相容。
- 共用字幕採完成順序仲裁（兩個來源各自驗證 epoch/request ID，失敗、取消、過期於其自身會話的回覆不覆蓋有效字幕）。較早發出的 AI 若仍有效而較晚完成，可以覆蓋已顯示 Hook；其後新 Hook 成功再覆蓋。Hook 自身過期台詞、切換包前的回覆及重複回傳不得覆蓋。錯誤提示與字幕內容分離。這是實作解釋，須以測試鎖定，不把「最新完成」改成「最新發出」。
- 單一字幕框使用既有 opaque framebuffer 安全防護及輸入管理；保留 AI 浮動按鈕及齒輪，原本機按鈕區域不再攔截遊戲觸控。所有字形渲染與查詢在 worker，不在畫面提交或 Hook callback 內執行。中文顯示原始譯文，不自動繁簡轉換，不做翻譯歷史；字型授權可再散布且有字形涵蓋測試。
- 完全離線時本機 Hook 查詢、字幕、包選擇、模式、位置、尺寸、字級皆可使用及持久化。離線原始資料保留，磁碟索引，不依賴電腦、Bridge 或網路。選擇或發佈必須驗證 Title ID、metadata、schema、checksum；多包切換只使用該遊戲合法已匯入包。先 exact，其次保守規則，模糊候選有索引及時間/記憶體上限，不掃描整庫；未收錄提示不自動 AI。
- 外部 Hook 規則只接受受限宣告格式，不執行任意程式、未驗證地址或腳本；必須驗證 title/version/module NID/指令簽名/範圍、可回復，失敗保留 AI。內建規則須釘選上游版本及確認授權。Rubi/Luna 規則可重用不代表全部實機相容；首款 PCSG01157 v1.01 已證明擷取與精確查詢。OCR 及 PSP/Adrenaline 延後，不混入此整合里程碑。

## 3. 發佈、資料與安全

- 目標單一 `VitaTranslate.vpk`，沿用原正式管理 App Title ID `VTTR00001` 以覆蓋升級；整合舊 AI 設定、遊戲列表、字幕偏好及離線包，資料優先保留，禁止任意刪除 `ux0:data`。既有 `ux0:data/VitaTranslateOffline/` 索引和來源保持可讀，不要求重建。獨立 `VTDU00001`、`VTBL00001`、probe VPK 僅是開發期成果，不作正式版必要元件。
- 完整 VPK 包含管理 App、單一遊戲 user plugin、核心 broker 與所需字型等；安裝所有元件，不強制每款遊戲開啟 Hook。安裝/配置應交易式備份、驗證及回退，不擅自改其他 taiHEN 項目或刪除使用者資料。核心常駐/載入策略須實機驗證，避免不必要重開機；不能宣稱 VPK 安裝本身必然能安全載入核心。
- 同一遊戲只載入一個 Vita Translate 遊戲插件，保留既有 pairing slot、desktop 協議與安全性；避免將舊 AI 與 trial 插件同時載入。broker 僅能依實際遊戲身分操作其已選用索引及受限設定記錄，不能提供任意檔案 I/O、任意 SQL、任意路徑或廣泛系統權限。遊戲內設定持久化如需新增 broker 寫入，只限嚴格驗證的 Vita Translate 自有記錄，另行設計，不擴充唯讀 API 為通用寫入。
- 全部工作在 `feature/offline-translation`，原 GitHub main、release、README.md 不修改、不 push，除非使用者明確要求。不要改 Vita Tailnet 或其他專案。不得發佈使用者預翻譯檔、私有憑證、資料庫或有權利限制的第三方資料。GPL-3.0、上游 notices/授權稽核保持完整。
- 目標驗收：完全離線（電腦與 Wi-Fi 關閉）、精確/模糊正確性、配對/升級、AI-only 回歸、兩來源並行、共用字幕/單一 AI 浮動按鈕與本機設定、不同遊戲與包、p95 本機 lookup ≤50ms、字幕 ≤200ms、FPS 下降 <5%、2 小時遊玩及 20 次休眠喚醒。這是目標不是已達成數據；資源不足安全停用 Hook 並保留 AI 可用性。

## 4. 固定開發基準與整合路線

GitHub `https://github.com/losyoply/translate-vita.git`，2026-12-06 `git ls-remote origin HEAD refs/heads/main` 確認 main = `b88fa31fc9064dd85c67f36c418d7f74a9407b4e`；現有 worktree 的 origin/main 及 merge-base 相同，AI native-capture、manager、README.md 與 main 無差異，無需重複下載。離線實機成功基準 `41d9725`（V6a）。兩基準保留，變更以小 commit 完成。

| 階段 | 工作與完成條件 |
|---|---|
| I0 準備 | 定版需求、更新 AGENTS、基準核對、整合風險與測試矩陣；保持現行 PSV 不動。 |
| I1 共用狀態與字幕契約 | host 測試：最新有效譯文、每來源世代/請求、失敗不覆蓋、取消/切包/暫停、無 AI 自動觸發、相同顯示管線。先做可獨立驗證的最小元件。 |
| I2 遊戲端垂直切片 | 從 native-capture/main.c 原渲染/觸控/AI 連線出發；提取現有 trial 的安全 Hook gate/observer 與 game_lookup、獨立 worker；本機 CJK 生成同一 bitmap 格式、單一渲染 hook、AI 浮動按鈕與本機設定、可觀測結果，AI-only/Hook-only/兩者同時測試。 |
| I3 統一管理 App | 復用 offline-manager/catalog/import_job/UI 與原 manager 設定/安裝；維持 VTTR00001、單一 VPK、舊資料遷移、完整安裝/回退；逐頁實作真實後端與觸控/按鍵驗證。 |
| I4 完整 Hook 能力 | 遊戲內模式/包切換及本地持久化、通用受限 broker、版本檢查及內建/外部規則、正規化與保守 fuzzy；先驗證首款，逐步擴充。 |
| I5 電腦端 | 快速匯入/產生同版索引/傳輸驗證與原 desktop AI 回歸；PSV 獨立匯入保留。 |
| I6 發佈門檻 | 實機離線/效能/休眠/退出/低記憶體/多遊戲/升級、授權、單一 VPK 安裝與回復、無 legacy 衝突；使用者確認後才合併發佈。 |

### 已識別的整合重點（非已實作）

- `native-capture/main.c`: 現有唯一 display/touch hook、`panel`/`incoming` 1bpp bitmap、`panel_lock`/`touch_lock`、`ui_state` 同時承擔 AI 工作與字幕狀態。`manual_translate()` 可等待 45–250 秒（socket timeout 24 秒），`sync_layout()` 使用電腦端；需拆分 AI job state/共用字幕狀態，Hook worker 不等待網路，AI reflow 不可誤用於 Hook 字幕；保留 clean capture 階段且能恢復當前字幕。
- `offline-hook-probe/trial.c` 的實機文字捕捉與版本 pin 已可重用，但其獨立 framebuffer 診斷 hook 不得合併成第二個 renderer。`offline-db/game_lookup.c` 的 broker-backed exact 已實機通過；當前 broker `PCSG01157` 固定、唯讀、單一 caller thread；必須擴充安全的 title/pack 選擇與本地設定通道才可支援完整遊戲內管理。
- SQLite 與 BearSSL 皆在遊戲 user mode：必須控制符號/記憶體/stack/worker 生命週期、避免共用遊戲 libc heap；保留 2 MiB 安全餘額及 1 MiB lookup heap 的原驗證策略，實機再測。不要求用戶在現有運行的 V6a 上測試中間半成品。
- 既有 manager `VTTR00001`、`config_edit.h` 與 desktop packaging `scripts/refresh_desktop_plugin.py`/`repack_diagnostic_vpk.py` 仍是原版；其個人化 pairing payload 不能被單一 VPK 打包流程破壞。先保持舊 AI 使用者相容，再規劃整合安裝交易。
- 原已實機驗證：64,098 筆索引（完整比對）、雙槽選擇、PCSG01157 v1.01 Hook、核心臨時載入、V6a exact 取得 72 bytes 譯文。未驗證：中文實機 renderer、AI/Hook 並行、Wi-Fi 關閉、長時間/休眠、退出競態、正式單 VPK 安裝、外部規則、fuzzy 與電腦端匯入。
