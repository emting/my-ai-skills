---
name: video-analyzer
description: "分析有權存取的影片、音軌、鏡頭及時間碼時使用；不處理只有逐字稿摘要或剪輯選段。候選 v0.2，須明確呼叫，尚未真實任務驗證。"
---
# 影片技術拆解與時間碼證據 Skill

候選 v0.2.0；主要執行環境：Codex。此為 instruction-only 指令，不是已安裝的執行器。

## 觸發與輸入

適用：分析有權存取的影片、音軌、鏡頭及時間碼。排除：只有逐字稿摘要或剪輯選段。必填：影片檔或合法可取來源、分析目的、範圍。若缺少會改變產出的資料，先列缺口，只完成不依賴該資料的工序。

## 標準執行契約

1. FFprobe 讀取容器、時基、旋轉與串流；記錄來源。
2. FFmpeg 依場景切換與固定間隔擷取影格，保留 PTS；VFR 不以固定 FPS 換算。
3. 分離音軌；ASR 可用才輸出時間碼逐字稿，標未知說話者與不確定字詞。
4. 產出 contact sheet、鏡頭索引與抽樣限制，交給風格分析或剪輯前製。

## 輸出契約

media-info.json、shots.csv（shot_id,start_ms,end_ms,frame_path,confidence）、影格索引；有音軌且 ASR 可用才交 transcript.srt。

以 FFprobe 量測來源時長，四捨五入至毫秒，將 duration_ms、asset_id、path、version 寫入素材清單。剪輯端用 source_asset_id 和來源檔時間碼選取區間。

完成條件：已報告鏡頭有證據、時間碼在片長內，未覆蓋區間明列。

跨 Agent 交接採 `schemas/media-handoff.schema.json`，記錄 project_id、run_id、skill_version、input_refs、outputs、checks、blockers、next_skill。未完成或未知不可偽稱通過；只引用存在且可存取的檔案。沒有後續工序略過 next_skill。

## 安全與人工核准

只使用有權處理的資料；原檔不覆寫；未授權不得外送、移除來源浮水印、發布、部署、改權限、付費或自動重試。外部生成須當次可見報價與分階段人工批准，先試件再放量；成本不明即停。生成畫面不得冒稱事實或實測。公開前需人工驗收。

## 停止條件

無法存取媒體就停止；沒有 ASR 不捏造對白。抽幀不能代表完整播放。

## 關聯技能

`visual-style-analyzer`, `podcast-clipper`, `video-editing-preproduction-script-cuts`。已指定單一工序時不載入全部技能；同一工作區可直接續做時不額外建立交接。既有角色、費用及發布限制優先。

## 範例與驗證

示意（非真實認可案例）：只有影片網址且無下載權限，回傳 blocked 而不是虛構影格。

未經實跑與人工驗收，不得標記正式驗證。紀錄平台、版本、輸入、輸出、證據、失敗與修正。

## 來源追蹤

original / 0.2.0；由共用影音與美術工作流候選規格改寫為公開可重用版本，未包含私有工作區網址或個人素材。
