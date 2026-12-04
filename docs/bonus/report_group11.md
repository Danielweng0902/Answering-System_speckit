# 課堂搶答系統：Spec Kit 與 OpenSpec 兩套流程的 AI 使用比較

> **報告草稿（第 11 組）**，交付檔名 `report_group11.pdf`。
> Flow A＝SpecKit 組（本組）與 Flow B＝OpenSpec 組的數據均已入表（2026-12-05）；僅第 5 章問題表右欄待 OpenSpec 組回填。
> 圖表由 `docs/bonus/make_figures.py` 產生，Flow A 數字由 `collect_stats.py` 彙出、Flow B 數字由對方彙整表轉入 `data/flowB_totals.json`（均已驗算）。

## 1. 兩套流程與資料來源

**Flow A：SpecKit（本組）。** 以 Spec Kit 為規格單一來源，流程為釐清（clarify）→ 計畫（plan）→ 任務（tasks）→ 分析（analyze）→ 實作（implement）→ 複查（review）→ 補漏（converge）。角色分工：Claude Opus 5.5 為監督模型（思考、拆工、審 diff、跑測試、驗收），Kimi K3 為實作 worker，GLM-5.3-max 為安全複查 worker。**量得到的工具**：Claude Code（監督 session）與 Codex CLI；**主要開發工具 OpenCode**（worker 對話）存於 SQLite，非 JSONL，`session_stats.py` 無法讀取（補充數據見附錄 C）。

**Flow B：OpenSpec 組。** 採 OpenSpec 規格驅動開發：每個 change 依序經過 **explore（釐清需求）→ propose（提案整理成規格文件）→ apply（依提案產生的 tasks 實作）→ verify（與 Spec／Tasks 比對驗收）→ sync（將 change 的 spec 同步回主 spec）→ archive（封存 change）**；apply 中發現功能需調整時可回到 explore。實作工具**全程使用 Claude Code 與 Codex CLI**（含 codex-auto-review 輔助審查），主力模型 Claude Opus 5.5 與 GPT-6-Luna（搭配少量 Haiku 5.5、Fable 5.2）。（來源：OpenSpec 組 2026-12-05 提供）

**資料範圍與口徑（兩組一致）**

- 使用課程提供之 `session_stats.py` 讀取 Codex／Claude Code 的 JSONL session log；`--idle` 皆為預設 300 秒；兩組都已排除 demo 影片製作紀錄。
- Flow A 共 **13 個 session**（2 Claude Code＋11 Codex CLI），2026-11-10 至 11-27，逐 session 清單見附錄 A。Codex session 以 `session_meta.cwd` 是否為本 repo（或其 worktree）認定；Codex CLI 會將較舊 session 壓縮為 `.jsonl.zst`，已解壓後計入。
- Flow B 共 **27 個 session**（16 Codex＋11 Claude Code），2026-11-14 至 11-28，數據由 OpenSpec 組以 `session_stats.py` 產出後彙整提供（本組已驗算各項加總一致；其 Claude log 因 cost-state 重複問題改以逐筆訊息估算，見附錄 B）。
- 費用為 **API 等值估算**，非帳單金額；估算法與 `cost_estimate_status` 見附錄 B。
- 為避免模型選擇不同造成不公平，費用除原始估值外，另以 **Claude Sonnet 5.5 公開單價**（input \$2／output \$10／cache read \$0.10／cache creation \$2.50，每 MTok；取自 `session_stats.py` 內建價格表）將兩邊 token 統一換算。
- **量測限制（兩組不對稱，解讀時必讀）**：Flow B 的開發全程使用可量測工具（Claude Code／Codex CLI），數字涵蓋全流程；Flow A 的實作 worker（OpenCode＋NCHC 模型）存於 SQLite、非 JSONL，`session_stats.py` 量不到（另有 82 個 session、約 26.6 億 tokens，見附錄 C）。因此「總量」比較對 Flow A 系統性低報，「每小時換算費用」是較可比的指標。

## 2. 流程時間比較

![流程時間比較](figures/fig7-flow-time.png)

| 指標（分鐘） | Flow A：SpecKit | Flow B：OpenSpec |
|---|---:|---:|
| API 回應（api_min） | 250.8 | 315.4 |
| 工具執行（tool_min） | 152.9 | 385.6 |
| 非 AI 占用（active − api − tool） | 48.0（10.6%） | 415.3（37.2%）† |
| 活動時間合計（active_min） | 451.8 | 1,116.3 |

> † Flow B 的 api_min 以逐筆訊息估算（該組註明較官方摘要低估約一半），因此其非 AI 占用相對高估；兩邊的非 AI 不宜直接相比（見第 6 章與附錄 B）。

## 3. Token 使用量比較

![Token 使用比較](figures/fig8-tokens.png)

| Token 類別 | Flow A：SpecKit | Flow B：OpenSpec |
|---|---:|---:|
| 輸入（input） | 2,016,737 | 4,703,508 |
| 輸出（output） | 990,585 | 2,190,417 |
| Cache 讀取（cache read） | 236,568,840 | 829,224,111 |
| Cache 寫入（cache creation） | 5,296,630 | 8,854,961 |
| 合計 | 244,872,792 | 844,972,997 |

> 註 A：兩個 session（`01a1d638`、`01a1d86e`）的 log 缺 token 累計紀錄（工具標 `partial`），Flow A 上表略微低估；其費用仍依逐 response 用量計入第 4 節。
> 註 B：Flow B 的 Codex 端含 11 筆 codex-auto-review session（工具無法定價，費用欄為空），其 token（679,659 input／11,131 output／3,783,424 cache read）已計入上表。

## 4. 費用比較

![費用比較](figures/fig9-cost.png)

| 費用（美元） | Flow A：SpecKit | Flow B：OpenSpec |
|---|---:|---:|
| 輸入 | 22.77 | 0.42 |
| 輸出 | 25.97 | 35.14 |
| Cache 讀取 | 86.74 | 142.64 |
| Cache 寫入 | 36.21 | 72.29 |
| 總計（原始估值） | 171.69 | 250.49 |
| 每小時平均費用（原始估值） | 22.80 | 13.46 |
| 總計（Sonnet 5.5 單價換算） | 50.84 | 136.37 |
| 每小時平均費用（Sonnet 5.5 換算） | 6.75 | 7.33 |

## 5. 問題發現階段比較

> 完整表格與證據（commit／文件行號）見 [`problem-table.md`](problem-table.md)；此處放合併兩組後的最終版。
> 【待 OpenSpec 組回填右欄後併入；左半邊已備妥 13 列共同候選＋22 列本組獨有問題】

## 6. 討論

1. **換算後的每小時費用幾乎相同**：Sonnet 5.5 單價換算後，Flow A 為 \$6.75／active 小時、Flow B 為 \$7.33（相差約 8%）。也就是說，兩條流程在「可量測工具層」的花錢速率其實相當；**總費用的差異（\$50.84 vs \$136.37）主要來自投入的活動時間與 token 總量**（452 vs 1,116 分鐘；2.45 億 vs 8.45 億 tokens），而不是單位效率。

2. **原始估值的每小時費用差異（\$22.80 vs \$13.46）主要來自模型組合**：Flow A 以 Claude Opus 5.5 為主力；Flow B 的 Codex 端用 GPT-6-Luna（16 個 session 合計僅 \$1.83、\$0.30／小時）。這正是本報告同時附上「統一單價換算」的原因——不換算的話，比較的是模型牌價，不是流程。

3. **量測範圍不對稱，總量比較要小心解讀（本報告最重要的caveat）**：Flow B 的開發**全程**都在 Claude Code／Codex CLI 裡，數字涵蓋全流程；Flow A 的實作 worker（OpenCode＋NCHC 模型）不可量測——附錄 C 顯示這層還有 82 個 session、約 26.6 億 tokens（因走自架 API，費用 0）。因此「Flow B 總量是 Flow A 的 2.5～3.4 倍」不能解讀為「SpecKit 流程較省」，只能說「**SpecKit 流程把大部分 token 用量放在 session_stats.py 量不到的 worker 層**」。兩種分工形態（單體 CLI 一條龍 vs 監督＋worker 分層）的用量結構本來就不同。

4. **兩邊的 token 結構都是 cache read 主導**（A：96.6%、B：98.1%）：規格驅動開發會反覆重讀 spec／plan／tasks，長 session＋prompt cache 是兩條流程共同的形態。差別在 Flow A 的 worker 層（NCHC 模型）**沒有 prompt cache**，82 個 session 重送了 25.2 億 input tokens——同一個流程裡，「有 cache 的監督層」與「無 cache 的 worker 層」呈現完全相反的用量畫像。

5. **api_min／非 AI 的估算法不一致，非 AI 占用不能直接比**：Flow B 的 Claude log 有 cost-state 重複累計與摘要缺漏問題，該組改以逐筆訊息估算（並註明 API 時間較官方摘要低估約一半、工具時間略偏高）；Flow A 用工具預設估法。因此 Flow B 的非 AI 占用 37.2% 相對高估、Flow A 的 10.6% 用另一套估法，兩者並列時必須加註（附錄 B）。api_min＋tool_min 本身也是獨立估算（兩邊都有單一 session 超過 active_min 的情形），這是題目定義下已知的量測限制。

6. **工具的定價限制兩組都遇到**：Flow B 有 11 筆 codex-auto-review session 無法自動定價（token 已計入、費用空）；Flow A 也有 2 個 session 缺 token 累計（partial）與 1 個逐 response 合計對不上的 session。統一 Sonnet 5.5 換算恰好把這些缺漏補齊（兩邊都用同一組單價重算），這是換算版的第二個用途。

7. **問題發現階段的分佈**：待問題表右欄回填後補（初步觀察：Flow A 的問題大量在「複查／驗證」階段才發現——資安審計、壓測、人工驗證各抓出一批；這與監督＋worker 分層、以及「實測驗證」關卡的設計有關，B20 為代表案例）。

## 附錄 A：Flow A session 清單

| session | agent | 期間（UTC） | active | api | tool | tokens | 費用 | 備註 |
|---|---|---|---:|---:|---:|---:|---:|---|
| `85881546` | claude | 2026-11-10 → 11-27 | 92.7 | 59.6 | 6.4 | 62,346,722 | $39.18 | |
| `01a1c84e` | codex | 2026-11-11 → 11-26 | 125.5 | 55.9 | 53.5 | 45,271,259 | $53.29 | |
| `f0fbf32f` | claude | 2026-11-11 → 11-17 | 179.1 | 87.2 | 54.4 | 125,044,971 | $54.19 | |
| `01a1d5e6` | codex | 2026-11-13 | 3.3 | 2.8 | 0.6 | 1,643,128 | $2.55 | |
| `01a1d5e9` | codex | 2026-11-13 | 2.6 | 1.8 | 0.7 | 662,234 | $1.32 | |
| `01a1d5f7` | codex | 2026-11-13 | 1.8 | 1.7 | 0.1 | 923,266 | $1.54 | |
| `01a1d5fa` | codex | 2026-11-13 | 2.2 | 1.5 | 0.7 | 696,207 | $1.29 | |
| `01a1d604` | codex | 2026-11-13 | 10.2 | 3.2 | 7.0 | 3,018,798 | $4.07 | |
| `01a1d638` | codex | 2026-11-13 | 10.0 | 9.0 | 1.3 | — | $7.27 | token 累計缺漏（partial） |
| `01a1d86e` | codex | 2026-11-14 | 5.8 | 18.1 | 1.8 | — | $1.25 | token 累計缺漏（partial） |
| `01a1f982` | codex | 2026-11-20 | 5.2 | 3.8 | 1.4 | 1,125,751 | $1.30 | worktree |
| `01a1fbf7` | codex | 2026-11-21 | 9.2 | 2.0 | 24.8 | 3,253,610 | $2.89 | worktree |
| `01a2077e` | codex | 2026-11-23 | 4.3 | 4.2 | 0.2 | 886,846 | $1.56 | |

未計入（透明化）：demo 影片製作 session（`e8cf83d2`，2026-11-25→27，屬課程交付但非系統實作，`collect_stats.py` 可切換計入）；OpenCode worker（見附錄 C）。Codex 的 `.jsonl.zst` 壓縮檔（11 個中的 9 個）由 `collect_stats.py` 解壓後計入。

## 附錄 B：估算法與狀態

**Flow A（本組）**

- Claude Code：token 取自 assistant message usage；`api_min`／`tool_min` 優先取 session summary，其次依 transcript 估算；費用依 summary 總額按 token 比例分攤（`claude_summary_cost_*`）。
- Codex：`api_min` 以 task_complete duration 減工具區間聯集估算、`tool_min` 以 item 時間估算；費用以逐 response usage 按公開標準價估算（`codex_api_equivalent_rate_estimate`）。
- `cost_estimate_status`：`complete`（11 個）與 `partial`（2 個：`01a1c84e` 逐 response 合計與累計紀錄不完全一致；`01a1d638`／`01a1d86e` log 缺 token 累計紀錄）；無 unpriced model。
- 完整欄位輸出：`data/flowA_sessions.csv`（與 `session_stats.py --format csv` 相同欄位）。

**Flow B（OpenSpec 組，依該組 2026-12-05 提供）**

- Claude Code（11 sessions，11/14–11/28）：續接 session 時 log 會重複複製先前的 cost-state 累計摘要、且 11/22 後缺少摘要，故移除 cost-state 改以**逐筆訊息估算**（相同訊息不重複計費）；active 時間採所有 log 時間戳聯集（間隔 >300 秒排除）以避免並行重疊。該組註明：逐筆估算的 API 時間較官方摘要**低估約一半**、工具時間略偏高。
- Codex（16 sessions，11/14–11/24）：已解壓所有 `.jsonl.zst`。其中 11 筆 codex-auto-review session 工具無法自動判定定價（共 679,659 input／11,131 output／3,783,424 cache read tokens），費用欄為空；token 已計入總量，統一 Sonnet 5.5 換算時直接納入。
- 資料形式：彙整表（經本組驗算各項加總一致），非 CSV 原始輸出；詳存 `data/flowB_totals.json`。

## 附錄 C：OpenCode（主要開發工具）補充數據

`session_stats.py` 只支援 Codex／Claude Code 的 JSONL log；本組主要開發工具 OpenCode 的 session 存於 SQLite（`~/.local/share/opencode/opencode.db`），不在量測範圍。為完整起見，以下為直接查詢該資料庫的補充數據（**非** `session_stats.py` 產出，無 api／工具時間拆分）：

| 項目 | 數值（2026-11-10 → 11-28） |
|---|---|
| session 數 | 82 |
| input tokens | 2,520,127,404 |
| output tokens | 2,463,289 |
| cache read tokens | 135,463,680 |
| 合計 | 約 26.6 億 |
| 模型 | GLM-5.3-max（28）、Kimi-K3-max（17）、Kimi-K3（13）、MiniMax-M3.1-Flash（12）、Muse-Spark（8）等，皆走 NCHC 自架 API |

此補充數據說明：本組「監督（CLI）＋實作（worker）」的分工中，worker 端因無 prompt cache，input token 遠高於監督端（25.2 億 vs 202 萬），但費用為 0（自架 API）；監督端則靠 cache 把費用集中在 cache read。兩端的「用量—費用」結構完全不同，比較兩組流程時應一併考慮各自的工具形態。
