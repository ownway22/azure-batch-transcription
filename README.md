# 🎙️ Azure 批次語音轉文字 (Batch Transcription)

歡迎來到 **Azure Batch Transcription** 範例專案！這是一個使用 Python 呼叫 **Azure AI Speech Service** 進行「批次語音轉文字」的教學範例程式。🚀

這個專案示範了如何透過 REST API 提交轉譯工作、等待處理完成，並將結果整理成易讀的文字檔。特別適合用來處理長錄音檔，並支援 **語者辨識 (Diarization)** 功能，可以區分不同的說話者。🗣️

---

## 📂 專案結構 (Project Structure)

```text
azure-batch-transcription/
├── main.py                 # 核心程式碼 (包含 API 呼叫、狀態檢查、下載與後處理邏輯) 🐍
├── .env                    # 環境變數設定檔 (存放 API Key 和 Region，需自行建立) ⚙️
├── .env.example            # 環境變數範例檔 (設定檔模板) 📋
├── .gitignore              # Git 忽略設定 (避免將機密資訊上傳) 🔒
├── pyproject.toml          # Python 專案依賴設定 (由 uv 套件管理器使用) 📦
├── README.md               # 你現在看到的這份說明文件 📖
└── transcription_output/   # [自動產生] 存放轉譯結果的資料夾 📁
```

> 💡 **提示**: 執行程式後，會自動產生 `transcription_output/` 資料夾來存放轉譯結果。

---

## 🛠️ 前置準備 (Prerequisites)

在開始之前，請確保你的電腦已經安裝了以下工具：

1. **Python 3.10 或以上版本**: [下載 Python](https://www.python.org/downloads/) 🐍
2. **uv (推薦)**: 一個超快的 Python 套件管理工具。
    * 安裝方式 (Windows PowerShell):

        ```powershell
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        ```

    * 安裝方式 (macOS / Linux):

        ```bash
        curl -LsSf https://astral.sh/uv/install.sh | sh
        ```

3. **Azure 帳號**: 你需要有一個有效的 Azure 訂閱。若還沒有，可以到 [Azure 官網](https://azure.microsoft.com/zh-tw/free/) 申請免費帳號。☁️

---

## 🚀 快速開始 (Quick Start)

### 1. 建立 Azure Speech Service 資源 🔑

1. 前往 [Azure Portal](https://portal.azure.com/)。
2. 點選「建立資源」，搜尋「**語音 (Speech)**」。
3. 建立一個「語音服務」資源。
4. 建立完成後，進入資源頁面，從「金鑰與端點」記下：
    * **金鑰 1 (Key 1)**
    * **區域 (Location/Region)** (例如 `eastus`, `japaneast`)

### 2. 下載專案 📥

```bash
git clone https://github.com/ownway22/azure-batch-transcription
cd azure-batch-transcription
```

### 3. 設定環境變數 (.env) ⚙️

複製範例檔並重新命名為 `.env`：

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

然後用文字編輯器開啟 `.env`，填入你的 Azure 資訊：

```ini
SPEECH_KEY=你的_Azure_Speech_Key_貼在這裡
SPEECH_REGION=你的_Service_Region (例如 eastus)
API_VERSION=2024-11-15
```

> ⚠️ **注意**: `.env` 檔案包含機密資訊，已被 `.gitignore` 排除，不會被上傳到 GitHub。請妥善保管！🔒

### 4. 安裝依賴套件 📦

我們建議使用 `uv` 來管理環境，因為它非常快！⚡

**使用 uv (推薦):**

```powershell
uv sync
```

**使用傳統 pip:**

```powershell
pip install requests python-dotenv
```

### 5. 準備音檔 🎵

在 `main.py` 中找到 `contentUrls` 的設定，將其換成你想要轉譯的音檔網址。
音檔必須是 **公開可存取的 URL**，例如存放在 Azure Blob Storage 並設定公開存取。

```python
"contentUrls": [
    "https://你的儲存空間.blob.core.windows.net/容器名稱/你的音檔.mp3"
],
```

> 💡 **提示**: 目前支援的音檔格式包含 MP3、WAV、OGG 等。建議避免使用 MP4 影片檔，可能會有相容性問題。

### 6. 執行程式 ▶️

```powershell
uv run main.py
# 或 python main.py
```

### 7. 查看結果 📄

程式執行時會即時顯示進度與耗時。當看到 `🎉 轉譯成功！` 後，請到 `transcription_output/` 資料夾查看結果。

輸出的文字檔 (`.txt`) 內容格式如下：

```text
[00:00:00.470 - 00:00:07.630] Speaker 1: 大家好，歡迎參加今天的會議。
[00:00:08.100 - 00:00:12.500] Speaker 2: 謝謝，我們開始吧。
```

---

## 💡 功能亮點 (Features)

| 功能 | 說明 |
|------|------|
| 🔄 **自動化流程** | 一鍵完成「提交 → 等待 → 下載 → 整理」的所有步驟 |
| 🗣️ **語者辨識 (Diarization)** | 程式已設定 `diarizationEnabled=True`，可辨識 1-8 位說話者 |
| 🇹🇼 **繁體中文支援** | `locale` 設定為 `zh-TW`，專為台灣繁體中文優化 |
| 📝 **格式化輸出** | 自動將 Azure 回傳的複雜 JSON 轉換為包含時間戳記的對話紀錄 |
| ⏱️ **執行時間統計** | 程式結束時會顯示總共花費的時間 |

---

## 💡 注意事項 (Notes)

* **費用提醒**: 使用 Azure Speech Service 進行轉譯會產生費用，請留意你的使用量。💰
* **音檔格式**: 建議使用 MP3、WAV 格式，避免使用 MP4 影片檔。🎵
* **轉譯時間**: 通常約為音檔長度的 **25%-50%** 時間，實際速度取決於 Azure 伺服器負載。⏱️

---

## ❓ 常見問題 (FAQ)

**Q1: 為什麼程式顯示 "The audio format is invalid"？**

> **A:** Azure Batch Transcription 對影片檔 (如 MP4) 的支援度較不穩定。建議使用轉檔工具 (例如 [FFmpeg](https://ffmpeg.org/) 或線上轉檔網站) 將影片轉為 **MP3** 或 **WAV** 格式後再上傳轉譯。

**Q2: 可以轉譯私人的音檔嗎？**

> **A:** 可以！只要產生一個 **SAS URL** (共用存取簽章) 給 Azure Blob Storage 中的檔案，就可以讓 Azure Speech Service 存取你的私人檔案。🔑

**Q3: 語者辨識的準確度如何？**

> **A:** 在語音清晰、背景噪音低的情況下，辨識效果相當不錯。但如果說話者聲音相似或同時發言，準確度可能會下降。

---

## 📚 參考文件 (References)

* [Batch Transcription 概觀](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/batch-transcription) - 服務架構與使用情境
* [Batch Transcription API 請求設定](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/batch-transcription-create?pivots=rest-api#request-configuration-options) - API 參數詳細說明
* [Speech to Text REST API v3.2 (Preview) - Models](https://learn.microsoft.com/en-us/rest/api/speechtotext/models?view=rest-speechtotext-v3.2-preview.2) - 語音轉文字模型 API 文件
* [Azure Speech Service 定價](https://azure.microsoft.com/zh-tw/pricing/details/cognitive-services/speech-services/) - 費用計算方式
* [uv - Python package manager](https://github.com/astral-sh/uv) - 超快的套件管理工具

---

Happy Coding! 🎉 如果有任何問題，歡迎隨時發問！
