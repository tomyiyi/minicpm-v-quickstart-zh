#!/usr/bin/env python3
"""零依赖调用 ModelBest OpenAI 兼容接口进行图片理解 / UI 截图质检（支持重试与 JSON 提取）。"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

JSON_RE = re.compile(r"\{.*\}", re.S)


def extract_json_object(raw: str) -> dict:
    """从模型回复中容错提取首个 JSON 对象（兼容 ```json 代码块）。"""
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    m = JSON_RE.search(text)
    if not m:
        raise ValueError(f"回复中未找到 JSON 对象: {raw[:120]}")
    obj = json.loads(m.group(0))
    if not isinstance(obj, dict):
        raise ValueError("提取的 JSON 不是对象")
    return obj


def call_minicpm_vision(
    image_path: Path,
    prompt: str,
    model: str = "MiniCPM-V-4.7-35B-A3B",
    max_retries: int = 2,
    timeout: int = 60,
) -> str:
    api_key = os.environ.get("MODELBEST_API_KEY", "").strip()
    base_url = os.environ.get("MODELBEST_BASE_URL", "https://api.modelbest.cn/v1").rstrip("/")
    if not api_key:
        raise RuntimeError("请先设置环境变量 MODELBEST_API_KEY")
    if not image_path.is_file():
        raise FileNotFoundError(f"找不到图片文件: {image_path}")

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
    raw_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=raw_body,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            last_err = e
            if attempt < max_retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"调用 MiniCPM-V 失败（已重试 {max_retries} 次）: {e}") from e
    raise RuntimeError(str(last_err))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="MiniCPM-V-4.7 零依赖视觉质检 CLI")
    ap.add_argument("image", help="图片路径")
    ap.add_argument("prompt", help="检查指令")
    ap.add_argument("--model", default="MiniCPM-V-4.7-35B-A3B")
    ap.add_argument("--json", action="store_true", help="提取并校验 JSON 输出")
    ap.add_argument("--retries", type=int, default=2)
    args = ap.parse_args(argv)

    out = call_minicpm_vision(Path(args.image), args.prompt, model=args.model, max_retries=args.retries)
    if args.json:
        print(json.dumps(extract_json_object(out), ensure_ascii=False, indent=2))
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
