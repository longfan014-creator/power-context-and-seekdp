# seekdb 源码改动与复现指南

本目录归档 **seekdb** 三个独立方向的完整源码补丁与验证说明。三个方向互不干扰，请各自使用独立 checkout 或 worktree 复现：

| 方向 | 补丁文件 | 上游基线 | 涉及文件数 |
| --- | --- | --- | :---: |
| **全文检索（FTS）** | [`fts-cand26.patch`](fts-cand26.patch) / [`fts-incremental-from-cand24.patch`](fts-incremental-from-cand24.patch) | [`oceanbase/seekdb@5bce9e06`](https://github.com/oceanbase/seekdb/commit/5bce9e06d1281347ad61344e4b01fab9158c58a2) | 32 / 1 |
| **AI 内核与文件 SQL** | [`kernel-ai-and-file-sql.patch`](kernel-ai-and-file-sql.patch) | [`oceanbase/seekdb@5bce9e06`](https://github.com/oceanbase/seekdb/commit/5bce9e06d1281347ad61344e4b01fab9158c58a2) | 68 |
| **AMD GPU 向量索引** | [`amd-gpu-cagra.patch`](amd-gpu-cagra.patch) | [`zihaomu/seekdb@de5be277`](https://github.com/zihaomu/seekdb/commit/de5be277d4398b0cad018a666a54be0d99470543)（4.5.0.1 开发分支快照） | 25 |

---

## 全文检索

[`fts-cand26.patch`](fts-cand26.patch) 来自第八轮交付包，累计优化 **32 个文件**，覆盖索引构建、IK 词典、倒排合并及 Top-K 搜索，并为成功的 `TOKENIZE` 结果引入**有界线程内缓存**（缓存键包含原文、排序规则、分词器及规范化参数）。

### 应用补丁

在**本仓库根目录**执行：

```bash
git clone https://github.com/oceanbase/seekdb.git ../seekdb-fts
git -C ../seekdb-fts switch --detach 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-fts apply --check "$PWD/seekdb/fts-cand26.patch"
git -C ../seekdb-fts apply "$PWD/seekdb/fts-cand26.patch"
```

### 基准对照与验证记录

使用基线 CMake 流程分别构建对照版与候选版，在固定核数和相同负载下于独立测试实例交替运行上游 [`tools/benchmark/fts_large_bench.sh`](https://github.com/oceanbase/seekdb/blob/5bce9e06d1281347ad61344e4b01fab9158c58a2/tools/benchmark/fts_large_bench.sh)（脚本会自动重建测试库）：

- **回归覆盖（2026-11-05 记录）**：`15,197` 条 IK 分词回归、`2,731` 条全文检索专项回归、`402` 条 SQL 回归、`32` 项 `mysqltest` 全部通过。
- **性能对比**（两核完整负载交替 4 组）：
  - 分词类整体较 `cand24` 提升 **+10.3%**
  - `IK` 单次平均：`0.1999 ms → 0.1694 ms`
  - `BENG` 单次平均：`0.1703 ms → 0.1612 ms`
- **构造 `cand24` 对照副本**：在另一份已应用 `cand26` 的副本上运行 `git apply --reverse "$PWD/seekdb/fts-incremental-from-cand24.patch"` 即可还原出 `cand24` 版本进行精确 A/B 对照。

---

## 内核功能

[`kernel-ai-and-file-sql.patch`](kernel-ai-and-file-sql.patch) 累计涵盖 **68 个文件**，统一实现三类核心内核能力：

1. **AI 函数增强**：结构化 Prompt 校验与独立 System Message、Embedding 批量与维度校验、Rerank 索引响应校验。
2. **原生文件 SQL**：流式 CSV / JSONL / Parquet（V1/V2、多 Row Group、NULL、列裁剪）查询与原子临时文件 CSV 导出（不依赖 Arrow 运行时，受 `enable_file_sql` 与 `secure_file_priv` 保护）。
3. **异步 AI 列**：持久化元数据与任务队列、业务事务内触发器失效与入队、后台 4 线程 Worker 异步计算与单事务发布，完整联动向量索引维护及回滚。

### 应用补丁

```bash
git -C ../seekdb-fts worktree add --detach "$PWD/../seekdb-kernel" 5bce9e06d1281347ad61344e4b01fab9158c58a2
git -C ../seekdb-kernel apply --check "$PWD/seekdb/kernel-ai-and-file-sql.patch"
git -C ../seekdb-kernel apply "$PWD/seekdb/kernel-ai-and-file-sql.patch"
```

### 验证记录

- 2026-11-05 联合版本记录：**8 项公开 `mysqltest`**、**39 条 AI 函数 SQL 检查**、**35 条文件 SQL 检查**全部通过（使用确定性本地模型桩与隔离数据目录，无需外部模型凭证）。
- 应用补丁后，可按仓库根目录生成的 `COMPETITION_KERNEL_NOTES.md` 执行完整集成测试脚本。

---

## AMD GPU 向量索引

[`amd-gpu-cagra.patch`](amd-gpu-cagra.patch)（25 个文件）为稠密 L2 向量索引接入按索引启用的 **hipVS / cuVS CAGRA** 后端，新增 `dbms_vector.batch_knn`、向量索引构图与落盘、重启加载及 VSAG 自动回退检查。

### 应用补丁

```bash
git clone https://github.com/zihaomu/seekdb.git ../seekdb-gpu
git -C ../seekdb-gpu switch --detach de5be277d4398b0cad018a666a54be0d99470543
git -C ../seekdb-gpu apply --check "$PWD/seekdb/amd-gpu-cagra.patch"
git -C ../seekdb-gpu apply "$PWD/seekdb/amd-gpu-cagra.patch"
```

### 构建与检查指引

- 应用后参阅 `docs/gpu-vector-index-hipvs-cuvs/README.md`，其中详述了第一阶段环境 **AMD `gfx1100` / ROCm 7.2.4** 下的 C ABI 桥接库构建（`tools/hipvs_bridge/build.sh`）、`OB_BUILD_CUVS=ON` 编译开关、SQL 示例及自包含 GPU Smoke Test。
- 持久化重启校验脚本位于 `docs/gpu-vector-index-hipvs-cuvs/validation/run_ddl_persistence_smoke.sh`。
