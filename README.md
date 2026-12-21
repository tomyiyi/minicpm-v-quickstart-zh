# MiniCPM-V-4.7 中文零门槛实战指南（API + Agent 接入）

![minicpm-v-quickstart-zh cover](assets/cover.png)


> 作者：汤彪龙（tom） · 个人开发者 · 联系邮箱：`6691770@qq.com`
>
> 面向 OpenBMB / MiniCPM 全球大使计划的开源中文实践仓库，帮助开发者在 5 分钟内将 `MiniCPM-V-4.7-35B-A3B` / `MiniCPM-V-4.7-1B` 接入日常脚本与多智能体工作流。

## 为什么选择 MiniCPM-V-4.7
- **原生 OpenAI 兼容 API**：只需替换 `base_url` 与 `api_key`，即可接入现有 Python / Node.js / Agent 工具。
- **限时免费多模态模型**：`MiniCPM-V-4.7-35B-A3B`（MoE 高效推理）与 `MiniCPM-V-4.7-1B`（轻量端侧友好），适合图像理解、文档解析与 UI 截图质检。

## 5 分钟快速上手

### 1. 配置环境变量
```bash
export MODELBEST_API_KEY="your_api_key_here"
export MODELBEST_BASE_URL="https://api.modelbest.cn/v1"
```

### 2. 运行图片理解示例
```bash
python3 examples/vision_check.py ./sample.png "请检查这张界面截图是否存在文字截断或按钮重叠，输出 JSON。"
```

## 目录结构
- `examples/vision_check.py`：零依赖 Python 视觉质检 CLI（支持 `--json` 容错提取与自动重试）
- `docs/agent-integration.md`：接入 `opencode` / `Mira` / 飞书卡片实战指南与排障
- `tests/test_vision_check.py`：零密钥单元测试

## 本地验证
```bash
python3 -m unittest discover -s tests -v
```

## 致谢
感谢 OpenBMB 社区与面壁智能开源 MiniCPM 系列模型。
