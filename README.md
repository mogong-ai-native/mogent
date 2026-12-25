# AI 原生组织 Framework

> 让每一家企业都能成为 AI 原生组织——让工作更轻松，让决策更高效，让组织更智能。

面向企业的智能体（Agent）落地开源框架：提供可复用的 Agent 模板、工作流编排、系统集成与评估方法，帮助企业把 AI 从 Demo 推进到真实业务生产。

## 快速体验

```bash
git clone https://github.com/mogong-ai-native/framework.git
cd framework/examples/enterprise-knowledge-agent
python run_eval.py
```

示例零依赖、无需 API Key 即可运行，包含权限过滤、引用来源与 10 条评测用例，详见 [企业知识问答 Agent](./examples/enterprise-knowledge-agent/README.md)。

## 设计目标

- **可落地**：围绕真实企业场景，从流程诊断到上线运维全链路覆盖
- **可复用**：沉淀角色型 Agent、工具连接器和行业模板
- **可度量**：内置效果评估、成本与质量指标，持续迭代
- **可扩展**：支持私有化部署，适配企业内部系统与模型

## 模块导航

| 模块 | 内容 | 入口 |
| --- | --- | --- |
| docs/ | 参考架构与设计原则 | [参考架构](./docs/architecture.md) |
| agents/ | 角色型 Agent 模板与提示词 | [Agents](./agents/README.md) |
| workflows/ | 流程编排与多智能体协作 | [Workflows](./workflows/README.md) |
| integrations/ | 企业系统连接器与工具 | [Integrations](./integrations/README.md) |
| evals/ | 效果评估与质量基准 | [Evals](./evals/README.md) |
| examples/ | 行业场景示例 | [Examples](./examples/README.md) |

## 项目进展

见 [ROADMAP.md](./ROADMAP.md)，贡献方式见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 参与共建

欢迎提交 Issue、案例和 Pull Request，一起完善企业级智能体落地实践。

## 商业支持

开源框架面向社区免费开放；企业级部署、安全合规、定制开发与 FDE（Forward Deployed Engineer）驻场服务，请通过官网 [aizmomo.com](https://aizmomo.com) 联系墨工智能。

## License

本项目采用 [Apache License 2.0](./LICENSE) 开源：允许商业使用、修改与再分发，需保留版权与许可声明。详见 [LICENSE](./LICENSE)。
