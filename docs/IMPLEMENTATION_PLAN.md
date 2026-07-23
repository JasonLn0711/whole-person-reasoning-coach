# 全人思辨教練分階段實作計畫與驗收清單

> **For Hermes:** 實作時逐一執行本計畫的工作包；每個 Phase 必須完成證據化驗收與回復驗證後，才可進入下一階段。Phase 0–2 優先於所有內容擴充與 production 自動化。

**Goal：** 建立一套可恢復、可觀測、可測試、可演進且資料狀態確定的單一使用者全人思辨訓練系統，先以 `A1-S1` vertical slice 證明架構，再逐步擴充至 12 學域、60 章。

**Architecture：** 採 Python modular monolith，依賴方向固定為 `adapters/CLI/Hermes skills → application → domain`。學習狀態由 application-owned relational database 管理；LLM 只產生語言與候選評量，所有 progression、mastery、review 與 mutation 由可重現的 policy engine、transaction、unique constraint 與 audit/outbox 控制。排程分為 application due scheduler、Hermes cron dispatcher、host supervisor/timers 三層。

**Tech Stack：** Python 3.11+、uv、Pydantic、SQLAlchemy 2.x、Alembic、SQLite WAL、Typer、pytest、Hypothesis、ruff、mypy/pyright、JSON structured logging、Git、systemd user services（Linux）、Hermes Agent 專用 profiles/skills/cron。

**規劃基準：** `Hermes_Agent_Whole_Person_Reasoning_Coach_Goal_Prompt.md` v1.0.0（2026-07-23）。Hermes 的實際 CLI、config schema、profiles、cron、context、skills、backup 與 checkpoint 行為，一律以 Phase 0 的 runtime discovery 和當時官方文件為準。

---

## 1. 交付策略與範圍控制

### 1.1 第一個可交付里程碑

第一個可交付成果不是 60 章課程，而是 **staging 環境中的 `A1 注意力控制 / Session 1` 完整 vertical slice**，它必須證明：

- session 可 start、answer、pause、resume、finalize；
- 初答與修訂答案都永久保留；
- evaluator 只提交 schema-valid、evidence-backed candidate；
- deterministic policy 才能 commit 狀態；
- mutation transactional、idempotent、audited；
- notification 經 transactional outbox，可安全重試；
- gateway restart、provider timeout、duplicate message 不造成重複狀態；
- session 可由 verified backup 還原；
- 20 分鐘、一題一目標、output-first 行為可觀測。

### 1.2 本計畫暫不執行

在 Phase 2 通過前，不做以下事項：

- 不批量生成 A–L、60 章內容；
- 不啟用 production cron；
- 不在 production 自動修改 skills、prompts、rubrics 或 curriculum；
- 不建立一章一 skill 或一題一 cron；
- 不採微服務、message broker、Kubernetes、vector DB；
- 不把 Hermes memory/session history 當學習資料庫；
- 不直接修改 Hermes internal files、`state.db` 或 cron storage；
- 不對真實學習資料執行 migration、刪除或批次重算。

### 1.3 權責

| 角色 | 責任 |
|---|---|
| **Implementation Agent** | discovery、設計、程式、測試、文件、staging 驗證；不得自行批准 production promotion |
| **Operator** | profile/gateway/systemd/backup/monitoring 的部署與維運；保管 secrets；執行復原演練 |
| **Education Reviewer** | rubric、題目、答案洩漏、偏誤、遷移距離與 gate item 審核 |
| **Human Approver / User** | production profile、cron 啟用、付費 provider、外部備份目的地、資料保留/刪除政策、風險接受 |
| **Evaluator QA Reviewer** | golden set、human/LLM 一致性、model drift 與高風險評量抽查 |

### 1.4 全域啟用閘門

以下行為必須另行取得明確確認：

- 建立或修改 production profile；
- 啟用、修改或刪除 production cron；
- 對外傳送真實提醒、報表或學習資料；
- 部署 systemd service/timer 到實際主機；
- 設定或旋轉 secrets；
- 建立付費 provider 或外部儲存；
- migration、restore cutover、資料刪除或 production rollback；
- 將 agent-generated content/skill/rubric promotion 到 production。

---

## 2. 階段依賴圖

```text
P0 Capability discovery + safety baseline
 └── P1 Repository + architecture + schemas
      └── P2 A1-S1 vertical slice  ← 第一個重大 Go/No-Go
           ├── P3 Mastery + review + calibration
           └── P4 Hermes skills + interaction UX
                └── P5 Three-layer scheduling + operations
                     └── P6 Observability + security + chaos
                          └── P7 Curriculum A–L expansion
                               └── P8 Pilot + evaluator calibration
                                    └── P9 Production hardening
```

**平行原則：** 同一 Phase 中，schema、文件、測試 fixture 等可並行；會改變共同 DB schema、CLI contract 或 runtime profile 的工作必須序列化。P3 與 P4 可在 P2 通過後部分並行，但 P5 必須等兩者的穩定 contract 成立。

---

# Phase 0 — Capability discovery 與安全基線

**能力主張：** 本階段建立可安全實作的已知環境；所有 Hermes 能力都有 runtime evidence，所有後續修改都有隔離、備份和還原路徑。

**Owner：** Implementation Agent（read-only discovery）；Operator（備份與 staging profile）；Human Approver（核准會產生持久狀態的步驟）。

**Inputs：** Goal Prompt v1.0.0、目前 Hermes 安裝、官方文件、目前 host/profile 狀態。

## P0.1 Read-only capability discovery

**檢查項目：**

- `hermes --version`、`hermes --help`；
- active profile、所有 profiles 的隔離範圍；
- config 路徑與 schema check/migrate 能力；
- tools/toolsets、skills、skill bundles、external skill dirs、write approval；
- cron list/status、fresh session、model pinning、workdir、script/no-agent、delivery、execution history；
- project context discovery 規則與 size limit；
- terminal backend、cwd、安全邊界；
- gateway/service 狀態；
- backup、profile export、checkpoints、rollback；
- Git repo/current branch/worktree；
- OS/systemd user service/linger 可用性；
- production/default profile 被碰觸的風險。

**Outputs：**

- `ops/hermes-capabilities.json`
- `docs/compatibility-matrix.md`
- `docs/RISK_REGISTER.md`
- discovery evidence（去除 secrets）

**Validation：** 每個 capability 都標記 `supported_as_is`、`supported_with_config`、`requires_application`、`requires_host_service`、`unsupported_or_uncertain`、`security_sensitive` 或 `user_decision_needed`，並附命令、文件 URL 或實際輸出摘要。

**Side effects：** 無；只讀。

**Rollback：** 不適用。

## P0.2 建立隔離 staging 工作面

**Proposed target：**

- repo：`whole-person-reasoning-coach/`
- branch/worktree：`staging/bootstrap`
- Hermes profile：`reasoning-coach-staging`
- production profile：本階段不建立或保持 disabled

**Outputs：** staging profile、獨立 config/secrets/skills/cron/session/log/memory 路徑紀錄。

**Validation：** 在 staging 建立的 test skill/session/cron dry run 不出現在 default 或既有日常 profile；profile export 可建立並辨識。

**Side effects：** 建立 staging profile、branch/worktree；屬可逆持久變更，執行前顯示 target 與差異。

**Rollback：** 匯出必要證據後移除 staging profile/worktree；不碰 default profile。

## P0.3 Baseline backup 與 restore verification

**Outputs：**

- baseline full backup；
- checksum；
- isolated restore path；
- restore verification report；
- 實測 RTO；
- `docs/runbooks/backup-restore.md` v0。

**Validation：** 備份可解密/解壓、checksum 正確、SQLite 可 read-only open、profile export 可檢視、restore 不覆寫原環境。

**Rollback：** 刪除 isolated test restore 前先保留 verification summary；原 profile 不變。

## P0.4 Architecture baseline

**Outputs：**

- `docs/adr/ADR-0001-modular-monolith.md`
- `docs/adr/ADR-0002-application-owned-state.md`
- `docs/adr/ADR-0003-three-scheduler-boundaries.md`
- 建議同步建立 ADR-0004～0007
- `docs/threat-model.md` v0
- `docs/RISK_REGISTER.md` v0

**Phase 0 Exit Checklist：**

- [ ] 所有 discovery 都是 read-only，證據不含 secrets。
- [ ] 已記錄 Hermes version、active profile、config path、terminal backend、gateway、cron、skills、context、backup/checkpoint 能力。
- [ ] staging profile 與現有 profile 隔離已被實證。
- [ ] baseline backup 有 checksum，且 isolated restore 已成功讀取。
- [ ] capability matrix 不用猜測填補未知；未知都有 owner 與驗證路徑。
- [ ] ADR-0001～0003 已核准，risk register 有初始 owner/mitigation。
- [ ] 未啟用 production cron，未修改 production/default profile。

**Go/No-Go：** 只有 profile isolation、backup/restore、CLI/config/cron 能力邊界可被證明時才進入 P1。

---

# Phase 1 — Repository、架構邊界、schema 與工程基線

**能力主張：** 本階段建立可持續演進的最小工程骨架；所有資料、內容和 CLI 邊界先被 schema 與測試固定，再加入業務流程。

**Owner：** Implementation Agent；Architecture Reviewer。

**Dependencies：** Phase 0 exit pass。

## P1.1 Repository 與 context skeleton

**Create：**

- `AGENTS.md`
- `README.md`
- `pyproject.toml`
- `uv.lock`
- `.env.example`
- `.gitignore`
- `CHANGELOG.md`
- `SECURITY.md`
- `CONTRIBUTING.md`
- `docs/HERMES_GOAL_PROMPT.md`
- `docs/architecture.md`
- `docs/pedagogy.md`
- `docs/data-governance.md`
- `docs/operations.md`
- nested `AGENTS.md` under `src/reasoning_coach/domain/`、`content/`、`hermes/skills/`、`ops/`

**Validation：** root context 保持精簡，實測 Hermes 在所選 cwd 的 context 載入行為；不依賴規格中可能不成立的 nested `AGENTS.md` 假設。

## P1.2 Package 與 dependency boundaries

**Create：**

- `src/reasoning_coach/domain/`
- `src/reasoning_coach/application/`
- `src/reasoning_coach/ports/`
- `src/reasoning_coach/adapters/`
- `src/reasoning_coach/cli/`
- `src/reasoning_coach/bootstrap.py`
- `tests/unit/`、`tests/property/`、`tests/contract/`、`tests/integration/`

**Validation：** architecture/dependency test 阻止 domain import Hermes、SQLAlchemy、filesystem、network、LLM SDK、CLI；application 只依賴 domain/ports。

## P1.3 Domain types 與 pure policies

**Create：**

- `src/reasoning_coach/domain/entities.py`
- `src/reasoning_coach/domain/value_objects.py`
- `src/reasoning_coach/domain/events.py`
- `src/reasoning_coach/domain/exceptions.py`
- `src/reasoning_coach/domain/policies/timebox.py`
- 初始 state enums 與合法轉移表

**Validation：** unit/property tests 覆蓋 invalid states、UTC/timezone 邊界、score 0–4、confidence 0–100、UUID/ULID 格式。

## P1.4 Persistence schema 與 migration harness

**Create：**

- SQLAlchemy models/repositories under `src/reasoning_coach/adapters/persistence/sqlite/`
- `migrations/`
- initial Alembic revision
- tables 至少涵蓋 learners、content_versions、session_attempts、turns、assessments、assessment_evidence、outbox_events、audit_events、job_runs、backup_records

**Required controls：** WAL、foreign keys、busy timeout、short transactions、stable migration version、one-active-session unique constraint、append-only history boundaries。

**Validation：** fresh upgrade、upgrade from previous fixture、downgrade where feasible、quick_check、FK check、unique constraints、transaction rollback。

## P1.5 Content、assessment 與 CLI schemas

**Create：**

- `content/schemas/curriculum.schema.json`
- `content/schemas/chapter.schema.json`
- `content/schemas/item.schema.json`
- `content/schemas/assessment.schema.json`
- `content/schemas/cron-manifest.schema.json`
- versioned Pydantic DTOs
- Typer CLI skeleton with machine-readable JSON and documented exit/error codes

**Validation：** malformed content、unknown schema version、invalid score、unresolvable evidence span、missing idempotency key 均被拒絕。

## P1.6 Observability 與 CI baseline

**Create：** JSON logging、correlation IDs、test runner、ruff/type-check config、CI workflow、secret/dependency scan baseline。

**Canonical verification commands（實作後固定在 repo 文件）：**

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest tests/unit tests/property tests/contract -q
uv run alembic upgrade head
uv run reasoning-coach content validate --all --json
```

**Rollback：** 每個 task 使用獨立 commit；schema 尚無 production data，可回退 migration/code commit 並重建 staging DB。

**Phase 1 Exit Checklist：**

- [ ] repo skeleton、lockfile、CI、docs 與 context files 存在。
- [ ] dependency test 強制 inward-only imports。
- [ ] domain 無 Hermes/SQLAlchemy/filesystem/network/LLM imports。
- [ ] SQLite WAL/FK/busy timeout 已設定並測試。
- [ ] migration fresh/upgrade/downgrade 或不可降級理由有證據。
- [ ] content/assessment/CLI schema 可拒絕錯誤輸入。
- [ ] JSON stdout 與 logs/stderr 分離。
- [ ] 所有 mutation contract 都預留 `--idempotency-key`。
- [ ] CI baseline 全綠。

---

# Phase 2 — `A1-S1` 端到端 vertical slice

**能力主張：** 本階段證明一個真實 20 分鐘習會能安全穿越 Hermes skill、CLI、application、DB、evaluator、policy、audit、outbox 與 delivery 邊界。

**Owner：** Implementation Agent；Education Reviewer；Evaluator QA Reviewer。

**Dependencies：** Phase 1 exit pass。

## P2.1 A1-S1 最小內容包

**Create：**

- `content/curriculum/v1/manifest.yaml`
- `content/curriculum/v1/domains/A/A1.yaml`
- 一個 `approved` A1-S1 item（由人類/教育 reviewer 核准）
- `content/prompts/v1/tutor_contract.md`
- `content/prompts/v1/grill_turn.md`
- `content/prompts/v1/assessor.md`
- `content/rubrics/v1/A1-S1.yaml`

**Validation：** 單一 target、無 early anchor、required output 包含 answer/confidence、scoring anchors 不進 learner-facing payload、version/provenance 完整。

## P2.2 Session command path

**Implement CLI：**

- `session next`
- `session start`
- `session answer`
- `session pause`
- `session resume`
- `session finalize`
- `status`

**Controls：** 一位 learner 最多一個 active session；每 turn commit；文字由 stdin/`--text-file` 輸入；platform message ID/idempotency key 去重。

## P2.3 Tutor/grill directive

Application 每 turn 產生 versioned `turn_directive`，只允許 Hermes skill 呈現一個 learner-facing question、收集 answer/confidence、呼叫下一個 CLI command。禁止 skill 自行換章、洩漏 anchor、改 mastery。

**Validation：** 20 分鐘 timebox、18 分鐘收束提示、20 分鐘停止新增分支；中斷可 pause；resume payload 不含標準答案。

## P2.4 Evaluator candidate 與 evidence validation

**Implement：** evaluator adapter、一次 schema repair retry、evidence exact/normalized span resolver、provisional/final status、raw invalid output quarantining。

**Validation：** invalid JSON、invalid score、missing span、fallback provider、eloquent-but-empty answer 都不能形成 final progression evidence。

## P2.5 Atomic commit、audit 與 outbox

**Atomic unit：** answer revision + assessment + state transition + audit event + outbox event。

**Validation：** 模擬 process 在 commit 與 delivery 間中止；restart 後只補 delivery，不重做 session/assessment；duplicate answer 返回原結果。

## P2.6 Basic Hermes skill

**Create：** `hermes/skills/workflows/reasoning-session/SKILL.md`，只呼叫 versioned CLI，不讀 DB，不包含 business logic。

**Validation：** frontmatter valid、最小 toolsets、一次一題、active session 只能 resume、CLI exit/schema checked、無 secrets/絕對機密路徑。

## P2.7 Vertical-slice failure matrix

必測：

- happy path；
- pause/resume；
- gateway restart；
- provider timeout；
- evaluator invalid JSON；
- fallback evaluator；
- duplicate Telegram/platform message；
- DB locked；
- delivery timeout；
- process restart after commit/before send；
- backup/restore recent session。

**Rollback：** 停用 staging skill；回退 application/content commit；用 pre-test backup 重建 staging DB；不得覆寫 audit evidence。

**Phase 2 Exit Checklist（第一重大 Go/No-Go）：**

- [ ] A1-S1 content、prompt、rubric、schema 與 provenance 完整。
- [ ] session start/answer/pause/resume/finalize 實際執行成功。
- [ ] initial/revised answer 都保存且 immutable。
- [ ] 每個 assessment score 都有可定位 evidence span。
- [ ] fallback evaluator 只能 provisional。
- [ ] duplicate input 不造成第二次 mutation/delivery。
- [ ] commit 後 delivery failure 可由 outbox 補送。
- [ ] gateway/provider/process failure 後可 resume。
- [ ] 20 分鐘規則與一次一題有自動化證據。
- [ ] verified backup 可還原該 session、versions、audit、outbox。
- [ ] staging E2E 與 failure matrix 全綠。

**Go/No-Go：** 任一資料完整性、idempotency、restore、evidence traceability 或 timebox 條件失敗，停止內容擴充，留在 P2 修正。

---

# Phase 3 — Mastery、review、remediation 與 calibration

**能力主張：** 本階段讓學習 progression 可重現、可測試且不由 LLM 自由決定。

**Key files：**

- `src/reasoning_coach/domain/policies/mastery.py`
- `progression.py`
- `review_schedule.py`
- `scoring.py`
- review/mastery/calibration repositories and migrations
- `tests/property/test_mastery.py`
- `tests/property/test_review_schedule.py`

**Work packages：**

1. 實作 chapter state machine 與 M0–M5 append-only snapshots。
2. 實作 session-6、day-7、day-30 far-transfer gates。
3. 實作 day-1/7/30/90 assignments、remediation 與 prerequisite diagnosis。
4. 實作 confidence gap、prediction resolution、Brier score。
5. 實作 Gate-in/Gate-out framework。
6. 實作 human override audit path，禁止 silent overwrite。

**Acceptance：**

- [ ] 無 completed/schema-valid evidence 不 progression。
- [ ] fallback/high-stakes provisional assessment 不改 final mastery。
- [ ] immediate pass、M4、M5 thresholds 與 per-dimension minimum 被 property tests 固定。
- [ ] M5 必須有 day-30 unfamiliar far-transfer evidence。
- [ ] repeated error 三次觸發 prerequisite diagnosis，不只是同型加題。
- [ ] 任意 retry 次數不重複 mastery snapshot/review assignment。
- [ ] timezone conversion 不改 due ordering。
- [ ] override 有 actor、reason、before/after、timestamp、policy version。

**Rollback：** policy version 回退至 last-known-good；不刪歷史 snapshot；新 policy 以新版本重新計算候選結果，不覆寫舊評量。

---

# Phase 4 — Hermes skills、bundles 與完整互動 UX

**能力主張：** Hermes 成為薄而可替換的控制/呈現層；所有教育和資料真源仍留在 application。

**Create：**

- `socratic-grill`
- `evidence-assessor`
- `reasoning-session`
- `reasoning-review`
- `reasoning-progress`
- `decision-journal`
- `transfer-item-designer`
- `remediation-planner`
- `curriculum-authoring`
- `content-quality-gate`
- `reasoning-ops`
- `backup-restore`
- `incident-response`
- skill bundles with non-colliding names
- approved skill hash manifest

**Work packages：**

1. 逐 skill 定義 one responsibility、inputs/outputs、preconditions、pitfalls、verification、minimal toolsets。
2. 建立 bundle naming/collision contract，依 P0 discovery 適配 runtime。
3. 實作跨 Telegram/CLI 的 pause/resume payload。
4. staging 安裝或 external mount；驗證 write approval/read-only production design。
5. 實作 skill drift check。
6. 建立 prompt-injection regression cases。

**Acceptance：**

- [ ] skills 只呼叫 CLI/API，不直接讀寫 DB。
- [ ] 每 turn 只有一個主問題與至多一個 follow-up。
- [ ] 初答前 learner context 不含 anchors/expected answer。
- [ ] installed hash 與 approved manifest 一致。
- [ ] production deployment design 對 skill directory 實際 read-only，而非只靠文字規則。
- [ ] agent-generated patch 只能 staged；不能 self-approve/self-promote。
- [ ] context file、skill、SOUL、memory 的責任互不混用。

**Rollback：** disable affected bundle、切回 last-known-good hash、保留 staged diff 與 session pin version。

---

# Phase 5 — 三層排程與 operations

**能力主張：** 教育 due、Hermes 喚醒/報告與 host liveness/backup 各由最適合的層負責；任一層故障都可被偵測與補算。

## P5.1 Application scheduler

實作 review assignments、notification intents、quiet hours、dedupe、catch-up policy；不建立一題一 cron。

## P5.2 Hermes cron desired state

**Create：**

- `hermes/cron/manifest.yaml`
- self-contained prompts
- thin wrappers under `scripts/`
- reconcile/diff tool

**Initial jobs：** learning nudge、morning due check、stale session reconcile、job/outbox reconcile、weekly progress、monthly retention、content integrity、skill drift、Hermes update check（check only）、ops summary。

**Control：** 所有 jobs 在 staging 先 `enabled: false`，逐一 manual run；production 仍需 human enable。

## P5.3 Host reliability plane

**Create：** systemd user service/timers 或環境等價物，用於 gateway restart、external health、DB backup/integrity、off-host encrypted sync、backup verify、restore drill、disk/permissions、log rotation。

## P5.4 Runbooks

完成 gateway-down、cron-missed-run、provider-outage、database-corruption、disk-full、bad-skill-release、bad-content-release、duplicate-delivery、security-incident。

**Acceptance：**

- [ ] app scheduler 只建立 due records/intents，不建立大量 cron。
- [ ] cron prompt fresh-session self-contained，使用 absolute verified workdir。
- [ ] deterministic jobs 使用 no-agent script；empty stdout 正確 silent；non-zero 可見。
- [ ] model/provider 在需 LLM 的 job 中 pinned；fallback 評分 provisional。
- [ ] kill gateway 後由外部 supervisor 偵測與有限重啟。
- [ ] missed run 可補算，且通知/報表不重複。
- [ ] unknown side effect 不盲重跑。
- [ ] weekly verify 與 monthly-style isolated restore drill 通過。
- [ ] production cron 尚未經人類批准時保持 disabled。

**Rollback：** pause/disable jobs、restore manifest mapping、stop timers/service、回到 last-known-good unit files；application due state保留並可下次 reconcile。

---

# Phase 6 — Observability、security、cost 與 chaos

**能力主張：** 系統能偵測重要故障、保護敏感資料、限制權限與成本，並以失敗注入證明不會產生不一致 mastery。

**Work packages：**

1. Reliability/educational metrics 與 SLO dashboard。
2. Append-only audit coverage 和 correlation IDs。
3. secret/PII/raw-answer redaction tests。
4. prompt injection、malicious curriculum、shell interpolation、skill supply-chain tests。
5. token/cost/tool/turn/retry budgets 與 70/90/100% guardrails。
6. P1/P2 alert routing 與演練。
7. Chaos suite：LLM timeout、rate limit、invalid JSON、DB lock、disk full、gateway kill、duplicate cron claim、stale lock、corrupt content、partial backup。
8. Incident report templates 與 postmortem format。

**Acceptance：**

- [ ] gateway、cron、outbox、DB integrity、backup age、restore age、disk、provider、delivery、drift 可量測。
- [ ] logs 不含 secrets、完整 raw private answers、完整 system prompts。
- [ ] P1/P2 condition 可被實際觸發、偵測、路由。
- [ ] failure injection 不造成 duplicate completion、invalid mastery 或遺失 committed state。
- [ ] toolsets 遵循最小權限；production terminal backend 安全邊界有實證。
- [ ] 100% budget 時保留 deterministic maintenance，不靜默降級 final evaluator。
- [ ] runbook 的 containment、recovery、verification 均被演練。

**Rollback：** 關閉新增 observability exporter/alert route、回退 policy config；保留 audit/incident evidence；不得因 rollback 刪 logs。

---

# Phase 7 — A–L 課程內容擴充

**能力主張：** 課程以 versioned content-as-data 演進；每個 domain 完成自己的品質閘門後才擴充下一個。

**順序：** `A pilot → A QA → B → B QA → … → L → L QA`。

**每個 domain 的標準工作包：**

1. Gate-in 與 Gate-out。
2. 5 chapters × 6 core sessions。
3. 每章 familiar、near、far、analogy-failure items。
4. day-7 retention 與 day-30 far-transfer items。
5. positive/negative reasoning markers、anchors、common error codes。
6. schema validation。
7. pedagogy review。
8. adversarial/bias/prompt-leakage review。
9. pilot evidence 或明確 `not_yet_piloted` 標記。
10. approved hash/version/provenance。

**每章 Acceptance Checklist：**

- [ ] single target 可觀察且不混入其他章核心能力。
- [ ] prerequisites 正確且無無意 cycle。
- [ ] 6 sessions + day-7 + day-30 完整。
- [ ] familiar/near/far 與 analogy failure point 完整。
- [ ] scoring anchors 0/2/4 清楚，與 target 對齊。
- [ ] common errors 和 remediation 路徑存在。
- [ ] learner-facing 初答 payload 無答案洩漏。
- [ ] schema、pedagogy、adversarial review 通過。
- [ ] gate/retention items 具 human approval。
- [ ] version/provenance/hash 可追溯。
- [ ] content update 不需改 application logic。

**Phase Acceptance：**

- [ ] 12 domains、60 chapters manifest 完整。
- [ ] 所有高風險 gate/retention items approved。
- [ ] duplicate、surface leakage、最近重複案例檢查通過。
- [ ] approved content immutable；retired content 保留歷史引用。
- [ ] 每個 domain 有 QA report 與已知限制。

**Rollback：** quarantine bad version；新 session 回到 last-known-good；active session 繼續使用 pinned 原版本；不覆寫既有評量。

---

# Phase 8 — Pilot 與 evaluator calibration

**能力主張：** 本階段以實際使用證據驗證 20 分鐘教學、評量一致性、偏誤控制與通知人因，而不是只依工程測試宣告教育有效。

**Outputs：** 前測、A-domain pilot、human/LLM blind rating comparison、notification preference、duration/friction/drop-off analysis、rubric refinement、model drift baseline。

**Metrics：** score vector、evidence-span validity、revision gain、day-7/day-30 retention、far-transfer、confidence gap、Brier、high-confidence error、hint dependence、human/LLM agreement。

**Acceptance：**

- [ ] 多數完整 session 可在 20 分鐘規則內收束；超時路徑可 pause/resume。
- [ ] grill 不退化為長篇講課或多題轟炸。
- [ ] evaluator 不因學歷、長度、文采、自信給虛高分。
- [ ] 流暢但空洞、高信心錯誤、表面類比等 golden cases 分數合理。
- [ ] human/LLM rating 差異落在預先定義的容許區間；超出時不 promotion。
- [ ] rubric/model/prompt 版本變更有 linking 或 discontinuity 標記。
- [ ] 通知時間、quiet hours、頻率與 pause 偏好取得使用者確認。

**Decision gate：** pilot 樣本量、agreement threshold、可接受 completion duration 和 notification policy 在啟動 pilot 前由 Human Approver 明確設定。

**Rollback：** 回退 prompt/rubric/model registry 至 last-known-good；新 assessment 建 revision，不覆寫歷史結果。

---

# Phase 9 — Production hardening 與正式啟用

**能力主張：** production 只接收已被 staging、backup/restore、chaos、pilot 和人類審核共同證明的 release。

**Outputs：**

- dedicated production profile；
- release artifacts、hashes、SBOM；
- production config/skill/content/cron manifests；
- encrypted off-host backup；
- SLO dashboard/alerts；
- operations ownership/on-call path；
- export/delete flow；
- release/rollback checklist；
- production acceptance report；
- known limitations/final report。

**Promotion sequence：**

```text
feature branch → CI → staging profile → E2E/chaos/restore
→ non-critical canary → human approval → production promotion
→ post-deploy smoke → observation window
```

**Production Readiness Checklist：**

### Platform

- [ ] production 使用專用 profile，與日常/default profile 隔離。
- [ ] gateway 由 Hermes 外部 supervisor 管理。
- [ ] terminal backend、cwd、mount、safe root 邊界有實測。
- [ ] config schema check 通過。
- [ ] `.env`/secrets 權限與 redaction 通過。
- [ ] skill/memory writes approval-gated；production skills 實際 read-only。
- [ ] cron approvals 安全，jobs 預設 disabled 至人工啟用。

### Application

- [ ] DB WAL/FK/integrity 設定通過。
- [ ] transactional outbox、idempotency、locks 通過 chaos/E2E。
- [ ] one-active-session invariant 由 DB constraint 與 policy 共同保證。
- [ ] audit append-only，所有版本欄位完整。
- [ ] migrations 有 backup、dry-run、validation、rollback/cutover plan。
- [ ] export/delete scope 包含 DB、exports、backups 與 retention delay 說明。

### Education

- [ ] 一次一 target、output-first、no early anchor。
- [ ] evidence-backed assessment 與 deterministic mastery。
- [ ] day-7/day-30/day-90、remediation、transfer 已啟用。
- [ ] error/calibration metrics 可見。
- [ ] evaluator calibration 與 bias regression 通過。
- [ ] 未 pilot 內容有清楚標記，不偽稱有效。

### Operations

- [ ] cron manifest/runtime diff clean。
- [ ] 每個 job staging manual run 通過。
- [ ] daily backup、weekly verify、monthly restore drill 排程存在。
- [ ] isolated full restore 在 60 分鐘 RTO 內通過。
- [ ] P1/P2 alerts 與 runbooks 已演練。
- [ ] rollback 到 last-known-good 已實測。
- [ ] Hermes/dependency updates 只 check，不 auto-install production。

### Governance

- [ ] ADR、risk register、compatibility matrix current。
- [ ] content/skill/prompt/rubric/model approved hashes 完整。
- [ ] 人類 approver 與 operations owner 明確。
- [ ] retention、privacy、export、delete、consent 文件完成。
- [ ] known limitations 對使用者揭露。
- [ ] 使用者已確認風險接受與 production cron 啟用範圍。

**Rollback：** pause cron、停止新 writes、保全 DB/WAL/logs、切回 last-known-good application/content/skills/config、restore 到新路徑驗證、人工確認後 cutover；所有步驟記 audit。

---

## 3. 跨階段測試與證據矩陣

| 能力 | 最早建立 | 必要證據 | Release gate |
|---|---|---|---|
| Dependency rule | P1 | architecture test | 每次 CI |
| DB migration/integrity | P1 | fresh/upgrade/FK/quick_check | 每次 release |
| Idempotency | P2 | duplicate input + unique constraint tests | P2/P9 |
| Transactional outbox | P2 | crash-after-commit test | P2/P9 |
| Evidence assessment | P2 | span resolver + golden cases | P2/P8/P9 |
| Deterministic mastery | P3 | unit/property tests | P3/P9 |
| Timebox/pause/resume | P2/P4 | monotonic clock + cross-surface E2E | P2/P8 |
| Cron reconciliation | P5 | missed/unknown/duplicate run tests | P5/P9 |
| Gateway recovery | P5 | kill/restart/reconcile drill | P5/P9 |
| Backup/restore | P0/P5 | checksum + isolated restore + RTO | 每月/P9 |
| Security/redaction | P6 | secret/PII/prompt-injection suite | P6/P9 |
| Model drift | P6/P8 | golden regression + human sample | model change/P9 |
| Content quality | P2/P7 | schema/pedagogy/adversarial/pilot | 每個 content version |

---

## 4. 每個工作包的標準完成格式

每個 implementation task 必須記錄：

```text
Task：
Owner：
Inputs：
Outputs / exact paths：
Dependencies：
Side effects：
Validation command(s)：
Observed result：
Rollback：
Definition of Done：
Human decision required：
```

每個 Phase 結束報告：

```text
Phase：
完成：
可驗證證據：
測試結果：
尚未完成：
風險/假設：
資料或設定變更：
Rollback：
下一 Phase：
需要人類決定：只列不可逆、秘密、付費、公開或 production 事項
```

---

## 5. 建議 Git / delivery cadence

- 每個工作包使用短分支與小 commit；commit message 採 `feat:`、`fix:`、`test:`、`docs:`、`ops:`。
- schema/CLI/policy contract 變更各自有 ADR 或清楚 change note。
- 每個 Phase 產生 signed-off acceptance report；未通過項目不得用「之後補」繞過 gate。
- release artifacts 必須包含 application、migration、content、prompts/rubrics、skills、cron manifest、config compatibility、checksums/SBOM、rollback instructions。
- production promotion 必須從 approved Git commit/build artifact 進行，不從 agent 工作目錄直接複製未審核內容。

---

## 6. 執行前仍需確定的決策

這些決策不阻礙本計畫成立，但會在相應 Phase 前形成明確 activation gate：

1. **Repository root / remote：** 本機最終路徑與是否建立 GitHub/private remote。
2. **Staging profile 名稱：** 預設 `reasoning-coach-staging`。
3. **Production profile 名稱：** 建議 `reasoning-coach-prod`，P9 才建立。
4. **Terminal isolation：** Docker backend 或專用低權限 OS user。
5. **Primary/fallback evaluator：** provider、model、成本上限、資料處理條款。
6. **Backup destinations：** 本機 failure domain、加密 off-host 目的地與 key custody。
7. **Notification policy：** timezone、提醒時間、quiet hours、platform、每日上限。
8. **Pilot acceptance thresholds：** human/LLM agreement、樣本量、可接受偏差。
9. **Privacy/retention：** raw answers、decision journal、logs、audit、backups 的實際保留期與刪除延遲。
10. **Operations ownership：** P1/P2 alert 收件人、維護窗口、事故回應責任。

---

## 7. 推薦的第一個執行批次

下一步只執行 **Phase 0 read-only discovery**，產出 capability matrix 與風險盤點；完成預覽並取得確認後，再建立 staging profile、branch/worktree 與 baseline backup。這條路徑提供最高資訊增益，同時維持目前環境完全可逆。
