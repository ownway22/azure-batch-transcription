import os
import requests
import json
import time
import datetime
from dotenv import load_dotenv

# 載入 .env 檔案中的環境變數 (就像是讀取設定檔一樣)
load_dotenv()

def create_batch_transcription():
    """
    這個函式負責建立一個批次轉譯工作，並等待它完成。
    """
    
    # 1. 從環境變數取得設定 (金鑰、區域、API版本)
    # 這些資訊是連線到 Azure 服務的通行證
    subscription_key = os.getenv("SPEECH_KEY")
    service_region = os.getenv("SPEECH_REGION")
    api_version = os.getenv("API_VERSION")

    # 檢查是否有漏填設定，如果有就提醒使用者
    if not subscription_key or not service_region or not api_version:
        print("❌ 錯誤: 請檢查 .env 檔案，確認 SPEECH_KEY, SPEECH_REGION, 和 API_VERSION 都已設定。")
        return

    # 2. 準備 API 的網址 (Endpoint)
    # 這是我們要發送請求的目標地址
    url = f"https://{service_region}.api.cognitive.microsoft.com/speechtotext/transcriptions:submit?api-version={api_version}"

    # 3. 設定 HTTP 請求標頭 (Headers)
    # 這裡告訴 Azure 我們是誰 (Key) 以及我們要傳送什麼格式的資料 (JSON)
    headers = {
        "Ocp-Apim-Subscription-Key": subscription_key,
        "Content-Type": "application/json"
    }

    # 4. 準備請求內容 (Payload)
    # 這裡設定我們要轉譯哪些音檔，以及使用什麼語言
    # contentUrls: 音檔的網址 (必須是公開的，或是 Azure Blob SAS URL)
    payload = {
        "contentUrls": [
            "https://storage0fkl0eastus.blob.core.windows.net/audio-and-video/sample-vidio.mp3"
        ],
        "locale": "zh-TW",  # 設定音檔的語言為台灣的繁體中文
        "displayName": "My Python Batch Transcription", # 給這個工作取個名字
        "model": None, # 設為 None 代表使用 Azure 預設的模型
        "properties": {
            "wordLevelTimestampsEnabled": True, # 是否要紀錄每個字的詳細時間點
            "diarizationEnabled": True, # 開啟語者辨識
            "diarization": {
                "speakers": {
                    "minCount": 2,
                    "maxCount": 8
                }
            },
            "timeToLiveHours": 12, # 轉譯結果在伺服器上保留多久 (小時)
        }
    }

    print(f"🚀 正在提交轉譯工作到: {url}")
    # 印出我們要傳送的資料，方便檢查
    # print(f"📦 請求內容 (Payload): {json.dumps(payload, indent=2)}") 

    try:
        # 5. 發送 POST 請求到 Azure (就像寄信出去一樣)
        start_time = time.time()
        response = requests.post(url, headers=headers, json=payload)

        # 6. 檢查是否寄送成功
        # HTTP 狀態碼 200 或 201 代表成功
        if response.status_code == 200 or response.status_code == 201:
            print("\n✅ 成功！轉譯工作已建立。")
            response_data = response.json()
            
            # 從回應中取得工作的 ID 和查詢狀態的網址
            # self 欄位通常就是查詢狀態的網址
            status_url = response_data.get('self')
            job_id = status_url.split('/')[-1].split('?')[0]
            
            print("\n------------------------------------------------")
            print(f"🆔 工作 ID: {job_id}")
            print(f"📊 初始狀態: {response_data.get('status')}")
            print(f"🔗 查詢連結: {status_url}")
            
            # 7. 開始輪詢 (Polling) 狀態，直到工作完成
            # 因為轉譯需要時間，我們每隔一段時間去問一次 "好了沒？"
            while True:
                print("\n⏳ 等待 10 秒鐘...")
                time.sleep(10) # 暫停程式 10 秒，避免太頻繁騷擾伺服器
                
                # 發送 GET 請求去檢查狀態
                status_response = requests.get(status_url, headers=headers)
                
                if status_response.status_code != 200:
                    print(f"❌ 檢查狀態時發生錯誤: {status_response.status_code}")
                    print(status_response.text)
                    break
                
                status_data = status_response.json()
                status = status_data.get('status')
                print(f"🔄 目前狀態: {status}")
                
                # 如果狀態是 Succeeded (成功) 或 Failed (失敗)，就停止等待
                if status == "Succeeded":
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    minutes, seconds = divmod(elapsed_time, 60)
                    print(f"🎉 轉譯成功！(耗時: {int(minutes)} 分 {int(seconds)} 秒)")
                    
                    # 取得結果檔案的連結列表
                    files_url = status_data.get('links', {}).get('files')
                    if files_url:
                        get_transcription_results(files_url, headers)
                    break
                
                elif status == "Failed":
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    minutes, seconds = divmod(elapsed_time, 60)
                    print(f"❌ 轉譯失敗。(耗時: {int(minutes)} 分 {int(seconds)} 秒)")
                    print(json.dumps(status_data, indent=2)) # 印出失敗原因
                    break
                
                # 如果狀態是 Running (執行中) 或 NotStarted (未開始)，就繼續迴圈等待
                
        else:
            # 如果建立工作失敗 (例如 Key 錯誤或參數錯誤)
            print(f"\n❌ 建立工作失敗，錯誤代碼: {response.status_code}")
            print(response.text)

    except Exception as e:
        # 捕捉其他預期外的錯誤 (例如網路斷線)
        print(f"\n❌ 發生未預期的錯誤: {e}")

def get_transcription_results(files_url, headers):
    """
    這個函式負責下載並儲存轉譯結果。
    """
    print(f"\n📥 正在取得結果檔案列表: {files_url}")
    
    # 取得檔案列表
    response = requests.get(files_url, headers=headers)
    
    if response.status_code != 200:
        print(f"❌ 取得檔案列表失敗: {response.status_code}")
        print(response.text)
        return

    files_data = response.json()
    
    # 建立一個資料夾來放結果，如果不存在就建立它
    output_dir = "transcription_output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # 遍歷所有檔案，尋找轉譯結果 (kind 為 Transcription)
    for file_info in files_data.get('values', []):
        if file_info.get('kind') == 'Transcription':
            content_url = file_info.get('links', {}).get('contentUrl')
            
            print(f"⬇️ 正在下載並處理轉譯檔案...")
            
            # 下載實際的轉譯內容 JSON
            content_response = requests.get(content_url)
            if content_response.status_code == 200:
                content_data = content_response.json()
                
                # --- 後處理邏輯 ---
                
                # 1. 決定檔案名稱: 來源檔名(去副檔名) + 底線 + 時間戳記 + _azure
                source_url = content_data.get('source', '')
                if source_url:
                    # 去掉 URL 參數 (如 SAS token) 並取得檔名
                    clean_url = source_url.split('?')[0]
                    filename_with_ext = os.path.basename(clean_url)
                    filename_base = os.path.splitext(filename_with_ext)[0]
                else:
                    filename_base = "unknown_source"

                timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                new_filename = f"{filename_base}_{timestamp}_azure.txt"
                output_path = os.path.join(output_dir, new_filename)

                # 2. 整理內容 (說話者、內容、起迄時間)
                formatted_lines = []
                
                # 輔助函式：將 Ticks 轉換為 HH:MM:SS.mmm
                def ticks_to_time_string(ticks):
                    seconds = ticks / 10000000
                    m, s = divmod(seconds, 60)
                    h, m = divmod(m, 60)
                    return f"{int(h):02}:{int(m):02}:{s:06.3f}"

                for phrase in content_data.get('recognizedPhrases', []):
                    offset_ticks = phrase.get('offsetInTicks', 0)
                    duration_ticks = phrase.get('durationInTicks', 0)
                    
                    start_time = ticks_to_time_string(offset_ticks)
                    end_time = ticks_to_time_string(offset_ticks + duration_ticks)
                    
                    # 取得說話者 (若無 speaker 則顯示 Channel)
                    speaker = phrase.get('speaker', str(phrase.get('channel', 'Unknown')))
                    
                    # 取得文字 (nBest 第一筆)
                    text = phrase.get('nBest', [{}])[0].get('display', '')
                    
                    # 格式: "[時間起  - 時間訖] 說話者: 說話內容"
                    line = f"[{start_time} - {end_time}] {speaker}: {text}"
                    formatted_lines.append(line)

                # 3. 儲存檔案
                with open(output_path, 'w', encoding='utf-8') as f:
                    for line in formatted_lines:
                        f.write(line + "\n")
                
                print(f"💾 已儲存整理後的檔案至: {output_path}")
                
                # 顯示前幾筆資料供確認
                print("📝 整理後的內容預覽 (前 3 筆):")
                for line in formatted_lines[:3]:
                    print(line)
                print(f"ℹ️ 總共 {len(formatted_lines)} 筆對話紀錄")

            else:
                print(f"❌ 下載內容失敗: {content_response.status_code}")

if __name__ == "__main__":
    # 這是程式的進入點
    create_batch_transcription()
