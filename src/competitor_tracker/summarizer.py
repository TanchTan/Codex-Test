from __future__ import annotations

from openai import OpenAI

from .models import ChangelogEntry


class AISummarizer:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def summarize(self, competitor: str, entries: list[ChangelogEntry]) -> str:
        payload = []
        for idx, entry in enumerate(entries, start=1):
            payload.append(
                f"[{idx}] 标题: {entry.title}\n链接: {entry.url}\n正文:\n{entry.content_text[:6000]}"
            )

        prompt = (
            "你是产品经理助手。请用中文总结本周竞品更新日志，要求：\n"
            "1) 先给总体变化；2) 按条目给出要点；3) 最后给对我方产品的启发建议。\n"
            "输出使用 Markdown。"
        )

        completion = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": f"竞品: {competitor}\n\n以下是本周检测到的全部新增或变更日志:\n\n" + "\n\n".join(payload),
                },
            ],
        )
        return completion.output_text.strip()
