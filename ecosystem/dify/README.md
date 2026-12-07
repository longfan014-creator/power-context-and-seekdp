# Dify 知识侦探社

用三道案件演示带来源的知识问答。Dify Chatflow 编排问答与闯关，PowerContext 检索版本化学习笔记并保存玩家进度。使用同一私密代号可以在新会话继续。

目标环境为 Dify 1.9.1、PowerContext 1.2.0、Python 3.12。配套服务通过 `bash deploy.sh` 启动，首次启动会生成本机 `.env` 和随机 Token。已有的 Dify 实例需能访问配套服务。容器部署可将负责工作流的 Dify 容器接入 `knowledge-detective_default` 网络，使用 `http://detective:18003` 作为后端地址，并按现有代理规则开通该目标。

1. 在 Dify 导入 [Chatflow DSL](smart-knowledge-assistant.yml)，绑定已配置的聊天模型。
2. 设置 `bridge_url` 为 Dify 可以访问的后端地址，再把 `.env` 中的 `BRIDGE_TOKEN` 填入 Dify 的 `bridge_token` secret。
3. 使用自行生成的玩家代号输入“开始挑战”，尝试选择 A/B/C、获取提示或进入下一题。

```bash
python -m pip install -r requirements-dev.txt
python tests/check_dsl.py
python tests/check_story_text.py
```

`tests/check_integration.py` 还会使用本机 PowerContext 验证检索与进度。真实 Dify 的历史记录显示九个节点曾全部运行成功，完整多轮真实模型体验尚待复测。玩家代号用于恢复进度，演示应放在可信的私有环境中。
