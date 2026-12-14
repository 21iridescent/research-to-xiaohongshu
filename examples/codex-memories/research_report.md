# OpenAI Codex 长期记忆系统源码级深度拆解台账

- **分析对象**：`openai/codex` 仓库中以 `codex-rs/memories/` 为核心，联动 `codex-rs/ext/memories/`、`codex-rs/state/`、`codex-rs/core/`、`codex-rs/config/`、`codex-rs/protocol/` 与 `codex-rs/external-agent-migration/` 的完整长期记忆子系统。
- **验证基线**：`openai/codex` `main` 分支 HEAD 提交 `2855ee11f484195eea3871c8b8382f030b8c88d6`（提交时间 `2026-12-12T02:59:10Z`）。
- **核心发现摘要**：
  1. **零向量库、零图谱、零 Embedding**：Codex 的生产级记忆没有引入外部向量数据库，而是构建了一套「本地独立 SQLite 状态机 + 本地 Git 基线 Markdown 工作区 + 后台异步双阶段（Phase 1 / Phase 2）编译器」。
  2. **V1 → V2 颠覆性重构（正通过 `dual_write` 双写平滑切换）**：源码中同时存在 V1（`~/.codex/memories`）与 V2（`~/.codex/memories_v2`）两套管线。V2 将三段核心提示词体量从 **88.3 KB（1,579 行 / 12,616 词）砍至 8.4 KB（149 行 / 1,160 词），缩水 90.5%**；直接取消 `raw_memory`、`raw_memories.md` 与 `MEMORY.md` 中间手册层，转为 `rollout_summaries/`（单份上限 9 KB）直连 `memory_summary.md`（上限 10 KB）；并把「怎么从长对话里保住人类指令」从万字 Prompt 提示词下沉为 Rust 确定性 **6 级来源优先级分配器**。
  3. **Git 作为增量更新与遗忘引擎**：Phase 2 不用数据库 watermark 判定是否需要运行，而是把 Top 256 记忆按稳定升序 `thread_id` 同步到本地 Git 目录，用 `git diff` 驱动合并与遗忘；无变更且产物合法直接零 Token 退出；合并成功后先删除 `phase2_workspace_diff.md` 再重置 Git 基线，避免已删记忆残留在提示词产物或不可达 Git 对象中。
  4. **闭环引用反馈与自然衰减**：Read 路径要求模型在回答末尾输出 `<oai-mem-citation>` 块，解析后把被引用的 `rollout_ids` 回写 SQLite（`usage_count + 1`、`last_usage = now`）；配合 Shell 命令 AST 遥测统计文件读取，高复用记忆自动上浮，30 天未被使用的记忆自动淘汰，被标为 `polluted` 或删除的会话立即入队遗忘。
  5. **防劫持沙盒与跨 Agent 迁移**：Phase 2 合并子 Agent 运行在强制隔离沙盒中（无审批、断网、排除 `/tmp`、写权限锁死 `memory_root`、关闭 `Collab/MCP/Apps/Plugins/MemoryTool` 防止递归与数据外泄）；显式记忆编辑通过只追加的 `ad_hoc/notes/` 异步流转；内置 `external_agent_import` 扩展可直接导入外部 Agent（如 Claude Code `~/.claude/projects/<key>/memory/*.md`）的项目记忆。

---

## 一、代码版图与 Crate 职责分工

| 模块 / Crate | 路径 | 核心职责 |
|---|---|---|
| 写入管线 `codex-memories-write` | `codex-rs/memories/write/` | 启动任务编排（`start.rs`）、配额守卫（`guard.rs`）、Phase 1 抽取（`phase1.rs`、`rollout_input.rs`、`phase1_output.rs`）、Phase 2 合并（`phase2.rs`）、Git 基线与 Diff（`workspace.rs`）、跨进程文件锁（`workspace_lock.rs`）、本地落盘（`storage.rs`）、扩展资源清理与 `ad_hoc` 指令初始化（`extensions/`）、V1/V2 模板（`templates/`） |
| 读取解析与遥测 `codex-memories-read` | `codex-rs/memories/read/` | 解析模型回答末尾的 `<oai-mem-citation>` 引用块与 `rollout_ids`（`citations.rs`）；解析 `exec_command` Shell AST 识别读取的记忆文件类别与版本（`usage.rs`） |
| 读取注入与专用工具 `codex-ext-memories` | `codex-rs/ext/memories/` | 会话启动时注入 `memory_summary.md` 到 developer 上下文（`extension.rs`、`prompts.rs`、`templates/memories/read_path*.md`）；提供 4 个本地沙盒化记忆工具 `memories.list / read / search / add_ad_hoc_note`（`tools/`、`local/`） |
| 独立记忆数据库 `codex-state` | `codex-rs/state/` | 从主状态库拆出独立 SQLite（`migrations/0035_drop_memory_tables.sql`、`memory_migrations/0001_memories.sql`、`0002_consolidation_progress.sql`）；V1/V2 双库按需隔离（`memory_versions.rs`）；任务抢占、租约、心跳、冷却、筛选排序与污染遗忘 SQL（`runtime/memories.rs`） |
| 核心上下文与协议 | `codex-rs/core/src/context/memory.rs`、`memory_usage.rs`、`codex-rs/protocol/src/memory_*.rs` | V2 分片上下文 `MemoryContextFragment`（每片 8,900 字节上限）、`MemoryVersion`（`V1` → `memories`，`V2` → `memories_v2`）、`MemoryCitation` 结构 |
| 外部 Agent 记忆迁移 | `codex-rs/external-agent-migration/src/memory*.rs` | 扫描外部 Agent `projects/<key>/memory/*.md`，从 `.jsonl` 会话中反推项目 `cwd` 写入 `scope.json`，原子锁住 V1/V2 双工作区并写入 `extensions/external_agent_import/resources/` 触发合并 |

> 注：`codex-rs/memories/README.md` 顶部仍写着“Phase 1/2 编排仍在 `codex-rs/core/src/memories/`”，但实际源码在当前 `main`（`2855ee11`）已完成迁入 `codex-rs/memories/write/src/`，且 `read_path.md` 也已迁移至 `codex-rs/ext/memories/templates/memories/`。

---

## 二、V1 → V2 架构大重构：提示词瘦身 90.5% 与防过度泛化

### 1. 提示词体量实测对比（按文件字节 / 行数 / 英文词数）

| 模板用途 | V1 文件与体量 | V2 文件与体量 | 缩减幅度 |
|---|---|---|---|
| Phase 1 抽取系统提示词 | `stage_one_system.md`：**30,449 B** / 569 行 / 4,390 词 | `stage_one_system_v2.md`：**3,153 B** / 53 行 / 453 词 | **−89.6%（缩至 1/9.7）** |
| Phase 2 合并系统提示词 | `consolidation.md`：**51,237 B** / 880 行 / 7,263 词 | `consolidation_v2.md`：**3,128 B** / 52 行 / 431 词 | **−93.9%（缩至 1/16.4）** |
| Read 路径注入指令 | `read_path.md`：**6,593 B** / 130 行 / 963 词 | `read_path_v2.md`：**2,099 B** / 44 行 / 276 词 | **−68.2%（缩至 1/3.1）** |
| **三段核心提示词合计** | **88,279 B（88.3 KB）/ 1,579 行 / 12,616 词** | **8,380 B（8.4 KB）/ 149 行 / 1,160 词** | **−90.5%** |
| Phase 1 输入包装模板 | `stage_one_input.md`：401 B / 11 行 | `stage_one_input_v2.md`：939 B / 21 行（新增 `git_branch` 提示与防过度归因警示） | +134% |

### 2. 结构层级的激进精简

| 维度 | V1（默认稳定版，`~/.codex/memories`） | V2（新一代架构，`~/.codex/memories_v2`） |
|---|---|---|
| Phase 1 输入处理 | 过滤 JSON 后直接整体按 Token 预算首尾截断 | Rust 实现 **6 级来源优先级分配器** + `8,900 B` 分片 `ExtractionEvidence` |
| Phase 1 输出 Schema | 必填 3 字段：`raw_memory`、`rollout_summary`、`rollout_slug`（可空） | 仅 2 字段：`rollout_summary`（**硬截断 9,000 B**）、`rollout_slug`（非空）；**不再产出 `raw_memory`** |
| Phase 2 产物层级 | 4 层：`raw_memories.md` → `MEMORY.md`（按 `# Task Group` 聚类手册）+ `skills/` → `memory_summary.md` → `rollout_summaries/` | 2 层直连：删除 `raw_memories.md` 与 `MEMORY.md`，由 `rollout_summaries/` 直接合并为 `memory_summary.md`（**<10,000 B 硬校验**，必须含 4 个固定章节标题） |
| 偏好归纳策略 | 激进归纳：“若用户花了按键说明，考虑升格为未来默认”；鼓励产出 `skills/` | 极度克制、防过度泛化：明确区分单次要求与显式跨任务偏好（例：`"show me the plan before editing this"` ≠ `"the user prefers showing plans"`） |
| 读取注入策略 | `read_path.md` 要求默认做 4–6 步 Quick Pass（先搜 `MEMORY.md` 再查 summary） | `read_path_v2.md` 直接用 `memory_summary.md` 里的精确指针干活；仅在额外证据会改变结论时才打开具体 `rollout_summaries/*.md`，禁止投机检索 |
| 迁移策略 | 单写 V1；开启 `dual_write = true` 时在 V1 激活期间并行预热 V2 | 独立 SQLite (`memories_v2`) + 独立目录 + `consolidation_progress.max_thread_count` 就绪度追踪；重置与删除会话同时覆盖双版本 |

---

## 三、启动门禁、配额保护与全量配置默认值

来源：`codex-rs/config/src/types.rs`（L60–L69、L382–L460）、`codex-rs/memories/write/src/start.rs`、`guard.rs`、`lib.rs`、`state/src/runtime/memories.rs`。

### 1. 启动触发条件（`start_memories_startup_task`）
仅在 **根会话（root session）启动** 时异步 `tokio::spawn` 后台运行，以下任一条件直接跳过：
- `config.ephemeral == true`（临时会话，包括合并子 Agent 自身）
- `!config.features.enabled(Feature::MemoryTool)`
- `source.is_non_root_agent()`（子 Agent 不触发）
- State DB 不可用
- `ensure_layout(&root)` 失败（如 `root` 为符号链接）

### 2. 零 Token 清理优先 + 额度熔断守卫（`guard.rs`）
1. **先执行零 Token 清理**：调用 `phase1::prune`，清理 `selected_for_phase2 = 0` 且 `COALESCE(last_usage, source_updated_at)` 超过 `max_unused_days` 的死记录（每批最多 `200` 条）。
2. **再查账号限流余量**：通过 `BackendClient::get_rate_limits_many()` 拉取 `limit_id == "codex"` 的主/副时间窗口（`primary` / `secondary`）。若已触达限流，或任一窗口已用比例 `used_percent > 100 - min_rate_limit_remaining_percent`（默认余量门槛 **25%**，即已用超 **75%**），直接记录 `skipped_rate_limit` 并放弃本次后台记忆任务，避免偷吃用户交互配额。

### 3. 全量配置常量与默认值清单

| 配置项 / 源码常量 | 默认值 | 允许范围 / 备注 | 源码出处 |
|---|---:|---|---|
| `max_rollouts_per_startup` | **2** | `1..=128`（每次启动最多认领抽取的会话数） | `config/src/types.rs` L60 |
| `max_rollout_age_days` | **10 天** | `0..=90`（仅扫描最近 10 天更新过的会话） | `config/src/types.rs` L61 |
| `min_rollout_idle_hours` | **6 小时** | `1..=48`（静默满 6 小时才抽取，避开活跃对话） | `config/src/types.rs` L62 |
| `min_rate_limit_remaining_percent` | **25%** | `0..=100`（主副窗口剩余额度均须 ≥25%） | `config/src/types.rs` L63 |
| `max_raw_memories_for_consolidation` | **256 条** | `1..=4096`（Phase 2 最多载入的 Top-N 记忆） | `config/src/types.rs` L64 |
| `max_unused_days` | **30 天** | `0..=365`（超过 30 天未被引用的记忆淘汰） | `config/src/types.rs` L65 |
| `stage_one::CONCURRENCY_LIMIT` | **8** | Phase 1 并行抽取并发上限（`buffer_unordered(8)`） | `memories/write/src/lib.rs` L85 |
| `stage_one::REASONING_EFFORT` | **Low** | Phase 1 抽取推理强度 | `memories/write/src/lib.rs` L83 |
| `stage_two::REASONING_EFFORT` | **Medium** | Phase 2 合并子 Agent 推理强度 | `memories/write/src/lib.rs` L107 |
| `stage_one::THREAD_SCAN_LIMIT` | **5,000** | 每次启动最多扫描的 `threads` 行数 | `memories/write/src/lib.rs` L88 |
| `stage_one::CONTEXT_WINDOW_PERCENT` | **70%** | 留 30% 给系统词与输出；缺省上限 `150,000 tokens` | `memories/write/src/lib.rs` L96, L103 |
| `JOB_LEASE_SECONDS` / `RETRY_DELAY` | **3,600 秒** | 1 小时任务租约 / 失败后 1 小时退避重试（默认 3 次） | `memories/write/src/lib.rs` L86–87 |
| `stage_two::JOB_HEARTBEAT_SECONDS` | **90 秒** | Phase 2 运行期间每 90 秒续租一次 | `memories/write/src/lib.rs` L111 |
| `PHASE2_SUCCESS_COOLDOWN_SECONDS` | **6 小时** | 上次 Phase 2 成功后 6 小时冷却窗口 | `state/src/runtime/memories.rs` L26 |
| `workspace_diff::MAX_BYTES` | **4 MB** | `phase2_workspace_diff.md` 最大 diff 字节截断 | `memories/write/src/lib.rs` L117 |
| `extension_resources::RETENTION_DAYS` | **14 天** | 扩展资源文件超过 14 天自动清理 | `memories/write/src/lib.rs` L47 |
| `SUMMARY_TOKEN_LIMIT` | **2,500 tokens** | 注入 developer 上下文时 `memory_summary.md` 截断上限 | `ext/memories/src/lib.rs` L16 |

---

## 四、Phase 1 抽取管线：逆向读取与 6 级来源优先级分配器

来源：`codex-rs/memories/write/src/phase1.rs`、`rollout_input.rs`、`phase1_output.rs`。

1. **会话过滤与原子认领**：仅选 `memory_mode = 'enabled'`、属于交互式会话源（`INTERACTIVE_SESSION_SOURCES`）、非当前会话、在 `[10天内, 静默≥6h]` 窗口内，且 `source_updated_at` 晚于既有 `stage1_outputs` 与 `jobs.last_success_watermark` 的线程；在 `BEGIN IMMEDIATE` 事务内校验全局运行中作业数并写入 UUID `ownership_token`。
2. **逆向有界读取（`read_recent_rollout_items`）**：
   - 先读首行校验必须是合法 `SessionMeta`（且不超过 `MAX_RECORD_BYTES = 1 MB`）。
   - 用 `ReverseJsonlScanner` **从文件末尾倒着读**，累计上限 `MAX_ROLLOUT_BYTES = 8 MB`，只保留 `ResponseItem` 与 `InterAgentCommunication`，舍弃心跳事件、Token 账单、风险分等噪声；读完再 `reverse()` 恢复时间正序。
   - **静态指令剥离（`sanitize_response_item_for_memories`）**：清空 `encrypted_content`，剔除 `# AGENTS.md instructions ... </INSTRUCTIONS>` 与 `<skill>...</skill>` 注入块，防止把静态仓库规范误抽成用户长期记忆。
3. **V2 的 6 级来源优先级分配器（`serialize_tiered_input`）**：
   - 多模态媒体替换为 `[image omitted]` / `[audio omitted]`；若识别到 `request_user_input` 调用及非空用户回答，则把「助手提问 + 人类回答」配对升格为 `Human` 级。
   - 每条记录标记来源并进入 6 级优先队列：
     1. `Tier::Human`（`[human user]` — 人类消息 & 问答配对）
     2. `Tier::Final`（`[assistant final]` — 助手最终回复）
     3. `Tier::OtherAgent`（`[other agent]` — 子 Agent 通知与多 Agent 通信）
     4. `Tier::Commentary`（`[assistant commentary]` — 中间过程说明）
     5. `Tier::Context`（`[harness context]` — `<environment_context>` 等框架上下文）
     6. `Tier::Tool`（`[tool]` — 工具调用与输出；其中工具输出单独截断在 `2,000 tokens` 内）
   - 每条单行上限 `MAX_ROW_BYTES = 10,000 B`，并先做一次 `redact_secrets`（`[REDACTED_SECRET]`）脱敏。
   - **预算分配算法**：按 Tier 1 → Tier 6 顺序，在每个 Tier 内部**倒序从最新条目开始装填**直至 70% 上下文预算耗尽，最后**按原始时间正序拼接**，省略处插入 `[... response items omitted ...]`，再切分为每片 ≤ `8,900 B` 的 `ExtractionEvidence` 消息。
4. **严格 JSON Schema + 双重脱敏**：`output_schema_strict = true`；反序列化使用 `#[serde(deny_unknown_fields)]`；输出字段再次 `redact_secrets`；V2 还将 `rollout_summary` 硬截断在 `9,000 B` 内。若输出为空（No-op 门控），执行 `mark_stage1_job_succeeded_no_output`，甚至会顺带删除该线程旧的 `stage1_outputs` 行并触发 Phase 2 清理。

---

## 五、Phase 2 全局合并：Git 基线 Diff、单机分布式锁与沙盒约束

来源：`codex-rs/memories/write/src/phase2.rs`、`workspace.rs`、`workspace_lock.rs`、`storage.rs`、`runtime.rs`。

### 1. 双层锁机制（进程锁 + SQLite 租约）
- **外部文件锁 `MemoryWorkspaceLock`**：锁文件放在工作区目录**外部同级**（`~/.codex/memories.lock` / `memories_v2.lock`），采用非阻塞 `try_lock()`。特意放外部是为了确保 Git 基线重置或记忆清空不会替换锁文件 inode，避免并发导入与合并踩踏。
- **SQLite 全局单例作业锁**：`jobs(kind='memory_consolidate_global', job_key='global')`，带 `6 小时` 成功冷却、`1 小时` 租约、`90 秒` 心跳续租。Agent 跑完关闭后、重置 Git 基线前会**再次 heartbeat 确认仍持有锁**，防止租约过期后把新 worker 的工作区覆盖掉。

### 2. 确定性落盘 + Git Diff 驱动增量与遗忘
1. **Top-N 筛选与淘汰排序（`get_phase2_input_selection`）**：
   - 窗口过滤：`last_usage >= cutoff`（最近 30 天用过），或从未用过但 `source_updated_at >= cutoff`。
   - 价值排序：`usage_count DESC` → `COALESCE(last_usage, source_updated_at) DESC` → `source_updated_at DESC` → `thread_id DESC`。
   - **反抖动重排**：选出 Top 256 后，在落盘前统一按 **`thread_id ASC` 升序排列**！这样即使某条记忆的引用次数变化导致排名上升，也不会引起 `raw_memories.md` 块顺序乱跳、制造无意义的 Git Diff 噪声。
2. **文件同步与清理**：
   - `rollout_summaries/` 文件名采用 `YYYY-MM-DDTHH-MM-SS-<4位base62短哈希>-<slug>.md`（时间优先从 UUIDv7 提取），不在 Top-N 内的旧摘要直接删除。
   - 清理 `extensions/*/resources/` 下时间戳早于 14 天的 `.md` 文件。
   - V1 重建 `raw_memories.md`；V2 跳过不建。
3. **Git 判脏与零成本短路**：
   - 删掉上轮遗留的 `phase2_workspace_diff.md`，与 `~/.codex/memories/.git` 基线做 `diff_since_latest_init`。
   - 若 **无 diff 且产物校验通过**（无软链接、V1 有 `MEMORY.md`、首行 `v1`、V2 满足 `<10,000 B` 且含 4 固定标题），**直接标记成功并退出，零 LLM 调用**！
4. **沙盒化合并子 Agent 的 7 层权限约束（`phase2.rs` L310–L375）**：
   - `cwd = memory_root`（写权限仅绑定记忆目录）
   - `ephemeral = true` + `generate_memories = false` + `use_memories = false`（绝不自产记忆、不循环反馈）
   - `notify = None` + `include_apps_instructions = false`（后台静默，不发用户通知）
   - `mcp_servers = {}`（清空所有 MCP 工具）
   - `approval_policy = AskForApproval::Never`（无人值守）
   - 强制禁用 `Collab`、`MemoryTool`、`Apps`、`Plugins`、`SkillMcpDependencyInstall`（彻底阻断递归派发子 Agent 与插件安装）
   - 托管沙盒下：`PermissionProfile::workspace_write_with(&[root], NetworkSandboxPolicy::Restricted, exclude_tmpdir_env_var=true, exclude_slash_tmp=true)`（**断网 + 排除 `/tmp` + 仅限记忆根目录可写**）
5. **收尾与防残留**：
   - Agent 正常终止后，10 秒超时关闭线程并从 `ThreadManager` 移除；校验产物并清理任何软链接；确认锁仍有效后，**先删除 `phase2_workspace_diff.md` 再调用 `reset_git_repository`**（防止被遗忘的旧记忆留在 diff 文件或不可达 Git 对象中）；最后在 SQLite 事务中重写 `selected_for_phase2 = 1` 快照集合并更新 `consolidation_progress.max_thread_count`。

---

## 六、闭环读取、引用回流、专用工具与扩展生态

### 1. 读取路径与引用回流（`ext/memories` + `memories/read` + `core/memory_usage.rs`）
- **开发指令注入**：`MemoriesExtension` 在线程启动时读取 `memory_summary.md`，按 `2,500 tokens` 截断；V2 进一步切片为每段 ≤ `8,900 B` 的 `MemoryContextFragment::ReadInstructions`，以 `developer_policy` 角色注入。配置热更新时锁定线程初始 `MemoryVersion`，防止中途摘要与检索工具跨命名空间错位。
- **双通道使用遥测**：
  1. **显式引用闭环**：模型使用历史记忆后，在最终回复末尾输出 `<oai-mem-citation>`（含 `<citation_entries>` 文件行号范围 + `<rollout_ids>` UUID 列表，明确禁止写进 PR 信息中）。`citations.rs` 解析出 `ThreadId` 列表后调用 `record_stage1_output_usage`，在 SQLite 事务内原子递增 `usage_count` 并更新 `last_usage`。
  2. **隐式 Shell AST 监测**：`usage.rs` 与 `core/memory_usage.rs` 在 `exec_command` 执行后用 `parse_shell_script` 解析读/搜路径，自动归类 `memory_md / memory_summary / raw_memories / rollout_summaries / skills` 与 `v1 / v2` 版本并上报 OTel 指标 `codex.memories.usage`。

### 2. 记忆专用工具（`dedicated_tools = true` 启用）
`codex-rs/ext/memories/src/tools/` 在 `memories` 命名空间下暴露 4 个严格拒绝对路径逃逸与软链接的本地工具：
- `memories.list`：分页列目录（默认/上限 `2,000` 条），自动跳过 `.git` 等隐藏项与软链接。
- `memories.read`：按行号区间读取（默认 `20,000 tokens` 上限）。
- `memories.search`：多关键词文本检索（上限 `200` 条，支持 `Any` / `AllOnSameLine` / `AllWithinLines { line_count }` 最小滑窗去冗余匹配，以及忽略标点大小写的 `normalized` 模式）。
- `memories.add_ad_hoc_note`：仅当用户明确要求「记住/忘掉/修改」时使用，按严格正则 `^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]{0,79}\.md$` 以 `create_new(true)` 只追加写入 `extensions/ad_hoc/notes/`，**绝不允许直接改写生成物**。

### 3. 扩展机制与外部 Agent（Claude Code）记忆迁移
- **扩展协议**：任何放在 `<memory_root>/extensions/<name>/` 下且含 `instructions.md` 的目录，都会被自动注入 Phase 2 提示词；`resources/` 下带时间戳前缀的文件保留 `14 天`，超期删除后会出现在 Git Diff 中，提示合并 Agent 清除仅依赖该过期资源的记忆。
- **外部 Agent 导入（`external-agent-migration`）**：自动探测外部 Agent 目录下的 `projects/<project-key>/memory/*.md`，从最新 `.jsonl` 会话逆推绝对 `cwd` 写入 `scope.json`，同时加锁 V1 与 V2 双工作区（防半导入），写入 `extensions/external_agent_import/resources/` 并触发 Phase 2 合并；解释规则明确要求**不伪造 Codex `thread_id` 与日期**，非 `MEMORY.md` 主题文件保持渐进式按需读取，不强行塞进 `User Profile / User preferences`。
