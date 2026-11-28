# VitaTranslate

在 PS Vita 遊戲內顯示 AI 翻譯。


[下載](https://github.com/losyoply/translate-vita/releases) 
> PSV 截圖/顯示字幕，電腦接收圖片、呼叫 AI 並回傳翻譯結果。因此遊玩時電腦必須保持開機不休眠且不關閉應用。

macOS： 在終端機（Terminal）執行 caffeinate -ims，可防止電腦休眠。

Windows： 在終端機（Terminal）執行 powercfg /change standby-timeout-ac 0，可防止電腦在接上電源時自動休眠。

## 2. 下載電腦端程式

可直接在 [Releases](https://github.com/losyoply/translate-vita/releases)，下載對應版本：

| 電腦 | 下載檔案 |
| --- | --- |
| Windows x64 | `VitaTranslate-Windows-x64.zip` |
| macOS Apple Silicon | `VitaTranslate-macOS-arm64.zip` |

1. 下載並解壓縮 ZIP。開啟 `VitaTranslate.exe`或`VitaTranslate.app`


## 3. 設定 API Key

在電腦端「API 金鑰」選擇 Groq 或自訂 API。

- **Groq**：沿用原有的 Key 管理與自動輪替，已儲存的 Key 不需重新輸入。
- **自訂 API**：若無法使用 Groq，可填入其他支援圖片輸入的 OpenAI-compatible API 的 Base URL（例如 `https://example.com/v1`）、完整 Model ID 與 API Key，再按「儲存並使用自訂 API」。請勿將 `/chat/completions` 加在 Base URL 末尾。

自訂 API 的金鑰與 Groq 分開儲存，可隨時切換回 Groq。自訂 API 不提供 Groq 額度統計及多 Key 輪替，模型與費用以你選擇的服務為準。截圖會傳送至所選的服務。

按「測試翻譯」可使用內建日文圖片測試當前頁面的 API，顯示譯文、耗時或錯誤。自訂 API 使用目前表單內容（不需先儲存），不會改變已儲存的設定。測試不需連接 PSV，但會消耗一次實際 API 請求；若啟用 PSV 推理等級，測試使用 low。

自訂 API 可依模型文件填寫「額外 API 參數（JSON）」，例如 `{"temperature": 0.2, "enable_thinking": false}`。留空或填 `{}` 使用服務預設。額外參數會直接加入請求；`model`、`messages`、`stream` 由程式管理，不可覆蓋。若模型支援 Groq 相同的 `reasoning_effort` 參數，可勾選「使用 PSV 推理等級」：僅此欄位會隨 PSV 的 none/low/medium/high 變化，並覆蓋 JSON 內同名欄位，其餘參數維持原值。預設不勾選，避免不支援此參數的模型報錯。Groq 仍使用原本的 PSV 推理等級。
![截圖_2026-11-28_中午12.02.50](docs/screenshots/readme/01-api.jpg)


## 4. 設定連線（二選一）
這邊有改的話psv安裝的vdk也要更新！沒改就不用。

### A. 同一 Wi-Fi

1. 電腦與 PSV 連上同一個 Wi-Fi。
2. 電腦 IPv4：按「自動偵測」。
3. PSV IPv4：在 VitaShell 按 SELECT 開啟 FTP，可看到 IP。
4. 「儲存連線設定」。
5. 「啟動並測試連線」。

### B. 遠端連線

只需要在電腦安裝 Tailscale，PSV 不需要。

1. [下載 Tailscale](https://tailscale.com/download)，安裝並登入。
2. 回到 VitaTranslate，「偵測登入」。
3. 「儲存連線設定」。
4. 「① 啟用遠端通道」。
5. 若要求批准，「② 開啟批准頁面」，完成批准後再啟用一次。
6. 「③ 測試連線」。


## 5. 安裝到 PSV

將 `VitaTranslate.vpk` 傳到 PSV 安裝。
開啟 **VitaTranslate Manager**。啟用想翻譯的遊戲。
按「套用設定」。
重開遊戲。
![02-manager](docs/screenshots/readme/02-manager.webp)


## 6. 翻譯

遊戲內按「譯」。字幕會直接出現在畫面上。


### 遊戲內操作

| 操作 | 功能 |
| --- | --- |
| 點「譯」 | 擷取畫面並翻譯 |
| 翻譯中再點「譯」 | 取消翻譯 |
| 長按「譯」可拖曳 | 移動按鈕 |
| 點齒輪 | 開啟翻譯設定 |
| 長按字幕框頂部可拖拽 | 移動字幕框 |
| 長按字幕框右下角可調整大小 | 調整字幕框大小 |
| 點字幕框 | 切換字幕頁面（多頁時） |
| 點字幕右上角 × | 關閉字幕 |

### 框選翻譯區域
一開始默認全圖翻譯。
自己框選後會保存位置，之後都擷取同一個位置
![05-psv-screen](docs/screenshots/readme/03-region.png)
![06-psv-screen](docs/screenshots/readme/04-translation.png)

## 7. 之後使用

**不需重新安裝 VPK。**


電腦可以熄屏，App 可以最小化，不能讓電腦休眠。

## 其他
mac擋的話隱私權欲安全性可以強制打開
![截圖 2026-11-28 清晨5.09.25](docs/screenshots/readme/05-macos-security.png)
![截圖 2026-11-28 清晨5.09.52](docs/screenshots/readme/06-macos-security.png)
