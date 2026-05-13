# DeepSeek V4 Pro Runtime

本文说明如何使用“Codex 修改代码，DeepSeek V4 Pro 运行”的分层模式。本项目仍然是 Claude Code / OpenClaw 可加载的 story skill 包，不会被改成 DeepSeek 专用版。

## 分层模式

### Codex 层

Codex 只负责维护仓库本身，包括：

- 阅读和修改仓库文件
- 生成补丁
- 修改 README、docs、配置模板和检查脚本
- 运行静态检查

Codex 本身不需要切换成 DeepSeek。它不负责实际执行 story skills，也不应该在仓库中写入真实 API key。

### Runtime 层

实际运行阶段由 Claude Code 或 OpenClaw 加载本项目提供的 skills、agents、hooks、references、rules 和 scripts，并执行 story 工作流，例如：

- story setup
- scan
- analyze
- write
- review
- deslop
- cover

Runtime 层负责把本项目中的能力档位别名映射到实际模型。

### Model 层

推荐使用：

- DeepSeek V4 Pro 作为主模型
- DeepSeek V4 Flash 作为轻量检查模型

推荐模型映射：

| 能力档位 | 推荐 DeepSeek 模型 |
|:--|:--|
| `opus` | `deepseek-v4-pro` |
| `sonnet` | `deepseek-v4-pro` |
| `haiku` | `deepseek-v4-flash` |
| subagent 默认模型 | `deepseek-v4-flash` |

## Claude Code 路线

Claude Code 可以通过 DeepSeek Anthropic-compatible API 运行本项目的 story skills。请在运行器环境中设置变量，不要把真实 key 写进仓库。

示例环境变量：

```bash
export DEEPSEEK_API_KEY="replace_with_your_deepseek_api_key"
export ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
export ANTHROPIC_AUTH_TOKEN="$DEEPSEEK_API_KEY"
export ANTHROPIC_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_OPUS_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_SONNET_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="deepseek-v4-flash"
export CLAUDE_CODE_SUBAGENT_MODEL="deepseek-v4-flash"
export CLAUDE_CODE_EFFORT_LEVEL="high"
```

仓库只提交 `.env.deepseek.example`。如果你需要本地环境文件，可以在自己的机器上创建 `.env.deepseek`，但该文件不得提交。

## OpenClaw 路线

在 OpenClaw 的 provider / onboard 配置中选择 DeepSeek，并把默认模型设置为 `deepseek-v4-pro` 或等价的 DeepSeek V4 Pro 模型 ID。

项目本体不需要写死 DeepSeek provider。OpenClaw 的运行器配置负责选择供应商、设置 API key、配置默认模型，并加载本项目的 skills / agents / hooks。

## 为什么不直接修改 agent frontmatter

不要把 agent frontmatter 中的 `model: opus`、`model: sonnet`、`model: haiku` 直接替换成 DeepSeek 模型名，原因是：

- `opus` / `sonnet` / `haiku` 是 Claude Code、OpenClaw 等运行器可识别的能力档位别名。
- 直接替换可能破坏 Claude Code 或 OpenClaw 对 agent frontmatter 的兼容性。
- runtime 映射更容易切回 Claude、Qwen、OpenAI 或其他模型。
- 保留能力档位可以让本项目继续作为通用 story skill 包使用，而不是 DeepSeek 专用版。

因此，本项目保留原有 agent 能力档位，DeepSeek 的具体模型选择放在 runtime 层完成。

## 安全要求

- API key 只能放在环境变量或本地未提交文件中。
- 不得提交 `.env.deepseek`。
- 只提交 `.env.deepseek.example`。
- 不要在 README、docs、skills、agents、hooks、references、rules、scripts 中硬编码真实 key。
- 检查脚本不应要求真实 `.env.deepseek` 存在，也不应打印 API key。
