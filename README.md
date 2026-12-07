# PowerContext × seekdb｜OceanBase 2026 初赛

本仓库汇集初赛中的 PowerContext 上下文工程、seekdb 数据库优化，以及 Dify 和高德的配套练习。核心实现以 Git 补丁发布，可应用到对应的上游版本。每个方向的复现入口和验证记录如下。

| 方向 | 实现 | 已记录的验证 |
| --- | --- | --- |
| [PowerContext](powercontext/README.md) | CSV、Pi、PDF 采集，HTTP 重排，增量上下文，数量触发，Embedding 请求合并，来源生命周期，证据选择和 seekdb 混合检索 | 重做交接版 95 项公开测试通过。后续证据选择修订单独验证 |
| [seekdb 全文检索](seekdb/README.md#全文检索) | 优化 IK 词典、倒排合并、Top-K 查询和 `TOKENIZE` 结果缓存 | cand26 的 32 项 mysqltest 通过。本机对照中，分词类较 cand24 提升 10.3% |
| [seekdb 内核](seekdb/README.md#内核功能) | AI 函数增强、CSV/JSONL/Parquet 文件 SQL、异步 AI 列 | 8 项公开 mysqltest 通过，另有 39 条 AI 函数和 35 条文件 SQL 检查 |
| [seekdb AMD GPU 向量索引](seekdb/README.md#amd-gpu-向量索引) | 用 hipVS/cuVS 为稠密 L2 向量索引接入 CAGRA，包含批量 ANN 和索引持久化检查 | 补丁提供 GPU smoke test、重启检查和 CPU 回退检查 |
| [Dify 知识侦探社](ecosystem/dify/README.md) | Dify Chatflow 调用 PowerContext 检索资料、返回引用并恢复玩家进度 | 有本地回归，且曾在真实 Dify 中完成一次九节点流程验证 |
| [高德周边步行推荐](ecosystem/gaode/SKILL.md) | 按实际步行时间、距离与用户偏好筛选附近地点 | 提供可复用的 Skill 工作流 |

从 [PowerContext 复现说明](powercontext/README.md) 可以运行十道代码题的公开自测。[seekdb 复现说明](seekdb/README.md) 列出了全文检索、内核和 GPU 补丁各自的基线。表中的测试和性能来自工作区记录。正式评测的质量、性能和分数以比赛平台为准。

PowerContext 和 seekdb 的上游许可证及适用声明随补丁提供。[PowerContext 许可证](powercontext/LICENSE) · [seekdb 许可证](seekdb/LICENSE) · [seekdb 声明](seekdb/NOTICE)
