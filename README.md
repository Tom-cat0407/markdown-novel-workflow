# AI 小说创作工作流模板

这是一个面向长篇小说创作的本地工作流模板，用于把“构思、材料检索、场景建立、细纲、章节生成、审稿、修订、导出、发布记录”整理成可复用的工程。

本模板的定位不是“一键生成小说”，而是把小说写作变成一个可追踪、可审稿、可持续发布的项目流程。

本项目的核心不是脚本，而是一组 Markdown 文档。脚本只负责调用模型和导出文本；真正让长篇作品稳定推进的是 `设定/`、`大纲/`、`参考资料/`、`场景/`、`追踪/` 里的长期上下文。

## 适合谁

- 想写长篇连载，但需要稳定管理大纲、设定和章节的人。
- 想用 DeepSeek、Claude Code、OpenClaw、Codex 等工具协作写作的人。
- 想把 Markdown 作为 agent 工作材料，把 TXT 作为发布文本的人。
- 想保留完整创作记录，又避免真实 API key 和私密底稿泄露的人。

## 核心原则

```text
Markdown 给 agent 读。
TXT 给平台发布。
HTML 或文档给人审阅。
真实 API key 永远不进仓库。
```

## 推荐模型分工

| 层级 | 用途 | 建议 |
| --- | --- | --- |
| Codex / 代码助手 | 修改项目、整理文档、运行脚本、导出 TXT | 不负责真实写作模型身份 |
| DeepSeek V4 Pro | 长文生成、章节正文、重写 | 主写作模型 |
| DeepSeek V4 Flash | 轻量检查、短任务 | 辅助模型 |
| qianfan-codeplan 或其他规划模型 | 审稿、结构诊断、改稿计划 | 审稿/规划 |

## 目录结构

```text
.
├─ docs/                         # 运行说明、模型路由、工作流文档
├─ scripts/                      # 本地运行和导出脚本
├─ templates/
│  └─ 小说项目模板/
│     ├─ 大纲/                   # 总章纲、分章细纲
│     ├─ 设定/                   # 角色、关系、文风、约束
│     ├─ 参考资料/               # 材料检索记录、生活材料库
│     ├─ 场景/                   # 场景卡、地点库、职业/流程库
│     ├─ 追踪/                   # 审稿、复盘、上下文
│     ├─ 正文/                   # 章节 Markdown
│     ├─ 发布/豆瓣/章节/         # 平台发布 TXT
│     └─ 发布包/通用/            # 通用投稿 TXT
├─ examples/                     # 脱敏示例
├─ .env.deepseek.example
├─ .env.story-runner.example
└─ .gitignore
```

## 基本流程

```text
1. 建立作品设定
2. 写总章纲
3. 建立材料检索记录和场景库
4. 拆分 6 章一个批次
5. 每章写作卡
6. 从材料库和场景库挑选本章可用材料
7. 调用写作模型生成审阅稿
8. 调用审稿模型生成问题清单
9. 局部修订
10. 导出无空行 TXT
11. 人工确认后发布
12. 记录发布状态和读者反馈
```

## 快速开始

复制模板目录：

```powershell
Copy-Item -Recurse templates\小说项目模板 my-novel
```

建议先填这些 Markdown 文件：

```text
my-novel\设定\作品定位.md
my-novel\设定\角色.md
my-novel\大纲\总章纲.md
my-novel\参考资料\材料检索记录.md
my-novel\参考资料\生活材料库.md
my-novel\场景\场景库.md
my-novel\追踪\上下文.md
```

配置本地密钥文件或环境变量。不要把真实 key 写进仓库。

可参考：

- [docs/local-deepseek-runner.md](docs/local-deepseek-runner.md)
- [docs/model-routing.md](docs/model-routing.md)
- [docs/deepseek-v4-pro-runtime.md](docs/deepseek-v4-pro-runtime.md)

导出发布 TXT：

```powershell
python scripts/export-submission.py --src "my-novel\正文\第01章_审阅稿.md" --dest "my-novel\发布\豆瓣\章节\第01章_平台版.txt" --force
```

## 安全说明

不要提交：

```text
key.txt
.env
.env.deepseek
.env.story-runner
.env.qianfan-codeplan
真实小说未公开正文
平台账号信息
检测报告原文
```

可以提交：

```text
.env.deepseek.example
.env.story-runner.example
模板文件
脱敏示例
脚本
公开文档
```

## 公开分享建议

如果你要公开 GitHub，建议分享这个模板仓库，而不是直接分享完整小说底稿。

完整小说项目更适合放在私有仓库中。公开仓库保留方法论、脚本、模板和脱敏示例即可。
