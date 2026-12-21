#!/usr/bin/env python3
"""零依赖调用 ModelBest OpenAI 兼容接口进行图片理解 / UI 截图质检。"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import sys
import urllib.request
from pathlib import Path


def call_minicpm_vision(image_path: Path, prompt: str, model: str = "MiniCPM-V-4.7-35B-A3B") -> str:
    api_key = os.environ.get("MODELBEST_API_KEY", "").strip()
    base_url = os.environ.get("MODELBEST_BASE_URL", "https://api.modelbest.cn/v1").rstrip("/")
    if not api_key:
        raise RuntimeError("请先设置环境变量 MODELBEST_API_KEY")

    mime, _ = mimetypes.guess_type(str(image_path))
    mime = mime or "image/png"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                ],
            }
        ],
        "temperature": 0.1,
    }
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python3 examples/vision_check.py <图片路径> <检查指令>", file=sys.stderr)
        raise SystemExit(2)
    print(call_minicpm_vision(Path(sys.argv[1]), sys.argv[2]))
