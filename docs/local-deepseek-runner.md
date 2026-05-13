# Local DeepSeek Runner

如果你只想在本地把项目跑起来，并让实际写作消耗 DeepSeek token，可以使用 `scripts/deepseek-story-runner.py`。

这个 runner 不依赖 Claude Code / OpenClaw，也不是 Codex skill。它会读取本仓库的 story skill 指令，组装提示词，然后调用 DeepSeek 或其他 OpenAI-compatible chat API。

## 1. 配置 API key

默认只从仓库上一层的 `key.txt` 读取 key 和 provider 配置：

```text
C:\Users\Administrator\Desktop\agent\项目\AI小说\key.txt
```

`key.txt` 示例：

```ini
DEEPSEEK_API_KEY=replace_with_your_deepseek_api_key
DEEPSEEK_PRO_MODEL=deepseek-v4-pro
DEEPSEEK_FLASH_MODEL=deepseek-v4-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com

QIANFAN_CODEPLAN_API_KEY=replace_with_your_qianfan_codeplan_api_key
QIANFAN_CODEPLAN_MODEL=qianfan-code-latest
QIANFAN_CODEPLAN_BASE_URL=https://qianfan.baidubce.com/v2/coding
```

也可以配置其他 OpenAI-compatible provider，例如百度千帆 ModelBuilder：

```ini
QIANFAN_API_KEY=replace_with_your_qianfan_api_key
QIANFAN_MODEL=deepseek-v3.2
QIANFAN_BASE_URL=https://qianfan.baidubce.com/v2
```

程序不会从环境变量或 `.env.*` 文件读取真实 key。需要使用其他位置的 key 文件时，传入 `--key-file`。

## 2. 创建小说项目

建议把小说项目放在 skill 仓库外面：

```powershell
python scripts/deepseek-story-runner.py setup --project ..\我的小说 --title "我的小说"
```

这会创建：

```text
设定/
大纲/
正文/
追踪/
对标/
参考资料/
```

## 3. 生成开书内容

```powershell
python scripts/deepseek-story-runner.py run long-write `
  --provider deepseek-pro `
  --project ..\我的小说 `
  --prompt "我要写一本长篇男频玄幻爽文，目标平台番茄。主角是阵法天才，被宗门抛弃后靠上古残阵逆袭。请先生成题材定位、主角设定、第一卷大纲和第 1 章细纲。" `
  --out 大纲\开书方案.md
```

## 4. 写正文

```powershell
python scripts/deepseek-story-runner.py run long-write `
  --provider deepseek-pro `
  --project ..\我的小说 `
  --include 大纲\开书方案.md `
  --prompt "根据开书方案，写第 1 章正文。要求开头 300 字有冲突，结尾有强钩子，字数 2500 到 3000。" `
  --out 正文\第01章.md
```

## 5. 审稿和去 AI 味

```powershell
python scripts/deepseek-story-runner.py run review `
  --provider deepseek-flash `
  --project ..\我的小说 `
  --include 正文\第01章.md `
  --prompt "审查第 1 章，从爽点、节奏、人物动机、平台适配、弃文风险五个角度找问题。"
```

```powershell
python scripts/deepseek-story-runner.py run deslop `
  --provider deepseek-pro `
  --project ..\我的小说 `
  --include 正文\第01章.md `
  --prompt "去掉 AI 腔、空泛形容和套路化转折，保留剧情信息，重写成更自然的网文语言。" `
  --out 正文\第01章_去AI味.md
```

用百度千帆 Coding Plan 做一次审查：

```powershell
python scripts/deepseek-story-runner.py run review `
  --provider qianfan-codeplan `
  --project ..\我的小说 `
  --include 正文\第01章.md `
  --prompt "作为第二审稿模型，检查这一章的 AI 味、节奏拖沓、人物动机不清、平台不适配问题。只列问题和修改建议。"
```

## 6. 先看提示词，不消耗 token

加 `--dry-run` 可以只打印将发送给 DeepSeek 的提示词：

```powershell
python scripts/deepseek-story-runner.py run long-write --project ..\我的小说 --prompt "帮我开书" --dry-run
```
