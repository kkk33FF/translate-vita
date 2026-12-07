# Vita Translate — 離線預翻譯開發紀錄

建立日期：2026-12-04（M3）  
分支：`feature/offline-translation`  
基準：`b88fa31fc9064dd85c67f36c418d7f74a9407b4e`（main）

本文件是本項目的持續開發紀錄。每次工作後更新實際完成項目、決策、來源版本與授權、測試結果、未解問題及下一步。未驗證的假設不得標為完成。

## 2026-12-07：遊戲內即時模糊匹配設定（Beta 4）

- 基準 `c9700a1`。遊戲齒輪增加關/50–100% 的 5% 步進相似度設定，從關按加號為85%。Hook 可用時立即取消舊門檻待完成的 ticket，由單一 Hook worker 以新門檻重查當前台詞，不阻塞觸控或渲染線程，不變更檢索演算法。每遊戲透過既有雙槽 prefs broker 保存；VTL3 長度不變，原固定 opacity=100 欄位高位編碼相似度覆寫，舊記錄可讀，管理器 policy generation 更新後以管理器為準。管理器顯示當前有效覆寫。降級舊 broker 不理解有覆寫的 prefs，須保留舊設定備份。
- 觸控目標、broker prefs roundtrip/舊格式/範圍、catalog generation 覆寫測試均通過 ASan/UBSan；VitaSDK ARM 全套編譯、VPK 檔案與兩組合成配對 SDK byte comparison 通過。ID `6058a2322cf497d3`，VPK SHA256 `8a18b096820267a17debf6e2783833fe37909b53974e25b07c86a62b5a849681`；舊版 link warnings 仍存在。未實機驗證 UI、即時查詢、保存與升級。未修改 Hook 規則、索引格式或 AI 行為。

## 2026-12-07：免手動清核心的版本化更新

- 基準 `8bd4452`。使用者要求往後可覆蓋安裝 VPK，不需要自行刪除已安裝核心及插件。整合建置依 generic plugin/broker 的 SHA-256 摘要自動產生 16 位 hex release ID；新版本使用不可變的 `psv_translate_capture_r<ID>[-offline].suprx` / `vitatranslate_offline_broker_r<ID>.skprx`。完整驗證新檔案後才使用既有備份/設定遷移流程，並要求重啟；不就地覆蓋舊核心。已選用的遊戲（含暫時不在掃描清單的遊戲）遷移自有路徑，其他插件內容不變。相同 binary pair 重裝具冪等性；本版中斷的 payload staging 可重試。舊二進位及 config 備份保留，尚未自動清理歷史版本。
- 原 v11 配對資料位置不變；新版 generic plugin 可讀既有有效配對，不再以 KEEP_AI 方式重用舊插件。無配對或有效配對時均可部署 generic，部分/無效配對仍拒絕。保留原有資料庫、來源、索引、Hook 規則及 AI 行為。此改動不處理不同 Hook archive revision 的更新或異常 config transaction 的自動復原。
- 六個 manager host tests（含 `test_release_upgrade.c`）ASan/UBSan 通過；ARM 完整 manager link/VPK 驗證成功，沿用完全相同的 Beta 2 plugin、broker、profiles；ID `fc3c99520134e34d`，新版 VPK SHA256 `a4ae346b87ee2018220bd0ca17e1db6c248802e78decff45f0d53247682e8011`。generic/合成配對匯出通過；更新本地 `desktop-assets/VitaTranslate.vpk`。尚未實機測試舊版覆蓋升級、重啟與異常中斷，未提交/發佈或部署到 PSV。

## 2026-12-07：LunaTranslator 相似度匹配（公開測試版）

- 基準 `c294ad4`；保留精確/正規化匹配，替換單假名模糊匹配。參考 LunaTranslator `dc5a96b45dc7397ba4127c50d5c9b73855c9de77` 的 `premt.py`、`tools.cpp`（RapidFuzz normalized Levenshtein）；獨立 C 實作，未複製其原始碼或引入新函式庫。以 Unicode codepoint 計算，50–100% 可調整、原開關預設保持關閉、開啟預設 85%。同分異譯拒絕；有界候選、DP、SQLite VM budget；未完成搜尋不回傳部分最佳解。
- 新索引使用 SQLite length(src) covering index；現有 normalized 索引可讀、無需重建，但可能較慢或碰到上限。無 normalized 表的早期索引仍僅精確。舊 VTP2 設定 0/1 可讀，新百分比需新版 manager/broker/plugin 同步；保留 v11 安裝路徑和配對資料，安裝前需退出遊戲，舊 v11 plugin/core 衝突須先安全移除設定及舊二進位、重啟；不要刪除翻譯包或個人配對檔。
- 主機測試：18 萬次 reference metric 對照；RE:VICE[D] 23,229/23,229 原文匹配，實際 Rubi hook fixture 換行案例在 80% 通過；300 筆合成擾動於 80% 恢復 291，85% 恢復 277，未觀察錯譯。另保留 200 筆缺失原文測試，80% 有 8 筆不同譯文、85% 有 3 筆、90% 有 1 筆。測試資料僅本地保存，不散布。ASan/UBSan matching/import/service/catalog/broker、host index、Python desktop 測試通過。硬體效能尚未驗證。
- ARM 完整建置：既有 VitaSDK image `041d18c85aa5`，Rubi pin 及 archive hash 見 `HOOK-PROFILES.md`；SQLite 3.54.1 由 `scripts/build_host_index.py` 驗證，BearSSL 0.6 官方 tar.gz SHA256 `6705bba1714961b41a728dfc5debbe348d2966c117649392f8c8139efc83ff14`，Unifont 16.0.04 來源 hash 見 notices。生成 labels、hybrid font、profile catalog，`build_broker.sh`、`build_hybrid_trial.sh`、`build_integrated_preview.sh`；`VT_RELEASE_RC/PRE1/PRE2/PRE3=1`，SQLite flags 同 `offline-manager/build.sh` 加 `SQLITE_ENABLE_MEMSYS5`，lookup 加 `-fshort-wchar -DSQLITE_OMIT_LOCALTIME`；BearSSL `-Os -fno-builtin -ffunction-sections -fdata-sections`。Link 成功，既有 freestanding toolchain 有 wchar-width/GNU-stack warnings，未實機驗證。公開 VPK SHA256 `8ce9b4bc378558c5ce72622613637055b4ccc4f6e65a2ddf58897cdb5e59d3fe`，內含新 manager/plugin/broker、釘選 profiles，無個人配對；兩個 dummy pairing 與 VitaSDK 輸出逐 byte 一致。原 README 不改。既有授權稽核限制見 `LICENSE-AUDIT.md`，不是新增授權認證。

## 2026-12-06：整合需求定版（I0）

- 使用者完成十題整合訪談，正式採統一遊戲管理及單一完整 VPK；完整決策、行為、開發順序及驗收門檻寫入 `docs/INTEGRATION-REQUIREMENTS.md`，並更新 `AGENTS.md`，原獨立 App 計畫標為歷史。GitHub main `b88fa31...` 經 `git ls-remote` 確認等於本機基準；AI capture/manager/README 未變更。實機成功基準 `41d9725` 保留。現行 PSV 仍運行 V6a，不觸碰裝置或正式版；I1 先建立可驗證的字幕仲裁與雙引擎狀態契約。

## 2026-12-06：I1 共用字幕仲裁與雙引擎狀態（host/ARM）

- 新增 `native-capture/hybrid_state.h/.c`：獨立 AI/Hook request ticket、同來源取消/過期回應拒絕、最新有效完成順序仲裁、共用既有 1bpp panel buffer（不另配置大 bitmap）、失敗/缺詞保留有效字幕、關閉/切包只清除過期 Hook 字幕而不清除 AI、auto/manual/pause/off 與預設模式。Hook 事件不會建立 AI request。序號不回繞，溢位拒絕新工作。clean capture 暫時隱藏 UI 而非刪除字幕；reflow 綁定目前結果及最新 geometry ticket，不得覆蓋另一來源或復活已關閉字幕。
- 契約：一次 game process 初始化，外部既有 panel lock 序列化狀態/bitmap 讀寫；producer 在鎖外完成 I/O、SQLite、render，送入已驗證長度的 staging bitmap；不在 hook/display callback 等待。Hook capture producer 必須提供單調非零 line identity、有效 pack generation；每來源先驗證自己的原始 response ID。I1 不是完整 Vita worker 實作。
- `bash translation-plugin/native-capture/test_hybrid.sh`：ASan/UBSan、`-Wall -Wextra -Werror`，狀態測試 PASS，pthread 兩 producer 模擬 AI 等待而 Hook 可完成 2 次，再 AI 完成、下一 Hook 更新 PASS；既有 capture/layout/panel/prefs/render_guard 五組回歸 PASS。ARM VitaSDK object 交叉編譯 PASS（text 1182 B，data/bss 0）；初次 ARM enum signedness 警告已修正。主機測試非實機網路或 SQLite 並行證據；未連結進現有 game plugin 或部署。
- I1 完成條件達成（獨立契約與主機測試）。I2 接入前必須保留 AI pairing payload/協議、拆分現有 `ui_state` 與 AI clean/busy、把現有 `poll_result` 及本機 CJK 產物接入共用仲裁、獨立 Hook worker、按鈕及本地狀態；實機首輪只用一個整合 user plugin，不疊加 trial display hook。尚未實作 CJK renderer、完整整合插件、管理 App 或實機 UI。PSV 未操作，main/README 未改，不推送。

## 2026-12-06：I2a 原 AI 插件接入共用字幕、擷取 owner 拆分（host/ARM）

- `native-capture/main.c` 實際接入 I1 `hybrid_state`：AI busy/error/clean 狀態與共用字幕分離；AI 回覆經 ticket 仲裁才寫入既有 panel，失敗或取消不覆蓋原有效字幕；重排版綁定目前顯示的 AI job/result/reflow ticket，不使用最近發出的 job 覆蓋其他來源。touch hit test 使用 atomic visibility snapshot，panel lock 保護仲裁及 bitmap；維持 touch→panel 鎖序、不持鎖做 I/O。原 display/touch hook、畫面範圍檢查及不透明渲染保留，AI 仍手動。`build.sh` 已連結共用 state。
- `hybrid_hook.h/.c` 抽出實機 V6a 已使用的 PCSG01157 01.01 安全文字擷取：核對實際 title、module path/NID/offset/指令 pin、範圍及同輪 signature 再安裝；Rubi observer + bounded CP932 capture，worker poll 解碼，無 framebuffer/touch hook、I/O lookup 或網路。停止先關 observation、callback grace、釋放失敗保留 residency；不能宣稱 teardown 完全 race-free。現階段是獨立 ARM object，尚未被 main 呼叫或連入完整插件，不代表整合 Hook 已實機成功。
- Build：沿原 build-vita.sh 官方 BearSSL 0.6 來源下載，archive SHA256 `6705bba1714961b41a728dfc5debbe348d2966c117649392f8c8139efc83ff14`，使用 pinned VitaSDK Docker image `041d18c85aa5` ARM build，原本 Mac label generator。AI candidate `build/integration-i2/psv_translate_capture_i2.suprx` 174398 bytes SHA256 `4115f17bee48a4dc7e7ae733994d67010c80b074c3b2f2cfdabdf39451558fab`（未上傳/部署/更新 desktop assets）；原通用 FSELF 171170 bytes。新舊 pairing marker 各一；使用實際 `plugin_pairing.personalize`、新 VELF 及合成 391-byte pairing 的完整 round-trip PASS，不接觸真實憑證。`hybrid_hook.o` text 1993 B、data 4、bss 9304，pinned Rubi c780e802...。`test_hybrid.sh` 全七組 ASan/UBSan PASS；原 pin test 全 112 固定位變更拒絕、65536 MOVW immediate 變體接受 PASS（首次命令漏 hook_place.c，補齊連結後通過）。
- 下一步 I2b：建立本機可再散布字型／有界 UTF-8→1bpp panel renderer，接入獨立 Hook worker 與 broker-backed lookup，兩種來源 staging 分離，雙按鈕與同一 renderer；弱 broker import/缺服務仍可 AI-only。現 AI clean capture 保留舊行為（capture 含網路傳輸期間仍隱藏字幕），應將清屏期限縮至 framebuffer copy 並驗證取消與狀態回復，不能把網路等待算成純清屏；設定離線持久化、重排版競態及實機 teardown 仍需後續處理。I2 尚未完成。未操作正在運行的 PSV、未修改 GitHub main、README、release、desktop assets 或原 manager，未 push。

## 2026-12-06：I2b-1 本機中文字型、真實 SQLite 到共用字幕（host/ARM）

- 新增 `native-capture/hybrid_text.*`：嚴格 UTF-8、1bpp 同版 panel 格式、半/全形、16–36px 縮放、換行、CRLF、最多四頁、頁碼、明確截斷標記及缺字方框。無動態配置，worker 提供 staging buffer，只有成功輸出才交給共用仲裁。缺字與截斷透過 report 回報；原譯文不改動，不做繁簡轉換。未實作完整 Unicode shaping/combining 或所有罕見字。
- 字型選定 GNU Unifont 16.0.04（上游 COPYING 明載 GPL-2.0-or-later + font exception，亦可 OFL 1.1，jiskan16 部分公有領域）；選 GPL 相容路徑。上游官方 archive 與 hex hash 固定於 `third-party-notices/Unifont.md`，`generate_hybrid_font.py` 驗證 SHA 後產生 12 個常用 CJK/Latin/符號範圍的 29,933 個槽位、987789 bytes；不使用私人翻譯包/系統專有字型，生成物不 commit。這是原型內嵌表（並非所有槽位皆已指派 Unicode 字元或全 Unicode 字形覆蓋）；尚未完成 release COPYING/attribution/source 打包審查。ARM provider object 988037 bytes，接近 965 KiB，需考慮實機載入成本；若不符合記憶體預算，改為受限 disk glyph provider/小快取，不能在 renderer callback 做磁碟 I/O。
- `hybrid_local.*` 將獨立 Hook worker 的 ticket/key 交給現有 `VtoGameLookup.worker`/`vto_worker_query`，驗證 exact reply epoch/sequence/UTF-8 後渲染到獨立 staging；未收錄/歧義不觸發 AI；相同台詞手動重查由新 ticket 區分。此 adapter 不含 thread、UI、AI 網路或 framebuffer 操作。
- `bash translation-plugin/native-capture/test_hybrid_local.sh`：ASan/UBSan，真實 Unifont glyph 像素比對、中文/日文/英數混合、縮放、CRLF、四頁截斷、缺字、非法 UTF-8、短 buffer、provider error、5,346 組尺寸/字級 PASS。真實本機 SQLite 合成索引→native bitmap→共用 panel PASS（模擬 game_open ready，非實機 broker）：精確、手動重查、AI completion、miss、舊包票據拒絕。`test_hybrid.sh` 七組回歸 PASS。ARM 三個 object 以 VitaSDK image `041d18c85aa5`、原 embedded SQLite header、`-Wall -Wextra -Werror` 編譯 PASS：renderer 1166 B、adapter 330 B、font provider 988037 B，無新增 data/bss。初次下載普通 hex 名稱 404，改官方 all hex；初次 host fixture mkdtemp 宣告及 ARM sqlite header 設定已修正重跑通過。
- I2b 尚未完成：下一步為真正獨立 Hook worker lifecycle、弱 broker import、合併 SQLite/BearSSL/Rubi symbols、兩個按鈕與狀態/reflow、清屏只覆蓋 framebuffer copy，完整 plugin 連結後再安排單一安全實機測試。當前只證明主機 pipeline 與 ARM object 編譯，未連入遊戲插件、未證明 PSV 中文實際渲染或 RAM/效能/休眠。PSV、原 manager/desktop assets、README、GitHub main/release 未改、不 push。

## 2026-12-06：I2b-2 第一個完整雙引擎候選（ARM 已連結，未部署）

- `native-capture/main.c` 在開發限定 `VTH_OFFLINE_TRIAL` 下真正建立獨立 64 KiB stack Hook worker，僅 PCSG01157、已驗證 01.01 指紋、已選包、broker 與記憶體檢查通過時啟用。worker 獨自持有 SQLite heap/session、capture polling、文本及獨立 1bpp staging；每 30ms 輪詢，解碼去重、同來源 ticket、查詢後再次 poll 避免已知過期台詞；AI/Hook 共用 panel/lock 與單一 display/touch hook。Hook 不觸發任何 AI 或網路。低記憶體離開本機 worker、保留 AI，停止由 broker owner 關閉 DB；顯示鎖、觸控鎖不跨查詢/字形生成。仍待實機驗證實際並行、效能、teardown 競態。
- 第二按鈕以既有 AI 拖曳錨點定位，左右相隔 72px，保持原 AI 與齒輪操作，短按本機查詢，長按循環 auto/manual/pause；顯示待台詞、模式、未收錄或不可用。暫為單包、記憶體內設定、共用錨點；非最終遊戲內設定選單，不含 pack switch 或完全關閉後重新啟用。I3/I4 實作管理、持久化、完整 Off、外部規則與 fuzzy。Hook reflow 使用當前已顯示 ticket 及本機譯文，不打 AI API。AI clean capture 在 framebuffer copy 完成後、網路 transmit 前恢復顯示；socket 初始化仍在前置階段，實機清屏持續時間未測。
- `broker_client.c` 新增開發版弱 broker stub 呼叫前 `VJO_IMPORT_READY` 防護，缺服務回 DENIED；鏈結 `libVitaTranslateOfflineBroker_stub_weak.a`，不擅自載入核心。原 V6a 1MiB SQLite heap/2MiB reserve 與 broker ABI 保留。未實機證明 broker 缺席時弱 stub 解析、AI-only 完整功能或錯誤回復。
- 可重現整合 build 腳本 `native-capture/build_hybrid_trial.sh`：pinned Rubi、V6a SQLite object/broker stub、既有 BearSSL、生成字形及 labels，VitaSDK Docker `041d18c85aa5` 完整 ELF/VELF/FSELF 產生 PASS。`build/integration-i2b/psv_translate_hybrid_trial.suprx` 2020050 bytes SHA256 `2bf3d7b34d10a48756b75899dbce3afdd91e0856e2014168c064c860bac3ed76`；ELF text 1504700、data 9320、bss 445104、total 1959124 bytes（不是實機 RAM；另有動態 heap/stack/network）。連結仍有已知 4-byte/2-byte wchar_t ABI 及 libgcc GNU-stack warnings，非成功實機的證據。`PSV_DESKTOP=1` 不含 offline flag 的 AI-only 回歸完整 ELF build PASS。合成 391-byte pairing 真實 `personalize` round-trip PASS；未使用或輸出真實憑證。
- ASan/UBSan 八組回歸（含新增 25,116 個按鈕錨點、觸控判定、邊界/隱藏/選單優先）PASS；CJK/SQLite 兩組 PASS（5,346 geometry、真 SQLite 到 bitmap）。尚未實機測試，未上傳 candidate、未替換 V6a、未改 taiHEN 或其他 app/desktop assets/main/README/release，不 push。
- I2c 首次實機計畫：先確認使用者正常關閉遊戲而非只按 PS 回主畫面、broker 仍載入、實際 active plugin 路徑/hash 及只有一份 user plugin；原 V6a 可逆保留、候選與配對來源分開，僅更新已確認的目標試驗入口，禁止雙重 renderer。不需重匯 64098 rows 或預先重開機。以畫面觀察兩個按鈕/完整中文譯文、自動/手動/暫停/拖曳縮放、純離線，以及已有可用配對時的 AI 手動並行。若無網路配對或無法讀取憑證，先驗本機；不猜測/更改帳號資訊。若 GPU crash/黑屏/無回應立刻停止、保留證據、回退，不反覆安裝或宣稱已成功。第一輪不測熱卸載，正常遊戲退出後再驗證回收。I2 尚未完成實機門檻。

## 2026-12-06 22:50：I2c 可逆實機部署，等待首次正常遊戲啟動

- 使用者已關閉遊戲；Agent Bridge status app=80029001 PID 0、LiveArea 截圖確認。`ur0:tai/config.txt` 實際只有 *PCSG01157 指向 `ux0:data/vitatranslate_offline_trial.suprx`，無第二個相同遊戲插件；ux0:tai/config.txt 是目錄，未動。核心檔 `ux0:data/vitatranslate_offline_broker.v6a.skprx` 7408 B、SHA256 `bf62144218af4c71712e3c5a3755a629b256a57c9952e39881f35b7c4a0a0836` 不變；是否仍在核心記憶體中待遊戲啟動驗證，不重複載入。
- 使用者裝置原 `ux0:data/vitatranslate-network.bin` 391 B 既有格式驗證通過；在 M4 私有暫存目錄以原 `plugin_pairing.personalize` 原樣套入 I2b-2 通用候選，暫存目錄自動移除，未記錄或提交 pairing 內容，未改既有設定。上傳到 `.i2-next.suprx`、獨立 SHA 驗證；再次確認無遊戲 PID，原檔移至 `ux0:data/vitatranslate_offline_trial.v6a-prev.suprx` 並驗證舊 SHA256 `e39b361c111de340bed7e8f3d217d0351a63a592fa8978fe2ccc60035b4a7977`，候選移至原 active path，2020050 bytes、SHA256 `e60f6e209a4cdfa6cea04c252da061b11e5efb38129cf2919927419f6fb35e19` 驗證成功（私人配對後的本機測試產物，非公開發佈）。未修改 taiHEN、broker、其他遊戲、資料庫、桌面正式版、Vita Tailnet，不重開機，不遠端啟動或操作遊戲。原 V6a 保留回退。
- 下一步由使用者手動開啟 PCSG01157 並進入有台詞畫面，截圖驗證本機及 AI 按鈕、中文字幕；未證明實際 broker 存活、中文渲染、AI 連線或穩定性。若無畫面或 GPU crash 先觀察並回退，不強制重開或重載核心。電量畫面 29%，建議接電測試。

## 2026-12-06：I2c 首次畫面與框選追加需求、診斷候選

- 使用者推進台詞後，Agent Bridge 確認 PID 非零、960x544，截圖 `/tmp/vt-i2-now.png`（M4）顯示雙按鈕與「ねぇ、待って～！」，本機按鈕顯示不可用，無已知崩潰。兩個 selection 32 bytes、index.sqlite 9347072 bytes 仍存在；原 `psv_translate_capture_v08.log` 不存在，無當前初始化錯誤細節。不能從不可用判斷 broker 是否缺席或 Hook/DB/記憶體問題，不能聲稱離線已成功。保持當前程序與核心不動。
- 使用者追加 AI 框選需求：已記錄於正式需求。原 menu_action 全畫面清零座標；改為保存 rectangle、獨立 `use_region`、`layout_capture` 產生當次 capture 的局部副本。三個設定按鈕「使用框選／全畫面／重新框選」，已有框選可直接重用，重畫才覆蓋；取消保留。沿用 VTS3 每遊戲保存座標（不需更新 desktop），模式目前僅會話內、重啟有保存座標則恢復框選；離線設定持久化後續實作。現已被舊版清掉的座標無法憑空恢復。host layout regression 驗證 full→region 原座標及重框，八組回歸 PASS。
- 本機初始化失敗分類：`HD_MEMORY`、`HD_CORE`、`HD_PACK`、`HD_DB`、`HD_SITE`、`HD_QUERY`、`HD_LOCK`，按鈕顯示具體類別，設定底部顯示 8 位 hex 錯誤碼。弱 stub 未連結改 `VTB_NOT_LINKED=-108`，與 broker DENIED 區分；`HD_CORE` 也包含 broker 開啟拒絕等其他錯誤，以 detail 區分。故障實際根因仍待下一次啟動診斷。沒有擅自重載核心或改權限。第一次 build vita-elf-create SCE metadata 與 segment 1 overlap，新增 linker `__sce_headroom=0x1000` 後完整 ELF/VELF/FSELF 與合成 pairing round-trip PASS，仍有既有 wchar_t/GNU-stack warnings。
- 候選通用檔 2024254 B SHA256 `df608606001bb3810eed379a967120e270bd916f8314710886ea39c28f3931da`。用原配對設定私有個人化後已上傳獨立 `ux0:data/vitatranslate_offline_trial.i2diag-next.suprx`，2024254 B SHA256 `b60b3150baf2e098c5421ea86b126765f9dca7779f7a606edda8f84b59478aa1`，裝置端 SHA 驗證成功；當前 active I2c SHA `e60f6e209a4cdfa6cea04c252da061b11e5efb38129cf2919927419f6fb35e19` 未改，V6a 回退保留。等使用者正常退出遊戲後再可逆交換，無需重開機。此輪未測實機新框選流程或定位初始化根因，未改 taiHEN/翻譯包/desktop assets/main/README/release。
- 使用者確認遊戲關閉後，Agent Bridge status PID 0 再次確認。將舊 I2c active 移至 `ux0:data/vitatranslate_offline_trial.i2-prev.suprx` 並核對原 SHA，再將診斷候選移至原 active path `ux0:data/vitatranslate_offline_trial.suprx`，確認 2024254 B 候選 SHA `b60b3150baf2e098c5421ea86b126765f9dca7779f7a606edda8f84b59478aa1`。V6a 保留；未更改 taiHEN、核心或資料包，未啟動遊戲。等待使用者正常開啟後截圖觀察具體錯誤類別與設定頁 hex detail；新框選功能尚待實機驗證。

## 2026-12-06：核心匯入未解析、Skip 防積壓及強連結對照候選

- 使用者重新開啟遊戲、推進並打開設定。M4 截圖 `/tmp/vt-i2diag-now.png`、`/tmp/vt-i2diag-menu.png`：本機核心未連，hex `FFFFFF94` = VTB_NOT_LINKED (-108)，即 weak import guard 在呼叫前認定 `vtoBrokerCall` 未解析。這不證明 broker 未載入；也可能是弱匯入解析與動態 syscall export 不相容。前次成功 V6a 用相同 library/function NID 強匯入，shell PID 仍為 0x00011D3F，不是核心仍存在的證明。未重複載入核心、不擅自改 taiHEN。設定三個框選按鈕已實機可見，未驗證實際框選切換。截圖有水平撕裂，可能是非同步擷取，不證明 GPU crash 或持續顯示瑕疵，後續觀察。
- 使用者追加 Skip 情境，寫入需求。現有 Rubi 有界 capture 最新單槽、try-lock、無等待及 query 後再次 poll；新增 `hybrid_skip.h` 90ms quiet gate，僅 auto 等待、手動直查，使用單調時間且時間倒退重置。保留當前已顯示有效字幕，拒絕已觀察到的過期 in-flight 結果。不建立每句佇列、不自動 AI。`test_hybrid_skip.c` 100000 次合成台詞變更（1ms 間距）沒有排隊、停止後最後一筆可查、舊結果拒絕、手動 bypass/clock rollback/pause/AI independence PASS；九組 ASan/UBSan 回歸 PASS。不是實機 100000 句或實際 FPS 證據。後續需實機 Skip 停止恢復、效能及 callback/worker race 驗證。
- `build_hybrid_trial.sh` 額外開發限定 `HYBRID_STRONG_BROKER_DIAG=1`，使用先前 V6a 相同強 stub，不改 kernel ABI/NIDs；正式預設仍 weak。若 broker 缺席，強匯入可能使整個 plugin 無法載入（包含 AI），僅作可逆單遊戲對照，不得發佈為最終設計。編譯/封裝及合成 pairing round-trip PASS，通用候選 2024370 B SHA256 `4212840b5710dc8a23325d5abf3c30fdbf6648839bb4c15039c76890b62fb717`；個人化後暫存 `ux0:data/vitatranslate_offline_trial.i2strong-next.suprx` 2024370 B SHA256 `bb5ce677bd95904f6450cacd20f4605b400a32b0db392c8755687ac8b24b03b9` 已裝置端核對。當前仍運行 PID 0x08E22869 診斷版（active SHA b60b3150...），未替換。等待使用者正常退出，核對並可逆交換後正常啟動。若雙按鈕不出現，先回退弱診斷版再設計安全確認核心存活/載入流程，禁止盲目重複載入。若強匯入成功而 weak 失敗，證明目前匯入策略需要修正，不代表正式安裝或核心缺席 fallback 已解決。
- 使用者正常關閉遊戲後再次確認 Agent Bridge PID 0；原弱診斷版已移至 `ux0:data/vitatranslate_offline_trial.i2diag-prev.suprx`，SHA256 b60b3150... 核對成功。強連結對照版已移至 active path，2024370 B SHA256 `bb5ce677bd95904f6450cacd20f4605b400a32b0db392c8755687ac8b24b03b9` 核對成功。未重載核心、未重啟或遠端啟動遊戲、未更改其他設定及資料。等待使用者正常啟動後觀察雙按鈕與本機譯文，尚未取得實機結果。
- 強連結實機對照失敗：使用者啟動遊戲後回報插件消失，Agent Bridge PID `0x088E24A7`、960x544，M4 `/tmp/vt-i2strong-now.png` 顯示台詞「本当？」且兩個浮動按鈕皆不見，遊戲未見崩潰。再次核對 active SHA `bb5ce677...`、弱版回退 SHA `b60b3150...`、taiHEN *PCSG01157 路徑正確；VTBL00001 loader 及 7408 B broker payload 仍存在。與弱版 -108 相符，懷疑核心 export 缺席/解析失敗，但不等於已證明核心未載入。現有 Agent Bridge 沒有經驗證的核心 module-list API；不可盲目重複載入 broker。當前遊戲仍運行，不替換 live plugin；下一步正常退出後回退已知顯示雙按鈕的弱診斷版，若要確立核心初始狀態，安排一次使用者同意的乾淨重啟及 loader 單次載入（非反覆重啟）。未改裝置、未操作其他專案、未 push。
- 使用者關閉遊戲後確認 PID 0；已將失敗強連結版移至 `ux0:data/vitatranslate_offline_trial.i2strong-failed.suprx`，原弱診斷版恢復至 active `ux0:data/vitatranslate_offline_trial.suprx`，雙方 SHA 分別 `bb5ce677...`、`b60b3150...` 核對成功。V6a 保留。沒有重啟或重新載入核心；回退版包含框選修正及診斷，但不包含尚未實機驗證的 Skip quiet gate，後者仍保留在分支。下一步請使用者同意一次乾淨重啟、再單次載入已驗證 broker 以排除核心是否存活的歧義。

## 2026-12-06：I2c 弱連結整合版首次實機中文字幕成功

- 使用者完成一次乾淨重啟，Agent Bridge shell PID 由 0x00011D3F 變為 0x00011D51，無遊戲 PID。核對 V6a broker 檔與 VTBL00001 內附 payload 均為 7408 bytes、SHA256 `bf62144218af4c71712e3c5a3755a629b256a57c9952e39881f35b7c4a0a0836`；taiHEN 無 broker 自動載入項。使用者手動按 START 一次後退出 loader（未取得 loader 成功訊息截圖），正常啟動遊戲。未再次載入核心。active 弱診斷版 SHA256 `b60b3150baf2e098c5421ea86b126765f9dca7779f7a606edda8f84b59478aa1` 核對成功。
- 使用者回報遊戲自動載入台詞穩定；Agent Bridge PID 0x000820F3、960x544，M4 截圖 `/tmp/vt-i2-success.png` 確認本機按鈕綠色「自動」、AI 按鈕及齒輪正常、共用字幕框呈現與日文「あっ、詩紋くん。おはよう。」相符的中文譯文。首次完整弱連結整合版 Hook→broker→SQLite→本機中文 bitmap→原字幕框實機成功。此結果證明弱連結可以在核心可用時正常運作，不代表先前核心失效的根因已確定。
- 保留當前成功候選，不換檔、不重啟。注意目前實機回退版尚無新加的 90ms Skip gate，但有 bounded latest-only capture、去重、獨立 worker、查詢後重新 poll。先做短時間 3–5 秒 Skip、停止並觀察最新台詞、再手動推進一次；若畫面卡住、崩潰、持續舊字幕則立即停止並記錄。之後同一成功基準驗證 AI 手動交錯、框選/全畫面切換、字幕拖曳縮放、手動/暫停；再建置預設 weak 的 Skip gate 版，避免為測試而重新載入核心。實機 Skip、AI API 並行、純離線、休眠、效能與正式 VPK 安裝仍未通過驗收，I2 尚未完全完成。未修改裝置或正式版。

## 已確認需求（三輪訪談）

### 2026-12-06：專用唯讀橋接 v6（主機驗證、裝置 staging）

- V6a 實機查詢成功：使用者開啟 PCSG01157 並推進對話，Bridge 截圖 `/tmp/vt-v6a-current.png` 顯示 HOOK ACTIVE、CALLS=3、HITS=2、SEQ=2、hook rc=0、LOOKUP READY rc=0、slot A/B=0、pack `p000000000583ca15`、Q=2、最新 RESULT=1（exact）、BYTES=0x48（72 UTF-8 bytes），譯文十六進位前綴 `E4BDA0E8BF99E5AEB6E4BC99E58092E698AFE8BDBBE69DBE`。已證明本機 Hook→broker→選中 SQLite→精確譯文的實機鏈路，未證明完整兩次查詢皆 exact、中文渲染、Wi-Fi 關閉測試、休眠及退出回收、長期效能或穩定性。下一步 CJK 字幕 renderer；保留現行 v6a，不必重新匯入或重開機。

- V6a 實機：使用者安裝 loader 並按 START，截圖顯示 `Loaded for this boot: 400200B1`，臨時核心載入成功；未改 taiHEN 設定。確認 v5/v6a hash 後 Bridge jobs 11–14 可逆替換 active trial 為 v6a，原 v5 保存 `.v5-prev.suprx` 並核對 SHA；尚未啟動遊戲驗證 broker OPEN/READ 或字幕。下一步使用者退出 loader、開啟 PCSG01157 並推進對話，檢查診斷畫面。

- V6a 審查：加入 caller thread identity/owner thread 綁定、worker 對已消失的 owner 回收及 DONE 未取回結果的 REAPING/COPYING 互斥，避免正常完成後遊戲退出留下 mailbox；停止失敗後允許再等待 worker 結束。仍未證明硬體上的 syscall 強制退出時序（尤其 PREP/COPYING）、休眠及卸載競態，不宣稱完全安全。核心 ARM 編譯通過、未見 FPU/NEON 指令；核心 module NID 更新，library/function NID 不變，已用新 stub 重新連結 user trial；既有 wchar_t/GNU-stack 警告仍在。
- 新獨立測試 loader `VTBL00001`，START 由使用者確認後逐 byte 驗證 staged broker 與 VPK 內 payload 相同，再用 taiHEN 手動載入；不修改設定、不自動載入、不操作其他模組。每次開啟 loader 只嘗試一次；載入後不再次開啟重複載入，重開機可解除臨時核心。遊戲需先完全退出，先驗證 loader 畫面結果再替換 v5。VPK zip test PASS。
- 已上傳且 Bridge jobs 6/7/8 SHA 驗證：`ux0:data/vitatranslate_offline_broker.v6a.skprx` 7408 B `bf62144218af4c71712e3c5a3755a629b256a57c9952e39881f35b7c4a0a0836`；`ux0:data/vitatranslate_offline_trial.v6a-next.suprx` 919234 B `e39b361c111de340bed7e8f3d217d0351a63a592fa8978fe2ccc60035b4a7977`；`ux0:data/VitaTranslate-Broker-Test.vpk` 51628 B `10badc13357304329d01a7ea301676213ef36db7801565b476a3bd80df030ee4`。未載入核心、未替換 v5、未改 taiHEN；需使用者安裝及 START 確認，觀察畫面後繼續。原始 v6 staging 暫留，不使用。

- V5 retail 讀取選擇檔 0x80010013；新增固定範圍 broker，第一個試驗限定 PCSG01157。系統 worker 自行讀取選擇雙槽及對應 published index；呼叫者僅提供固定 ABI OPEN/READ/CLOSE，無任意路徑、寫入、原生 FD 或 SQL。PID/title 檢查、單一 owner/ticket、最大 4 KiB 單次讀取、512 MiB DB 上限、範圍驗證、2 秒 syscall 等待上限、失敗清理。實際 SQLite 保留於遊戲 user mode，VFS broker 模式唯讀、固定選中 DB，1 MiB 專用 heap。選擇格式/管理 App 不變，無 PC 或網路運行需求。
- 主機 ASan/UBSan mock transport + 真 SQLite（合成資料庫及已知 key）：精確/缺詞/去重、範圍拒絕、不同 owner/ticket 拒絕、I/O 失敗、破損雙槽 fallback、handle cleanup PASS；direct lookup、import job regression PASS。Mock 非實機 syscall/PID 驗證，未測核心 worker 生命週期、強制退出競態、裝置 I/O 及效能。ARM soft-float/general-register kernel 連結及 FPU/NEON grep 通過；user link 有既有 wchar_t ABI / GNU-stack 警告，無實機證明。需在安裝前審查 worker 強制退出及卸載競態，確認可逆載入方式，不直接改開機設定。
- 產物：broker 7038 B SHA-256 `e6d7a0d59b8980bdb3aa137e7190d86434634631b8d4742926e31f953fc7bd66`，trial 919234 B SHA-256 `573ae168ab9113ee27de7519029ab4b87fa1d0468543d771f301e6f5e7ecb8e1`。Bridge 上傳回報 session 10454 失效，重新 stat 及 jobs 4/5 hash 確認兩檔已完整 staging：`ux0:data/vitatranslate_offline_broker.next.skprx`、`ux0:data/vitatranslate_offline_trial.v6-next.suprx`。裝置回報 pid=0、frame 0x0，未確認遊戲關閉及喚醒，未載入 core、未替換 v5、未修改 taiHEN 或其他 App。下一階段先檢查安全載入及生命週期，再實機一次整合測試。

### 2026-12-06：UI-3 選擇確認及 Hook 本機查詢試驗

- V5 實機遊戲推進後截圖：HOOK ACTIVE、CALLS 7、HITS 4、SEQ 4、BYTES 0x1A、NID C19A3E88、offset 0x5C980、hook rc 0；LOOKUP NO SELECTION、slot A/B 都為 0x80010013（access denied）、Q=0。兩槽此前已獨立驗證有效，故不是未選擇或索引內容錯誤；零次查詢，SQLite 未配置 heap，未證明實機 DB lookup。遊戲仍可推進；未見 crash，但不代表長期穩定。保留索引、選擇及 active v5，不再反覆測試同一路徑。
- 下一設計決策：Rubi pinned kernel/game_ocr.c 的 game_ocr_model_tick 亦明確指出遊戲 syscall 內直接 I/O 保留不可用的 ux0 namespace，故用持久 worker 讀取。評估 Vita Translate 專屬最小權限唯讀 broker：只服務授權遊戲之當前選用索引，broker 自行解析兩槽及合法 pack ID，不接受任意路徑；限長、偏移、唯讀、PID/會話綁定與結束回收；SQLite 與字幕仍留 user mode，核心不載 SQL 或完整資料庫。不依賴電腦、Agent Bridge 或全域檔案權限插件。先驗證 broker transport，再合併實機查詢與字幕；尚未實作或安裝 broker，也不修改原 taiHEN 配置。

- 使用者回主畫面，Bridge 截圖確認首頁且遊戲 PID 為 0；ux0:tai/config.txt 是目錄，ur0 設定中 PCSG01157 僅引用現有 trial、無 *ALL。Bridge jobs 6–11 核對 v4/v5 SHA、v4 移至 `.v4-prev.suprx`、v5 移至既有 active path、重新核對兩者 SHA 通過。V5 已部署，未修改設定或其他 App；等待使用者開啟遊戲並推進對話，查看 lookup 診斷，尚未證明實機查詢或字幕。

- 實機 selection.a/b 各 32 B，VTS1、世代 1/2、checksum 均正確，指向既有 `PCSG01157/p000000000583ca15/index.sqlite`，不需重新匯入。已將 record ABI 共用於 manager 與 lookup。
- `game_lookup` 只讀取目前遊戲已選索引，先檢查選擇紀錄、唯讀開啟及 SQLite header，再配置 1 MiB 專用 SQLite memsys5 heap，保留 2 MiB user memory；使用既有 session/worker 精確查詢。試驗 v5 使用既有 v4 pin 與 framebuffer guard，查詢在 worker，診斷顯示 slot/open rc、pack、query count、結果與 UTF-8 hex，不是正式字幕。拒絕存取時不變更權限、不重試或 fallback。
- Host ASan/UBSan synthetic regression：選擇、exact/miss、dedup、不同 Title ID 拒絕通過；實機 SQLite heap、retail 檔案讀取、實際 query latency、CJK renderer 未驗證。交叉編譯完成（回報 session 失效，重新查驗產物存在）。SQLite object 使用原 embedded flags 加 MEMSYS5、OMIT_LOCALTIME。V5 suprx 918094 B，SHA-256 `e6522aa970ed3272086cf6d418922a485062388625138911e99e74ddc0195a0d`，已上傳 `ux0:data/vitatranslate_offline_trial.v5-next.suprx` 並核對裝置 hash。原 v4 SHA `42c302d0af319e4c42e758f02144992595501b739b4dd56a45fcfcfdadd4b41d` 不變；裝置 status pid=0、frame 0x0，且 ux0:tai/config.txt 回報為目錄，未確認安全替換條件，故僅 staging，不改 active plugin、taiHEN 或原 Vita Translate。下輪先喚醒並確認遊戲已完全關閉，再可逆替換進行實機 lookup；若遭拒，另評估最小權限本機橋接。

### 2026-12-06：UI-3 遊戲中心式管理與資料集選擇

- 依使用者回饋取消四個平行頁籤：首頁為已安裝遊戲，進入遊戲後顯示已匯入翻譯包、新增翻譯包、字幕設定。返回上一層，僅首頁返回退出；保留觸控與按鍵、原有不透明 renderer。現版使用文字清單，不載入遊戲封面。字幕仍為草稿，沒有啟用遊戲 Hook 的提示。
- catalog 只讀取該 Title ID 下已發佈 p<token>/index.sqlite，檢查 schema、Title ID、來源 metadata，跳過未完成或不合規資料；可選擇已匯入資料集，不需重建。雙槽 selection.a/b 使用 32-byte 帶 checksum/世代的記錄，切換時保留前一有效槽，寫入同步並重讀核對。掃描及選擇不得與匯入 worker 併行，未接遊戲查詢 transport。
- M3 ASan/UBSan：階層導航/觸控座標、兩份資料集選擇與重開讀取、破損槽回退、錯誤遊戲綁定、空清單、pending/corrupt 過濾、原匯入/取消/保留來源回歸均通過。ARM 使用同一已編譯 SQLite object 連結成功；VPK zip 完整性通過，431856 B，SHA-256 `838bcf88c93d2366b6f717c6b622804de30b4608521e7de0a081a85757d36a61`。Bridge job 11 上傳並驗證 `ux0:data/VitaTranslate-Offline-Library.vpk` hash 一致；原 PCSG01157 索引仍存在，9347072 B。尚未安裝或實機驗證新版 UI/selection。未修改 taiHEN、Hook、原 desktop App。
- 下次測試覆蓋安裝，進入 PCSG01157 → 已匯入的翻譯包 → 選用既有 64098 筆資料集；退出再進入確認保留選擇。無需再次匯入或重開機。其後才接本機 Hook 查詢與 CJK 字幕。

### 2026-12-06：本機匯入效能優化（FastImport）

**FastImport 實機通過：** 使用者完成匯入，截圖顯示 64098/64098、05:19、正在儲存及驗證（非最終完整耗時）。隨後 Bridge 確認 `index/PCSG01157/p000000000583ca15/index.sqlite` 正式產生，9347072 B，下載至主機暫存唯讀檢查：integrity_check ok、64098/64098 原文譯文一致、0 ambiguous、vto_meta (1, PCSG01157)、vto_pack 原檔名及列數正確、實機 Hook 已知 key 查詢成功；原始裝置 SQLite SHA-256 `2e0c44a8cee1a0e8d5f75d4aaf5fd12c349bd715751e442a6164fb01f0f8407f` 未變。主機暫存副本已清除。UI-2 核心實機驗證通過；未量到最終含驗證耗時、實機峰值 RAM 或遊戲內查詢延遲。保留正式索引，下一階段 UI-3 資料集管理/持久化與實際查詢，再 UI-4 Hook transport、UI-5 CJK 字幕。暫不追加匯入效能優化，未安裝或修改其他插件。

- 實機舊版匯入曾進展至 30904（01:42:48）及 32523（01:43:26），約 42.6 rows/s，25 分鐘僅為推估。使用者中途取消，Bridge 確認 PCSG01157 index 目錄無內容、原 `.pending-00000001b3013421` 不存在（80010002），原始 SQLite 仍 18337792 B；無需手動刪除。
- 僅嵌入引擎的私有 staging 建立採用 4 MiB cache、WITHOUT ROWID、單 UPSERT（原文同譯文去重、不同譯文永久標記歧義），journal_mode=OFF / synchronous=OFF；未完成索引不可使用，失敗/取消清除。COMMIT 後關閉、明確同步暫存 DB、唯讀重開及 integrity_check、驗證 Title ID 和列數，再 rename 發佈；未證明突然斷電後目錄 rename 持久性。原檔及正式索引不寫入，查詢 cache 仍 64 pages。8 MiB SQLite heap limit 不變。介面顯示 SQLite 來源總列數、百分比、經過時間與完成後讀寫/同步次數及引擎峰值；JSON 未預掃，維持不定進度。
- M3 同一真實 64098 筆來源、相同 SQLite/VFS、ASan/UBSan benchmark（舊 profile / 1 MiB / 2 MiB / 4 MiB）：elapsed 709/445/359/318 ms；read calls 161416/70696/46998/27721；write calls 66825/53317/33557/14417；sync calls 6/1/1/1；SQLite peak bytes 698440/1489600/2574912/4745536。索引 13844480 B → 9347072 B。2 MiB profile 與原來源逐筆比對 64098/64098，integrity_check ok；4 MiB profile 完成、已知實機 key 查詢成功、原檔 hash 不變。Host import job regression 含 UPSERT 重複/歧義、取消、malformed、collision、publish/reopen 通過；舊 core、Luna、service regression 通過。這些不是 Vita 耗時或整個 App RAM 的實測。
- VitaSDK build/pack 已產生並 zip 驗證通過；編譯工具回報 session 失效，重查成品存在，未重編。VPK 425924 B，SHA-256 `446eb176ac266007215314d5862123f493f9ea6b3f6eb3070f63804e969202f7`；已上傳 `ux0:data/VitaTranslate-Offline-FastImport.vpk`，Bridge job 7 hash 一致。未安裝、未改 Hook、taiHEN、原 Vita Translate 或 main。下一次實機測試：使用者覆蓋安裝、匯入同一來源，觀察百分比、完整耗時及 I/O 數據；完成後查核 index，若錯誤保留 code。若仍慢，優先依 I/O 數據評估排序批量建索引、減少 seek 或電腦可選預處理。

### 2026-12-06：UI-2 本機匯入整合（待實機）

**首次實機結果：未通過，停止重試。** 使用者完成安裝並確認匯入。Agent Bridge 截圖（M4 `/tmp/vt-offline-import-current.png`）顯示「匯入失敗，未啟用遊戲翻譯」、Error -21、已處理 0 筆、PCSG01157 正確；對應 import_job.c 的 VOU_JOB_SQLITE，即模組載入、sqlite3_initialize 或最低版本檢查之一，尚未進入來源解析。畫面已實際運行且正常顯示錯誤；不能宣稱原生 SQLite 匯入成功。此錯誤尚無分步原始返回碼。查閱 VitaSDK `psp2/sqlite.h` 與 https://docs.vitasdk.org/group__SceSqliteUser.html ：提供 sceSqliteConfigMallocMethods；參考 VitaSmith/xyzz 的 Vita SQLite 實作及 https://github.com/unveroleone/save-sync/blob/main/c/vita_sqlite_vfs.c ，原 firmware psp2 VFS 預設只讀，故除了初始化尚需驗證可寫 DB 的 VFS 路徑。後續先確立相容的 SQLite backend、逐步返回碼及建立/重開測試，合併到下一次實機版本，避免只修初始化又要求使用者重裝。這一輪只觀察與記錄，未替換 App、未改插件或來源資料。

**UI-2 修正：獨立嵌入 SQLite（待實機）。** 使用者同意在效能合理下繼續。選用 SQLite 官方 public-domain 3.54.1（2026-10-16），https://www.sqlite.org/2026/sqlite-amalgamation-3540100.zip，archive SHA-256 `0a9c8e34352dad46006aa82836d5383bff9dc6bc9ce5a60553c05aa30e6ad1f9`，source ID `555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`。fetch_sqlite.sh 固定下載與 hash 驗證，不更改 SDK。VitaSmith/libsqlite 與 xyzz 方案是 firmware VFS override，這次未引用其程式碼，改為原創 scoped_vfs.c、SQLite OS_OTHER，Vita native sceIo* 及 host POSIX 模擬同一 VFS；拒絕 WAL、extensions、任意路徑寫入、非 staging journal 刪除、額外 writer。僅適用單一擁有者/不可變來源/獨立暫存索引，不是一般多程序鎖定 VFS。來源不能在匯入中被其他程式修改，正式遊戲服務須另設唯讀權限及傳輸；尚未完成遊戲 runtime。SQLite 單 worker、硬 heap limit 8 MiB、各 DB 64 pages 目標、禁 mmap，原生 I/O error 額外顯示 raw hex；未證明 Vita 寫入/flush 行為。

- Host 使用相同 SQLite amalgamation + VFS、ASan/UBSan 進行 binding/publish/reopen/rollback/cancel/collision 測試全 PASS。真實 64098 筆全匯入、逐筆對照原始 JSON 解析完全一致、integrity_check ok，index 13844480 B，已知 Hook key lookup 成功；host CPU 0.570s / wall 1.051s，SQLite memory_highwater 698488 B（約682 KiB，僅引擎 allocations，不含 App/FB/stack 等）。原始及私用測試複製檔 hash 不變，暫存測試資料已移除。ARM build/link/zip pass，VPK 424672 B（相較 72679 B 增 351993 B），ELF text 483692 / data 8832 / bss 460424。新版不連 SceSqlite_stub，未證明 PSV RAM 或 FPS 實測；單次匯入在管理 App，遊戲內預期只按需查詢，尚未接入。
- 已上傳 `ux0:data/VitaTranslate-Offline-SQLite.vpk`，Agent Bridge job 16 hash `068222af3af01e64b4b94f5c9c90d36dafdec0270a5f06f8d12af6b93b81728a` 相符。Title ID VTDU00001；保留已上傳原始翻譯包及 LICENSE，未更改原 Vita Translate、v4 hook、taiHEN、正式分支。下一次讓使用者關閉目前 App、安裝新版、選 PCSG01157 與既有翻譯包匯入，若失敗查看新 raw code，若成功檢查 index 及原檔 hash。不需重開 PSV。

- 獨立 App `offline-manager/` 新增 `import_job.c/.h`、背景匯入執行緒、遊戲/檔案確認視窗、已處理筆數、忙碌指示、取消、儲存驗證、成功/錯誤提示。匯入前選 Title ID 與來源檔，JSON flat object 與 Luna `rengong` SQLite 接上既有 C 核心；普通 SQLite 自訂欄位映射仍未接 UI。匯入不啟用遊戲、不改 taiHEN。取消在 row 邊界處理，提交階段不允許取消；不顯示未量測的百分比。96 KiB worker stack，不在 UI thread 建索引。
- App 自有目錄 `ux0:data/VitaTranslateOffline/{import,index}`；每份索引以遊戲 Title ID 及唯一 token 保存至 `index/<title>/p<token>/index.sqlite`；`vto_pack` 記來源名稱及匯入筆數，原始檔保留。獨立新 staging 目錄 `.pending-<token>`，提交、重開、筆數檢查後才 rename 發佈，失敗/取消只清本次擁有的 staging。Vita staging 避開曾有相容性問題的 exclusive-open flags，先確認檔案不存在，普通 vto_create 仍保留 O_EXCL。資料集管理 UI/選擇持久化仍待 UI-3。若程式異常終止留下 pending，不當作可用索引。
- Host ASan/UBSan UI 與 import job 測試通過（綁定、publish/reopen、原檔保留、collision、預先取消、格式錯誤 rollback）；原 DB 100000 rows/2000 exact、Luna adapter、service session 及實機 bytes replay 回歸全 PASS。VitaSDK 使用 `SceSqlite_stub_weak`、worker 按需載入 SCE_SYSMODULE_SQLITE，初始化/最低版本檢查；ABI 已成功連結，但 firmware SQLite runtime、I/O、取消與耗時尚待實機。VPK 72679 B，SHA-256 `cb5e2b67a96fd03cc872fab741a0a29b5ddbf7d0eb61dcdfa5733c8c82003720`，封包驗證通過，Title ID 維持 VTDU00001。
- 已透過 Agent Bridge 上傳 `ux0:data/VitaTranslate-Offline-Import.vpk`（job 12 hash 一致），建立獨立資料根目錄與 import 子目錄，將使用者本機原始 18,337,792 B 翻譯檔私下複製到 `ux0:data/VitaTranslateOffline/import/Haruka-Ultimate-20261003.sqlite`（job 13，SHA-256 與原檔 `2e0c44a8cee1a0e8d5f75d4aaf5fd12c349bd715751e442a6164fb01f0f8407f` 相同），附 LICENSE 及說明原始 bytes（job 14、15 hash 一致）。不提交翻譯檔，不隨 VPK 發佈。未安裝/啟動新 App，未修改原 Vita Translate 或 v4 Hook。下一個集中實機驗證：使用者安裝 Import VPK，選 PCSG01157、來源檔、確認匯入，預期 64098 rows；成功後經 Bridge 檢查 index，若失敗保留畫面與錯誤碼，不重複盲測。

> 2026-12-06 更新：使用者明確要求新增獨立離線 App，不擴充既有 Vita Translate。下方第一點的原「單一 VPK 整合」與既有管理 App 匯入規劃為歷史需求，現改成離線產品自己的 VPK、Title ID、資料目錄，原 desktop App 完全獨立保留；其他離線功能需求不變。詳見 OFFLINE-UI-PLAN.md。

2026-12-06 獨立 App 實作：將四頁 UI、原生繪製、遊戲與來源檔掃描、草稿狀態、測試及建置移至 `translation-plugin/offline-manager/`。原 `translation-plugin/manager/` 與 `e3e828e` 完全一致（git diff exit 0），移除 preview admin stub 及 desktop/taiHEN 依賴。獨立 App 暫名 Vita Translate Offline、Title ID `VTDU00001`（可更新上一輪預覽，不覆蓋原 `VTTR00001`），獨立資料根目錄 `ux0:data/VitaTranslateOffline/`，原 V4 Hook 不變。Host UI ASan/UBSan、VitaSDK build/link、VPK integrity 通過，ELF text 68780 / data 2496 / BSS 454984 bytes，非 runtime 記憶體量測。VPK 54365 B，SHA-256 `088070d1720ec3a9bfdfaba270431a2ec5d898ce24a6843d99220358e0842db4`，已上傳 `ux0:data/VitaTranslate-Offline.vpk`，裝置 job 10 hash 相符。未安裝、未改 taiHEN 或原 App；實機 UI、匯入、持久化、查詢及字幕整合待驗證。先以獨立 App 繼續 UI-first；不自動建立另一 GitHub repo。

- 開發隔離於獨立 Git 分支，最終整合 Vita Translate 單一 VPK；保留原有即時 AI／電腦連線模式，不修改正式版或 README。
- 離線模式的匯入、索引、文字擷取、查詢、字幕渲染及遊玩全部在 PSV 本機完成，不依賴電腦、網路、API。開發工具可在電腦運行。
- 第一版先完成 Text Hook，實機穩定後發布 Hook 測試版，再開發 OCR；兩種擷取模式手動切換，Hook 模式不得載入 OCR。PSP/Adrenaline 延後。
- 第一候選遊戲：《遙かなる時空の中で Ultimate》；無現成可用 Hook 時改用已支援遊戲，不先耗費時間逆向適配。
- 記憶卡上的 JSON / SQLite 經 PSV 管理 App 選擇匯入；保留原始文件、本機建立磁碟索引。首次手動綁定遊戲 Title ID，記住選擇；每款可存多份並切換。
- 精確匹配優先、保守模糊匹配備援；歧義或無譯文時提示，不自動呼叫 AI。無 Hook 時提示不支援，不自動切換 OCR。
- 沿用可拖曳縮放字幕框及懸浮按鈕；自動（新台詞）、手動、暫停；字幕保留到下一句；按文件原樣顯示繁簡中文，不轉換，不儲存翻譯歷史。
- 低記憶體／性能不足時安全停用翻譯並提示；不強制超頻，不持續掃描整個記憶體或全表；限制快取、佇列和單次工作量。集中實機測試，減少重開機。

## 上游調研及授權登記

| 對象 | 擬重用／參考 | 狀態 |
|---|---|---|
| https://github.com/bee-san/Rubi_for_vita | 原生 Hook、遊戲資料、生命週期、記憶體防護 | 待確認具體版本、授權及實機 |
| https://github.com/HIllya51/LunaTranslator | 預翻譯格式、文字過濾、Hook 資料及匹配 | 待查原始碼、版本及依賴授權 |
| https://www.flamecho.top/p/trans?plat=PSV | 真實預翻譯樣本 | 待取得；不隨程式散布作者的翻譯 |
| https://github.com/bee-san/vita-vn-ocr | 後續本機 OCR | 延後，待審查 |
| https://github.com/vitasdk / SQLite / FreeType | 原生工具鏈、索引及字型 | 待確認本機環境與授權 |

任何直接重用的程式碼需登記精確 commit、來源檔案、授權、必要聲明及修改內容；不得把上游宣稱的支援數量當作本機實測結果。

## 里程碑與驗收

- [ ] 上游審查、版本與授權確認；建立隔離分支及回退方式。
- [ ] 獨立 Hook 實機驗證（已有 Hook 的遊戲；確認完整台詞、去重、生命週期）。
- [ ] 真實 JSON/SQLite 格式分析，涵蓋異常、歧義、編碼及重複台詞。
- [ ] 本機磁碟索引與有界查詢；原文精確匹配、保守模糊匹配，歧義拒絕。
- [ ] 本機 CJK 字幕渲染，沿用已穩定的顯示防護。
- [ ] M1：不開電腦、不開 Wi-Fi，遊戲內完整 Hook → 查詢 → 字幕。
- [ ] 管理 App 本機匯入、綁定、切換、移除及錯誤處理。
- [ ] M2：Hook 測試版（回歸、性能、休眠、長時間、安裝回退）。
- [ ] M3：OCR 獨立驗證後整合；手動模式切換；完整發布。

初步目標（非已測數據）：500 句擷取；已收錄無歧義的精確匹配 100%；模糊匹配精確率目標 99% 並報告覆蓋率；查詢 p95 50 ms、完整字幕延遲 p95 200 ms；FPS 影響目標 <5%；連續 2 小時、20 次休眠喚醒；低記憶體時安全退出。按實測修訂資源預算，不把系統總 RAM 當插件可用 RAM。

## 2026-12-04 開發日誌

- 已確認 Apple M3，正式 checkout `/Users/kurenai/Documents/translate-vita` 位於 `main`，基準 `b88fa31`，開始時工作樹乾淨。
- 已在獨立 worktree 建立 `feature/offline-translation`，正式 checkout 不切分支。尚未推送或安裝任何插件。
- 初步定位：`translation-plugin/native-capture/main.c`（原有顯示與觸控 Hook、worker、Title ID）、`translation-plugin/manager/manager.c`（PSV 管理 App）、`translation-plugin/native-capture/subtitle_bitmap.py`（既有字幕資料）。待進一步閱讀具體整合點。
- 當前 shell 未設定 VITASDK，且 PATH 未找到 arm-vita-eabi-gcc；需查現有建置腳本及既有 SDK，避免重複安裝。
- 尚無新增功能實測，也未取得實際預翻譯樣本。下一步：核對 Rubi/LunaTranslator 上游實際 Hook 資料及現有插件介面，制定最小驗證方案。

### 首輪原始碼調研（同日）

- Rubi `main` 已透過本機 Git 查核為 `c780e8027553e4afc1ec78f5fe33a7e1ac35b9b1`；`v0.10.6` tag ref `bcfbad4d2c607658f8c0b4d3e297d107516581e1`。LunaTranslator HEAD `780697865d3a7fe6f9f3ba8265f303b58092c92a`（僅查到遠端 ref）。Rubi 內部 Hook 資料採 LunaTranslator `51884b6c88cba8c42e98ce3e43c4f408017082a1`，v12.1.2.12；以上是調研 pin，不代表已選定最終依賴版本。參考 [Rubi 固定版本](https://github.com/bee-san/Rubi_for_vita/tree/c780e8027553e4afc1ec78f5fe33a7e1ac35b9b1) 的 `docs/native-hooks.md`、`docs/hook-titles.md`、`game_ocr/hooks.h`、`core/hook_luna.h`、`core/hook_luna_table.inc`、`third_party/LunaTranslator/README.md`。
- 更正先前調研：《遙かなる時空の中で Ultimate》PCSG01157 確實在 Rubi 該版本的資料表中，有 2 筆已移植 CP932 FULL_STRING / NewLineCharFilterA 記錄（未指定版本及 1.01）；來源表第 1056、1057 行。此遊戲仍需實機驗證，不能視為相容性已通過。
- 上游文件列出 206 個不同 Vita Title ID 有遊戲專用條目；不等於實機支援 206 款。CLANNAD（PCSG00415）的 CALL 字串複製來源有上游實機紀錄，但其暫存器 Hook 未實機證實。若首選遊戲失敗，CLANNAD 是候選對照（需合法持有遊戲、預翻譯樣本），不能把 CALL 機制的測試等同資料表地址 Hook 的驗證。
- `game_ocr/hooks.h` 提供 `vjo_hooks_start/stop/counts`、snapshot 與文字解碼路徑。Hook 回呼只做有界資料複製，解碼、過濾移到 worker；上游原有 OCR 選流耦合不能直接照搬。下一步核對 `game_ocr/hooks.c`、`core/hook_stream.*`、`core/hook_select.*` 及 host tests 的依賴圖，挑選可獨立使用的部分。
- 實際讀取 Rubi 該版本 LICENSE 為 EUPL-1.2，其相容授權附錄列 GPL v2/v3；Luna vendored README 說明 GPL-3.0，部分文字與實際 Rubi LICENSE 不一致。Vita Translate 為 GPL-3.0。直接重用可能可行，但需逐檔核對授權、相容條款及第三方聲明，尚未完成審查，未複製上游程式碼至本項目。
- 現有 `main.c` 的 `thread_main`、`sync_layout`、`manual_translate`、`poll_result` 依賴網路；`init_title`、現有 display/touch hook、render_guard 可作整合候選。離線分支必須在網路初始化及請求前明確選路，採本機持久化設定；字幕 reflow 也不能觸發遠端 poll。注意既有 capture build 使用 `-nostdlib`，不可假設 SQLite 或 FreeType 能直接連結；先測量依賴與記憶體後再決定放置位置。
- 基準回歸：使用原 checkout 的既有 `.desktop-venv/bin/python` 在隔離 worktree 執行 `test-mac.sh` 對應的三組 unittest（native-capture 13、translation-plugin 14、scripts 3），合計 **30/30 通過**，exit 0。尚未編譯 Vita binary，也未接觸 PSV 插件或 taiHEN 設定。原 checkout `main...origin/main` 仍乾淨。

### 下次實作順序（待執行）

1. 找回現有 VitaSDK／建置環境，不先安裝新 SDK；完成 Hook 依賴和逐檔授權審查。
2. 以現有的 Rubi 實作規劃最小 Hook-only 診斷版；限制單一遊戲與版本、驗證 Hook 安裝/卸載、完整台詞及去重；不接入 OCR、資料庫或網路，不自動 patch 未驗證位置。安裝前備份配置，避免與現有插件疊加。
3. 取得首選遊戲實際 JSON/SQLite 文件樣本，記錄 schema 與來源授權；測試文件格式後再定索引設計。
4. 上述通過才新增離線查詢及本機字幕模組；每項附 host 測試及集中實機驗收紀錄。

### 第二輪實作：Hook 相容性預檢（2026-12-04）

- 找到 M3 原有 VitaSDK Docker 映像 `041d18c85aa5`（既有本機 image，SDK `/usr/local/vitasdk`、taiHEN headers 與 stubs 已確認），未安裝新 SDK；容器編譯時禁用網路。
- 確認 Rubi `game_ocr/hooks.c` 的原生 Hook 與 `hooks_observer.S`、`hook_place`、`hook_stream`、`hook_luna`、`hook_re`、`hook_text`、`hook_sc3`、SFO、BearSSL 的依賴；原始 `vjo_hooks_start` 在安裝遊戲專用 site 後還會安裝通用 CALL 字串複製 Hook，因此不直接搬整個啟動路徑。先驗證 site，再設計 site-only 適配；無須載入 OCR 或其 kernel/Shell broker。
- 新增 `translation-plugin/offline-hook-probe/`：`probe_plan.h`、`probe.c`、`exports.yml`、`build.sh`、`test_probe_plan.c`。這是**只讀預檢**，不是可擷取台詞的正式 Hook。僅允許 PCSG01157 的 01.00/01.01；從實際 PARAM.SFO 及 eboot 模組檢查版本、NID、segment 0、候選位址、ISA 與 Rubi `vjo_place_check` 的拒絕原因；未知版本、模糊候選及失敗均拒絕。不安裝 Hook、不寫遊戲記憶體、不啟動執行緒、不使用網路或 OCR，結束後不常駐。輸出僅為 `ux0:data/vitatranslate-offline-probe.log` 的單次診斷；遊戲對 ux0:data 的寫入權限尚未驗證，不能用缺少日誌判定成功。
- 重用方式：本地隔離 checkout Rubi pin `c780e8027553e4afc1ec78f5fe33a7e1ac35b9b1`，只編譯其 `core/hook_luna.c`、`hook_place.c`、`hook_re.c`、`hook_text.c`、`sfo.c` 與 `shell/libc_shim.c` 及其 headers/table，未將上游內容加入本 repo；原始碼來源及 LICENSE（EUPL-1.2，GPL-3.0 Luna 衍生內容）仍由上游保留。這是私有本機調研 build，正式散布前需完成逐檔授權與聲明。`build.sh` 固定上游 commit。調研 checkout 在 `/tmp/vita-offline-upstream.gTLPhH/rubi`，若被系統清理則重新取得固定版本，不追蹤浮動 HEAD。
- Mac host `test_probe_plan` 通過（11 個 assert，版本／Title ID／位址／不安全內容的拒絕）。Rubi 原有 `hook_place` 15/15 通過（Mac）。`hook_stream` 首次 Mac 編譯因 Darwin 無 `pthread_barrier_t` 與 feature macro 衝突而失敗；改用原有 VitaSDK Docker Linux host GCC，`hook_stream` 10/10、`hook_stream_seams` 15/15 通過。合計 40 個上游測試 case 通過，另有本項目的 probe-plan 測試通過。未執行完整 Rubi 引擎測試、未驗證實際台詞。
- 交叉編譯及 `vita-elf-create`、`vita-make-fself` 成功：`build/offline-probe/vitatranslate_offline_probe.suprx` 約 30 KiB；ELF text=9936、data=1820、BSS=8192，共 19948 bytes（不是實機 RAM 量測）。SHA-256 `264e96be0e9989697e516b9dfca10148ade8ca378b10c1cf96b3b836db16f594`。未安裝、未修改 PSV taiHEN 設定，未修改正式版。建置輸出不提交 Git。
- 下一道關卡：使用現有合法遊戲及設備連線做一次只讀診斷，先確認 SFO/模組資料與候選位址安全檢查是否成功，再選擇是否使用同一遊戲的 site-only Rubi Hook；若失敗不自行盲試位址，改用已有實機記錄的候選遊戲。這次不需要重開 PSV。實機安裝與測試仍未完成，不能宣稱 Hook 已可用。

### 第三輪：實機準備及安全安裝工具（2026-12-04）

- M3 → M4 SSH → LAN Agent Bridge 1.1（vakern 0x0330）讀取成功；未變更防休眠或網路設定。PSV 安裝 PCSG01157，base PARAM.SFO `APP_VER=01.00`，update PARAM.SFO `APP_VER=01.01`；patch eboot 存在（1029552 B），base eboot 1029184 B。實際遊戲內 runtime SFO/segment 及指令檢查仍待執行，不能以磁碟版本代替執行時驗證。
- 只讀檢查：`ux0:tai/config.txt` 為目錄，`ur0:tai/config.txt` 為有效檔案（SHA-256 `4de57d7cb01ce26af63aae109fa9fa88d536bb37caf21d172dfe4bff0e0408aa`）；既有 `*PCSG01157` 中有 Vita Translate v08 條目。Agent Bridge 不提供任意遊戲進程插件載入，且系統設定有寫入保護，不繞過。選擇沿用現有管理 App 的安全交易和 taiHEN reload 設計，另做臨時診斷安裝 App，避免要求使用者手動編輯 taiHEN 或覆蓋原有 VPK。
- 新增 `setup_plan.h`、`test_setup_plan.c`、`setup.c`、`build_setup.sh`；僅針對既存的 `*PCSG01157` 插入/移除自身 `ux0:data/vitatranslate_offline_probe.suprx` 條目，其他設定逐 byte 保留；禁止重複、跨 section、容量不足及缺失目標。沿用 manager `trim_span`/`append_bytes` 與既有 ASCII 產生資產，不引入新 UI 依賴。安裝 App `VTDP00001` 名稱 `Vita Translate Hook Probe`；START 啟用、SELECT 停用、CIRCLE 離開；按鍵前不寫入；先備份、驗證 staging、再替換，發生錯誤保留備份並提示；原有翻譯插件不變。不需要預先重開機。此安裝交易尚未在實機執行。
- Mac `test_setup_plan` 10/10 assertions 通過，包含往返逐 byte 還原、重複/跨 section 拒絕、輸出容量、缺失及截斷 header；使用既有 Docker VitaSDK 完成交叉編譯和 VPK 包裝。VPK 內包含 `eboot.bin`、`probe.suprx`、`sce_sys/param.sfo`，不包含遊戲或預翻譯內容。VPK SHA-256 `910bec4dc4457e17c86cf52a30bd133af85772c6d1d5cfad4097d375e870c0df`，58497 B，已確認目的地不存在後透過 Agent Bridge 上傳 `ux0:data/VitaTranslate-Hook-Probe.vpk`，獨立裝置端 SHA-256 job 266 相符。未安裝 VPK、未更動 config 或執行 Hook。
- 下一步：使用者用 VitaShell 安裝 VPK，開啟 `Vita Translate Hook Probe`；確認畫面後才 START 啟用，檢查 config 僅插入單一 probe 條目、備份存在且 reload OK，再重開遊戲（非重開主機）並取回單次診斷 log。安全檢查 PASS 仍非實機文字擷取通過；失敗即拒絕，不猜測 Hook。測試後 SELECT 停用，保留其他插件；清理診斷文件需另確認。正式版、授權審查狀態不變。

### 第四輪：實機安裝工具修正（2026-12-04）

- 使用者已安裝 VTDP00001 並開啟；Agent Bridge 截圖確認正常。遠端 START（CLI 使用小寫 `start`）第一次顯示 `Probe copy failed; no config change.`。Agent Bridge 以正常 data 路徑上傳未變更的 30250 B probe.suprx，裝置 SHA-256 與原 build 相符。第二次 START 顯示 `Backup/staging failed; original config unchanged.`；沒有 vtprobe 備份／staging，也沒有 setup log。原 ur0:tai/config.txt 仍為 819 B，裝置 SHA-256 再驗證與前次完全一致。未啟用 probe、未重開機、未執行遊戲 Hook。
- 比對現有 Vita Translate manager 與 Tailnet 已實機驗證的寫入方式：兩者使用 `SCE_O_WRONLY|SCE_O_CREAT, 0666`，而本版使用 0600。修正 `setup.c` 為一致模式，保留不存在目的地檢查、完整資料校驗、備份及復原；加入細分 backup/staging 失敗原因及畫面 I/O stage / hex error code，log 模式同步調整。0600 為待驗證的可能原因，不宣稱確診；未繞過 Agent Bridge 系統目錄寫入保護。probe binary 本身未變更，避免覆蓋已驗證 payload。
- setup-plan 10/10 assertions 重跑通過；VitaSDK 交叉編譯及 VPK 包裝成功。`build/offline-probe/setup-v2/VitaTranslate-Hook-Probe.vpk` 58566 B SHA-256 `7d832d43dd3b232fad49993e48a2e569f39eb8e8877a4dfc9642599307a6ff19`，已上傳到 `ux0:data/VitaTranslate-Hook-Probe-v2.vpk`，確認新目的地原先不存在，裝置 SHA-256 job 3 相符。使用者須退出 v1、以 VitaShell 安裝 v2 並開啟；畫面 `Setup v2 ready` 後再操作。若仍失敗，以具體錯誤碼決定下一步，避免盲目反覆安裝。

### 2026-12-05 實機異常：暫停部署

- v2 設定工具啟用成功，原始 819 B 設定備份逐 byte 驗證，當時只增加 PCSG01157 的 probe 條目。翌日讀取設定仍有 probe 與原翻譯插件，但其他專案也曾修改設定（目前 823 B，與昨晚不同），不能直接回復昨晚整份設定。
- 使用者進入劇情正常，但 probe log 不存在；尚無證據證明 probe 已正常執行或安全卸載。重新編譯只讀 probe 的日誌修正版本，獨立 v2 檔案傳輸尚未確認，未替換原插件或啟用新版。
- 使用者回報退出遊戲時黑屏疑似關機，Agent Bridge TCP 3 秒探測逾時。原因未定，可能涉及本 probe 的原生模組載入/卸載、其他插件或系統。禁止繼續啟用、重試、覆蓋或自動重啟。先讓使用者恢復主畫面，僅停用本項目的 probe 條目（保留其他專案設定），核對現況與備份；再以停用 probe 的基準測試與崩潰紀錄進行隔離。未完成隔離前不得宣稱實機安全。

- 停用對照：使用者重開機後經 Setup v2 按 SELECT 停用，讀取現行設定 780 B SHA-256 `36e63ae6120f9cdec9106ec77a6cd4c5aa345f875074f26eac5461b2ce1d2548`；將單一 probe 行插回原 section 可精確重現停用前 823 B 設定的 SHA-256，故確認只移除 probe，既有 Vita Translate 仍在。使用者按相同方式進入劇情並退出，未再發生問題（單次對照，非確診）。之後 Agent Bridge 正常回應。
- 只讀查看裝置 dump 清單：GPUCRASH 2026-12-04 21:43:09 +0800，另一未完成 eboot.bin dump 2026-12-05 10:05:02 +0800；時間均早於本次回報，不能當成本次故障的證據。未刪除或提取 dump。未確認新版 probe 上傳完成；未啟用、未替換現有 probe。維持停用。
- 原始碼比較：上游 Rubi 在不支援的流程使用 NO_RESIDENT（其註解稱不會呼叫 module_stop），因此不能直接把此返回值當作崩潰根因。現有 probe 依賴 app0 SFO 和可能被 retail 遊戲拒絕的 ux0:data 診斷輸出；缺少日誌不能證明未啟動。後續先審核模組啟停、弱 import、連結及日誌通道；優先參照 Rubi 已驗證生命週期或現有 Vita Translate worker，分離最小生命週期驗證與 Hook 擷取。不得以改檔案 mode 的 probe v2 直接重試，也不覆蓋其他專案的設定。先做 host/建置及可安全回退的驗證設計，再安排實機測試。

- 使用者自行重新啟用原版 probe、推進劇情，並回報此次正常退出。Agent Bridge 於退出後正常回應，Shell PID 仍為 0x00011D1B；設定 823 B SHA-256 `2dcc47da2f69d5bae8f07f652ef2a056378c4fd41702ea7cb085d2d8ffeaa20b` 與先前啟用時一致，原 Vita Translate 條目保留，probe payload SHA-256 `264e96be0e9989697e516b9dfca10148ade8ca378b10c1cf96b3b836db16f594` 為原版。仍無 `vitatranslate-offline-probe.log`，因此只有配置已啟用及遊戲本次正常退出的證據，不能確認 probe 確實執行或位址檢查通過。現有三次觀察（啟用黑屏一次、停用正常一次、再啟用正常一次）不足以定因或宣稱穩定；不再要求重複測試無可觀測性版本。建議再次停用此 probe，保留原功能，改良可觀測性後再驗證。此次僅讀取裝置，未變更任何 PSV 檔案或設定。

### 2026-12-05：離線文字擷取核心（host / ARM build）

- 明確區分上一輪只讀位址 probe（從未安裝實際文字 Hook）與本輪原生擷取核心。此前使用者推進對話沒有被擷取，無日誌，不能宣稱實機取得台詞。
- 新增 `capture_core.h`、`capture_adapter.c`、`test_capture_core.c`、`build_capture_core.sh`。使用固定 Rubi 上游的 `vjo_luna_capture`、`vjo_stream_offer/read`、`vjo_luna_text`、`vjo_hook_clean`；限定 PCSG01157 01.00/01.01、CP932、FULL_STRING、r4、無額外間接讀取。單一 slot、512-byte scratch、非阻塞 try-lock；回呼只讀取有邊界且含 NUL 的完整原始文字，拒絕截斷，不做 I/O 或查詢；worker 端才解碼、過濾及去重。上游解碼器可能捨棄不合法字元，正式精確匹配前仍應處理該限制。未移植遊戲安裝及 observer 生命週期，未掛實機 Hook。
- Mac clang `-Wall -Wextra -Werror` host 測試 18 assertions 通過；ASan/UBSan 版本同樣通過且未報錯。使用合成 CP932 測試資料 `こんにちは\n世界。` → `こんにちは世界。`、`ありがとう`，包含無效版號/位址、未終止記憶體、重複行、lock busy、輸出空間不足等。不是遊戲實際台詞；單一 latest-slot 設計可能跳過極快連續事件，尚未實機量測。
- 固定既有 VitaSDK Docker image、禁網路成功交叉編譯 5 個 ARM object，`build/offline-probe/capture-arm/libvt_offline_capture.a` 約 80 KiB（archive 檔案大小，非遊戲 RAM）；匯出 `vtc_offline_capture_init/hit/poll`。未連結成可安裝插件，未部署或修改 PSV。本次無需使用者再測試。
- 下一步診斷策略：不再把 ux0:data 日誌當唯一證據。現有正式 Vita Translate `report()` 已註明 retail 遊戲可能拒絕寫入 ux0:data；Rubi 使用原生 observer 與 kernel/Shell 服務。優先設計隔離測試 build，沿用 Vita Translate 已有 framebuffer guard／不透明顯示路徑，顯示初始化階段、版本、位址拒絕原因，後續可顯示擷取行計數及可核對的原文；不在原版之外疊加另一個 framebuffer hook、不依賴雲端、不改正式分支。先確認可觀測的安全位址檢查及精確 signature，再接單一 site observer 與有界卸載；若仍無法安全驗證則轉已驗證遊戲，不盲試。此診斷回傳/畫面路徑尚未實作，需另做審查與實測。

### 2026-12-05：整合式 Hook Trial（已建置、上傳，待實機）

- 遵循分支 `AGENTS.md`：整合原本分離的版本/位址檢查、單一 Rubi observer、擷取核心與可觀測畫面。`trial.c` 使用上游固定版本的原生暫存器保存組語，先以既有 framebuffer mapping/stability guard 及不透明 ASCII glyphs 顯示狀態，至少三次成功畫面提交後才開始檢查遊戲程式。只接受 PCSG01157 的 APP_VER 01.01；檢查 eboot/main module、可讀範圍、Luna 位址與 Rubi placement，顯示 APP_VER、NID、offset、16-byte signature、RC。只有另行核對並提供正確 32-byte `VTCPIN01` pin record（NID、offset 0x5C980、signature），且重新比對 live bytes 通過，才會啟用 site；不存在 pin、讀取失敗、版本或 signature 不符，維持只讀/拒絕，不自動信任觀測到的 bytes。pin 檔可在同一插件下一次啟動時讀取，不必重裝 VPK；是否可讀仍待實機。不能將 1.01 的檔案存在當成 runtime 版號或 signature 已驗證。
- 實際捕捉後的面板顯示 hits、seq、raw byte length 及最多 96 bytes CP932 hex（超出則標註 prefix），供開發者從截圖核對文字；不是正式字幕或 OCR，也尚未取得任何實機台詞。停止 worker、關閉 capture/display live、檢查 callback、逐一 release 並在失敗時保留模組；低記憶體停用擷取。與上游相同的 grace period 不等於已證明 race-free，仍須測退出及休眠。畫面 guard 不能 pin 遊戲 framebuffer，實機 GPU 風險仍待驗證。
- 新 `trial_setup_plan.h` 及原 setup transaction 的 trial build：同 Title ID VTDP00001 升級舊診斷 App；START 只在 PCSG01157 將原 v08 capture 條目切成 trial、移除舊 probe 條目（若存在），不讓兩個 display hook 疊加；SELECT 將 trial 還原為原 v08、維持舊 probe 停用。保留其他設定/檔案及備份，拒絕不明配置、重複/全域條目；不自動動手安裝或操作使用者機器。
- Host ASan/UBSan：trial-status（pin、可讀狀態、長度限制）、trial-setup 13/13、舊 setup 10/10、trial-paint（全不透明、padding/邊界/canary）與 capture-core 18/18 均通過；檢視 synthetic preview 確認 ASCII/hex 可讀，非實機截圖。ARM cross build/link/pack 通過，toolchain 仍有既有 .note.GNU-stack 警告；未驗證硬體生命週期。最終 VPK 70750 bytes，SHA-256 `efeba49bdd350be33f3ecffba841d91a82c39d62950acc885b4735f4643e049b`；trial.suprx SHA-256 `6363df9907df82e8cd48801ba44590c32082c1566b27d860b6f18f5e757d853f`。VPK zip 驗證通過。Agent Bridge 確認試驗檔、pin、VPK 均不存在，再僅上傳 VPK 至 `ux0:data/VitaTranslate-Hook-Trial.vpk`，裝置 job 3 SHA-256 相符；未安裝、未改設定、未植入 pin。
- 首輪實機步驟：先關閉遊戲，安裝新 VPK 覆蓋舊診斷 App，開啟 Trial Setup 按 START，確認 enabled/reload OK，退出並開啟遊戲。觀測目標是畫面出現可讀的版本/NID/offset/signature 或明確拒絕原因；此輪無 pin 預期不擷取。取得並人工審核 signature 後才決定是否供應 pin、重開遊戲進行實際 capture；不需重裝 VPK。若面板無法顯示、出現崩潰或位址不符，不重複測試、不盲目掛 Hook；使用 SELECT 恢復原始桌面翻譯模式並保留現有證據。

### 2026-12-05：實機面板通過，修正版本 metadata 阻塞

- Agent Bridge 實機截圖確認遊戲標題畫面出現 `OFFLINE HOOK TRIAL`；`REFUSED: GAME VERSION VER ?`、`RC 80010002`、NID/offset/signature/hits 均零。確認 trial 插件已載入、實機顯示路徑可用，但 `sceIoOpen(app0:sce_sys/param.sfo)` 失敗，尚未取得執行中程式特徵或擷取台詞。使用者可退出遊戲。
- 查核 VitaSDK AppMgr 文件及本機 SDK header：已成功使用 Title ID 12，未找到可可靠讀取 APP_VER 的參數編號，不能猜測。Bridge 唯讀確認 base SFO APP_VER 01.00、patch SFO APP_VER 01.01；appmeta 檔案不是本次解析器可確認的 SFO。新增 `trial_version.h` 與 fallback：嘗試兩種 app0 路徑及已知 patch SFO，區分 APP0、PATCH（安裝資訊非 runtime 證據）、UNKNOWN；明確版本不符則拒絕，未知版本只允許檢查已知 01.01 候選位址，仍必須有獨立審核的 NID+signature pin 才允許安裝 site。面板新增來源、APP0 RC、main module path。未猜測未記載 API 參數、未繞過遊戲沙箱。
- Host ASan/UBSan：trial-status（新增 6 版本分支測試）、trial-paint、capture-core 18/18、trial-setup 13/13 皆通過。ARM build/link 成功；trial-v2 suprx 59554 B SHA-256 `6bc234ad063e5ec675636096a57bcc5997d6b2537abc59c4d0a50b04d5be135b`。已傳到裝置 `ux0:data/vitatranslate_offline_trial.next.suprx`（新路徑，裝置 job 21 hash 相符）。原 trial payload hash 仍為 `6363df9907df82e8cd48801ba44590c32082c1566b27d860b6f18f5e757d853f`。尚未替換。
- 裝置已回主畫面（Bridge app PID 0）。替換前 preflight 發現 config 恢復為原 819 B SHA-256 `4de57d7cb01ce26af63aae109fa9fa88d536bb37caf21d172dfe4bff0e0408aa`，PCSG01157 為原 v08 desktop plugin，無 trial 條目。安全中止替換，沒有執行 mv 或修改設定；不推測何人改動。使用者可先以現有 Trial Setup START 切換至 trial，再退出 Setup、不要啟動遊戲；核對 config 後才替換已驗證的新 payload、保留可回退檔案。舊 Setup 的 packaged-payload 相等檢查意味著替換後若再 SELECT/START，舊安裝包會拒絕新 payload；正式修正版管理流程仍需處理此限制。若要恢復原版，SELECT 不需讀取 packaged payload。此輪未發佈、未實機驗證 v2。

### 2026-12-05：實機指令特徵取得，啟用限定 build 的 Hook Trial v3

- 使用者啟用 trial 並退出前景 App 後，已驗證僅 PCSG01157 trial 條目，v2 payload 經 staging、備份、move 與 SHA-256 驗證替換；config 逐 byte 不變。實機 v2 截圖顯示 `READ-ONLY: SIGNATURE NOT PINNED`、`NID C19A3E88`、offset `0005C980`、sig `2DE9F04F81B00A9D0C9B4AF668170B9E`、module `ux0:/patch/PCSG01157/eboot.bin`，APP0 RC `80010002`、pin open RC `80010013`、版本來源 UNKNOWN。證據支持更新版模組路徑與 placement 通過，但沒有擷取文字，並非 runtime APP_VER 已讀到。
- 使用 VitaSDK objdump 獨立反組譯 16 bytes：8-byte patch window 為 Thumb `stmdb sp!,{r4-r11,lr}`、`sub sp,#4`、`ldr r5,[sp,#40]`，後續 `ldr r3,[sp,#48]`、`movw r7,#0xa968`、`ldr r6,[sp,#44]`。與 Rubi placement allow-list 及 Luna 01.01 r4/CP932/FULL_STRING 條目一致；不代表 r4 語意已實機確認，也未完整審核整個函式的 control-flow。
- 因遊戲內 pin 檔案開啟被拒，新增 `trial_pin_101.h` 與顯式 `VTC_TRIAL_LOCAL_PIN_101=1` 建置開關；只允許已觀測的精確 patch module path、NID、offset、Thumb ISA、16-byte signature 全相符，仍須通過 placement 與安裝前再次讀取比對。預設通用 build 不自動採信此 pin。加入 `CALLS`（observer 次數），與 `HITS`（有效 raw offer 次數）區分，以便辨識 hook hit 但 r4 文字讀取失敗。未繞過檔案沙箱。
- ASan/UBSan local-pin 測試含 path、NID、offset、ISA、16 bytes 逐一突變拒絕及 placement，均通過；status、paint、capture 18/18、setup 13/13 回歸通過。VitaSDK 本機交叉編譯 v3 成功，toolchain .note.GNU-stack 警告仍在；payload 59670 B SHA-256 `2e0c3cd1e14104bc07c7a714e3d08a21470f20f6b269d9e091eb2596456ad5c7`。裝置無前景 App、trial config 唯讀核對，v3 staging hash job 30，v2 hash job 31，move 及備份 hash 32–35 全成功；active payload 已替換，v2 保留 `ux0:data/vitatranslate_offline_trial.v2-prev.suprx`，原 v1 `.prev.suprx` 不動；config 未修改。未啟動遊戲，未實機驗證 v3，無正式發佈。
- 下一次請使用者只開遊戲、儲存可回復進度後推進幾句對話，觀察 `HOOK ACTIVE`、CALLS/HITS/SEQ/CP932 hex；以截圖解碼確認內容與對話相符。若拒絕、崩潰或無有效文字，停測並保留證據，不自動嘗試另一位址。正常退出和休眠仍需單獨驗證，SELECT 可恢復 desktop plugin；不要求重裝 VPK 或重開機。

### 2026-12-05：v4 relocation-aware signature gate

- v3 實機截圖 `REFUSED: SIGNATURE MISMATCH`；NID C19A3E88、offset 0005C980、patch module path、前 8-byte patch window 皆不變，第二次 signature `2DE9F04F81B00A9D0C9B49F668770B9E`。獨立 objdump 比對唯一變動指令為 +10 的 `MOVW r7,#0x9f68`（原 `#0xa968`）；與載入 relocation 一致但未獨立證明重定位機制。HITS/SEQ 仍零，未實機掛載文字 Hook。
- 只放寬此單一 Thumb MOVW 指令的 imm4/i/imm3/imm8 共 16 bits，其餘 112 bits 精確比對（包含完整 8-byte patch window、MOVW opcode/destination、其餘指令）。仍限制已觀測 NID、path、offset、Thumb ISA、placement、同次執行安裝前 16 bytes 全量重讀比對。不取消其他安全檢查。ASan/UBSan 兩個實測 signature、112 個固定 bit 單獨突變全部拒絕、16 個 immediate bit 及全部 65536 個合法 immediate 值接受，其他 status/paint/capture 18/18/setup 13/13 回歸通過。
- ARM v4 編譯成功（既有 .note.GNU-stack warning），payload 59730 B SHA-256 `42c302d0af319e4c42e758f02144992595501b739b4dd56a45fcfcfdadd4b41d`。Agent Bridge 一開始逾時，後續恢復，v4 成功上傳至 `ux0:data/vitatranslate_offline_trial.v4-next.suprx`，job 1 hash 相符。PCSG01157 trial 條目仍正確，但裝置前景 PID 非零（Shell PID 也與前次不同，原因未查明），依 preflight 中止替換；v3 active payload 未動、未改 config、未啟動 App。待使用者完全退出前景 App 後再驗證及替換。不要求重裝或重開機。

### 實機里程碑：首次原生 Text Hook 文字擷取成功

- 使用者完全退出前景 App，確認 PCSG01157 只啟用 trial；v4 經 job 3–8 雜湊驗證、備份 v3、rename 及 active path 再驗證完成，config 逐 byte 不變。使用者自行重開遊戲、推進劇情。
- Agent Bridge 實機截圖 `/tmp/vt-hook-trial-v4-current.png`（M4）顯示 `HOOK ACTIVE`、`CALLS 00000005`、`HITS 00000003`、`SEQ 00000003`、`BYTES 0010`、`RC 00000000`，NID C19A3E88、offset 0005C980、第三個 signature `2DE9F04F81B00A9D0C9B4AF2E8670B9E`。證明 MOVW immediate mask 允許第三次 relocation 變體，實機 text site 已安裝並擷取。擷取 16 bytes `82CB82A5814191D282C182C481608149`，Python CP932 解碼為 `ねぇ、待って～！`，roundtrip bytes 相等，與遊戲畫面可見的日文對話相符。非 OCR、非模擬資料、非 PC 端文字擷取；此次 PC 僅遠端查看診斷畫面及解碼核對。遊戲內解碼核心已在 host 測試，但目前實機面板只顯示 raw CP932 hex。
- 此為單次原生擷取功能成功，尚未驗證所有台詞、角色名、長句、退出、休眠、離線無 WiFi 或長時間穩定性。下一步建議在同一版本觀察下一句原文及序號，再做正常退出對照；保留成功版本，之後進入本機預翻譯索引與字幕渲染。此次僅截圖/讀取/紀錄，未更動 PSV 設定或插件。

### 離線磁碟索引與匯入核心（host 驗證、ARM object build）

- 新增 `translation-plugin/offline-db/`：`index.h/.c`、`import.c`、`sqlite_abi.h`、`test_index.c`、`test_hook_index.c`、`build_core.sh`。保留已通過實機的 v4 Hook 與既有 desktop plugin，不更動 PSV。選擇標準 SQLite B-tree，原文 BINARY primary key，逐筆讀寫而非一次載入整份翻譯；每一份索引有 schema version + Title ID，開啟時核對，不混用遊戲。管理 App 可用同一核心為每個檔案建立獨立索引，切換 UI 尚未完成。
- 匯入初步支援 UTF-8 flat JSON object（原文 -> 字串譯文，支援 BOM、Unicode escape、surrogate pair）及顯式指定普通 SQLite table/key/text 欄位（唯讀、不接受任意 SQL、view/virtual table、WAL/sidecar）。保留原檔、不做繁簡轉換；同原文同譯文去重，不同譯文標 ambiguous，查詢不猜測。建立新 staging 檔使用 O_EXCL；transaction parse/row 錯誤 poison 並 rollback，finish 才 commit；上層仍需完成 staging 發佈與失敗檔清理。查詢結果 EXACT/MISS/AMBIGUOUS/ERROR/LIMIT 分離；沒有 AI fallback。未做 fuzzy，避免用合成資料設定真實閾值。
- 暫定資源上限：每份原檔 512 MiB、最多 1,000,000 匯入列、source 1536 bytes、translation 8192 bytes、SQLite row length 32768、64 pages cache（新索引 4096-byte page，目標 256 KiB page cache；非總 RAM 上限）。JSON 逐字串解析約 9.5 KiB key/value buffer，非法 UTF-8、NUL、截斷、空值及超長資料拒絕，避免錯誤譯文。SQLite source schema 需真實樣本核對；LunaTranslator 公開 `textio/textsource/filetrans.py` 顯示 artificialtrans/machineTrans/origin（可能需要額外 JSON adapter），不可視為已相容。本輪沒有取得 Flamecho 實際預翻譯檔。
- M3 ASan/UBSan host 測試兩次均通過：JSON、SQLite、精確匹配、繁簡/emoji、重複衝突、錯誤 transaction rollback、Title ID 不符、缺失欄位、view、SQL identifier、無資料、容量不足；合成 100000 筆索引 8359936 B（7.97 MiB），2000/2000 查詢正確，EXPLAIN QUERY PLAN `SEARCH vto_lines USING INDEX sqlite_autoindex_vto_lines_1 (src=?)`，首次匯入 0.176s／p95 0.0080ms，第二次 0.178s／0.0070ms。僅 Mac host 暖快取測試，不能當 PSV 實測。
- `test_hook_index.c` 使用實機 v4 截圖所擷取的 16 bytes（另補 NUL 模擬記憶體）走 pinned Rubi capture_core→CP932 decode→disk exact lookup，輸出 `ねぇ、待って～！`→自製測試譯文 `欸，等等我～！`，dedup 正常，ASan/UBSan 通過。不是實機查詢、不是下載的預翻譯。
- VitaSDK 已有 SceSqlite exports（`psp2/sqlite.h` 只宣告 allocator 設定；以 SQLite 公開 C ABI 的最小 subset 配合已查核 SDK NID 名稱）；`VTO_VITA` 下 index/import ARM object 編譯成功，archive `build/offline-db/arm/libvt_offline_db.a`，text 2125+2003 bytes（不含 SQLite 模組及 runtime RAM）。尚未實機連結/初始化 SceSqlite、驗證 I/O 或記憶體上限；需確認 firmware API、讀寫權限和獨立服務架構，不能直接把資料庫操作放到 retail game hook 回呼。此前實機對 ux0:data 讀檔曾被拒，因此下一階段優先設計本機資料服務或已授權的檔案路徑，並集中驗證匯入→查詢→本機 CJK 字幕，不反覆安裝中間 probe。無 VPK 發佈，未修改 PSV、main、README。

### 本機查詢服務協定與遊戲端狀態機（host / ARM core）

- 查核 pinned Rubi `kernel/exports.yml`、`kernel/game_ocr.c`、`kernel/text_source.c`：其跨程序 broker 以固定 syscall、驗證 caller PID、user/kernel 有界複製及 epoch 隔離；本項目先建立獨立的純 C service core，並不直接重用 OCR broker、安裝 kernel plugin 或依賴 Agent Bridge/Tailnet。遊戲內此前讀檔被拒，故服務側持有 SQLite，遊戲側只傳文字/序號，不傳任意檔案路徑、SQL 或記憶體位址。實際 Vita IPC transport、caller authorization、服務啟停、SceSqlite 初始化與 I/O 尚未實作/實測；不能把 host 呼叫視為跨程序實機成功。
- `service.h/.c`、`service_worker.h/.c`：固定 ABI request/reply，1536-byte key / 8192-byte reply 上限、UTF-8 嚴格驗證、epoch + sequence + awaiting 狀態拒絕舊回覆及未請求結果；新對話清掉上一句、同字串不重複自動查詢、暫停只保存當前台詞、手動按鈕可請求目前台詞、恢復不重播歷史。序號溢位停止 session，切換資料集需新 epoch，錯誤 title 只回 unavailable；miss/ambiguous 明確區分，無 AI fallback。單 owner API，未聲稱可直接並行或已完成 IPC。每個 session/worker 只保存當前狀態，不保存翻譯歷史；實際記憶體還含 transport、SQLite 及 renderer。
- 拆出 `utf8.c/text_limits.h`，遊戲端 archive `libvt_offline_client.a` 僅含 service/utf8 ARM object（600+140 bytes text），以 nm 驗證不引用 sqlite3 符號；服務 archive 含 index/import/worker；不把 SQLite 連入遊戲客戶端。Host ASan/UBSan 全部回歸通過：快速新台詞、重複及未請求回覆、暫停/手動/恢復、資料集切換、錯 title、無資料/歧義、非法長度及 NUL、sequence wrap；100000 筆索引 2000/2000 及實機 byte replay 亦通過。ARM archive 編譯通過；host session 9792 B、worker 8248 B（結構尺寸非總 RAM）。未部署、不改 v4 或 main。
- 使用者詢問是否需要真實預翻譯：需要合法可使用的 PCSG01157 原始 JSON/SQLite 最佳；其他 PSV 樣本亦可先核對 schema；不把第三方翻譯隨程式散佈。待樣本到手才確認 Luna/Flamecho 實際 schema、原文規範及模糊匹配。下一步是選擇最小授權的本機 IPC/檔案存取方式，實機驗證服務與 CJK 渲染；未完成前不要求安裝中間測試 VPK。

### 真實 PCSG01157 預翻譯格式確認與完整匯入

- 使用者提供 Downloads 中日期標為 20261003 的 PCSG01157 翻譯包；原 SQLite 18337792 B、SHA-256 `2e0c44a8cee1a0e8d5f75d4aaf5fd12c349bd715751e442a6164fb01f0f8407f`。附說明為 DeepSeek-V4.1-Flash 未校對機翻，可能漏翻，附 LICENSE CC BY-NC-ND 4.0；僅本機私用，不將原包、生成的索引或大量譯文納入 repo/release。未確認翻譯品質或完整劇情覆蓋率。
- 唯讀掃描全部 64098 rows：`artificialtrans(id,source,machineTrans,origin)`，machineTrans 每列均為單一 `rengong` JSON string，source==origin 全部，原文唯一、無空白譯文或 JSON 壞列；max UTF-8 key 141 B / translation 144 B。原 DB 查詢 source 無索引（SCAN）。v4 實機觀測的日文 key 在原包 row id 3 精確匹配。未將第三方樣本嵌入測試 source。
- 新增 `vto_import_luna()`、共用 bounded JSON reader（FILE/memory）、`check_luna_pack.c` 與 `test_luna.c`，只支援已觀測的單一 rengong 變體，不推測其他引擎欄位，格式錯誤使交易失效。通用 JSON/SQLite 行為保留。真實匯入以 C 核心完成（M3 0.606 s），64098/64098 rows 再由獨立 Python JSON parser 逐筆核對完全一致；新索引 13840384 B、Title ID PCSG01157、integrity_check ok、EXPLAIN 使用 B-tree INDEX，原始檔 hash 不變，暫存索引已移除。實機 key 在索引也精確匹配。Host ASan/UBSan 回歸、Luna 合成 Unicode 與 6 種非法/歧義格式測試、ARM archive build 通過。上述不是 PSV 匯入實測，仍待 IPC/本機 SQLite runtime 與 CJK 渲染整合。未上傳 PSV、未改 v4、未改正式分支。

### UI-first 轉向：UI-1 原生管理介面

- 使用者要求先做 UI 再逐步接後端。新增 `docs/OFFLINE-UI-PLAN.md`，並把 UI-first/垂直切片規則寫入 AGENTS.md。既有 `manager.c` 擴充離線入口、總覽/遊戲/預翻譯/字幕四頁，沿用原有 bitmap、touch、pad、遊戲掃描、double buffer 及事件驅動重繪。`offline_ui.h` 提供共用 UI state/hit-test；選擇/觸發/大小為草稿，不假裝已啟用。遊戲清單來源為實際已安裝遊戲，PCSG01157 標註已驗證的 1.01 Hook，其他版本/遊戲待驗證。檔案清單實際唯讀掃描 `ux0:data/VitaTranslate/import`，辨識 JSON/SQLite 副檔名（不是 schema 驗證）、大小及空白/錯誤；支援 128 檔，超出提示。字幕 16–36 px 靜態字樣預覽，非正式 CJK renderer。未實作匯入按鈕、資料集持久化、實際 overlay 或 IPC。
- `test_offline_ui.c` ASan/UBSan 通過（tab/分頁/選擇/重掃/字級/副檔名/觸控邊界）；既有 SDK ARM preview build/link/pack 成功，VPK 78750 B，SHA-256 `1cdccb3429444f6d5a63dec27071ed4159ed2233cc63ba84588c984629bd943a`，zip 完整性通過。預覽編譯 `VTC_OFFLINE_UI_PREVIEW`，不同 Title ID VTDU00001，不套用 taiHEN，不連線 desktop、不含 private credentials 或翻譯包；正式 manager 繼續使用原 admin client，未完成正式 build 回歸及硬體 UI 實測。已上傳 `ux0:data/VitaTranslate-UI-Preview.vpk`，裝置 job 8 hash 相符；未安裝，未修改既有 manager、trial 或設定。裝置目前匯入目錄不存在；本輪保持唯讀，不擅自建立/複製翻譯包。預覽首次可驗證空狀態及遊戲/字幕頁操作。下一輪接實際匯入與來源檔目錄管理，再集中驗證服務、渲染及完整離線流程。
