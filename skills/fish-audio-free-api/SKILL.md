---
name: fish-audio-free-api
description: Preview and generate Fish Audio speech with the s3-pro-free developer tier for 四季夏目 (Natsume) and 明月栞那 (Kanna), including two-voice dialogue and emotion direction in Taiwanese Mandarin, Japanese, and English.
---

# Fish Audio 免費 API 角色語音

從本 skill 目錄用 Python 3.8 以上執行 `scripts/speak.py`。先用[情緒導演指南](references/emotion-direction.md)選擇表演方式，將簡短的方括號提示放在台詞裡，保留使用者指定的台詞。依角色 ID 選角。

| 角色 | `--voice` | Fish Audio `reference_id` | 對話索引 |
| --- | --- | --- | --- |
| 四季夏目（四季ナツメ） | `natsume` | `23d37feb258f4235a2282e8bd280cf4d` | `<\|speaker:0\|>` |
| 明月栞那 | `kanna` | `837b4699a18b41e49d0418c26e406893` | `<\|speaker:1\|>` |

## 離線預覽

預設只印出方法、網址、公開標頭與 JSON 內容。預覽會顯示台詞，請選擇適合顯示的內容。可用 `--text`、UTF-8 的 `--text-file FILE` 或 `--text-file -`（標準輸入）。單語稿可用 `--lang zh-TW`、`--lang ja` 或 `--lang en` 輔助文字正規化。混語稿保留預設 `auto`。

```bash
python3 scripts/speak.py --voice kanna --lang zh-TW \
  --text '[worried] 你有沒有受傷？ [relieved] 沒事就好。'

python3 scripts/speak.py --voice natsume --lang ja \
  --text '[embarrassed] べ、別に待ってたわけじゃないから。'

python3 scripts/speak.py --dialogue --lang zh-TW --text-file - <<'TEXT'
<|speaker:0|>[slightly embarrassed] 你也太晚了吧。 [break] 走吧。
<|speaker:1|>[soft tone] 好。 [chuckling] 謝謝你等我。
TEXT
```

`--dialogue` 按固定順序送出兩個 `reference_id`（夏目、明月）。每輪台詞以對應的索引起頭，整份稿須包含兩角，任一角皆可先開口。單人請求使用一個字串 `reference_id`，`model` 則是固定的 HTTP 標頭。

## 送出與儲存

1. 先確認 Fish Audio 仍將 `s3-pro-free` 列為 $0，並確認本次用途符合測試、原型或開發的合理使用條件。確認使用者允許將預覽的台詞送給 Fish Audio。免費方案不支援 `latency: "low"`，也沒有企業方案的首音延遲、資料處理協議與零資料留存保證。 [S3 Pro 免費方案](https://docs.fish.audio/developer-guide/models-pricing/models/s3-pro.md#free-tier-s3-pro-free) · [計費與速率限制](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits.md)
2. 從環境變數 `FISH_API_KEY` 讀取 Fish Audio API 金鑰。送出前請在環境中設定金鑰，避免將金鑰寫入指令或檔案。
3. 確認後加上 `--send --confirm-free-terms`，並用 `-o` 指定既有目錄中的新 `.wav` 檔。每次正式送出前，腳本以公開 HTTPS GET 核對 OpenAPI 的 `POST /v1/tts` 標頭列舉仍含確切的 `s3-pro-free`，以及 TTS 價格表中該 ID 只有一列、明列為 $0。文件 GET 不含金鑰或台詞。任一文件無法讀取、格式變動致無法判讀或證據有歧義，立即停止。這項檢查以當次官方文件為準，實際計費仍取決於送出時服務端的行為。 [OpenAPI](https://docs.fish.audio/api-reference/openapi.json) · [TTS 價格表](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits.md#text-to-speech-tts-models)
4. 通過檢查後，腳本固定以 `model: s3-pro-free`、`latency: "balanced"` 向 `api.fish.audio` 的 `/v1/tts` 送出一次 HTTPS POST。收到可讀且含音訊幀的 WAV 才發布檔案，既有檔案與符號連結不會被覆寫。 [TTS API 規格](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech.md)

```bash
python3 scripts/speak.py --voice natsume --lang ja --text-file line-ja.txt \
  --send --confirm-free-terms -o natsume-ja.wav
```

For Fish Audio’s 44-byte mono 44.1 kHz PCM16 header with RIFF size `0xffffff24` and data size `0xffffff00`, the CLI fills in the two lengths after the download completes. It preserves the samples and rejects short transfers, incomplete frames and inconsistent declared lengths. If validation fails, no output file is published.

HTTP 錯誤只顯示狀態碼，發生重新導向、限流或其他失敗時即停止。遇到 `401`／`403`，請由操作者確認金鑰與語音權限。遇到 `402`／`429`，先複查免費條款與用量。文件範例皆可離線預覽，兩角存取權、口音和演出效果仍待實際試聽。 [疑難排解](references/emotion-direction.md#疑難排解)
