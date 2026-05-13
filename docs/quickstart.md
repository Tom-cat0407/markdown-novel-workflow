# Quickstart：5 分钟创建第一本小说项目

这个指南带你在 5 分钟内完成：

1. 复制小说项目模板
2. 填最小设定
3. 建立第一章写作卡
4. 放入第一章审阅稿
5. 导出无空行 TXT

## 1. 复制模板

在仓库根目录执行：

```powershell
Copy-Item -Recurse templates\小说项目模板 my-novel
```

得到：

```text
my-novel/
├─ 大纲/
├─ 设定/
├─ 参考资料/
├─ 场景/
├─ 追踪/
├─ 正文/
├─ 发布/
└─ 发布包/
```

## 2. 填最小作品设定

打开：

```text
my-novel\设定\作品定位.md
```

至少填写：

```text
书名：
平台：
分类：
一句话简介：
核心命题：
不能偏成：
```

再打开：

```text
my-novel\设定\角色.md
```

至少填写两个主角：

```text
年龄：
职业：
出身：
外在性格：
内在问题：
核心动机：
致命误区：
```

## 3. 写总章纲

打开：

```text
my-novel\大纲\总章纲.md
```

先不需要写很细，只要确定：

```text
全书章数：
预计字数：
发布节奏：
第01章核心事件：
第01章人物变化：
```

推荐从 6 章一个批次开始。

## 4. 建立材料和场景

打开：

```text
my-novel\参考资料\材料检索记录.md
my-novel\场景\场景库.md
```

先写一个最小材料：

```text
检索主题：
可用事实：
可转化为场景的细节：
可服务章节：第01章
```

再写一个最小场景：

```text
场景名称：
人物想要什么：
阻力：
可用物件：
动作偏差：
章尾变化：
```

材料不要直接堆进正文。只选择能推动冲突、暴露防御或让场景落地的细节。

## 5. 写第一章写作卡

打开：

```text
my-novel\追踪\写作卡_第01章.md
```

填写：

```text
本章任务：
刺中的私人伤口：
表面冲突：
暗层冲突：
动作失误或新动作：
场景材料：
章尾目标：
```

写作卡越清楚，模型越不容易跑偏。

## 6. 生成或手写第一章审阅稿

创建：

```text
my-novel\正文\第01章_审阅稿.md
```

格式建议：

```text
第01章 标题
正文第一段。
正文第二段。
正文第三段。
```

注意：

- 标题单独一行。
- 每段一行。
- 段落之间不插空行。
- 不写内部流程词。
- 不写本地路径。

## 7. 导出平台 TXT

执行：

```powershell
python scripts/export-submission.py --src "my-novel\正文\第01章_审阅稿.md" --dest "my-novel\发布\豆瓣\章节\第01章_平台版.txt" --force
```

同时也可以导出通用投稿版：

```powershell
python scripts/export-submission.py --src "my-novel\正文\第01章_审阅稿.md" --dest "my-novel\发布包\通用\第01章_审阅稿.txt" --force
```

## 8. 更新发布记录

如果你还没有发布记录文件，可以新建：

```text
my-novel\发布\豆瓣\发布记录.md
```

示例：

```markdown
# 发布记录

| 章节 | 本地来源 | 平台 TXT | 发布时间 | 状态 | 链接 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 第01章 标题 | 正文/第01章_审阅稿.md | 发布/豆瓣/章节/第01章_平台版.txt | 未发布 | 审阅中 | 未发布 | 待审核 |
```

## 9. 后续循环

每章重复：

```text
写作卡
-> 材料/场景选择
-> 审阅稿
-> 审稿
-> 局部修订
-> 导出 TXT
-> 发布记录
```

每 6 章做一次：

```text
批次复盘
-> 检查是否跑偏
-> 标记需要压缩的章节
-> 更新上下文
```

## 10. API key 安全

不要提交：

```text
key.txt
.env
.env.deepseek
.env.story-runner
真实 API key
```

可以参考：

```text
.env.deepseek.example
.env.story-runner.example
```

真实 key 只放在本地未提交文件或环境变量中。

## 11. 使用 DeepSeek 生成正文

如果想直接在本地消耗 DeepSeek token，先复制配置模板：

```powershell
Copy-Item .env.story-runner.example key.txt
```

然后打开 `key.txt`，把 `DEEPSEEK_API_KEY` 改成自己的真实 key。不要提交 `key.txt`。

写第 1 章示例：

```powershell
python scripts/deepseek-story-runner.py run long-write --provider deepseek-pro --project my-novel --include "设定/作品定位.md" --include "设定/角色.md" --include "大纲/总章纲.md" --include "追踪/写作卡_第01章.md" --prompt "根据项目上下文写第 1 章审阅稿" --out "正文/第01章_审阅稿.md"
```

审稿示例：

```powershell
python scripts/deepseek-story-runner.py run review --provider deepseek-flash --project my-novel --include "正文/第01章_审阅稿.md" --include "设定/文风规则.md" --prompt "审稿，指出跑偏、空泛、节奏、人物不一致的问题，并给出改稿计划" --out "追踪/审稿_第01章.md"
```

完整配置说明见：

[configuration.md](configuration.md)
