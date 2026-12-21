# 将 MiniCPM-V-4.7 接入 opencode / Mira / 飞书卡片实战指南

> 本文所有示例均基于 OpenAI 兼容协议，不绑定任何私有框架，无明文密钥。

## 1. 限时免费模型选型建议

| 模型 | 适用场景 | 优势 | 建议 `temperature` |
| --- | --- | --- | --- |
| `MiniCPM-V-4.7-35B-A3B` | UI 截图质检、复杂版式分析、中文速办与复核 | MoE 结构，理解细粒度中文/界面报错更稳 | `0.0–0.1` |
| `MiniCPM-V-4.7-1B` | 轻量分类、本地/端侧批处理预筛 | 体积极小、延迟低，适合做一级过滤 | `0.0` |

## 2. 接入 `opencode`

在你的 `~/.config/opencode/opencode.json` 中新增自定义 provider（密钥通过环境变量注入，严禁硬编码）：

```json
{
  "provider": {
    "minicpm-api": {
      "npm": "@ai-sdk/openai-compatible",
      "options": {
        "baseURL": "https://api.modelbest.cn/v1",
        "apiKey": "{env:MODELBEST_API_KEY}"
      },
      "models": {
        "MiniCPM-V-4.7-35B-A3B": {
          "name": "MiniCPM-V-4.7-35B-A3B"
        },
        "MiniCPM-V-4.7-1B": {
          "name": "MiniCPM-V-4.7-1B"
        }
      }
    }
  }
}
```

## 3. 在桌面 Agent 工作流中的三段式路由
1. **90% 文本/结构化操作**：优先走无障碍树（AX）与浏览器 CDP 协议，消耗最低。
2. **一级视觉快筛**：先用 `MiniCPM-V-4.7-1B` 快速判定是否有明显红框报错或弹窗遮挡。
3. **二级视觉复核**：疑似异常截图交给 `MiniCPM-V-4.7-35B-A3B` 输出严格 JSON（`truncated` / `overlap` / `has_error_badge` / `reason`），并由上层工作流原地更新 IM 卡片（如飞书卡片 `patch`）。

## 4. 常见排障
- **返回 HTTP 401**：确认环境变量 `MODELBEST_API_KEY` 已 `export` 且未含首尾空格/换行。
- **JSON 解析失败**：模型偶尔会包裹 ```` ```json ```` 代码块，使用 `examples/vision_check.py` 中的 `extract_json_object()` 做正则容错提取。
- **代理异常**：若本地运行 Clash/代理，确认 `HTTP_PROXY` / `HTTPS_PROXY` 为 `http://` 而非 Python `urllib` 不支持的 `socks5://`。
