# Fish Audio S3 Pro 情緒導演指南

適用於 `s3-pro-free` 的 `text`。下列詞表依官方情緒文件整理。S3 Pro 接受同一套方括號提示，並支援七種局部成對標籤。這裡的台詞是導演稿範例，兩角的音色、情緒強度、口音與音效都待試聽。 [官方情緒控制](https://docs.fish.audio/developer-guide/core-features/emotions.md) · [S3 Pro 控制方式](https://docs.fish.audio/developer-guide/models-pricing/models/s3-pro.md#control)

## 寫提示與安排位置

- **句首定主情緒。** 先判斷說話者當下的目的，例如確認對方是否安全。在該句前放 `[worried]`。使用者指定的情緒優先，場景與他人的台詞只用來理解前因後果。
- **在變化處補方向。** 句中可以放 `[warm and happy]` 或 `[voice softens as she realizes they are safe]`。方括號是自然語言指示，將重點寫成一個可聽出的動作，例如聲音放低、語尾上揚或放慢速度。以簡短英文提示搭配原語台詞作為起點。
- **一句先試一個主情緒。** 同時存在的情緒與語氣可以用 `[sad][whispering]`，或用 `[slightly embarrassed, trying to sound composed]` 合寫。先只加一個輔助提示。官方建議每句至多三種情緒，短句疊太多容易聽不出重點。
- **用文字調強度。** `[slightly sad]`、`[sad]`、`[deeply sad]` 可以當作同稿的三個版本。`[very excited]` 或 `[extremely angry]` 也可用來描述較強的演出。強度是表演指示，幅度須靠聽感確認。
- **用分句做轉折。** `[worried] 你有沒有受傷？ [break] [relieved] 沒事就好。` 在新情緒開始的分句重新下提示。`[relieved]` 是自由指示。單純的標點與換句也可以提供停頓，先用它們建立自然節奏。
- **在想聽到聲音的位置放音效。** `[chuckling]` 可放台詞前或兩個片語之間。需要自然發聲時可加「呵」、「ふふ」或 “Ha ha”。`[break]`、`[long-break]` 表達相對長短，精確毫秒數須在後製處理。
- **局部指示用閉合標籤。** 只包目標詞句，在同一個話輪內關閉。需要突出一句時可在句首加提示，並用一組成對標籤控制重點。每個話輪以說話者索引起頭，接該輪提示和台詞。

使用 S3 的 `[happy]`、`[break]`。S1 用圓括號的舊情緒寫法，以及細部控制頁列出的 V1.6 圓括號效果，都應改用 S3 方括號提示。［全形括號］可改成 ASCII 半形。 [官方舊版語法](https://docs.fish.audio/developer-guide/core-features/emotions.md#s1-legacy-syntax) · [S1 遷移指南](https://docs.fish.audio/developer-guide/models-pricing/migrate-from-s1.md) · [細部控制](https://docs.fish.audio/developer-guide/core-features/fine-grained-control.md)

## 基本情緒（24）

| 提示 | 聽感與使用時機 |
| --- | --- |
| `[happy]` | 愉快明亮。打招呼或分享好消息。 |
| `[sad]` | 低落帶哀傷。失落、壞消息或道別。 |
| `[angry]` | 發怒、口氣強硬。對方踩線時的警告。 |
| `[excited]` | 興奮有活力。宣告好消息或慶祝。 |
| `[calm]` | 平穩安定。說明步驟或安撫對方。 |
| `[nervous]` | 緊張不安。試探、道歉或怕說錯話。 |
| `[confident]` | 自信篤定。承諾能處理或介紹熟悉的事。 |
| `[surprised]` | 驚訝、突然受震動。反應出乎意料的發現。 |
| `[satisfied]` | 心滿意足。確認結果合乎期待。 |
| `[delighted]` | 明顯喜悅。收到特別合意的驚喜。 |
| `[scared]` | 害怕。感到威脅或講到恐怖情節。 |
| `[worried]` | 擔心。追問對方的安危或結果。 |
| `[upset]` | 心煩或受傷。糾紛、變故後的失措。 |
| `[frustrated]` | 挫折、惱火。反覆出錯或等候太久。 |
| `[depressed]` | 很低落、近乎無望。適合沉重的獨白。 |
| `[empathetic]` | 理解對方感受。先接住情緒，再回應。 |
| `[embarrassed]` | 尷尬、難為情。被看穿心意或出小糗。 |
| `[disgusted]` | 厭惡、排斥。遇到令人作嘔或反感的事。 |
| `[moved]` | 被感動。意外收到真誠的關懷。 |
| `[proud]` | 驕傲、有成就感。替自己或對方的成果喝采。 |
| `[relaxed]` | 放鬆隨意。熟人閒聊或事情告一段落。 |
| `[grateful]` | 感激。認真道謝，點出對方做過的事。 |
| `[curious]` | 好奇、想弄明白。追問原因或探究新發現。 |
| `[sarcastic]` | 反諷、挖苦。字面讚美帶著調侃。 |

## 進階情緒（25）

| 提示 | 聽感與使用時機 |
| --- | --- |
| `[disdainful]` | 輕蔑、瞧不起。冷淡地駁斥某個提議。 |
| `[unhappy]` | 不高興、不滿。表達對安排或結果的不快。 |
| `[anxious]` | 焦慮難安。迫切等待消息或預想壞結果。 |
| `[hysterical]` | 情緒失控。崩潰、極度驚慌等強烈反應。 |
| `[indifferent]` | 漠不關心。對結果無所謂，語氣平淡。 |
| `[uncertain]` | 拿不定主意。猜測、缺乏把握地發問。 |
| `[doubtful]` | 懷疑、不太相信。質疑某個說法。 |
| `[confused]` | 困惑、摸不著頭緒。請對方再解釋一遍。 |
| `[disappointed]` | 失望。原本有期待，結果落空。 |
| `[regretful]` | 懊悔、惋惜。想到當時應該怎麼做。 |
| `[guilty]` | 內疚、自覺有責。承認是自己造成的。 |
| `[ashamed]` | 深感羞愧。為嚴重的錯誤低聲道歉。 |
| `[jealous]` | 嫉妒、帶怨氣。介意他人得到特別待遇。 |
| `[envious]` | 羨慕、想擁有。欣賞對方擁有的事物，也想有一份。 |
| `[hopeful]` | 抱著希望。提到仍有一點轉機。 |
| `[optimistic]` | 樂觀、看好後續。鼓勵大家相信事情會變好。 |
| `[pessimistic]` | 悲觀、預期不順。提醒情勢可能惡化。 |
| `[nostalgic]` | 懷念往事。提起熟悉的地方或回憶。 |
| `[lonely]` | 孤單、被隔絕。寂靜場景中的自白。 |
| `[bored]` | 無聊、提不起勁。已經聽過太多遍。 |
| `[contemptuous]` | 帶強烈鄙視。直斥令人看不起的行為。 |
| `[sympathetic]` | 同情、慰問。聽到對方遭遇不幸時致意。 |
| `[compassionate]` | 深切關懷。對受苦的人表達關心並提供幫助。 |
| `[determined]` | 下定決心。承諾完成某件事，句尾收得穩。 |
| `[resigned]` | 無奈接受。改變不了結果，只好放手。 |

## 語氣（6）

| 提示 | 聽感與使用時機 |
| --- | --- |
| `[in a hurry tone]` | 匆忙急促。趕著把訊息交代清楚。 |
| `[shouting]` | 提高音量喊話。隔一段距離叫住對方。 |
| `[screaming]` | 尖叫或驚恐大叫。突發驚嚇。 |
| `[whispering]` | 壓低音量悄聲說。怕被旁人聽見。 |
| `[soft tone]` | 輕柔。安撫或靜靜說話。 |
| `[emphasis]` | 強調緊接的字詞。需要準確範圍時以 `<emphasis>…</emphasis>` 包住。 |

## 人聲音效（11）

| 提示 | 聽感與使用時機 |
| --- | --- |
| `[laughing]` | 明顯笑出聲。開懷時可搭配「哈哈」。 |
| `[chuckling]` | 輕笑。忍不住笑了一下，可搭配「呵」。 |
| `[sobbing]` | 啜泣、抽噎。說到一半聲音哽咽。 |
| `[crying loudly]` | 大聲哭泣。情緒潰堤時使用。 |
| `[sighing]` | 嘆氣。鬆一口氣、懊惱或無奈時使用。 |
| `[groaning]` | 呻吟或悶哼。吃力或受挫時可搭配「唉」。 |
| `[panting]` | 喘氣。跑步停下後接著說話。 |
| `[gasping]` | 突然倒抽一口氣。瞬間受驚時用。 |
| `[yawning]` | 打哈欠。睏倦、半醒地開口。 |
| `[snoring]` | 打鼾。睡著的場景中插入。 |
| `[clear throat]` | 清喉嚨。正式開口或掩飾尷尬，可搭配「咳嗯」。 |

## 背景效果與停頓（5）

| 提示 | 聽感與使用時機 |
| --- | --- |
| `[audience laughing]` | 觀眾笑聲。演出或笑點後的觀眾反應。 |
| `[background laughter]` | 背景笑聲。遠處的談笑或畫面外的環境聲。 |
| `[crowd laughing]` | 一群人一起笑。需要人群反應的場景。 |
| `[break]` | 短停頓。猶豫、換氣或一句話的小轉折。 |
| `[long-break]` | 較長停頓。等待回應、情緒沉澱或轉場。 |

## S3 局部成對標籤（7）

| 標籤 | 作用與示例 |
| --- | --- |
| `<whisper>…</whisper>` | 耳語。`<whisper>別讓她聽見。</whisper>` |
| `<emphasis>…</emphasis>` | 突出訊息重點。`請在<emphasis>今天</emphasis>送到。` |
| `<soft>…</soft>` | 放輕力道。`<soft>我在這裡。</soft>` |
| `<fast>…</fast>` | 提高局部語速。`<fast>快，這邊走！</fast>` |
| `<slow>…</slow>` | 放慢局部語速。`<slow>一、二、三。</slow>` |
| `<stress>…</stress>` | 加重指定詞的重音。`我說的是<stress>這一把</stress>。` |
| `<forceful>…</forceful>` | 用更強的力道說詞句。`<forceful>立刻停下！</forceful>` |

官方列出 `<emphasis>` 和 `<stress>`，細微差別以同稿聽感確認。成對標籤保持原拼法，作用範圍內的文字仍經正規化。 [S3 Pro 局部標籤](https://docs.fish.audio/developer-guide/models-pricing/models/s3-pro.md#scoped-tags)

## 兩角三語導演稿

每列可直接作為 `--text`。填同列的 `--voice` 與 `--lang` 即可預覽。

| 角色 | 語言 | 可貼上的台詞 |
| --- | --- | --- |
| 夏目 `natsume` | `zh-TW` | `[slightly embarrassed, trying to sound composed] 才、才不是特地等你的。 [break] [soft tone] 不過，你平安就好。` |
| 夏目 `natsume` | `ja` | `[embarrassed] べ、別に待ってたわけじゃないから。 [break] <soft>でも、無事でよかった。</soft>` |
| 夏目 `natsume` | `en` | `[trying to sound indifferent] I was just about to leave. [break] [quietly relieved] I'm glad you made it.` |
| 明月 `kanna` | `zh-TW` | `[worried] 你有沒有受傷？ [break] [relieved][sighing] <soft>沒事就好。</soft>` |
| 明月 `kanna` | `ja` | `[curious] ねえ、何を隠してるの？ [chuckling] <whisper>私にだけ教えてよ。</whisper>` |
| 明月 `kanna` | `en` | `[playfully curious] What are you hiding? [chuckling] <whisper>You can tell me.</whisper>` |

雙人換話示例。這段由明月先開口，請求的聲音陣列順序仍為夏目、明月。

```text
<|speaker:1|>[curious] まだ帰らないの？
<|speaker:0|>[slightly embarrassed] 別に。 [break] <soft>もう少しだけ、ここにいる。</soft>
<|speaker:1|>[soft tone] じゃあ、私も。
```

## 疑難排解

- **情緒偏弱或太用力。** 保留同角同稿，先用無提示版當對照，再移動一個提示或改一個強度詞。若只想改一小段，縮小成對標籤的範圍再比較。
- **轉折生硬、笑聲擠掉台詞。** 讓不同情緒各有一句或分句，先試標點，再加一處 `[break]`。環境音與停頓的長度若要對齊畫面，可在後製調整。
- **指示被唸出來或有漏字。** 檢查半形方括號、局部標籤的閉合、每輪的索引。先用純台詞減少 Markdown 干擾，尤其相對連結的方括號會被解讀成提示。過短、全標點或只含控制標記的稿可能得到沒有語音的 WAV。 [S3 Pro Markdown 與保留標記](https://docs.fish.audio/developer-guide/models-pricing/models/s3-pro.md#markdown-cleanup)
- **專名或數字讀錯。** `--lang zh-TW` 在 S3 正規化走華語規則，臺灣口音須實聽。只有漢字的日文指定 `--lang ja`，避免按中文正規化。混語稿省略 `language`（預設 `auto`）。先用假名或完整念法改寫短詞，必要時用 `<|phoneme_start|>…<|phoneme_end|>`，英文使用 CMU Arpabet，華語用帶聲調數字的拼音，日語用 OpenJTalk 羅馬字及音高標記。 [語言欄位](https://docs.fish.audio/features/text-to-speech.md#language) · [英文音素](https://docs.fish.audio/developer-guide/core-features/fine-grained-control/english.md) · [華語音素](https://docs.fish.audio/developer-guide/core-features/fine-grained-control/chinese.md) · [日語音素](https://docs.fish.audio/developer-guide/core-features/fine-grained-control/japanese.md)
- **聲音錯置。** 先在預覽核對 `reference_id`。對話固定 `0` 夏目、`1` 明月，每輪都要標示。兩角的存取權與實際聲線須在獲准的試聽回合確認。
- **API 失敗。** 記下狀態碼即可。`3xx` 停止，`401`／`403` 複查授權，`402`／`429` 複查免費方案與用量，`5xx` 等待操作者決定是否另行發送。成功回覆卻無法產出 WAV 時，先核對台詞內是否有應朗讀的文字，再檢查輸出目錄及錯誤摘要。 [TTS 端點](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech.md) · [計費與速率限制](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits.md)
