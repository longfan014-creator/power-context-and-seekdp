<div align="center">

# ⚡ PowerContext × seekdb — OceanBase 2026 初赛全景实现

**面向 AI 原生数据库与智能体上下文工程的全栈源码补丁、内核深度优化、AMD GPU 向量加速与生态应用集合**

[![Competition](https://img.shields.io/badge/OceanBase-2026%20初赛-0066FF?style=flat-square)](https://github.com/longfan014-creator/power-context-and-seekdp)
[![PowerContext](https://img.shields.io/badge/PowerContext-95%2F95%20Public%20Tests-2EA44F?style=flat-square)](powercontext/README.md)
[![seekdb FTS](https://img.shields.io/badge/seekdb%20FTS-%2B10.3%25%20Tokenize%20Speedup-FF6A00?style=flat-square)](seekdb/README.md#全文检索)
[![seekdb Kernel](https://img.shields.io/badge/seekdb%20Kernel-68%20Files%20%7C%20AI%20%2B%20File%20SQL-7B61FF?style=flat-square)](seekdb/README.md#内核功能)
[![AMD GPU](https://img.shields.io/badge/AMD%20ROCm-hipVS%20%2F%20CAGRA%20ANN-ED1C24?style=flat-square)](seekdb/README.md#amd-gpu-向量索引)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-Dify%20Chatflow%20%2B%20Gaode%20Skill-0EA5E9?style=flat-square)](#生态应用与-agent-skill)

[全景总览](#全景成果总览) · [系统架构](#全栈技术架构) · [PowerContext 十题](#powercontext-上下文工程10-道代码题) · [seekdb 三大内核](#seekdb-内核优化与-amd-gpu-向量加速) · [生态应用](#生态应用与-agent-skill) · [快速复现](#快速复现指南) · [目录结构](#仓库目录结构)

</div>

---

> [!NOTE]
> 本仓库系统性归档 OceanBase 2026 初赛中的 **6 大技术方向** 实现：包含 **PowerContext** 10 道上下文工程代码题、**seekdb** 全文检索 / AI 内核与文件 SQL / AMD GPU CAGRA 向量索引三大核心源码补丁，以及 **Dify 知识侦探社** 与 **高德周边步行推荐 Skill** 生态落地。所有核心数据库与框架改动均以**可直接基于上游基线 `git apply` 复现的干净 Git Patch** 发布。

## 全景成果总览

| 方向 | 核心工程范围 | 交付形态与规模 | 工作区验证与实测记录 | 详细文档 |
| --- | --- | --- | --- | :---: |
| **PowerContext 十题** | CSV / Pi / PDF 多源采集、HTTP 重排、增量上下文、数量触发、Embedding 并发合并、来源生命周期、UTF-8 证据选择、seekdb 混合检索 | 2 份 Patch（`31 + 2` 文件，~241 KB） | 交接版 **95/95 公开自测全部通过**；第 10 题追加修订额外通过 **129 项补充回归** | [复现说明](powercontext/README.md) |
| **seekdb 全文检索** | IK 词典与索引构建优化、倒排合并、Top-K 搜索优化、线程内有界 `TOKENIZE` 结果缓存 | `fts-cand26.patch`（32 文件）+ 增量对照补丁 | **32 项 mysqltest + 15,197 IK + 2,731 FTS + 402 SQL 回归**；分词类较 cand24 **提速 10.3%** | [FTS 详情](seekdb/README.md#全文检索) |
| **seekdb 内核功能** | AI 函数增强（结构化 Prompt / Embed 分批 / Rerank）、原生 CSV/JSONL/Parquet 文件 SQL 与导出、事务内触发 + 后台异步 AI 列 | `kernel-ai-and-file-sql.patch`（68 文件，~306 KB） | **8 项公开 mysqltest + 39 条 AI 函数检查 + 35 条文件 SQL 检查**全通过 | [内核详情](seekdb/README.md#内核功能) |
| **seekdb AMD GPU 向量索引** | 基于 AMD `gfx1100` / ROCm 7.2.4 与 `hipVS/cuVS` C ABI 桥接层接入 CAGRA 后端、`dbms_vector.batch_knn`、落盘重启与 VSAG 安全回退 | `amd-gpu-cagra.patch`（25 文件，~127 KB） | 提供完整 **GPU Smoke Test、DDL 持久化重启校验、CPU/VSAG 自动回退检查** | [GPU 详情](seekdb/README.md#amd-gpu-向量索引) |
| **Dify 知识侦探社** | Dify 1.9.1 九节点 Chatflow + Python HTTP Bridge + PowerContext 1.2.0 持久记忆与版本化学习资料检索 | Docker Compose + 完整后端与单测/集成测试 | 本地 DSL / 文本 / 集成回归全绿，曾在真实 Dify 完成 **9 节点端到端验证** | [部署文档](ecosystem/dify/README.md) |
| **高德周边步行推荐** | 真实 POI 召回 + 原始秒级步行路线核验 + 硬/软约束分离与确定性排序的防幻觉 Skill | 标准化 `SKILL.md` 工作流规范 | 完整覆盖坐标保护、秒级时间门槛、失败降级与 Prompt 注入隔离 | [查看 Skill](ecosystem/gaode/SKILL.md) |

---

## 全栈技术架构

```mermaid
flowchart TB
    subgraph L1["应用与生态层 (Ecosystem)"]
        DIFY["Dify 知识侦探社<br/>9-Node Chatflow + Bridge API"]
        GAODE["高德周边步行推荐 Skill<br/>真实 POI + 秒级步行核验"]
    end

    subgraph L2["上下文工程层 (PowerContext — 10 道代码题)"]
        INGEST["多源采集<br/>CSV 行级 / Pi 会话分支 / PDF 全页引用"]
        PIPE["记忆编排管线<br/>Embedding 并发合并 · 数量触发 · 增量上下文 · 来源生命周期"]
        RETRIEVE["精准召回与组装<br/>seekdb 单 SQL 混合检索 → HTTP Rerank → UTF-8 预算证据选择"]
        INGEST --> PIPE --> RETRIEVE
    end

    subgraph L3["AI 原生数据库内核层 (seekdb — 三大源码方向)"]
        FTS["全文检索优化 (cand26)<br/>IK 词典 · 倒排合并 · Top-K · TOKENIZE 缓存"]
        KERNEL["AI 内核与文件 SQL<br/>AI 函数增强 · CSV/JSONL/Parquet 扫描 · 异步 AI 列"]
        GPU["AMD GPU 向量索引<br/>hipVS/cuVS CAGRA · dbms_vector.batch_knn · VSAG 回退"]
    end

    DIFY --> PIPE
    RETRIEVE --> FTS
    RETRIEVE --> KERNEL
    KERNEL -.->|"向量索引联动"| GPU
```

---

## PowerContext 上下文工程（10 道代码题）

基于上游 `oceanbase/powercontext`（基线提交 `dab24006`），通过 [`powercontext/competition.patch`](powercontext/competition.patch)（31 个文件）与 [`powercontext/evidence-follow-up.patch`](powercontext/evidence-follow-up.patch)（第 10 题格式对齐与引用一致性追加修订）完整实现全部 10 道竞赛题目：

| 题号 | 模块与核心能力 | 测试目标 | 交接版公开测试 |
| :---: | --- | --- | :---: |
| **#2** | **CSV 行级采集与原始记录回查**（`sources/csv_rows.py`） | `test-csv` | `17 / 17` |
| **#3** | **Pi 会话分支采集与断点恢复**（`sources/pi_session.py`） | `test-pi` | `15 / 15` |
| **#4** | **PDF 全页解析、页码定位与引用检索**（`sources/pdf_pages.py`） | `test-pdf` | `6 / 6` |
| **#5** | **HTTP 重排服务对接与跨批次排序**（`memory/http_reranker.py`） | `test-rerank` | `10 / 10` |
| **#6** | **增量上下文打包与完整重建**（`runtime/context_pack.py`） | `test-incremental` | `14 / 14` |
| **#7** | **按新增来源条目数触发记忆处理**（`runtime/artifact_processing.py`） | `test-count-trigger` | `17 / 17` |
| **#8** | **Embedding 请求并发合并与向量缓存**（`inference/coalescing.py`） | `test-embedding` | `8 / 8` |
| **#9** | **来源撤回后的记忆停用与恢复**（`runtime/source_lifecycle.py`） | `test-lifecycle` | `4 / 4` |
| **#10** | **相关性 × UTF-8 字节预算证据选择**（`runtime/evidence_selection.py`） | `test-evidence` | `3 / 3`（+129 补充回归） |
| **#11** | **seekdb 混合检索单 SQL 融合召回**（`persistence/seekdb/memory_index.py`） | `test-hybrid` | `1 / 1` |

> 完整环境要求与分步测试说明见 [`powercontext/README.md`](powercontext/README.md)。

---

## seekdb 内核优化与 AMD GPU 向量加速

三个独立源码方向各自对应干净可应用的 Git Patch，详细构建与基准步骤见 [`seekdb/README.md`](seekdb/README.md)。

### 1. 全文检索性能优化（`seekdb/fts-cand26.patch`）

- **改动范围**：累计优化 **32 个核心 C++ 文件**，覆盖全文索引构建、IK 词典查询、倒排链合并（DAAT）、Top-K 剪枝，并在第八轮交付中为 `TOKENIZE` 引入**线程内有界结果缓存**（缓存键严格绑定原文、排序规则、分词器与规范化参数）。
- **基准对照**（两核固定负载、独立实例交替 4 组 `fts_large_bench.sh`）：

| 基准项 | cand24 对照 | cand26 优化版 | 性能提升 |
| --- | :---: | :---: | :---: |
| **分词类综合表现** | Baseline | **cand26** | **+10.3%** |
| **IK 分词单次平均耗时** | `0.1999 ms` | **`0.1694 ms`** | **-15.3% 延迟** |
| **BENG 分词单次平均耗时** | `0.1703 ms` | **`0.1612 ms`** | **-5.3% 延迟** |
| **回归覆盖** | — | 15,197 IK + 2,731 FTS + 402 SQL + 32 mysqltest | **全部通过** |

> 仓库同时提供 [`seekdb/fts-incremental-from-cand24.patch`](seekdb/fts-incremental-from-cand24.patch)，可通过 `git apply --reverse` 一键还原出 `cand24` 对照版本进行 A/B 复测。

### 2. AI 函数、原生文件 SQL 与异步 AI 列（`seekdb/kernel-ai-and-file-sql.patch`）

累计修改 **68 个内核文件**（附带 [`COMPETITION_KERNEL_NOTES.md`](seekdb/README.md#内核功能) 集成文档）：

- **AI 函数增强**：补齐结构化 Prompt 独立 System Message 注入、Provider 配置校验、Embedding 批量与维度校验、Rerank 索引响应校验。
- **原生文件 SQL（零 Arrow 运行时依赖）**：内置 `T_FUN_SYS_FILE_TABLE` 流式文件表算子，支持 **CSV / JSONL / Parquet（V1/V2、多 Row Group、NULL 与列裁剪）** 直接查询与安全 CSV 导出；每次执行重新绑定元数据防陈旧缓存，`enable_file_sql` 默认关闭且严格受 `secure_file_priv` 约束。
- **事务级异步 AI 列**：在系统表持久化 AI 列定义与任务队列，业务事务内通过触发器自动失效并入队，后台 **4 线程 `AiColumnService` Worker** 抢占并按请求组单事务发布结果；同步打通逻辑更新计划与向量索引辅助表联动维护（含回滚语义）。

### 3. AMD GPU 向量索引加速（`seekdb/amd-gpu-cagra.patch`）

基于 AMD `gfx1100` / ROCm 7.2.4 与 `hipVS/cuVS`，通过轻量化 **C ABI 桥接库**（`tools/hipvs_bridge`）将 GPU CAGRA 索引接入 seekdb 向量适配器，避免侵入主干 C++ 类型：

- **编译与按索引按需启用**：默认 `OB_BUILD_CUVS=OFF` 零影响 CPU 构建；开启后支持单索引声明 `lib=cuvs`，其余 `lib=vsag` 索引保持原样。
- **全场景安全回退**：过滤条件、删除标记、索引过期或 GPU 不可用时自动无缝回退至 VSAG，保障查询正确性；配套 `dbms_vector.batch_knn` 批量 ANN 与 DDL 落盘重启检查。

```sql
-- 1. 按索引启用 hipVS/cuVS CAGRA 后端（稠密 L2）
CREATE TABLE items (
  id BIGINT PRIMARY KEY,
  embedding VECTOR(128),
  VECTOR INDEX idx_embedding(embedding)
    WITH (distance=l2, type=hnsw, lib=cuvs)
);

-- 2. 一键批量 GPU ANN 检索并落表
CALL dbms_vector.batch_knn("items", "query_vectors", 10, "batch_results");
```

---

## 生态应用与 Agent Skill

### 🔍 Dify 知识侦探社（[`ecosystem/dify/`](ecosystem/dify/README.md)）

基于 **Dify 1.9.1 + PowerContext 1.2.0** 构建的三案件互动问答应用：
- **架构设计**：Dify 9 节点 Chatflow DSL（[`smart-knowledge-assistant.yml`](ecosystem/dify/smart-knowledge-assistant.yml)）编排对话与闯关流转，Python Bridge（[`backend/app.py`](ecosystem/dify/backend/app.py)）通过 Bearer + HMAC 签名鉴权、请求幂等校验与乐观锁 `expected_revision` 对接 PowerContext HTTP API。
- **核心能力**：自动写入版本化学习资料并按 FTS 检索返回带来源引用；以玩家私密代号隔离 Scope，实现跨会话进度恢复与学习约定记忆。

### 🚶 高德周边步行推荐 Skill（[`ecosystem/gaode/SKILL.md`](ecosystem/gaode/SKILL.md)）

面向真实地理工具调用的高可靠性 Agent Skill：
- **严格核验链路**：保留用户原始经纬度不私自纠偏 → 仅召回同城真实 POI → 逐一调用步行路线规划并以**原始秒数**执行时间门槛（避免四舍五入放行超时地点）。
- **防幻觉与安全护栏**：明确分离硬限制与软偏好，禁止虚构评分/营业状态或拼凑不同路径的距离与耗时，并将所有 POI 文本严格视为不可信数据以防指令注入。

---

## 快速复现指南

### 1. PowerContext 补丁应用与公开自测（Linux x86_64 / WSL2）

```bash
git clone https://github.com/oceanbase/powercontext.git ../powercontext
git -C ../powercontext switch --detach dab240063bfcfa7917898dc44da4baadb3747bd0
git -C ../powercontext apply --check "$PWD/powercontext/competition.patch"
git -C ../powercontext apply "$PWD/powercontext/competition.patch"

make -C ../powercontext/competition install
make -C ../powercontext/competition check-baseline
make -C ../powercontext/competition test

# 可选：应用第 10 题追加修订并聚焦复测
git -C ../powercontext apply "$PWD/powercontext/evidence-follow-up.patch"
make -C ../powercontext/competition test-evidence
```

### 2. seekdb 三大方向补丁应用

```bash
# A. 全文检索（FTS cand26）
git clone https://github.com/oceanbase/seekdb.git ../seekdb-fts
git -C ../seekdb-fts switch --detach 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-fts apply "$PWD/seekdb/fts-cand26.patch"

# B. AI 函数 + 文件 SQL + 异步 AI 列（使用独立 worktree）
git -C ../seekdb-fts worktree add --detach "$PWD/../seekdb-kernel" 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-kernel apply "$PWD/seekdb/kernel-ai-and-file-sql.patch"

# C. AMD GPU CAGRA 向量索引（4.5.0.1 GPU 基线）
git clone https://github.com/zihaomu/seekdb.git ../seekdb-gpu
git -C ../seekdb-gpu switch --detach de5be277d4398b0cad018a666a54be0d99470543
git -C ../seekdb-gpu apply "$PWD/seekdb/amd-gpu-cagra.patch"
```

### 3. Dify 知识侦探社启动与本地回归

```bash
cd ecosystem/dify
bash deploy.sh                               # 首次自动生成 .env 与随机 Token 并拉起容器
python -m pip install -r requirements-dev.txt
python tests/check_dsl.py                    # 校验 Dify Chatflow DSL 结构
python tests/check_story_text.py             # 校验剧情文本归一化逻辑
```

---

## 仓库目录结构

<details open>
<summary>点击展开 / 折叠完整目录树</summary>

```text
power-context-and-seekdp/
├── README.md                                  # 项目全景总览与导航（本文件）
├── powercontext/
│   ├── README.md                              # PowerContext 十道代码题复现与测试明细
│   ├── competition.patch                      # 主补丁（31 文件，对应交接快照 49cce331）
│   ├── evidence-follow-up.patch               # 第 10 题证据选择格式与引用一致性追加补丁
│   └── LICENSE                                # 上游许可证
├── seekdb/
│   ├── README.md                              # FTS / 内核 / AMD GPU 三方向构建与评测指南
│   ├── fts-cand26.patch                       # 全文检索第八轮优化补丁（32 文件）
│   ├── fts-incremental-from-cand24.patch      # cand24 → cand26 增量对照补丁（TOKENIZE 缓存）
│   ├── kernel-ai-and-file-sql.patch           # AI 函数 + 文件 SQL + 异步 AI 列统一补丁（68 文件）
│   ├── amd-gpu-cagra.patch                    # AMD hipVS/cuVS CAGRA 向量索引补丁（25 文件）
│   ├── LICENSE                                # 上游许可证
│   └── NOTICE                                 # 上游版权与组件声明
└── ecosystem/
    ├── dify/                                  # Dify 知识侦探社完整工程
    │   ├── README.md                          # 部署、Dify 接入与测试说明
    │   ├── compose.yaml                       # PowerContext + Detective Bridge 编排
    │   ├── deploy.sh                          # 一键初始化与启动脚本
    │   ├── smart-knowledge-assistant.yml      # Dify 9 节点 Chatflow DSL
    │   ├── backend/                           # Bridge 服务与 Dockerfile
    │   ├── data/                              # 案件库（cases.json）与学习资料（knowledge.json）
    │   └── tests/                             # DSL、剧情文本与集成回归测试
    └── gaode/
        └── SKILL.md                           # 高德周边步行推荐 Agent Skill 规范
```

</details>

---

## 说明与开源许可

> [!IMPORTANT]
> 本仓库文档中记录的测试通过项与基准性能数据均来源于本地/工作区验证记录；正式赛题质量、性能与评分以 **OceanBase 2026 比赛平台** 官方评测结果为准。

- PowerContext 与 seekdb 的上游开源许可证及适用声明随补丁一并保留：
  [PowerContext LICENSE](powercontext/LICENSE) · [seekdb LICENSE](seekdb/LICENSE) · [seekdb NOTICE](seekdb/NOTICE)
