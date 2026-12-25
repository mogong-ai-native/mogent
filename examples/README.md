# Examples

行业场景示例目录。每个示例应包含：业务问题、Agent 设计、工具与数据依赖、评测集和部署说明。

## 可运行示例

- [企业知识问答 Agent](./enterprise-knowledge-agent/README.md)：零依赖本地运行，支持文档权限过滤、引用来源与 10 条评测用例（含 3 条权限拒答）。

```bash
cd examples/enterprise-knowledge-agent
python run_eval.py
python agent.py --user zhangsan "年假有几天？"
```

## 规划中的示例

- 企业知识问答 Agent（RAG + 权限过滤 + 引用）— 已提供本地检索基线版本
- 售后工单辅助 Agent（知识检索 + 工单系统只读集成）
- 销售拜访准备 Agent（公开信息检索 + CRM 摘要）
- 合同风险审查 Agent（条款抽取 + 规则校验 + 人工复核）

> 欢迎认领或提交新的示例，建议先提交 Issue 说明场景与数据边界。
