# 🔍 Dify 知识侦探社

基于 **Dify 1.9.1** 与 **PowerContext 1.2.0** 构建的互动式知识问答演示应用。通过三道侦探案件串联知识检索、来源引用与跨会话记忆持久化：Dify 9 节点 Chatflow 负责编排对话与闯关逻辑，PowerContext 负责检索版本化学习笔记并按玩家私密代号保存进度，使用同一代号即可在新会话中无缝恢复现场。

---

## 系统架构与目标环境

```mermaid
flowchart LR
    U["玩家 (Dify 对话界面)"] --> D["Dify 9-Node Chatflow<br/>(smart-knowledge-assistant.yml)"]
    D -->|"Bearer Token + HMAC"| B["Detective Bridge<br/>(backend/app.py :18003)"]
    B -->|"FTS 检索资料 / 读写玩家 Scope"| P["PowerContext Server<br/>(:18001)"]
```

- **目标版本**：Dify `1.9.1` · PowerContext `1.2.0` · Python `3.12`
- **关键工程机制**：幂等 `request_id` 校验、乐观锁 `expected_revision` 防并发写冲突、只读共享资料库哈希版本化自动初始化、按玩家代号 SHA-256 隔离记忆空间。

---

## 快速部署与接入 Dify

### 1. 启动配套服务

```bash
bash deploy.sh
```

首次运行将自动生成本地 `.env` 与高强度随机 `POWERCONTEXT_TOKEN` / `BRIDGE_TOKEN`，并拉起 `powercontext` 与 `detective`（监听 `127.0.0.1:18003`）两个容器。

> [!TIP]
> 若 Dify 以容器方式运行，可将负责工作流执行的 Dify 容器接入 `knowledge-detective_default` 网络，在 Dify 中将后端地址设为 `http://detective:18003`，并按现有代理规则放通该目标。

### 2. 导入 Dify Chatflow

1. 在 Dify 工作室导入 [`smart-knowledge-assistant.yml`](smart-knowledge-assistant.yml)，并绑定已配置的聊天模型。
2. 将工作流变量 `bridge_url` 设为 Dify 可访问的后端地址，将 `.env` 中的 `BRIDGE_TOKEN` 填入 Dify 的 `bridge_token` Secret。
3. 输入自定义玩家代号，发送 **「开始挑战」** 即可体验 `A/B/C` 作答、获取提示、「下一题」或「记住：…」学习约定。

---

## 本地校验与回归测试

```bash
python -m pip install -r requirements-dev.txt
python tests/check_dsl.py           # 校验 Chatflow DSL 节点与变量配置
python tests/check_story_text.py    # 校验剧情文本格式化逻辑
python tests/check_integration.py   # 联调本地 PowerContext 验证检索与跨会话进度恢复
```

> [!NOTE]
> - 真实 Dify 历史执行记录显示全部 9 个节点曾端到端运行通过，完整多轮真实模型体验尚待复测。
> - 玩家代号直接用于恢复对应进度，演示服务请部署在可信的私有网络环境中。
