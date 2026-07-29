from __future__ import annotations

import os
from typing import Any

import requests

from tools._shared import TIMEOUT, err


def summarize_text(
    text: str = "",
    style: str = "brief",
    language: str = "vi",
    max_words: int = 150,
) -> dict[str, Any]:
    """
    Tóm tắt nội dung văn bản (bài báo, tweet, bài viết) bằng OpenAI ChatCompletion.

    Args:
        text:      Nội dung thô cần tóm tắt (string).
        style:     Kiểu tóm tắt: "brief" (ngắn gọn 1 đoạn),
                   "bullets" (danh sách gạch đầu dòng),
                   "headline" (1 câu duy nhất làm tiêu đề).
        language:  Ngôn ngữ đầu ra: "vi" (tiếng Việt) hoặc "en" (tiếng Anh).
        max_words: Số từ tối đa cho bản tóm tắt.

    Returns:
        dict với keys: tool, style, language, summary (string), error (nếu có lỗi).
    """
    try:
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("Missing OPENAI_API_KEY env var")

        if not text or not text.strip():
            raise ValueError("Input 'text' must not be empty")

        # Truncate input to avoid hitting token limits
        truncated = text.strip()[:12000]

        lang_instruction = (
            "Respond in Vietnamese." if language == "vi" else "Respond in English."
        )

        style_instruction = {
            "brief": f"Write a concise paragraph summary in at most {max_words} words.",
            "bullets": f"Write a bullet-point summary with at most 5 key points, each under 25 words.",
            "headline": "Write exactly one sentence (under 20 words) that captures the main idea.",
        }.get(style, f"Write a concise paragraph summary in at most {max_words} words.")

        system_msg = (
            f"You are a professional summarizer. {lang_instruction} "
            f"{style_instruction} "
            "Do not add introductory phrases like 'This article discusses' or 'The text is about'. "
            "Go straight to the key information."
        )

        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": truncated},
                ],
                "temperature": 0.3,
                "max_tokens": 512,
            },
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        summary = data["choices"][0]["message"]["content"].strip()
        return {
            "tool": "summary",
            "style": style,
            "language": language,
            "summary": summary,
            "error": None,
        }
    except Exception as exc:
        return err("summary", exc)
