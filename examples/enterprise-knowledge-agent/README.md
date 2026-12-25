# 企业知识问答 Agent（可运行示例）

一个**零依赖、可本地运行**的示例：把企业内部制度文档变成带权限过滤和引用来源的问答 Agent，并配套一份可回归的评测集。

> 说明：本示例使用标准库实现 TF-IDF 检索基线，方便直接运行和验证；生产环境可把检索层替换为向量检索，把回答层替换为任意大模型，并用企业 IAM 替换 `acl.json`。

## 快速开始

环境要求：Python 3.8+（无需安装第三方依赖）

```bash
# 1. 查看示例用户与角色
python agent.py --list-users

# 2. 提问（普通员工）
python agent.py --user zhangsan "年假有几天？"

# 3. 提问（财务角色，可访问财务内部预算）
python agent.py --user lisi "财务部门差旅预算额度是多少？"

# 4. 无权限用户提问敏感问题，应明确拒答
python agent.py --user zhangsan "公司并购计划是什么？"

# 5. 运行评测集
python run_eval.py
```

## 示例目录

```text
enterprise-knowledge-agent/
├── agent.py           # 检索 + 权限过滤 + 引用回答
├── run_eval.py        # 评测脚本
├── eval_set.json      # 10 条评测用例（含 3 条权限拒答）
├── acl.json           # 用户与角色映射（生产环境替换为企业 IAM）
└── knowledge/         # 示例知识库（Markdown + roles 元数据）
    ├── hr/leave-policy.md
    ├── finance/expense-policy.md
    ├── finance/department-budget.md
    ├── it/vpn-guide.md
    └── exec/merger-plan.md
```

## 工作链路

1. **加载文档**：读取 `knowledge/**/*.md` 与 front matter 中的 `roles`
2. **权限过滤**：按 `acl.json` 中用户角色过滤可访问段落
3. **检索排序**：中文 2-gram + 英文分词，TF-IDF 相似度排序
4. **生成回答**：返回最相关段落，并强制附带文件、章节引用
5. **拒答兜底**：无依据则提示未找到；只命中受限文档则提示无权限
6. **评测回归**：`run_eval.py` 校验来源命中、关键信息与权限拒答

## 替换为真实大模型

`agent.py` 中的 `rank_passages()` 是检索层，`answer_question()` 是编排层。接入企业模型时建议：

- 检索层：替换为向量数据库 + 关键词混合检索，保留 `roles` 过滤
- 生成层：把检索到的段落作为上下文交给大模型，并强制 `[1]` 引用格式
- 评测层：在 `eval_set.json` 增加真实业务问题，每次换模型/提示词都跑一遍
- 权限层：将 `acl.json` 替换为企业 SSO / IAM，并在数据源侧做二次校验

## 已知边界

- 本示例不会调用外部模型或网络，适合演示与教学
- 关键词检索对同义表达覆盖有限，生产环境应换成语义检索
- 文档权限为段落级粗粒度控制，生产环境需要结合字段级脱敏与审计日志