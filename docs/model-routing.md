# Model Routing

本文给出本地 runner、Claude Code、OpenClaw 使用本项目时的模型分工建议。

## 推荐结论

| 任务 | 推荐模型/服务 | 原因 |
|:--|:--|:--|
| 开书、题材定位、世界观、主角设定 | `deepseek-v4-pro` | 需要长上下文、结构判断、商业网文取舍 |
| 卷纲、前 30 章细纲、关键反转设计 | `deepseek-v4-pro` | 大纲错误会放大到全书，优先用主模型 |
| 正文首稿 | `deepseek-v4-pro` | 文风、节奏、人设一致性要求最高 |
| 日更续写的轻量承接 | `deepseek-v4-flash` 或 `deepseek-v4-pro` | 简单续写可用 Flash，关键章节用 Pro |
| 审稿、爽点检查、逻辑检查 | `deepseek-v4-flash` / Qianfan Coding Plan | 检查任务可拆分，可用不同模型做交叉检查 |
| 去 AI 味初筛 | `deepseek-v4-flash` | 适合按规则扫禁用词、句式、段落节奏 |
| 去 AI 味最终重写 | `deepseek-v4-pro` | 最终稿需要语言质感和人物口吻稳定 |
| 封面提示词 | `deepseek-v4-flash` | 主要是结构化提示词生成 |
| 仓库代码维护、runner 脚本、文档检查 | Codex 或 Coding Plan 编程工具 | 这是代码任务 |

## DeepSeek V4

DeepSeek 官方 API 文档列出的 V4 模型 ID 是：

- `deepseek-v4-pro`
- `deepseek-v4-flash`

推荐把 Pro 当作主创作模型，把 Flash 当作轻量检查模型。二者都适合文本任务，但分工不同：

- Pro：负责“定方向、定结构、写正文、最终润色”。
- Flash：负责“扫问题、列清单、做轻量审稿、去 AI 味初筛”。

## 百度千帆 ModelBuilder

千帆 ModelBuilder 的普通模型 API 可以作为 OpenAI-compatible provider 接入本地 runner。适合场景：

- 替代或补充 DeepSeek Flash 做审稿。
- 用不同模型做二审，发现 DeepSeek 自审漏掉的问题。
- 做风格对照、禁用词扫描、平台适配检查。

配置示例：

```ini
QIANFAN_API_KEY=replace_with_your_qianfan_api_key
QIANFAN_MODEL=replace_with_your_qianfan_model
QIANFAN_BASE_URL=https://qianfan.baidubce.com/v2
```

模型名以千帆控制台实际可用模型 ID 为准。

## 百度千帆 Coding Plan

Coding Plan 已在本地 runner 中作为可选 provider 预设接入：

```ini
QIANFAN_CODEPLAN_API_KEY=replace_with_your_qianfan_codeplan_api_key
QIANFAN_CODEPLAN_MODEL=qianfan-code-latest
QIANFAN_CODEPLAN_BASE_URL=https://qianfan.baidubce.com/v2/coding
```

默认使用 `qianfan-code-latest`，由千帆控制台决定实际激活的 Coding Plan 模型。也可以设置为官方支持的固定 Model Name，例如 `kimi-k2.5`、`deepseek-v3.2`、`glm-5`、`minimax-m2.5`、`ernie-4.5-turbo-20260402`。

建议分工：

- 适合：代码维护、结构检查、第二视角审稿、AI 味问题清单。
- 谨慎：长篇正文首稿、最终润色稿。
- 不建议：替代 `deepseek-v4-pro` 成为主写作模型。

## 推荐流水线

1. `deepseek-v4-pro`：开书方案、核心设定、第一卷大纲。
2. `deepseek-v4-pro`：第 1 章到第 3 章正文。
3. `deepseek-v4-flash`：审稿初筛，列出问题清单。
4. Qianfan Coding Plan：可选二审，检查平台适配、AI 味和逻辑漏洞。
5. `deepseek-v4-pro`：根据问题清单做最终修改。
6. 千帆 ModelBuilder 普通 API：可选替代二审 provider。
