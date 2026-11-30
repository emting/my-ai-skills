---
name: media-qa
description: "客觀驗收實際影片、音訊、GIF 或圖片時使用；不處理內容敘事、品牌、美術或正式發布審核。候選 v0.2，須明確呼叫，尚未真實任務驗證。"
---
# 影音技術與檔案交付驗收 Skill

候選 v0.2.0；主要執行環境：Codex。此為 instruction-only 指令，不是已安裝的執行器。

## 觸發與輸入

適用：客觀驗收實際影片、音訊、GIF 或圖片。排除：內容敘事、品牌、美術或正式發布審核。必填：實檔、規格、manifest、預期時長／串流／畫幅；可選響度。若缺少會改變產出的資料，先列缺口，只完成不依賴該資料的工序。

## 標準執行契約

1. 核對檔案存在且可讀，使用 FFprobe／Pillow 量測尺寸、編碼、時長、音軌、alpha。
2. 實際解碼並查錯誤；字幕時間遞增且不越界；響度按指定目標量測。
3. 擷取片頭中尾與轉場證據，抽樣不代替播放或聽驗。
4. 產出 pass/fail/unknown/not_applicable 與重現資訊。

## 輸出契約

media_qa.json（file,check,expected,actual,status,evidence）；錯誤與命令；不適用項標明。

驗收單段剪輯時，以 qa.subject 核對 project_id、run_id、asset_id 與 version。pass／fail 填入實測 actual 、QA 目錄下的證據檔相對路徑與 evidence_sha256；待測項填 unknown 與 null。交接須保留每項檢查的狀態、證據與 required。執行 validate_media_contracts.py handoff 並帶入 --assets 與 --qa。

完成條件：所有適用必檢項有量測證據且通過才技術放行；另保留內容人審。

跨 Agent 交接採 `schemas/media-handoff.schema.json`，記錄 project_id、run_id、skill_version、input_refs、outputs、checks、blockers、next_skill。未完成或未知不可偽稱通過；只引用存在且可存取的檔案。沒有後續工序略過 next_skill。

## 安全與人工核准

只使用有權處理的資料；原檔不覆寫；未授權不得外送、移除來源浮水印、發布、部署、改權限、付費或自動重試。外部生成須當次可見報價與分階段人工批准，先試件再放量；成本不明即停。生成畫面不得冒稱事實或實測。公開前需人工驗收。

## 停止條件

缺工具、規格或解碼失敗則阻斷或未知；不自動覆寫修復。

## 關聯技能

`video-renderer`, `podcast-clipper`, `sprite-processor`, `gif-animator`, `creative-qa`。已指定單一工序時不載入全部技能；同一工作區可直接續做時不額外建立交接。既有角色、費用及發布限制優先。

## 範例與驗證

示意（非真實認可案例）：字幕超出影片時長即未通過，回渲染工序。

未經實跑與人工驗收，不得標記正式驗證。紀錄平台、版本、輸入、輸出、證據、失敗與修正。

## 來源追蹤

original / 0.2.0；由共用影音與美術工作流候選規格改寫為公開可重用版本，未包含私有工作區網址或個人素材。
