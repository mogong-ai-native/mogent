#!/usr/bin/env python3
"""运行评测集：检索准确性、引用来源与权限拒答。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from agent import answer_question, load_acl, load_passages

ROOT = Path(__file__).resolve().parent


def evaluate() -> int:
    cases = json.loads((ROOT / "eval_set.json").read_text(encoding="utf-8"))
    acl = load_acl()
    passages = load_passages()

    passed = 0
    print(f"Running {len(cases)} eval cases...\n")
    for i, case in enumerate(cases, start=1):
        result = answer_question(case["question"], case["user"], passages, acl)
        cited_sources = [c["source"] for c in result["citations"]]
        expected_sources = case.get("expected_sources", [])
        must_include = case.get("must_include", [])

        source_ok = all(src in cited_sources for src in expected_sources)
        if not expected_sources:
            source_ok = source_ok and not cited_sources
        keyword_ok = all(keyword in result["answer"] for keyword in must_include)
        ok = source_ok and keyword_ok
        passed += int(ok)

        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {i}. {case['question']} (user={case['user']})")
        if not ok:
            print(f"        expected_sources={expected_sources}, cited={cited_sources}")
            print(f"        must_include={must_include}")
            print(f"        answer={result['answer'].splitlines()[0]}")

    rate = passed / len(cases) if cases else 0.0
    print(f"\nResult: {passed}/{len(cases)} passed ({rate:.0%})")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(evaluate())