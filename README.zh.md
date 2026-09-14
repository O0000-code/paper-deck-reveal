<div align="right">

[English](./README.md) · **中文**

</div>

<br />

<div align="center">

# paper-deck-reveal

**一篇论文，排成一场可直接投影的 reveal.js 汇报成片。**
<br/>
原生支持 Claude Code；也可在 Codex 等加载 SKILL.md 格式的 Agent 中使用。
<br/>
忠实还原的页内实验交互 · 论文级正确性门 · 演讲者双屏 · file:// 直接放映，零网络请求。

<br/>

<a href="LICENSE.txt"><img src="https://img.shields.io/badge/license-Apache_2.0-000?style=flat-square" alt="Apache 2.0"/></a>
<a href="SKILL.md"><img src="https://img.shields.io/badge/agent-Skill-000?style=flat-square" alt="Agent Skill"/></a>
<img src="https://img.shields.io/badge/Node-18+_·_Playwright-000?style=flat-square" alt="Node 18+ · Playwright"/>
<img src="https://img.shields.io/badge/Python-3.10+_·_Pillow-000?style=flat-square" alt="Python 3.10+ · Pillow"/>
<img src="https://img.shields.io/badge/version-1.2.0-000?style=flat-square" alt="v1.2.0"/>

</div>

<br/>

![组会文献精读成片的封面页：一道红色发丝线，中文追问句立在论文英文标题（Fraunces）之上，APA 引用压在发丝线下方](docs/screenshots/hero.png)

<div align="center">

**[→ 在线 Demo（一份真实成片，浏览器直接放映——方向键翻页，`S` 开演讲者视图）](https://o0000-code.github.io/paper-deck-reveal/)**

</div>

<br/>

## 它做什么

你把一篇论文交给你的 Agent。这个 Skill 用两条轨读它——*这篇论文的核心张力是什么*，以及*它是什么体裁、什么结构*——写出逐页 Markdown 文字稿。然后它把文字稿按一套精调过的安静奢华设计语言装配成 reveal.js 成片——每一页都是同一个 `index.html` 里的一个 `<section>`，无 build 脚本——把论文里的实验重建成一个听众真能亲手做的分步流程，再把演讲者备注写进成片。

产物是一个文件夹：双击 `index.html` 就能讲，网断了也照放。全程不需要任何 API key——你的 Agent 本身就是 LLM。被验证过的那条路是「用中文汇报一篇英文论文」，因为 [`references/`](references/) 里的方法论文档是中文写的——英文成片不享有什么，见[诚实边界](#诚实边界)。

```text
安装后，在你的 Agent 对话框里：

  把这篇论文做成组会汇报的 deck。实验那页让听众亲手做一遍
  被试当年做的任务。
```

<br/>

## 它凭什么不一样

四个设计决策，把它和「让模型把这个 PDF 变成幻灯片」分开。

**1 · 实验是内嵌进去的，不是被描述出来的——而且它永不泄漏结果。**
实验页承载的是被试当年真正看到、真正做过的那套程序的分步复刻：指导语、练习、任务本身、结束语。`faithful` 是契约，不是标签——纯第一人称，无旁白，无场地描述，不会有「实验员站在你身后」。而且**结果永不进入程序**：无均值、无系数、无「你答得像 40 岁组」。结果归结果页，论文把它放在哪就在哪。听众可以亲手做完任务，却仍然一无所知，直到你开口。这一条是被检查的，不是被信任的：render-QA 会走遍每一个交互态，逐态 grep 结果泄漏信号。

**2 · 三道把关，而设计评审有权打回。**
交付要过设计评审（*美 / 贴合？*）、render-QA（*崩 / 溢出 / 断链？*）与正确性门（*统计 / 引用 / 真图？*）。只有中间那道能自动化，而它恰恰是每个工具都有的那道。设计评审是把「能用」和「成片」分开的那道闸——它用设计师之眼逐页挑刺，且有身份把某一页打回重做。只跑 render-QA 加正确性门，等于把初稿当终稿交出去——那正是本 skill 定义的失败态。

**3 · 正确性指的是实证主义导师逐字挑刺时会挑的那些。**
是五道门，不是通读一遍。统计斜体**逐 token 判**——拉丁单字母统计量斜体，希腊 χ² 与 ACME 一类缩写正体，数字正体——绝不用整块 class 套斜体，那会把数字一起斜掉，是返工挣来的真 bug。然后是：文内 APA 引用判断、对着原文 PDF 的内容归因核实、每条参考文献的 DOI 核验，以及图表审计。这个 Skill **绝不自己画数据图**——图从论文里来，从已发表的分图拼出来，出处一路留痕。论文里的图不好，成片里就是一张不好的图加一行读图提示，而不是一个更漂亮的谎。

**4 · 离线是交付契约，不是一个功能点。**
reveal.js 与成片用的那两套字体，装配时从 [`assets/`](assets/) 复制进每一份 deck；装配过程绝不吐出任何外链。这是量出来的，不是声称的——从 `file://` 走遍 demo 成片全部 26 页、含交互页：**0 次 HTTP 请求、0 次失败请求、0 条 console error**，字体全部本地解析。它兑现两次：会议室的 wifi 是讲砸的头号死因；而一份零外部依赖的成片，三年后 CDN 早已改朝换代时依然渲染如初。

<br/>

## 使用场景

体裁判定跑在拆解**之前**：理论论文根本没有方法块与结果块，把实证四段式硬套上去，只会造出四个假章节。

| 场景 | 体裁分支 | 成片会得到 |
|---|---|---|
| 实证论文的组会文献精读 | **实证**——一等公民 | 判结构树 → 逐实验四段式、被试漏斗、结果三层、实验本身内嵌进页 |
| 理论 / 建模论文的读书会 | 理论 | 定义 → 命题 → 直觉；主定理前置，不留悬念 |
| 汇报一篇综述或元分析 | 综述 | 纳入流程、逐主题证据、效应量照原文转录 |
| 带组里过一篇方法 / benchmark 论文 | 方法 | 数据集描述顶替被试漏斗；指标 → 结果 → 是否达标 |
| 一篇立场或哲学论文 | 立场 | 论点 → 论证 → 评估；论点先行 |
| 你已经写好了逐页文字稿 | *第二入口* | 跳过拆解；装配 → 讲稿 → 三道把关照常跑 |

<br/>

## 安装

clone 到你 Agent 的 Skills 目录。具体路径因 Agent 而异——选你正在用的那个：

```bash
# 选 ONE 个目标目录，根据你的 Agent：
#   ~/.claude/skills/paper-deck-reveal        # Claude Code
#   ~/.codex/skills/paper-deck-reveal         # Codex CLI
#   ~/.cursor/skills/paper-deck-reveal        # Cursor
#   ~/.config/goose/skills/paper-deck-reveal  # Goose
#   ~/.roo/skills/paper-deck-reveal           # Roo Code
#   ./.claude/skills/paper-deck-reveal        # 项目级（Claude Code）
# 其他 Agent：下面的 `npx skills add` 知道各家路径——或查你的 Agent 文档。

git clone https://github.com/O0000-code/paper-deck-reveal.git \
  ~/.claude/skills/paper-deck-reveal   # 改成你选的路径
```

或者一行、不挑 Agent：`npx skills add O0000-code/paper-deck-reveal`

| 依赖 | 驱动什么 | 安装 | 没有它会怎样 |
|---|---|---|---|
| **Node 18+ · Playwright** | `scripts/render_qa.mjs`——render-QA 门 | `npm i playwright && npx playwright install chromium`，**在 deck 目录或其父目录**执行（装在别处则用 `--playwright <root>` 指过去） | 门跑不起来，且保持 fail-closed。「没装」永远不是跳过 QA 的理由 |
| **Python 3.10+ · Pillow** | 拼图、图表辨图、刺激图获取 | `pip install Pillow` | 图表退回人眼手动审计。别拿 ImageMagick 顶替——它的字体配置在 macOS 上是坏的 |
| **MCP servers**（*可选*） | DOI 查证、图片取材 | 按各家官方说明 | DOI 核验的主路径本来就是公开 HTTP；图片取材另有自己的回退表 |

<br/>

## 成片长什么样

下面每一张都是本仓库里那份 demo 成片——同一篇论文，走完整条管线。

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/screenshots/funnel.png"><img src="docs/screenshots/funnel.png" alt="被试漏斗页：招募 N = 976 → 剔除 −59 → 分析样本 N = 917"/></a>
      <br/>
      <sub><strong>被试漏斗</strong> — 从招募到分析样本、逐条剔除与其理由，以及「论文根本没报告什么」的明写。</sub>
    </td>
    <td width="50%" valign="top">
      <a href="docs/screenshots/forest.png"><img src="docs/screenshots/forest.png" alt="逐语言结果页：论文自己的 Figure 4，上方一行读图提示与四个关键数，下方结论带"/></a>
      <br/>
      <sub><strong>结果三层</strong> — 论文自己的图、一行告诉全场怎么读它的读图提示，结论最后落地。</sub>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <a href="docs/screenshots/interactive.png"><img src="docs/screenshots/interactive.png" alt="交互页：被试的任务内嵌在幻灯片里——听音、二选一选形状、第 2 / 2 个 trial"/></a>
      <br/>
      <sub><strong>实验，内嵌</strong> — 被试自己的那块屏，跑在幻灯片里。零结果，且刺激是替代物的地方都如实标注。</sub>
    </td>
    <td valign="top">
      <a href="docs/screenshots/speaker.png"><img src="docs/screenshots/speaker.png" alt="演讲者视图：当前页、下一页、计时器与分层演讲者备注"/></a>
      <br/>
      <sub><strong>演讲者双屏</strong> — 当前页与下一页、计时器，以及为「说出口」而写、不是为「念出来」而写的备注。</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <a href="docs/screenshots/presets.png"><img src="docs/screenshots/presets.png" alt="八个强调色预设，作用在同一份成片的同一页上"/></a>
      <br/>
      <sub><strong>八个强调色预设</strong> — 换肤就是 <code>tokens.css</code> 里三行。也可以直接报机构名，由一张 23 条的判定表解析；或者甩给它一个 hex，准入带核对比度与明度后<strong>给你修正值，而不是拒绝你</strong>。见 <a href="references/accent_presets.md"><code>references/accent_presets.md</code></a>。</sub>
    </td>
  </tr>
</table>

<br/>

## 工序

串行主干 + 一处三分叉。顺序是承重的，不是装饰：内容先于形式，且下游每一道门读的都是上一道门产出的那个工件。

```text
   论文
    ├──▶ 设计轨：这篇论文的核心张力是什么？（写不出这一句，不许动手排版）
    └──▶ 内容轨：什么体裁？实证 → 几个 Study？
         │
         ▼
   逐页 Markdown 文字稿 ── 内容先于形式，这是锁，不是偏好
    │
    ├──▶ 装配 HTML ── 从骨架库复制填充，无 build 脚本
    ├──▶ 交互页 ── 刺激 file→file；faithful ＝ 被试视角，零结果
    ├──▶ 增量点 / 节点表 ── 锚在页序上
    │
    ▼
   render-QA #1 ── 溢出 · console · 断链 · CDN grep · 结果泄漏扫描
    │
    ▼
   演讲稿 ── 路径 A（起草给你改）或 路径 B（你自己写的，原文装入；
    │         脚本绝不改写你的字）
    ▼
   render-QA #2 ── ＋ 演讲者视图 · 双屏同步 · 方向键焦点
    │
    ▼
   三道把关，缺一不可
    |     设计评审   美 / 贴合？　← 有权打回重做
    |     render-QA  崩 / 溢出 / 断链？
    |     正确性门   统计 / 引用 / 真图？
    ▼
   离线、投影就绪的成片
```

[`SKILL.md`](SKILL.md) 里的路由表告诉你每一步该翻开 [`references/`](references/) 18 份文档里的哪一份；[`scripts/`](scripts/) 里的 10 个脚本干确定性的活。

<br/>

## 本仓也含 `deck-craft`（pptx 轨姊妹）

本仓还带 [`deck-craft/`](deck-craft/)——本 skill 的 pptx 轨对应物。同一套设计哲学与工序，介质不同：它把源材料做成投影就绪、内容密集的 **`.pptx`** 报告成片（python-pptx），而 `paper-deck-reveal` 产出可交互的离线 **HTML**。它是**自包含的姊妹 skill——不是本 skill 的依赖**，故本 README 不再对它展开叙述。完整 `git clone` 会一并带上它；若想单独安装：

```bash
npx skills add https://github.com/O0000-code/paper-deck-reveal/tree/main/deck-craft
```

分流：要可交互离线 HTML → `paper-deck-reveal`；要内容密集的 `.pptx` 报告 → `deck-craft`；轻量单次 `.pptx` → 公开的 `pptx` skill。

<br/>

## 配套 Skill，以及没有它们会怎样

配套 Skill 接在这条链上，且都不随本仓分发。每一条都有写死的降级契约——没有它们，这个 Skill 照样跑，那几道门照样关着。每个依赖的分发档位在 [`docs/DEPENDENCY-MATRIX.md`](docs/DEPENDENCY-MATRIX.md)。

- **`academic-ref-check`** 驱动 DOI 核验门。它在 [`O0000-code/meta-analysis-skill`](https://github.com/O0000-code/meta-analysis-skill) 的 `skills/academic-ref-check/` 下，**刻意不随本仓分发**：它的非商用条款（PolyForm-NC-1.0.0 ＋ CC-BY-NC-SA-4.0）是跟着它走的，把它 vendor 进一个 Apache-2.0 仓库，等于把那条限制悄悄转嫁给你。没有它，这道门退回 MCP 或逐条人工核验——但无论如何它都不会为你打开。
- **`humanizer-zh`** 是讲稿写后的 AI 痕迹终扫。它是 **op7418 的公开 MIT skill**（派生链 [`blader/humanizer`](https://github.com/blader/humanizer) © Siqi Chen → [`op7418/Humanizer-zh`](https://github.com/op7418/Humanizer-zh) → `hardikpandya/stop-slop`）。**不随本仓分发**；当讲稿去 AI 那步用得到它、而环境里没装时，运行本 skill 的 agent 就地把它装上再用——`npx skills add op7418/Humanizer-zh`，或 `git clone` 到你的 skills 目录——装完即用。若确实装不了（离线 / 沙箱），终扫退化为随仓分发的 `scripts/check_notes_voice.py`（强制那两条硬禁忌）。本仓只作 humanizer-zh 的使用者，保留其完整归属链。英文成片则用它的英文上游 [`blader/humanizer`](https://github.com/blader/humanizer)（同为 MIT）。
- **`academic-voice-zh`** 是写前的写作理念内化。它是**作者自己的、尚未公开**，无法自动安装；没有它，这一步退回 [`references/speaker_notes_method.md`](references/speaker_notes_method.md) §1–§4 已写死的口吻纪律 + 同样的硬禁忌。

<br/>

## 诚实边界

这个 Skill 会拿正确性门审成片对论文提出的每一个主张——这一节，就是那道门掉过头来对着这个仓库自己。

- **中文组会汇报才是被验证过的那条路。** 方法论文档是中文写的，Skill 产出的成片默认就是「用中文汇报一篇英文论文」——包括「每个承重构念旁边保留原始英文」这条惯例。英文成片享有全部手艺层、工程层与正确性层；不享有的是一趟被验证过的去 AI，因为上面那两个中文 Skill 没有随仓分发的英文对应物。v1 没有为英文凭空造禁忌正则：它们没有实测基线，而猜一个出来，比把这句话说清楚更糟。
- **实证心理学是一等公民；另外四个体裁是骨架级。** 判结构树、逐实验页、被试漏斗、faithful 交互，以及正确性门的全部深度，都长在实证分支上，且是对着真实证论文反复返工到站得住为止的。其余体裁拿到的是骨架加那些免费层。这也意味着，看起来普适的惯例会被标成它本来的样子——「不剧透」是**实证的默认**，不是规矩：经济学明确要求 preview of results，数学则把主定理放到最前面。
- **macOS 是一等公民平台。** 开发、render-QA 门、CI runner，以及这里每一张截图，都是 macOS。中文走系统 PingFang；每一条字体栈里 `"Microsoft YaHei"` 与 `"Noto Sans CJK SC"` 紧随其后，因此 Windows 与 Linux 是优雅降级而不是直接崩——但 render-QA 那些像素级溢出断言是照着 PingFang 的字体度量调出来的，换一套字体栈可能报出不同的结果。CI 钉死 `macos-latest` 而不用更便宜的 runner，正是为此。
- **worldview 子系统是 experimental 的。** 默认的安静奢华是稳定、被反复跑过的那条路。其他世界观在唯一一个外观决策点上按需选用，并继承同一套冻结的科学不变量——但它们跑过的里程少得多，且目前只有一个。
- **成片不等于一场汇报。** 这个 Skill 不会替你决定你的论文意味着什么、20 分钟的场子该砍掉哪些、你是否同意作者的结论。它把你送到一个经得起逐字读的成品；判断与讲述，仍然是你的。

<br/>

## Demo 成片

上面这一切都是同一份真实成片，用这个 Skill 做的，随仓放在 [`examples/cwiek-2022-bouba-kiki/`](examples/cwiek-2022-bouba-kiki/)，同时充当 CI 的 fixture。交付出来的是一个文件夹，不是一个文件：`index.html` 挨着 `theme.css` 与 `tokens.css`，再加上放字体与交互骨架的 `assets/`、`reveal/`、装论文分图的 `figures/`（`provenance/` 就在旁边），以及装实验本身的 `interactive/`。这条管线的输入也一并留在里面——`_deck_md.md` 是逐页文字稿，`_notes_draft.md` 是演讲稿——因此进去的是什么，和出来的是什么，一样可查。

> Ćwiek, A., Fuchs, S., Draxler, C., Asu, E. L., Dediu, D., Hiovain, K., Kawahara, S., Koutalidis, S., Krifka, M., Lippus, P., Lupyan, G., Oh, G. E., Paul, J., Petrone, C., Ridouane, R., Reiter, S., Schümchen, N., Szalontai, Á., Ünal-Logacev, Ö., … Winter, B. (2022). The bouba/kiki effect is robust across cultures and writing systems. *Philosophical Transactions of the Royal Society B*, 377(1841), 20200390. <https://doi.org/10.1098/rstb.2020.0390>

由 Royal Society 以 **CC BY 4.0** 发表；Fig. 2–6 是作者自己的图，原样复制并署名。现象页与交互里的那两个形状是**自绘的原创图，不是论文的图**——论文 Fig. 1 的形状本身「改编自 Bremner et al. (2013)」，为避免转发那份第三方衍生美术，本成片自己画，并在每一处出现时都标注为示意。音频是自制的示意替代物，在观众层如实标注。完整出处：[`CREDITS.md`](examples/cwiek-2022-bouba-kiki/CREDITS.md)。

<br/>

## License

Apache License 2.0 — 见 [`LICENSE.txt`](LICENSE.txt)。内置的 reveal.js（MIT）与 Inter · Fraunces · IBM Plex · Spectral 四套字体（SIL OFL 1.1）保留各自的条款；每份 license 副本都跟着它覆盖的那批资产走，[`THIRD_PARTY.md`](THIRD_PARTY.md) 逐项列出每一个及其上游出处。
