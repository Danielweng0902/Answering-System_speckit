# 加分作業・第 4 項「問題發現階段比較」— SpecKit 組左半邊

> 對應 `期末專題加分作業.pdf` 第 4 項：*列舉兩套流程實作時共同發現到的意料之外的問題，以及發現時是在該流程的哪個階段，若沒有共同問題則舉出分別遇到的問題。以表格的形式呈現。*
>
> 本文件只填 **SpecKit 組（左半邊）**；右半邊由 OpenSpec 組回填。兩邊都交的最終版本才會併進 `report_group11.pdf`。
>
> 建立日期：2026-11-25　｜　最後更新：2026-11-27（補 A13、B20–B22：D19 離線學生缺口與後續 PR 發現）　｜　維護：SpecKit 組

---

## 0. 填表口徑（兩組必須一致）

### 0.1 階段名稱（我們用本組 playbook §6 的 8 步，括號內是英文對照）

| 階段 | 說明 |
|---|---|
| **規格**（specify） | `$speckit-clarify`、寫 `spec.md`、Feature Contract 對齊 |
| **計畫**（plan） | `$speckit-plan`：plan.md、contracts、data-model、圖表與模組對應表 |
| **任務**（tasks） | `$speckit-tasks`：tasks.md、FR/AC 對應、Phase 切分 |
| **分析**（analyze） | `$speckit-analyze`：文件間一致性與缺口 |
| **實作**（implement） | 派工給 worker 寫程式與測試 |
| **複查**（review） | 獨立模型（GLM-5.3-max）安全複查、多模型交叉覆核、資安審查 |
| **驗證**（verify） | 自動測試、人工驗證、壓測、效能實測 |
| **補漏**（converge） | `$speckit-converge` 回頭補 task |
| **跨組對齊** | Feature Contract 決策（Ｄ編號）與另一組逐條確認 |

> 請 OpenSpec 組用**自己流程的階段名稱**填右欄（例如 propose / apply / verify / archive），不要硬套我們的用詞；只要能指出「在哪個階段才發現」即可。

### 0.2 什麼算「意料之外」

以下任一項即算（報告第 4 項要求的是「意料之外」，不是一般待辦）：

1. 規格／計畫／圖與程式**不一致**（寫下來的和做出來的不一樣）
2. **真實資料**與當初假設的版面、格式、限制不符
3. **跨層語意不一致**（兩處實作對同一個概念的理解不同）
4. **跨組落差**（契約寫的、兩組實作的、或其中一組量測出來的不一致）
5. **安全／效能**在預期情境下才出現的問題（含「以為有問題、實測推翻」）
6. **流程／工具限制**造成的意外（派工逾時、模型建議被實測推翻等）

### 0.3 證據

每一列左半邊都附可查證的證據位置（`docs/verification/*` 的章節行號或 commit hash），見文末附錄。**請 OpenSpec 組回填右欄時也附上對方的證據位置**（commit／PR／文件），以便報告裡互相對照。

---

## 1. 表 A：兩組共同發現的意料外問題（候選）

> 候選＝依據同一份課程需求與同一組 Feature Contract 決策，**兩邊高機率都會遇到**的類型。
> 請 OpenSpec 組依序回填；若該組確實沒遇到，該欄請填「—」，並在備註說明原因。

| # | 類別 | **SpecKit 發現問題描述** | **SpecKit 錯誤發現階段** | OpenSpec 發現問題描述 | OpenSpec 錯誤發現階段 |
|---|---|---|---|---|---|
| A1 | 規格↔程式不一致 | plan.md 的類別對應表寫了程式中**不存在的型別**（`GuidedNotes`、`Question`、`Blank`、`ImportError`、`GroupRegistry`），或把 domain／infra 的位置寫反（`Activity` 實際在 `activityRepo.ts`、`maxRank()` 在 `answerRepo.ts` 而非 `answerRanks.ts`） | **計畫（plan）** — 做圖與程式一致性核對時才逐條比出來 | （待回填） | （待回填） |
| A2 | 圖↔程式不一致 | 時序圖把「順位判定」畫成在送出 transaction 內即時重算，實際是**快照投影時**才呼叫 `decideWinner`；組件圖的元件名與實作檔名對不上 | **計畫（plan）** — 圖表一致性檢查 | （待回填） | （待回填） |
| A3 | 跨層語意不一致 | 「最新一次作廢」在兩處實作可能不同義：`buildClosedMyAnswers` 用 `.at(-1)`（rank 最大），US3 的 `findLatest` 必須同語意，否則學生看到與老師看到的不一致 | **複查（review）** — 中程安全複查 | （待回填） | （待回填） |
| A4 | 真實資料 vs 假設 | 匯出時題組答案寫進「前綴格」而非答案格：`research.md` R5 決定「前綴＋答案寫同一格」，但官方題組版面 G5/H5 是**分開的兩格**，答案位置與紙本學習單不一致 | **驗證（verify）** — 首次人工驗證步驟 8 | （待回填） | （待回填） |
| A5 | 安全 | 上傳端點先由 `express.raw` **讀完整個本體**才檢查身分與階段：無 token 的大檔會先吃記憶體再回 401/413 | **複查（review）** — 安全覆核 | （待回填） | （待回填） |
| A6 | 安全 | 單一 socket 的 snapshot／emit 例外會**中止整個廣播迴圈**，一個壞連線讓其他人收不到狀態 | **複查（review）** — 多模型交叉覆核（GLM 提出、另模型確認） | （待回填） | （待回填） |
| A7 | 安全 | 以 IP 為基準的登入限流可被 **IPv6 繞過**；限流、連線數上限都要一起補 | **複查（review）** — 資安審查 | （待回填） | （待回填） |
| A8 | 跨組落差 | Feature Contract 寫的**組數上限 50 組**在真實班級不成立：另一組實測到 64 組會被擋，兩組才統一成 **100 組** | **跨組對齊** — 實作後收到對方來信才發現 | （待回填） | （待回填） |
| A9 | 效能 | 「每筆作答都重建並送出整份全場看板」在 100 組 × 20 題時是每份約 600 KB：一輪 4,000 筆 = 2.4 GB 序列化，ACK p95 撞 5 秒上限、逾時 12.15%、必要 state 漏送 2,528 筆 | **驗證（verify）** — 壓測才暴露 | （待回填） | （待回填） |
| A10 | 跨組落差 | 規格留白導致行為不一致：搶答進行中可直接呼叫 `/api/student/join` 換組拿新 token，**換組限制只做在前端**；這牽涉兩組共用的 token 身分模型，不能單邊決定 | **複查（review）／跨組對齊** | （待回填） | （待回填） |
| A11 | AI 協作 | 模型審查提出的修正建議**被正式 E2E 反證推翻**：「submitted 後不顯示舊錯誤」在同組第二人撞車（`ALREADY_SUBMITTED`）時會誤藏必須保留的錯誤 → 審查建議不能直接採信 | **複查（review）** — 多模型交叉覆核 | （待回填） | （待回填） |
| A12 | 文件↔實作 | 驗證文件（quickstart／manual）的步驟描述與實際畫面不符，例如 quickstart 說老師端會看到題組輸入欄，實際輸入欄只有學生端開搶答後才有 | **驗證（verify）** — 人工驗證 | （待回填） | （待回填） |
| A13 | 規格留白 | 契約沒定義「活動重設時學生進場狀態（session）」的語意：重設後**舊 token 照樣有效**、伺服器重啟後 token 也仍有效——這是兩邊共用的 session lifecycle 留白，各自實作必然分歧（我們 11/24 主動提案 D2-1，11/25 兩組同意成 D19） | **規格（specify）／跨組對齊** | （待回填） | （待回填） |

---

## 2. 表 B：只有 SpecKit 組遇到的問題（OpenSpec 組若沒遇到，右欄填「—」）

| # | 類別 | **SpecKit 發現問題描述** | **SpecKit 錯誤發現階段** | OpenSpec 發現問題描述 | OpenSpec 錯誤發現階段 |
|---|---|---|---|---|---|
| B1 | 流程／工具 | 派工給實作 worker 有 **30 分鐘時限**，兩次 job 逾時留下半成品（已完成測試與部分實作），最後由監督模型補完用例、指令註冊與路由 | **實作（implement）** | （待回填） | （待回填） |
| B2 | 流程／工具 | worker 寫的測試用假密碼字串**觸發憑證過濾器**，job 被標記為 failed——不是 worker 沒做完，而是工具的政策擋下 | **實作（implement）** | （待回填） | （待回填） |
| B3 | 部署／環境 | `npm start` 以 `server/` 為工作目錄，**根目錄的 `.env` 讀不到**：老師登入一直顯示「未設定密碼」、埠固定 3000、資料庫建在 `server/data/` | **驗證（verify）** — 整合測試才發現 | （待回填） | （待回填） |
| B4 | 安全（假設被推翻） | 「zip 壓縮炸彈」假設**實測不成立**：偽造中央目錄與本地標頭的解壓大小後，JSZip 在展開途中就中止，最高記憶體約 110 MB；原本以為是中風險，實測後降為低（但保留回歸測試） | **複查（review）** | （待回填） | （待回填） |
| B5 | 安全 | Google 試算表轉址白名單只看協定與主機，`https://docs.google.com:8443/` 會被放行 | **複查（review）** | （待回填） | （待回填） |
| B6 | 安全／隱私 | 投影連線仍會收到作答事件、`revision` 裡含作答次數 → 違反 D16「投影畫面不得含任何作答資訊」 | **複查（review）** — 資安審查 | （待回填） | （待回填） |
| B7 | 安全／隱私 | 學生離開組別後**草稿沒有清除**；例外訊息還把堆疊寫進 log（違反原則 IV 機敏資料） | **複查（review）** — 資安審查 | （待回填） | （待回填） |
| B8 | 安全 | 指令用例拋例外會讓**伺服器程序崩潰**；非 production 的 500 回應含堆疊與本機絕對路徑 | **複查（review）** | （待回填） | （待回填） |
| B9 | 可重現性 | 匯出的 xlsx **位元組不可重現**：同一份資料匯出兩次內容不同（秒數欄位），無法做位元組層級的回歸比對 | **驗證（verify）** — 測試 | （待回填） | （待回填） |
| B10 | 驗證文件 | 人工驗證表的**步驟數寫錯（12→13）**，且漏列「未設定密碼」的步驟，測試者照表走會漏驗一個情境 | **驗證（verify）** | （待回填） | （待回填） |
| B11 | 分支合併 | 兩條分支合併後，001 Phase 9 的測試才失敗：開啟搶答前**必須先建立題目**，測試順序相依 | **實作（implement）** — 合併時 | （待回填） | （待回填） |
| B12 | 錯誤處理 | 寫回失敗的 7 種情況（沒編輯權限、金鑰錯、API 未啟用、檔案被刪、工作表改名、429、5xx）**全被合併成一則「暫時無法寫入，請稍後再試」**，把永久性錯誤講成暫時性 | **驗證（verify）** — 人工驗證建議 1 | （待回填） | （待回填） |
| B13 | UI 狀態 | 重設活動／重新匯入／階段切換後，**上一次的寫回錯誤訊息還留在畫面**，老師會誤以為新活動也失敗 | **驗證（verify）** — 人工驗證建議 2 | （待回填） | （待回填） |
| B14 | 外部限制 | 寫回只支援**原生 Google 試算表**；以「Google 試算表開啟的 xlsx」開啟的檔案，API 回 400 `not supported for this document`，使用者完全看不懂 | **驗證（verify）** — 人工驗證建議 1 | （待回填） | （待回填） |
| B15 | 真實資料 vs 假設 | 寫回座標是**匯入當時**的版面；匯入後老師在線上插了一列，座標就對不上了（後來改成內容比對＋位置比對，內容沒被改就自動重對座標） | **實作（implement）／驗證（verify）** | （待回填） | （待回填） |
| B16 | 顯示 | 為了防止公式注入，CSV 開頭是 `=`/`+`/`-`/`@` 的答案會加 `'` 前綴，**Excel 會把這個 `'` 顯示出來**（`-5` 變成 `'-5`），數學答案很常見，老師容易誤會 | **驗證（verify）** — 人工驗證 C | （待回填） | （待回填） |
| B17 | 時區 | 匯出檔名用 `getUTC*` 組時間，台灣時間 22:17 匯出檔名卻是 `_1417`，早上 8 點前匯出日期還會退一天 | **驗證（verify）** — 人工驗證 B | （待回填） | （待回填） |
| B18 | 跨組範圍 | 003 的 FR-029／FR-030（作廢）**必須另一組同意才能實作**，導致 T026／T028／T031／T053 整批作廢重排 | **規格（specify）／跨組對齊** | （待回填） | （待回填） |
| B19 | 跨組範圍 | 換組／token 身分模型牽涉 001 FR-012／D21 與另一組共同行為，**本分支不自行修改**，只能保留決策往上回報 | **複查（review）** | （待回填） | （待回填） |
| B20 | 規格漏了情境 | **已兩組確認的 D19 仍漏情境**：重設當下離線的學生（手機關螢幕、網路不穩）重連時**完全沒有通知**，畫面只是突然跳回選組頁；且伺服器無法從資料庫區分 session 是被「重設」還是被「老師刪組」作廢（兩者 DB 狀態相同），不能重用 `ACTIVITY_RESET` 訊息，須新增 `SESSION_EXPIRED` 原因代碼 | **驗證（verify）** — reviewer 實測已確認的規格時發現 | （待回填） | （待回填） |
| B21 | i18n 回歸 | i18n（007）上線後**新增的 UI 文字漏了翻譯**：選組頁三種失效原因沒走 i18n（英文模式顯示中文）、英文 `activityReset` 與標題用字不一致 | **複查（review）** — PR #44 審查 | （待回填） | （待回填） |
| B22 | UI 一致性 | 答案字體在學生、教師與投影三種畫面**不一致、可讀性差** | **驗證（verify）／複查** | （待回填） | （待回填） |

---

## 3. 附錄：左半邊每列的證據

| 列 | 證據位置 |
|---|---|
| A1 | `docs/verification/001-diagram-consistency.md:27`（plan.md 三項對應差異）；`docs/verification/002-diagram-consistency.md:115`（§6 五列型別名稱修正）；`docs/verification/003-diagram-consistency.md:47`（`maxRank()` 位置） |
| A2 | `docs/verification/003-diagram-consistency.md:42-50`（時序圖核對＋文件備忘）；`docs/verification/002-diagram-consistency.md:98`（§4 圖與原因） |
| A3 | `docs/verification/003-security-review-midcourse.md:29`（發現 2）與 `:34`（給 US3 的注意點 T028） |
| A4 | `docs/verification/004-manual.md:54`（§A 題組答案寫到前綴格，含 G5/H5 對照表與截圖） |
| A5 | `docs/verification/002-security-review.md:12`（發現 2）＋回歸測試「沒有 token 時即使本體超過 5 MB 也先回 401」 |
| A6 | `docs/verification/003-multi-model-review.md:25`（G5 接受）＋`:37`（T062／T063 實作結果：改為 per-socket try/catch）；實作 commit `e4882fa` |
| A7 | commit `62286e2`（關閉 IPv6 繞過登入限流） |
| A8 | `docs/shared/REPLY-2026-11-22.md:26-30`（D20 統一為 100 組：「你們的 64 組實測是關鍵——我們原本照契約寫 50 組，那會直接擋到真的能上課的班級」）；`docs/shared/DECISION-MAP.md` |
| A9 | `docs/verification/load-test-2026-11-22-100groups.md:23-34`（廣播合併前：p95 5,000 ms、逾時 12.15%、漏送 2,528 筆、錯誤順位 7 筆）＋`:36`（修正）；commit `e81fe9f`（ACK p95 4555ms→174ms） |
| A10 | `docs/verification/003-multi-model-review.md:33`（G4 接受但保留決策）＋`:55`（未完成與需決策 2） |
| A11 | `docs/verification/003-multi-model-review.md:29`（MiniMax 初期建議被 E2E 反證，撤回） |
| A12 | `docs/verification/004-manual.md:90`（§D 步驟 1 預期描述與畫面不符） |
| B1 | `docs/verification/001-phase3-5.md:31`（Phase 4 job 逾時）、`:37`（Phase 5 job 逾時，監督補完） |
| B2 | `docs/verification/001-phase3-5.md:7`（job 被標 failed：測試檔假密碼觸發憑證過濾器） |
| B3 | `docs/verification/001-phase3-5.md:41`（啟動設定的 bug（監督發現並修正）） |
| B4 | `docs/verification/002-security-review.md:11`（發現 1，含 1 GB 空白與偽造標頭的實測數字） |
| B5 | `docs/verification/002-security-review.md:13`（發現 3） |
| B6 | commit `2665c51`（投影不再收到作答事件、revision 不含作答次數） |
| B7 | commit `2665c51`（離組別清草稿、例外不寫堆疊到 log） |
| B8 | `docs/verification/001-phase3-5.md:18`（GLM 安全複查 1、2 項） |
| B9 | commit `b5ff841`（匯出的 xlsx 位元組可重現） |
| B10 | commit `4070086`（補上 001 人工驗證的第 13 步）、commit `fe1eb58`（步驟數更正為 13） |
| B11 | commit `219f1a9`（合併後調整：001 Phase 9 測試在開啟搶答前先建立題目） |
| B12 | `docs/verification/006-manual.md:52`（建議 1 的 7 種情況對照表） |
| B13 | `docs/verification/006-manual.md:68`（建議 2） |
| B14 | `docs/verification/006-manual.md:58`（Google API 400 `not supported for this document` 對照表列 1） |
| B15 | `docs/verification/006-manual.md:24`（額外實測：匯入後才修改版面）、`:74`（建議 3）；commit `00fc42d`（版面不一致就不寫回）、`856e9ca`（T029 自動重對座標） |
| B16 | `docs/verification/004-manual.md:82`（§C CSV 顯示 `'` 符號） |
| B17 | `docs/verification/004-manual.md:71`（§B 時間少 8 小時） |
| B18 | commit `ee6326e`（003 作廢 FR-029／FR-030，Feature Contract D24 兩組同意） |
| B19 | `docs/verification/003-multi-model-review.md:33,55`（G4、需決策 2） |
| A13 | `docs/shared/REPLY-2026-11-24.md:21`（D2-1 提案：sessions 表無到期／撤銷、`activity:reset` 後舊 token 仍有效、重啟後仍有效）、`:90`（2026-11-25 兩組同意並追加要求） |
| B20 | `docs/shared/REPLY-2026-11-27.md:11`（§一 缺口描述與 reviewer 原話）、`:24`（§二 修法與 `SESSION_EXPIRED` 的原因）；PR #44（commits `bfc4e4c`、`8290798`）；issue #35 |
| B21 | commit `bfc4e4c`（PR #44 review 三項修正：i18n 缺漏與英文用字不一致） |
| B22 | PR #46（commits `bd672cf`、`6a2be08`） |

---

## 4. 給 OpenSpec 組的回填說明

1. 表 A 逐列回填「OpenSpec 發現問題描述」與「OpenSpec 錯誤發現階段」；**沒遇到就填「—」**，不要空白。
2. 描述請用自己的話，但請保留**具體對象**（哪個檔案／哪個畫面／哪個數字），不要只寫「AI 寫錯了」。
3. 階段請用自己流程的名稱；若與我們的階段對應得上，可以順便加註（例如「apply（對應你們的 tasks）」）。
4. 若你們遇到**我們沒列到的問題**，請在表 B 下方自行新增列，並填上兩欄（我們左欄若沒有對應就填「—」）。
5. 回填後請一併回傳你們的原始 `session_stats.py` 輸出（CSV/JSON），我們會把兩邊放進同一張圖表。
6. 有任何一列的「描述」需要我們補證據或修正事實，請直接回信指出，我們會更新本文件左半邊。

---

## 5. 本文件與 `session_stats.py` 的關係

本文件只處理加分作業第 4 項（問題發現階段比較）。第 1–3 項的流程時間／Token／費用數據由 `session_stats.py` 產出，兩邊的數字與圖表會放在同一份 `report_group11.pdf`。
