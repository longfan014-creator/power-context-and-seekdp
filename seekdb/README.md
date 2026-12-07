# seekdb 源码改动与复现

全文检索与内核功能分别基于上游比赛提交 `5bce9e06d1281347ad61344e4b01fab9158c58a2`。AMD GPU 补丁使用 4.5.0.1 开发分支快照。三个方向各自使用独立 checkout。[比赛基线](https://github.com/oceanbase/seekdb/commit/5bce9e06d1281347ad61344e4b01fab9158c58a2) · [GPU 基线](https://github.com/zihaomu/seekdb/commit/de5be277d4398b0cad018a666a54be0d99470543)

## 全文检索

[cand26 源码补丁](fts-cand26.patch) 来自第八轮交付包，累计修改 32 个文件，覆盖索引构建、IK 字典、倒排合并及 Top-K 搜索。第八轮为成功的 `TOKENIZE` 结果增加有界的线程内缓存，缓存键包含原文、排序规则、分词器及规范化参数。

在本仓库根目录准备候选副本。

```bash
git clone https://github.com/oceanbase/seekdb.git ../seekdb-fts
git -C ../seekdb-fts switch --detach 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-fts apply --check "$PWD/seekdb/fts-cand26.patch"
git -C ../seekdb-fts apply "$PWD/seekdb/fts-cand26.patch"
```

使用基线的 CMake 构建流程分别构建两个版本。以固定核数和相同负载，在独立测试实例上交替运行上游 `tools/benchmark/fts_large_bench.sh`。脚本会重建其测试库。[上游基准脚本](https://github.com/oceanbase/seekdb/blob/5bce9e06d1281347ad61344e4b01fab9158c58a2/tools/benchmark/fts_large_bench.sh)

2026-11-05 的 cand26 记录包括 15,197 条 IK 分词回归、2,731 条全文检索专项回归、402 条 SQL 回归及 32 项 mysqltest。两核完整工作量交替 4 组后，分词类较 cand24 提升 10.3%。其中 IK 单次平均 0.1999 ms → 0.1694 ms，BENG 单次平均 0.1703 ms → 0.1612 ms。

复现这组对照时，可在另一份已应用 cand26 的副本中用 `git apply --reverse` 撤回 [cand24 到 cand26 的增量补丁](fts-incremental-from-cand24.patch)，得到对照版。

## 内核功能

[AI 函数、文件 SQL 与 AI 列补丁](kernel-ai-and-file-sql.patch) 涵盖结构化提示、Embedding 分批、Rerank 响应检查、CSV/JSONL/Parquet 查询、CSV 导出和异步 AI 列的事务内任务入队与结果发布。补丁内含 `COMPETITION_KERNEL_NOTES.md`，列出了原生构建之后可运行的集成检查命令。

```bash
git -C ../seekdb-fts worktree add --detach "$PWD/../seekdb-kernel" 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-kernel apply --check "$PWD/seekdb/kernel-ai-and-file-sql.patch"
git -C ../seekdb-kernel apply "$PWD/seekdb/kernel-ai-and-file-sql.patch"
```

2026-11-05 的内核联合版本记录了 8 项公开 mysqltest、39 条 AI 函数 SQL 检查和 35 条文件 SQL 检查。补丁涉及的 68 个文件已与该联合版本核对内容。集成测试使用本地模型桩和隔离数据目录。

## AMD GPU 向量索引

[AMD hipVS/cuVS 补丁](amd-gpu-cagra.patch) 给稠密 L2 向量索引提供按索引启用的 CAGRA 后端，并加入 `dbms_vector.batch_knn`、向量索引构建与落盘、重启加载和 VSAG 回退检查。

```bash
git clone https://github.com/zihaomu/seekdb.git ../seekdb-gpu
git -C ../seekdb-gpu switch --detach de5be277d4398b0cad018a666a54be0d99470543
git -C ../seekdb-gpu apply --check "$PWD/seekdb/amd-gpu-cagra.patch"
git -C ../seekdb-gpu apply "$PWD/seekdb/amd-gpu-cagra.patch"
```

应用后从 `docs/gpu-vector-index-hipvs-cuvs/README.md` 查看桥接库构建、`OB_BUILD_CUVS=ON` 配置、SQL 示例与 GPU 检查。该文档描述第一阶段环境 AMD `gfx1100` / ROCm 7.2.4。随后加入的重启检查位于 `docs/gpu-vector-index-hipvs-cuvs/validation/run_ddl_persistence_smoke.sh`。
