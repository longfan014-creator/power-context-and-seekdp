# PowerContext 十道代码题

[主补丁](competition.patch) 对应 2026-11-01 的交接快照 `49cce331193f304b869909250bcb194a6dd1e128`，在交接版中重做了 PDF 与原文证据选择。[证据选择追加补丁](evidence-follow-up.patch) 将封装格式与普通 Prepared Context 对齐，并补上引用一致性检查。追加补丁中的两个文件与 2026-11-04 核对过的修订版逐字一致。

## 公开自测

在 Linux x86_64 或 WSL2 的 Linux 文件系统中运行。需要 Git、make、uv 和 Python 3.12。公开测试使用嵌入式 seekdb 和本地样例。

在本仓库根目录运行以下命令。[上游比赛自测说明](https://github.com/oceanbase/powercontext/blob/dab240063bfcfa7917898dc44da4baadb3747bd0/competition/README.md)

```bash
git clone https://github.com/oceanbase/powercontext.git ../powercontext
git -C ../powercontext switch --detach dab240063bfcfa7917898dc44da4baadb3747bd0
git -C ../powercontext apply --check "$PWD/powercontext/competition.patch"
git -C ../powercontext apply "$PWD/powercontext/competition.patch"
make -C ../powercontext/competition install
make -C ../powercontext/competition check-baseline
make -C ../powercontext/competition test
```

| 题号 | 实现 | 公开测试目标 | 交接版通过数 |
| --- | --- | --- | ---: |
| 2 | CSV 行级采集与原始记录回查 | `test-csv` | 17 |
| 3 | Pi 会话分支采集与断点恢复 | `test-pi` | 15 |
| 4 | PDF 全页解析、页码与引用检索 | `test-pdf` | 6 |
| 5 | HTTP 重排与跨批次排序 | `test-rerank` | 10 |
| 6 | 增量上下文及完整重建 | `test-incremental` | 14 |
| 7 | 按新增来源条目数触发记忆处理 | `test-count-trigger` | 17 |
| 8 | Embedding 并发合并与向量缓存 | `test-embedding` | 8 |
| 9 | 来源撤回后的记忆停用与恢复 | `test-lifecycle` | 4 |
| 10 | 按相关性与 UTF-8 字节预算选择证据 | `test-evidence` | 3 |
| 11 | seekdb 混合检索单 SQL 召回 | `test-hybrid` | 1 |

全部 95 项的记录对应主补丁。后续第 10 题修订的记录为 3 项公开测试和 129 项补充回归通过。可在应用主补丁后应用追加补丁并聚焦复测。

```bash
git -C ../powercontext apply "$PWD/powercontext/evidence-follow-up.patch"
make -C ../powercontext/competition test-evidence
```

PDF 与证据选择有独立开发集测量。正式质量门槛需以比赛平台结果核验。
