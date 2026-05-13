# Configuration：别人拿到后怎么配置

这个公开仓库是 **Markdown-first 小说工作流模板**，不是完整的 Claude Code / OpenClaw skill 包。

它默认包含：

- Markdown 项目模板
- 写作、审稿、材料、场景、发布流程文档
- 本地 DeepSeek / OpenAI-compatible runner
- Markdown 转无空行 TXT 导出脚本
- 环境变量示例

它默认不包含：

- `skills/`
- `agents/`
- `hooks/`
- Claude Code 或 OpenClaw 的完整运行器配置
- 真实 API key
- 私密小说正文

## 推荐使用方式

### 方式一：只用 Markdown 模板

适合不想配置 API 的用户。

```powershell
git clone https://github.com/Tom-cat0407/markdown-novel-workflow.git
cd markdown-novel-workflow
Copy-Item -Recurse templates\小说项目模板 my-novel
```

然后手动填写：

```text
my-novel\设定\作品定位.md
my-novel\设定\角色.md
my-novel\大纲\总章纲.md
my-novel\参考资料\材料检索记录.md
my-novel\场景\场景库.md
my-novel\追踪\写作卡_第01章.md
```

把这些 Markdown 文件交给任意 AI 工具读取即可。

### 方式二：用本地 runner 调 DeepSeek

适合想在本地消耗 DeepSeek token 的用户。

1. 复制 key 模板：

```powershell
Copy-Item .env.story-runner.example key.txt
```

2. 打开 `key.txt`，填写自己的 key：

```text
DEEPSEEK_API_KEY=replace_with_your_deepseek_api_key
DEEPSEEK_PRO_MODEL=deepseek-v4-pro
DEEPSEEK_FLASH_MODEL=deepseek-v4-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

`key.txt` 已在 `.gitignore` 中，不能提交。

3. 运行写作：

```powershell
python scripts/deepseek-story-runner.py run long-write --provider deepseek-pro --project my-novel --include "设定/作品定位.md" --include "设定/角色.md" --include "大纲/总章纲.md" --include "追踪/写作卡_第01章.md" --prompt "根据项目上下文写第 1 章审阅稿" --out "正文/第01章_审阅稿.md"
```

4. 运行审稿：

```powershell
python scripts/deepseek-story-runner.py run review --provider deepseek-flash --project my-novel --include "正文/第01章_审阅稿.md" --include "设定/文风规则.md" --prompt "审稿，指出跑偏、空泛、节奏、人物不一致的问题，并给出改稿计划" --out "追踪/审稿_第01章.md"
```

5. 导出发布 TXT：

```powershell
python scripts/export-submission.py --src "my-novel\正文\第01章_审阅稿.md" --dest "my-novel\发布\豆瓣\章节\第01章_平台版.txt" --force
```

### 方式三：接入 Claude Code 或 OpenClaw

这个公开仓库不把 `skills/agents/hooks` 直接打包进去。原因是：

- 公开模板要保持轻量，避免绑定某一个运行器。
- Markdown 文件本身就是跨工具的长期记忆层。
- 不同用户的 Claude Code / OpenClaw 配置差异很大，强行内置反而容易冲突。

如果用户已经有 Claude Code 或 OpenClaw，可以这样做：

1. 把本仓库作为项目目录打开。
2. 让运行器读取 `README.md`、`docs/workflow.md`、`docs/quickstart.md` 和小说项目 Markdown。
3. 在运行器层配置 DeepSeek provider 或 Anthropic-compatible API。
4. 不要把真实 API key 写入仓库。

Claude Code 兼容 DeepSeek 的常见环境变量形式：

```powershell
$env:ANTHROPIC_BASE_URL="你的 Anthropic-compatible Base URL"
$env:ANTHROPIC_AUTH_TOKEN="你的真实 API key"
$env:ANTHROPIC_MODEL="deepseek-v4-pro"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL="deepseek-v4-pro"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL="deepseek-v4-pro"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL="deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL="deepseek-v4-flash"
```

具体变量名以用户自己的 Claude Code / OpenClaw 版本为准。

## 模型建议

```text
长文写作：DeepSeek V4 Pro
轻量检查：DeepSeek V4 Flash
结构审稿：qianfan-codeplan 或其他规划模型
格式导出：本地脚本
```

## API key 安全

不要提交：

```text
key.txt
.env
.env.deepseek
.env.story-runner
.env.qianfan-codeplan
真实 API key
平台账号信息
```

可以提交：

```text
.env.deepseek.example
.env.story-runner.example
空白模板
脱敏示例
公开文档
```

## 关于 skills / agents / hooks

当前公开版本不包含完整 `skills/agents/hooks`。

别人不需要这些目录也能使用这个项目，因为核心流程已经抽象成 Markdown：

```text
设定 -> 材料 -> 场景 -> 写作卡 -> 正文 -> 审稿 -> 修订 -> 导出 TXT -> 发布记录
```

如果将来要做成 Claude Code / OpenClaw 专用包，可以新增一个单独分支或目录，例如：

```text
runtime/
├─ claude-code/
│  ├─ skills/
│  ├─ agents/
│  └─ hooks/
└─ openclaw/
   └─ provider-example.md
```

但不建议把公开模板直接改成某个运行器专用版本。
