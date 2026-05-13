# GitHub 上传说明

## 上传前检查

确认本仓库只包含：

- 工作流文档
- 空白模板
- 脱敏示例
- 本地脚本
- 环境变量 example
- 材料检索和场景库的空白模板

不要包含：

- 真实 API key
- `.env`
- `key.txt`
- 完整小说正文
- 平台账号信息
- 检测报告原文
- 私密审稿记录
- 未脱敏的现实材料摘录
- 未公开作品的具体角色、地名和情节

## 推荐仓库名

```text
ai-novel-workflow-template
```

或：

```text
ai-novel-workflow-deepseek
```

## 初始化 Git

在当前目录执行：

```powershell
git init
git add .
git status
git commit -m "Initial public AI novel workflow template"
```

## 创建 GitHub 仓库后推送

把下面的地址换成你自己的 GitHub 仓库地址：

```powershell
git remote add origin https://github.com/你的用户名/ai-novel-workflow-template.git
git branch -M main
git push -u origin main
```

## 打包成 zip

如果只是发给别人，可以在上一级目录执行：

```powershell
Compress-Archive -Path ".\AI小说公开模板" -DestinationPath ".\AI小说公开模板.zip" -Force
```

## 公开说明建议

README 里建议强调：

```text
这是一个长篇小说创作工作流模板，用于管理大纲、设定、章节、审稿、修订、导出和发布记录。
```

不建议强调：

```text
检测结果承诺
平台识别对抗
非创作目的的技术宣传
```

这些表述容易让公开项目的定位变得不专业，也可能影响作品后续发布。
