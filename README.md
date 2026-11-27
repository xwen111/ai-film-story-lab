# AI Film Story Lab

**从获奖 AI 短片里学会看故事，再把理解用到自己的创作里。**

这个项目从 Higgsfield 全球电影节的 14 部获奖片出发，整理了一篇图文长文、两项 Agent Skills，以及可以照着讨论的实例。你可以自己读，也可以把仓库交给 Agent，让它帮助你拉片、发展故事或检查剧本。

我最想留下的，不是一套“电影感提示词”，而是这些作品怎样让我们关心里面的人：一个固执的老人，一个总掉稻草的小家伙，一只想飞却太重的寄居蟹。

![寄居蟹尝试飞行、水下救援、与海鸟一起飞翔](assets/films/ballast.jpg)

*《BALLAST》· studio141 · 02:00 / 03:42 / 05:06。同一个身体没有变得万能，任务与关系却变了。*

## 这里有什么值得用

| 你想做什么 | 从这里开始 | 得到什么 |
|---|---|---|
| 先理解这些作品为什么值得看 | [14 部获奖片图文长文](docs/festival-essay.md) | 故事、截图、GIF，以及有赞同也有保留的个人阅读 |
| 拆一部自己的参考片 | [film-close-reading](skills/film-close-reading/SKILL.md) | 先把故事说清，再用具体证据讲透洞见 |
| 让自己的故事更成立 | [story-development](skills/story-development/SKILL.md) | 找因果与情感断点，提出保留作者意图的修改 |

**不会承诺一键生成获奖短片，也不要求所有作品都讲大道理。** 喜剧、冒险、奇观同样值得认真做。这里学习的是创作者的选择，工具和模型只是实现的一部分。

## 三段画面，三个值得继续问的问题

| 《Listen to Meh》· nue_nue | 《Fukushima》· aist | 《The Field Agent》· zackmmurray |
|---|---|---|
| ![老人表情逐渐松动](assets/films/meh-reaction.gif) | ![水进入车厢](assets/films/fukushima-water.gif) | ![投影光中的稻草人](assets/films/agent-light.gif) |
| **04:15—04:19**：一个一直试图管住羊的人，为什么终于停了下来？ | **01:34—01:38**：从远处的海浪到车内的水，危险为什么变得切身？ | **05:10—05:15**：我们知道他很脆弱，对面的人却不知道，这个信息差怎样帮了他？ |

*GIF 是原片的无声、降帧节选，每个小于 1 MB。完整情境见长文；逐文件来源与时间记录在 [画面署名清单](assets/credits.json)。*

这类问题比“画面高级”“情绪饱满”更有用，因为它们可以回到原作检查。解释站得住，才值得迁移到自己的故事里。

## 直接交给 Agent

不需要先运行程序。把项目链接交给一个能读取仓库的 Agent，说明你想做什么。例如：

```text
请读取这个仓库的 AGENTS.md，使用 film-close-reading 分析我提供的短片。
先让没看过的人理解故事，再重点解释两三个真正重要的选择。
把画面事实、你的解释和无法核实的部分分清楚，不要凭截图编造声音。
```

```text
请使用这个仓库的 story-development，看看下面的故事哪里不成立。
保留我想表达的情绪，不要强加反转、催泪或社会议题。
指出最影响理解的问题，给一个最小修改和一个不同方向，并说明取舍。
```

支持目录式 Skills 的 Agent，可以将 `skills/` 里的所需技能文件夹连同其 `references/` 一起放进该 Agent 的技能目录。实际安装位置取决于所用产品；不支持技能安装时，直接读取 `SKILL.md` 及它链接的参考文件即可。一个链接本身不会让没有网页或文件访问能力的 Agent 自动获得内容。

## 方法是什么样的

**拉片：** 发生了什么 → 这让观众怎样理解 → 我为什么在意 → 这项判断有什么限度。

**创作：** 人物想做什么 → 为什么做不到 → 必须选择什么 → 那个选择改变了谁。

这不是固定的电影公式。两条路径都允许不同的风格与结局，最重要的是不要用漂亮词语跳过具体问题。

- [一次完整拉片示范](examples/close-reading-example.md)：把“高级、治愈”的空话，改成关于屋顶与误判的可核对解释。
- [一次原创故事修改示范](examples/story-review-example.md)：木匠为什么不让学徒坐旧凳？照片、哭泣与“传承”之间，究竟缺了什么？

## 如果你想继续扩展

```text
AGENTS.md                  Agent 任务入口
skills/                    两项可单独使用的技能，含案例与机制参考
examples/                  完整示范，明确哪些是新方案
workbench.md               可选的简短分析记录，不是强制填表
prompts.md                 直接复制给 Agent 的具体请求
data/films.json            14 部案例：观察、解释、局限、原作入口
docs/festival-essay.md      保留的完整图文长文
assets/                    评论取帧与逐文件署名
scripts/                   小片段提取与仓库检查工具
```

没有 SDK、账号或付费模型依赖。阅读与使用技能不需要 Python；只有可选脚本需要 Python 3.9 或更高版本，提取图片／GIF 还需要本机 FFmpeg。

```bash
python3 scripts/check_repo.py
python3 scripts/extract_excerpt.py --input my-film.mp4 --at 42 --output outputs/frame.jpg
python3 scripts/extract_excerpt.py --input my-film.mp4 --at 94 --duration 4 --output outputs/scene.gif
```

脚本只处理你本地可使用的影片，不下载平台视频，也不会声称抽帧等于观看。GIF 默认 384 像素宽、6 fps，适合嵌入分析文档；仍需自己检查截取点与内容。

## 研究与复用边界

目前案例研究采用全片时间轴抽样、部分关键段加密核对及字幕、页面信息，**没有完成全部影片的连续原声听审**。因此这里不提供未经核实的配乐、音效和精确剪辑判断。案例的解释不是作者意图证明，获奖也不代表作品没有可讨论的问题。

这是独立研究项目，与 Higgsfield 和影片作者没有官方关联。影片画面属于相应权利人，仅用于本项目的具体评论，**不在 MIT 开源许可内**。原创技能、脚本和文字可按 [MIT](LICENSE) 复用；画面与署名边界见 [NOTICE](NOTICE.md)。仓库不附完整影片。

原作与奖项入口：[Higgsfield 全球电影节获奖页](https://higgsfield.ai/contests/higgsfield-global-film-festival?tab=winners)。
