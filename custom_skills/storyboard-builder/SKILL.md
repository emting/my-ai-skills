---
name: storyboard-builder
description: "腳本已定，要建立分鏡、時間軸及素材需求時使用；不處理事實未確認、只要模型 prompt 或長片選段。候選 v0.1，須明確呼叫，尚未真實任務驗證。"
---
# 分鏡與可渲染時間軸規格 Skill

候選 v0.1.0；主要執行環境：Work。此為 instruction-only 指令，不是已安裝的執行器。

## 觸發與輸入

適用：腳本已定，要建立分鏡、時間軸及素材需求。排除：事實未確認、只要模型 prompt 或長片選段。必填：腳本版本、受眾、片長、畫幅、風格卡、素材清單；可選實際配音。若缺少會改變產出的資料，先列缺口，只完成不依賴該資料的工序。

## 標準執行契約

1. 鎖定事實來源與腳本，有實際配音依其時長，否則標估計。
2. 按敘事節拍寫每鏡旁白、畫面、鏡位、字幕、音效及資產 ID。
3. 沿用五維度規則及角色／場景鎖定。
4. 交付分鏡 JSON、缺件、風險及驗收條件。

## 輸出契約

storyboard.json（shot_id,start_ms,end_ms,voice_ref,visual_asset_ids,caption,camera,transition,review_status），分鏡表；無配音不宣稱精準同步。

完成條件：時間軸無未說明空隙重疊，鏡頭可追溯腳本與資產。

跨 Agent 交接採 `schemas/media-handoff.schema.json`，記錄 project_id、run_id、skill_version、input_refs、outputs、checks、blockers、next_skill。未完成或未知不可偽稱通過；只引用存在且可存取的檔案。沒有後續工序略過 next_skill。

## 安全與人工核准

只使用有權處理的資料；原檔不覆寫；未授權不得外送、移除來源浮水印、發布、部署、改權限、付費或自動重試。外部生成須當次可見報價與分階段人工批准，先試件再放量；成本不明即停。生成畫面不得冒稱事實或實測。公開前需人工驗收。

## 停止條件

來源矛盾或片長不足先回報；未批准腳本不進付費製作。

## 關聯技能

`visual-style-analyzer`, `asset-generator`, `video-renderer`, `veo-short-video-prompt-engineer`。已指定單一工序時不載入全部技能；同一工作區可直接續做時不額外建立交接。既有角色、費用及發布限制優先。

## 範例與驗證

示意（非真實認可案例）：先依已查核腳本規劃教學片，配音未到標估計時序。

未經實跑與人工驗收，不得標記正式驗證。紀錄平台、版本、輸入、輸出、證據、失敗與修正。

## 來源追蹤

original / 0.1.0；由共用影音與美術工作流候選規格改寫為公開可重用版本，未包含私有工作區網址或個人素材。
