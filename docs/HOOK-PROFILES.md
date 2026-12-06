# 通用 Hook 規則：I4a 開發版

## 內建規則

Rubi `c780e8027553e4afc1ec78f5fe33a7e1ac35b9b1` 的原始 exporter 生成完整 `profiles.vjhp`；213 個 profile，206 個有候選 site，294 ported Luna sites 與 70 verified entries。此統計是規則庫，不是本項目已實測遊戲數。`translation-plugin/hook-profiles/build_catalog.py` 生成 archive/manifest/header；固定 revision 及 SHA256，archive 與 engine 應協調升級。

開發版管理 App 遊戲頁 → Hook 規則管理 → 安裝內建規則，把內建 archive 安裝至 `ux0:data/VitaTranslateOffline/hooks/profiles.vjhp`。現有不同內容的 archive 不直接覆蓋。遊戲插件啟動時以實際 title/module/version 驗證，選擇通過安全檢查的 site；無規則或不相容時不安裝 Hook，也不自動觸發 AI。

## 外部規則

桌面工具接受 JSON：頂層 `title_id`、`sites`（1–8 筆）；每筆必須包含 `module_nid`、`offset`（module segment offset）、`thumb`、`register`、`encoding`、`signature`（32 個 hex 字元）、`version`（例如 01.00）、`read`、`padding`。必須由實際遊戲與相容分析取得，不能猜測。只接受 CP932/UTF-8/UTF-16LE、string/deref，不接受任意可執行程式、script、filter bytecode 或未驗證地址。

```sh
python3 translation-plugin/hook-profiles/convert_custom.py rule.json \
  --catalog build/integration-i4/catalog.json --out PCSG00992.vjhook
```

上例僅說明命令與檔名，沒有提供真實可用的遙時3自訂規則。轉換工具拒絕覆蓋輸出。將合法 `.vjhook` 放在 `ux0:data/VitaTranslateOffline/import/`，於對應遊戲的 Hook 規則管理選擇匯入並確認；保留原始檔。自訂規則啟用時優先；格式/安全驗證失敗不猜測。停用自訂規則使用備份後回到內建。執行 Hook 前再核對實際 title/version/NID、16 bytes 指令及保守 placement。管理頁通過匯入不等於遊戲可成功擷取。

## 驗收與限制

目前 host 測試及 ARM 完整 build 成功，尚未部署。先用現有 PCSG01157 1.01 回歸，再用 PCSG00992 實機驗證不需逐款改程式。兩款遊戲須各自選用合法翻譯包，且需驗證原文、精確查詢、自動/手動字幕、AI 獨立、正常退出與再次進入；外部匯入、錯版與停用亦需實機驗收。更新前保留成功 I2e/V6a、備份設定；不可混用新插件與舊 broker 當作完整驗收。開發版管理 App、broker、插件為三件產物，非正式單一 VPK。

SC3 特殊字元表需額外合法來源，六份表尚未封裝。未知遊戲的 CALL/OCR 自動探測不在本輪 profile 機制內。Rubi 此 pin 的 LICENSE 為 EUPL-1.2；上游及其他來源的再散布條款需完成稽核才公開發佈。不得散布使用者的翻譯資料、遊戲或私有憑證。
