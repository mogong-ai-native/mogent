#!/usr/bin/env python3
"""企业知识问答 Agent（最小可运行示例）.

特点：
- 仅使用 Python 标准库，零依赖即可运行
- 基于关键词/TF-IDF 的本地检索（RAG 的检索基线，可替换为向量检索 + 大模型）
- 按 acl.json 做文档级权限过滤
- 回答必须附带引用来源；无命中或无权访问时明确拒答

用法：
    python agent.py --user zhangsan "年假有几天？"
    python agent.py --user lisi "报销发票多少天内提交？"
    python agent.py --list-users
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KNOWLEDGE_DIR = ROOT / "knowledge"
ACL_PATH = ROOT / "acl.json"

TOKEN_RE = re.compile(r"[a-z0-9_]+|[\u4e00-\u9fff]+")

STOPWORDS = {
    "怎么", "么样", "什么", "多少", "如何", "请问", "可以", "是否", "需要",
    "我们", "你们", "这个", "那个", "一下", "哪些", "哪个", "为什么", "怎么办",
    "今天", "明天", "现在", "帮我", "我想", "想知道",
}


@dataclass
class Passage:
    doc_path: str
    title: str
    roles: set[str]
    section: str
    text: str

    @property
    def allowed_roles(self) -> set[str]:
        return {"all"} | self.roles


def parse_document(file_path: Path) -> list[Passage]:
    """解析带简单 front matter 的 Markdown 文档，按二级标题切分段落。"""
    raw = file_path.read_text(encoding="utf-8").strip()
    meta: dict[str, str] = {}
    body = raw

    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = value.strip()
            body = parts[2].strip()

    title = meta.get("title") or file_path.stem
    roles = {r.strip() for r in meta.get("roles", "all").split(",") if r.strip()}

    sections = re.split(r"(?=^##\s+)", body, flags=re.MULTILINE)
    passages: list[Passage] = []
    for section in sections:
        section = section.strip()
        if not section:
            continue
        heading_match = re.match(r"^##\s+(.+)", section)
        section_name = heading_match.group(1).strip() if heading_match else "概述"
        passages.append(
            Passage(
                doc_path=file_path.relative_to(ROOT).as_posix(),
                title=title,
                roles=roles,
                section=section_name,
                text=section,
            )
        )
    return passages


def load_passages() -> list[Passage]:
    passages: list[Passage] = []
    for file_path in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        passages.extend(parse_document(file_path))
    return passages


def load_acl() -> dict[str, list[str]]:
    data = json.loads(ACL_PATH.read_text(encoding="utf-8"))
    return {user: list(roles) for user, roles in data.get("users", {}).items()}


def tokenize(text: str) -> list[str]:
    """中文按 2-gram 切分，英文/数字按单词切分，并过滤常见停用词。"""
    tokens: list[str] = []
    for match in TOKEN_RE.findall(text.lower()):
        if match[0].isascii():
            if len(match) > 1:
                tokens.append(match)
            continue
        if len(match) == 1:
            continue
        for i in range(len(match) - 1):
            token = match[i : i + 2]
            if token not in STOPWORDS:
                tokens.append(token)
    return tokens


def is_allowed(passage: Passage, user_roles: set[str]) -> bool:
    return "all" in passage.roles or bool(passage.roles & user_roles)


def rank_passages(question: str, passages: list[Passage]) -> list[tuple[float, Passage]]:
    if not passages:
        return []
    query_tokens = tokenize(question)
    if not query_tokens:
        return []

    doc_tokens = [tokenize(f"{p.title} {p.text}") for p in passages]
    doc_counts = [Counter(tokens) for tokens in doc_tokens]
    n = len(passages)

    df: Counter[str] = Counter()
    for counts in doc_counts:
        for token in set(counts):
            df[token] += 1

    scored: list[tuple[float, Passage]] = []
    for passage, counts in zip(passages, doc_counts):
        score = 0.0
        for token in set(query_tokens):
            tf = counts.get(token, 0)
            if not tf:
                continue
            idf = math.log((n + 1) / (df[token] + 1)) + 1.0
            score += (1.0 + math.log(tf)) * idf
        if score > 0:
            scored.append((score, passage))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored


def extract_content(passage: Passage) -> str:
    lines = passage.text.splitlines()
    if lines and lines[0].startswith("## "):
        lines = lines[1:]
    return "\n".join(lines).strip()


def answer_question(question: str, user: str, passages: list[Passage], acl: dict[str, list[str]]) -> dict:
    if user not in acl:
        return {
            "answer": f"未知用户 {user}，请检查 acl.json 中的用户配置。",
            "citations": [],
            "score": 0.0,
        }

    user_roles = set(acl[user])
    accessible = [p for p in passages if is_allowed(p, user_roles)]
    restricted = [p for p in passages if not is_allowed(p, user_roles)]

    hits = rank_passages(question, accessible)
    restricted_hits = rank_passages(question, restricted)
    if hits and restricted_hits and restricted_hits[0][0] > hits[0][0]:
        return {
            "answer": "未找到你有权限访问的相关内容。该问题涉及受限知识，请联系管理员申请相应权限。",
            "citations": [],
            "score": 0.0,
        }

    if hits:
        score, best = hits[0]
        content = extract_content(best)
        answer = f"根据《{best.title}》· {best.section}：\n{content}\n\n依据：\n[1] {best.doc_path} · {best.title} · {best.section}"
        return {
            "answer": answer,
            "citations": [{"source": best.doc_path, "title": best.title, "section": best.section}],
            "score": round(score, 3),
        }

    # 如果问题只命中受限文档，明确告知无权限，而不是编造答案。
    if restricted_hits:
        return {
            "answer": "未找到你有权限访问的相关内容。该问题涉及受限知识，请联系管理员申请相应权限。",
            "citations": [],
            "score": 0.0,
        }

    return {
        "answer": "未找到足够依据：企业知识库中没有相关内容，请补充更具体的问题，或联系知识库管理员。",
        "citations": [],
        "score": 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="企业知识问答 Agent（本地检索基线）")
    parser.add_argument("question", nargs="*", help="要提问的问题")
    parser.add_argument("--user", default="zhangsan", help="用户 ID，对应 acl.json")
    parser.add_argument("--list-users", action="store_true", help="列出可用用户与角色")
    args = parser.parse_args()

    acl = load_acl()
    if args.list_users:
        for user, roles in acl.items():
            print(f"{user}: {', '.join(roles)}")
        return

    question = " ".join(args.question).strip()
    if not question:
        parser.error("请提供问题，例如：python agent.py --user zhangsan \"年假有几天？\"")

    passages = load_passages()
    result = answer_question(question, args.user, passages, acl)
    print(f"用户：{args.user}（角色：{', '.join(acl.get(args.user, []))}）")
    print(f"问题：{question}")
    print("-" * 60)
    print(result["answer"])


if __name__ == "__main__":
    main()