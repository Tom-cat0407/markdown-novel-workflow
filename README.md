# Markdown Novel Workflow

一个 **Markdown-first** 的长篇小说创作工作流模板。

它不是“一键生成小说”的脚本集合，而是一套把长篇创作拆成可管理工程的文档系统：作品设定、材料检索、场景建立、总章纲、章节写作卡、审稿复盘、TXT 导出和发布记录。

> 脚本负责运行，Markdown 负责记忆。

## 为什么 Markdown-first

长篇小说最难的不是生成一章，而是持续 30 章、50 章、100 章后仍然不跑偏。

Markdown 适合承担这个长期记忆层：

- **低 token**：agent 可以反复读取，不会像长报告一样臃肿。
- **可追踪**：设定、大纲、写作卡、复盘都能进入版本管理。
- **可审稿**：每章为什么这样写、哪里需要压缩、哪里跑偏，都有记录。
- **可迁移**：不绑定某一个模型或平台，DeepSeek、Claude Code、OpenClaw、Codex 都能读取。
- **可发布**：正文用 Markdown 管理，最终导出无空行 TXT 给平台发布。

这个模板的核心不是 `scripts/`，而是这些目录：

```text
设定/      作品边界、角色、文风规则
大纲/      总章纲、分章细纲
参考资料/  材料检索记录、生活材料库
场景/      场景库、地点库、职业流程库
追踪/      上下文、写作卡、审稿、批次复盘
正文/      章节审阅稿和终稿
发布/      平台版 TXT 和发布记录
```

## 它解决什么问题

这个模板用于把长篇小说创作变成一个稳定流程：

- 不让作品只靠临时灵感推进。
- 不让 agent 忘记人物、主题和写作边界。
- 不把生活材料堆成流水账。
- 不把审稿变成“感觉不对”。
- 不把发布文本和创作底稿混在一起。
- 不把真实 API key、私密底稿或内部审稿记录提交到公开仓库。

## 工作流

```mermaid
flowchart TD
    A["作品定位"] --> B["角色与关系"]
    B --> C["总章纲"]
    C --> D["材料检索"]
    D --> E["场景库"]
    E --> F["章节写作卡"]
    F --> G["章节审阅稿"]
    G --> H["审稿与问题清单"]
    H --> I["局部修订"]
    I --> J["导出无空行 TXT"]
    J --> K["人工确认发布"]
    K --> L["发布记录"]
    L --> M["批次复盘"]
    M --> F
```

推荐每 6 章做一次批次复盘：

```text
第01-06章 -> 复盘
第07-12章 -> 复盘
第13-18章 -> 复盘
第19-24章 -> 复盘
第25-30章 -> 复盘
第31-36章 -> 复盘/全书收束
```

## 快速开始

5 分钟启动流程见：

[docs/quickstart.md](docs/quickstart.md)

别人拿到仓库后的模型、API key、Claude Code / OpenClaw 配置方式见：

[docs/configuration.md](docs/configuration.md)

最短路径：

```powershell
Copy-Item -Recurse templates\小说项目模板 my-novel
```

先填这些 Markdown：

```text
my-novel\设定\作品定位.md
my-novel\设定\角色.md
my-novel\大纲\总章纲.md
my-novel\参考资料\材料检索记录.md
my-novel\场景\场景库.md
my-novel\追踪\写作卡_第01章.md
```

导出发布 TXT：

```powershell
python scripts/export-submission.py --src "my-novel\正文\第01章_审阅稿.md" --dest "my-novel\发布\豆瓣\章节\第01章_平台版.txt" --force
```

## 目录解释

```text
.
├─ docs/
│  ├─ quickstart.md                 # 5 分钟快速开始
│  ├─ workflow.md                   # 长篇工作流
│  ├─ materials-and-scenes.md       # 材料检索与场景建立
│  ├─ review-method.md              # 审稿方法
│  ├─ publishing.md                 # 发布管理
│  ├─ configuration.md              # API key、DeepSeek、Claude Code/OpenClaw 配置
│  ├─ local-deepseek-runner.md      # 本地 DeepSeek 运行
│  ├─ model-routing.md              # 模型分工
│  └─ deepseek-v4-pro-runtime.md    # Runtime 分层说明
├─ scripts/
│  ├─ deepseek-story-runner.py      # 本地生成/审稿调用脚本
│  └─ export-submission.py          # Markdown -> 无空行 TXT
├─ templates/
│  └─ 小说项目模板/
│     ├─ 大纲/
│     ├─ 设定/
│     ├─ 参考资料/
│     ├─ 场景/
│     ├─ 追踪/
│     ├─ 正文/
│     ├─ 发布/
│     └─ 发布包/
├─ examples/
│  └─ chapter-sample-redacted.md    # 脱敏示例
├─ .env.deepseek.example
├─ .env.story-runner.example
└─ .gitignore
```

## 模型分工

| 层级 | 用途 | 建议 |
| --- | --- | --- |
| Codex / 代码助手 | 修改项目、整理文档、运行脚本、导出 TXT | 维护仓库，不替代写作模型 |
| DeepSeek V4 Pro | 长文生成、章节正文、局部重写 | 主写作模型 |
| DeepSeek V4 Flash | 轻量检查、短任务、格式整理 | 辅助模型 |
| qianfan-codeplan 或其他规划模型 | 审稿、结构诊断、改稿计划 | 审稿/规划 |

更多说明见：

- [docs/local-deepseek-runner.md](docs/local-deepseek-runner.md)
- [docs/model-routing.md](docs/model-routing.md)
- [docs/deepseek-v4-pro-runtime.md](docs/deepseek-v4-pro-runtime.md)

## 材料检索与场景建立

本模板把材料检索作为正式流程，而不是写作时的临时搜索。

材料进入正文前必须回答：

```text
它推动冲突了吗？
它暴露人物防御了吗？
它让场景落地了吗？
```

相关模板：

- `templates/小说项目模板/参考资料/材料检索记录.md`
- `templates/小说项目模板/参考资料/生活材料库.md`
- `templates/小说项目模板/场景/场景库.md`
- `templates/小说项目模板/场景/地点库.md`
- `templates/小说项目模板/场景/职业流程库.md`

详细说明见：

[docs/materials-and-scenes.md](docs/materials-and-scenes.md)

## 安全边界

不要提交：

```text
key.txt
.env
.env.deepseek
.env.story-runner
.env.qianfan-codeplan
真实 API key
未公开完整正文
平台账号信息
检测报告原文
私密审稿记录
未脱敏现实材料
```

可以提交：

```text
.env.deepseek.example
.env.story-runner.example
空白模板
脱敏示例
脚本
公开文档
```

## 适合公开什么

适合公开：

- 工作流
- 文档模板
- 脚本
- 脱敏示例
- 材料库和场景库的空白模板

不建议公开：

- 完整小说底稿
- 未发布章节
- 平台发布数据
- 检测报告原文
- 私密改稿记录

完整小说项目更适合放在私有仓库。公开仓库保留方法论、脚本、模板和脱敏示例即可。

## 文档导航

- [快速开始](docs/quickstart.md)
- [长篇小说工作流](docs/workflow.md)
- [材料检索与场景建立](docs/materials-and-scenes.md)
- [审稿方法](docs/review-method.md)
- [发布管理](docs/publishing.md)
- [本地 DeepSeek Runner](docs/local-deepseek-runner.md)
- [模型路由](docs/model-routing.md)
- [DeepSeek V4 Pro Runtime](docs/deepseek-v4-pro-runtime.md)
