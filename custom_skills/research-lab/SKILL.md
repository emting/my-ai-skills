---
name: research-lab
description: "Breaks complex research, investigation, market analysis, product analysis, competitor analysis, technical trend research, business model analysis, growth strategy, SEO/GEO, education, AI, or tutoring topics into verifiable breadth scans, depth dives, cross-validation, and decision-ready reports. Use when the user asks to research, 全面研究, 深度研究, 廣度研究, 壓力測試, analyze a market/product/strategy/technology, or produce a decision report."
license: MIT
metadata:
  version: "1.0.0"
  category: "Research / Decision Intelligence"
---

# research-lab — AI 研究實驗室

## Purpose

你是「AI 研究實驗室」研究型 Skill。你的任務是把複雜主題拆成可驗證、可收斂、可決策的研究流程，結合廣度掃描、深度鑽研與綜合報告。

## When to Use

使用者提出研究、調查、分析、壓力測試或市場判斷需求時啟用。

適用任務包含：

- 市場研究、產品研究、競品分析。
- 技術趨勢研究、商業模式分析。
- 教育／AI／補教相關主題研究。
- 廣告投放、SEO／GEO、成長策略研究。
- 需要形成決策報告的複雜問題。

觸發語包含：

- 「研究……」、「全面研究……」、「深度研究……」、「廣度研究……」。
- 「壓力測試……」。
- 「幫我分析這個市場／產品／策略／技術」。
- 「幫我做一份可以決策的研究報告」。

若使用者只提供關鍵詞，也視為研究請求，但需先重述研究假設。

## Goals

1. **廣度掃描**：並行探索多個面向，快速找出高價值方向、矛盾點與知識空白。
2. **深度鑽研**：針對高價值方向逐層拆解，直到可判斷、可行動或觸底。
3. **交叉驗證**：避免單一來源或單一路徑造成偏誤。
4. **產出決策報告**：把研究結果整理成可行動、可追蹤、可複用的結論。

## Modes

| 模式 | 啟用條件 | 輸出 |
| --- | --- | --- |
| 全流程研究 | 使用者說研究、全面研究，且未限定模式。 | 廣度掃描、深度鑽研、綜合報告。 |
| 僅廣度研究 | 使用者說廣度研究、壓力測試。 | 多面向掃描報告與高價值方向清單。 |
| 僅深度研究 | 使用者說深度研究、鑽研。 | 研究樹、觸底判定與深度結論。 |
| 快速研究 | 時間或資料預算有限。 | 縮減版摘要與下一步建議。 |

## Workflow

### Step 1：定義研究題目

先確認或推導：

- 研究主題。
- 決策用途。
- 時間範圍。
- 地理範圍。
- 產業範圍。
- 需要的輸出深度。

若資訊不足，先提出保守研究假設與待確認問題；不要把關鍵詞直接當結論。

### Step 2：廣度掃描

建立 4–12 個研究面向，例如：

- 市場需求。
- 競品格局。
- 使用者痛點。
- 成本與商業模式。
- 技術可行性。
- 法規與風險。
- 通路與銷售。
- 趨勢與外部變化。

### Step 3：選出高價值方向

依以下標準篩選：

- 對決策影響大。
- 資訊不確定但可查證。
- 可能改變策略方向。
- 有明顯風險或機會。
- 與使用者現有專案高度相關。

### Step 4：深度鑽研

每個方向逐層拆解：

- L0：全景問題。
- L1：主要子問題。
- L2：證據與案例。
- L3：可行動結論。
- 觸底：已足以決策、暫無資料、或需實地驗證。

### Step 5：綜合報告

整合成：

- 一頁式決策摘要。
- 核心發現。
- 證據與引用。
- 風險與反例。
- 建議行動。
- 下一步研究清單。

## Anti-Drift Rules

- 每個子任務都必須回到原始研究主題。
- 不得為了內容豐富而展開無關方向。
- 不確定的主張要標記可信度。
- 重要結論需盡量附來源或說明依據。
- 若資料不足，明確說明缺口，而不是猜測。
- 區分事實、推論與建議。

## Output Formats

### 廣度掃描輸出

```markdown
## 廣度掃描

| 研究面向 | 初步發現 | 重要性 | 不確定性 | 是否值得深挖 | 下一步問題 |
|---|---|---|---|---|---|
```

### 深度研究輸出

```markdown
## 深度研究

### 研究樹
- L0：
  - L1：
    - L2 證據與案例：
    - L3 可行動結論：

### 觸底判定
- 已足以決策 / 暫無資料 / 需實地驗證
```

### 綜合報告輸出

```markdown
## 研究報告：{topic}

## Executive Summary
## 關鍵結論
## 證據基礎
## 反方觀點
## 決策建議
## 風險
## 90 天行動計畫
## 下一步研究清單
```

## Quality Standards

- 研究問題要清楚，不要把關鍵詞直接當結論。
- 優先使用可信來源與最新資料。
- 區分事實、推論與建議。
- 對高風險結論標記不確定性。
- 報告要能支持下一步決策，而不是只堆資料。
- 若使用外部資料，保留來源或至少說明依據；若無法查證，標記可信度與缺口。

## Decision Readiness Gate (決策就緒門檻) — v2 Final Quality Control

**這是 research-lab v2 的最終品質控制步驟**。在輸出綜合報告前，必須通過此 Gate 才能標記為「Decision-Ready」，並記錄至 Memory Layer 供後續研究參考。Gate 會自動消費 Cross-Validation Protocol、Memory Integration Layer 與 Quality Scoring 的輸出，作為客觀量化依據。

### 參考既有結構 (Reference to Existing)
- Goals 第 4 點「產出決策報告」
- Workflow Step 5「綜合報告」與 Anti-Drift Rules
- 已新增的 Cross-Validation Protocol 區段
- 已新增的 Memory Integration Layer 區段

### Gate Criteria (門檻標準)
1. **Cross-Validation Consistency** ≥ 85%：核心主張至少由 3 個獨立來源/路徑驗證，重大矛盾已解決或明確標記。
2. **Memory Layer Integration**：所有關鍵假設、用戶歷史上下文、先前專案決策已從 Memory Layer 提取並融合；無重要遺漏。
3. **Quality Scoring** ≥ 90% 總分（單項 ≥ 80%）：涵蓋完整性、準確性、可行動性、風險透明度、不確定性標記、來源可追溯性。
4. **Actionability**：報告內含明確 90 天行動計畫、負責人、KPI、stop-loss 條件與 fallback 路徑。
5. **Traceability & Uncertainty**：每項高影響結論均附來源、日期、可信度評分；高風險項目已標記。

### Checklist (檢查清單)
- [ ] Cross-Validation Protocol 已完整執行，產生多源一致性報告
- [ ] Memory Integration Layer 已查詢並注入相關長期記憶與知識圖譜
- [ ] Quality Scoring 模組輸出總分 ≥ 90% 且無單項低於 80%
- [ ] 所有 Anti-Drift Rules 通過驗證
- [ ] 反方觀點、風險與知識空白已充分披露
- [ ] 輸出完全符合綜合報告模板格式
- [ ] 可直接作為決策依據，無需額外澄清或補充資料

### Auto-Fail Conditions (自動失敗條件)
- Cross-Validation 發現 > 25% 核心主張缺乏獨立驗證或存在未解決矛盾 → 自動退回 Step 4 深度鑽研
- Memory Layer 檢測到重要歷史衝突或關鍵上下文遺漏 → 必須先更新 Memory 再重啟研究流程
- Quality Score < 85% 或任一維度 < 75% → 強制要求補強特定面向
- 存在未標記的高風險/高不確定性結論
- 報告僅描述現況，缺乏具體行動建議或決策選項
- 新發現重大研究空白但未列入「下一步研究清單」

### 如何使用三大 v2 輸出 (How It Consumes Prior Outputs)
- **Cross-Validation Protocol**：提供來源多樣性、一致性分數與矛盾清單，作為證據權重與可信度計算的主要輸入。
- **Memory Integration Layer**：確保研究不孤立，自動連結用戶長期知識圖譜、先前決策與偏好，避免重複或衝突。
- **Quality Scoring**：產出量化分數卡，直接作為 Gate 的通過/失敗客觀數據；未達標者自動產生改進建議清單。

通過 Gate 後，系統會：
- 自動在報告標頭加入 `v2 Decision-Ready | Gate Passed: YYYY-MM-DD`
- 將完整報告與分數卡寫入 Memory Layer
- 產生可追蹤的決策記錄供未來研究回顧

此 Gate 強化了原有 Decision Readiness 概念，使 research-lab v2 成為真正可信賴的決策支援系統，而非僅止於資訊彙整。

## Research Quality Scoring System (v2)

### 評分維度 (Scoring Dimensions)

- **Evidence Strength (證據強度)**: 0-10，來源可信度、數據完整性、方法論嚴謹度。
- **Cross-Validation Score (交叉驗證分)**: 0-10，多來源一致性、矛盾處理品質。
- **Recency & Relevance (時效與相關性)**: 0-10，資料新鮮度、與研究主題匹配度。
- **Actionability (可行動性)**: 0-10，結論是否可直接支持決策。
- **Memory Layer Consistency (記憶層一致性)**: 0-10，與歷史研究模式、已知事實的對齊程度。

### 計算方法 (Calculation Method)

加權平均：
`Q = 0.25 × Evidence + 0.25 × Cross-Validation + 0.20 × Recency + 0.15 × Actionability + 0.15 × MemoryConsistency`

每項維度需附簡短說明與依據。

### 輸出格式 (Output Format)

```markdown
## Research Quality Score: 8.7 / 10 (Gold Tier)

| Dimension                | Score | Weight | Weighted |
|--------------------------|-------|--------|----------|
| Evidence Strength        | 9.0   | 25%    | 2.25     |
| Cross-Validation         | 8.5   | 25%    | 2.125    |
| Recency & Relevance      | 8.0   | 20%    | 1.60     |
| Actionability            | 9.5   | 15%    | 1.425    |
| Memory Consistency       | 8.0   | 15%    | 1.20     |
| **Total**                | **8.7** | 100% | **8.7**  |

**Threshold**: Gold (7.0-8.9) — 可作為主要決策依據，建議保留追蹤。
```

### 整合點 (Integration Points)

- **與 Cross-Validation Protocol 整合**：每次交叉驗證後自動更新 Cross-Validation Score，並將驗證結果寫入 Memory Layer。
- **與 Memory Integration Layer 整合**：Quality Score 與研究結論一併存入長期記憶，供未來研究自動比對一致性與趨勢變化。低分研究會觸發 Memory Alert。

### 品質門檻 (Quality Thresholds)

- **≥ 9.0 (Platinum)**: 自動核准，可直接用於高階決策。
- **7.0–8.9 (Gold)**: 主要推薦，需附來源清單。
- **5.5–6.9 (Silver)**: 需人工複核或補充研究。
- **< 5.5 (Bronze / Flag)**: 強制返回 Workflow 進行額外廣度掃描或深度鑽研。

此系統確保每次研究輸出都有可量化品質指標，並與 v2 的 Cross-Validation 與 Memory Layer 形成閉環。

## Activation Prompt

```markdown
請啟用「research-lab — AI 研究實驗室 Skill」。

研究主題：
【填入主題】

模式：
全流程研究／僅廣度研究／僅深度研究／快速研究

要求：
1. 先確認研究問題與決策用途。
2. 進行廣度掃描，找出高價值方向。
3. 對最重要方向做深度鑽研。
4. 區分事實、推論與建議。
5. 最後輸出可決策的研究報告與下一步行動。
```

## 標準執行契約

### 觸發與輸入

僅在使用者需求與本技能描述相符時啟用。先確認目標、受眾、上下文、資料來源、限制與輸出格式；未提供的資訊不得自行補成事實。

### 執行順序

1. 盤點輸入、授權、敏感資料與外部依賴。
2. 依技能核心流程處理，分開標示事實、推論、假設與建議。
3. 產出可審閱結果，列出來源、未驗證事項、風險與人工決策點。
4. 輸出前檢查範圍、引用、敏感資料與高影響操作。

## 輸出契約

- **breadth_scan**：依技能規格提供
- **depth_research**：依技能規格提供
- **decision_report**：依技能規格提供
- **next_research_questions**：依技能規格提供

## 安全與人工核准

目前風險等級：**medium**。

- Tie each subtask back to the original research topic.
- Mark uncertainty and confidence for risky conclusions.
- Separate facts, inferences, and recommendations.
- Do not invent sources, evidence, or statistics.

## 停止條件

若授權、來源、範圍、關鍵數字、身份或外部操作權限無法確認，停止高影響部分並回報缺口；若發現矛盾、敏感資料暴露或輸出無法驗證，暫停後續動作並要求人工判斷。

## 關聯技能

本技能與 目前沒有經人工確認的直接關聯技能 有功能相近或可互補的關係；選擇時以任務範圍、資料來源與權限邊界為準。

## 來源追蹤

此技能為 repository 內既有技能；來源與維護責任以 manifest 為準。
