# PowerContext 十道代码题实现与复现

本目录包含 **PowerContext** 初赛十道代码题的源码补丁与公开自测指南，基于上游 [`oceanbase/powercontext`](https://github.com/oceanbase/powercontext) 提交 `dab240063bfcfa7917898dc44da4baadb3747bd0`。

> [!NOTE]
> - **主补丁** [`competition.patch`](competition.patch)（31 个文件）对应 2026-11-01 交接快照 `49cce331193f304b869909250bcb194a6dd1e128`，在交接版中重做了 PDF 解析与原文证据选择。
> - **追加补丁** [`evidence-follow-up.patch`](evidence-follow-up.patch)（2 个文件）将第 10 题证据选择封装格式与普通 Prepared Context 对齐，并补齐引用一致性检查（与 2026-11-04 核对修订版逐字一致）。

---

## 题目清单与测试记录

| 题号 | 核心功能实现 | 关键源码路径 | 公开测试目标 | 交接版通过数 |
| :---: | --- | --- | --- | :---: |
| **2** | CSV 行级采集与原始记录回查 | `sources/csv_rows.py` | `test-csv` | **17** |
| **3** | Pi 会话分支采集与断点恢复 | `sources/pi_session.py` | `test-pi` | **15** |
| **4** | PDF 全页解析、页码与引用检索 | `sources/pdf_pages.py` | `test-pdf` | **6** |
| **5** | HTTP 重排与跨批次排序 | `builtin/artifacts/memory/http_reranker.py` | `test-rerank` | **10** |
| **6** | 增量上下文及完整重建 | `builtin/runtime/context_pack.py` | `test-incremental` | **14** |
| **7** | 按新增来源条目数触发记忆处理 | `builtin/runtime/artifact_processing.py` | `test-count-trigger` | **17** |
| **8** | Embedding 并发合并与向量缓存 | `builtin/inference/coalescing.py` | `test-embedding` | **8** |
| **9** | 来源撤回后的记忆停用与恢复 | `builtin/runtime/source_lifecycle.py` | `test-lifecycle` | **4** |
| **10** | 按相关性与 UTF-8 字节预算选择证据 | `builtin/runtime/evidence_selection.py` | `test-evidence` | **3**（追加版 +129 回归） |
| **11** | seekdb 混合检索单 SQL 召回 | `builtin/persistence/seekdb/memory_index.py` | `test-hybrid` | **1** |
| **合计** | **10 道代码题全覆盖** | **31 个源码与测试文件** | `make test` | **95 / 95** |

---

## 公开自测复现步骤

### 环境要求

- 操作系统：**Linux x86_64** 或 **WSL2**（需在 Linux 原生文件系统中执行）
- 基础依赖：`Git`、`make`、`uv`、`Python 3.12`
- 公开测试使用嵌入式 seekdb 与本地样例数据，详见[上游比赛自测说明](https://github.com/oceanbase/powercontext/blob/dab240063bfcfa7917898dc44da4baadb3747bd0/competition/README.md)。

### 1. 应用主补丁并运行全部 95 项公开自测

在**本仓库根目录**运行：

```bash
git clone https://github.com/oceanbase/powercontext.git ../powercontext
git -C ../powercontext switch --detach dab240063bfcfa7917898dc44da4baadb3747bd0
git -C ../powercontext apply --check "$PWD/powercontext/competition.patch"
git -C ../powercontext apply "$PWD/powercontext/competition.patch"

make -C ../powercontext/competition install
make -C ../powercontext/competition check-baseline
make -C ../powercontext/competition test
```

### 2. 应用第 10 题追加修订并聚焦复测

主补丁验证通过后，可继续应用证据选择追加补丁（记录为 **3 项公开测试 + 129 项补充回归通过**）：

```bash
git -C ../powercontext apply "$PWD/powercontext/evidence-follow-up.patch"
make -C ../powercontext/competition test-evidence
```

> [!TIP]
> PDF 与证据选择另配有独立开发集测量；正式质量门槛请以比赛平台评测结果为准。
