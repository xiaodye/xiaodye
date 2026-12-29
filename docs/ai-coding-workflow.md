# AI 辅助编程工程工作流指南

> 这套工作流基于 [mattpocock/skills](https://github.com/mattpocock/skills)（[github.com/mattpocock](https://github.com/mattpocock)）的工程化主干实践整理，并结合日常开发里的实际痛点，补入了 **`/open-code-review`**（深度审查）、**`/ego-browser`**（真实浏览器 QA）和 **`/unslop`**（UI 视觉精修）三个开源/社区 Skill，跑通从需求对齐到上线的完整闭环。

---

## 一、工具栈全景：主干 + 三大扩展件

| 组件 / Skill | 来源与仓库 | 在工作流中的角色 | 解决什么痛点 |
| :--- | :--- | :--- | :--- |
| **工程主干套件** | [mattpocock/skills](https://github.com/mattpocock/skills)（[github.com/mattpocock](https://github.com/mattpocock)） | `grill-me` / `prototype` / `to-spec` / `to-tickets` / `implement`（`tdd` + `code-review`） | 解决“需求未清就狂写代码、上下文腐化、测试脆弱、任务太大失控” |
| **`/open-code-review`** | [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | **合并前 / PR 深度代码审查与影响面分析**（支持独立模型审查或 `delegate` 委托宿主模型） | 补齐轻量 review 的深度短板：跨模型盲区交叉检查、行级缺陷定位、行为影响面分析（`--analysis`）与自定义规则集 |
| **`/ego-browser`** | `ego-browser`（ego-lite） | **真实浏览器 QA / Dogfooding / 联调排查**（可复用用户已登录态与个人上下文） | 补齐“单测全绿、静态 diff 没问题，但页面跑起来白屏/联调报错”的运行时盲区 |
| **`/unslop`** | Damir Sokolovsky（[heydamir.design/unslop](https://heydamir.design/unslop)） | **UI 视觉精修与去“AI 味”**（9 步红线精修） | 解决 AI 生成界面千篇一律的紫蓝渐变、发光、Emoji 图标、松散间距等模板感问题 |

> [!TIP]
> **快速安装参考**：
> - 主干套件：`npx skills@latest add mattpocock/skills`
> - Open Code Review CLI：`npm install -g @alibaba-group/open-code-review`

---

## 二、工作流全景图

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../assets/workflow-light.svg" />
    <img width="100%" src="../assets/workflow-light.svg" alt="AI Coding Workflow" />
  </picture>
</div>

> **核心原则**：并非每个需求都要走完全程。**`prototype`、`to-spec`、`to-tickets` 以及收尾阶段的 `/open-code-review`、`/ego-browser`、`/unslop` 均按需启用，避免过度工程化与无谓的 Token 消耗。**

---

## 三、六个核心阶段详解

### 阶段 0：项目初始化（每仓库一次）

在第一次使用规格、拆票和审查工具前，完成最轻量的基础设施准备：

- **必须先有本地 Git 仓库（`git init`）**：即便不推远程，后续的一票一 Commit、回滚止损以及 `code-review` / `/open-code-review` 的 diff 分析都强依赖 Git。
- **运行 `setup-matt-pocock-skills`**：个人项目或不想污染团队 Issue 列表时，优先选 **Local Markdown** 模式——规格与任务票全部落在本地 `.scratch/<feature>/` 目录，零外部依赖。
- **沉淀长期约定**：根目录维护 `AGENTS.md`（或 `CLAUDE.md`），核心领域项目可懒加载维护术语表 `GLOSSARY.md` 和架构决策记录 `docs/adr/`。

---

### 阶段 1：反向拷问对齐需求（`grill-me`）

写第一行代码前，**反转人机角色**——让 AI 拷问你，把隐含假设、边界条件和取舍全部挖出来。

- **分工铁律**：查代码库、查依赖、查现状（**Facts**）全部交给 AI 自己查；你只负责拍板业务与架构取舍（**Decisions**）。
- **工具选型建议**：
  - **日常功能 / 轻快节奏**：优先用平台原生 `/grill-me`（交互式选项，快速收敛，不至于连刷十几二十题）。
  - **核心领域 / 复杂架构**：用 Matt Pocock 套件里的 `grill-with-docs`（设计树 Frontier 拷问 + `domain-modeling`），边问边把业务术语沉淀进 `GLOSSARY.md`、把难逆转的重大权衡写进 `docs/adr/`。

---

### 阶段 2：用“一次性原型”消灭脑补风险（`prototype`，按需插播）

面对不熟悉的产品品类或复杂状态流转，光看文字很难想象真实手感。动手前先用 `prototype` 低成本试错——**注意它并不是只有“纯 HTML”一种形态，而是按验证目标决定技术形态**：

| 原型类型 | 解决什么问题 | 产物形态 | 怎么用 |
| :--- | :--- | :--- | :--- |
| **逻辑原型** | 状态机、业务规则、复杂边界流转对不对 | **独立可运行 Demo**（通常为单文件纯 HTML 或极简脚本，双击/一键即跑，核心逻辑与外壳隔离） | 自由点击 + 预设边界剧本，验证完直接把纯逻辑抽进正式设计 |
| **UI 原型** | 不熟悉的产品 / 重界面功能到底长什么样 | **优先用项目真实前端栈**（React/Vue + 现有组件库，在已有页面或 `/prototype/` 临时路由用 `?variant=` 切换 3 套结构迥异的变体） | 放在真实导航与数据密度里切着挑（如“要 B 的导航 + C 的详情抽屉”） |

> [!TIP]
> **空目录新项目技巧**：只有连前端脚手架都还没建时，做 UI 原型才退化成**单个纯 HTML 文件**的 3 变体预览（10 秒出稿、零 `node_modules`）；技术栈已定死则先搭 1 分钟空白脚手架再在真实路由里跑原型。拍板后原型归档到临时分支留底，不直接当正式代码上线。

---

### 阶段 3：文档冻结与垂直拆票（`to-spec` / `to-tickets`，按需使用）

当任务超出单个上下文窗口、需要跨会话交接或需要清晰验收基线时启用：

#### 3a. `to-spec`：面向 AI 的“三合一”精简规格书
把传统研发的 **PRD + 轻量化技术方案 + 测试策略** 压缩进一份 `.scratch/<feature>/spec.md`（或父 Issue），作为单一真相源：

1. **产品层**：Problem Statement、Solution、详尽编号的 User Stories、明确写清不做什么的 **Out of Scope**（防范围蔓延）。
2. **技术层**：Implementation Decisions（只写模块职责、接口契约、Schema 与关键决策，**禁止写死文件路径和普通代码片段**，避免代码一改文档就过期；仅允许内联原型验证出的核心状态机/类型片段）。
3. **测试层**：Testing Decisions——**落盘前必须先和你敲定高层测试接缝（Seam）**（尽量高层、越少越好，理想是 1 个）。

#### 3b. `to-tickets`：垂直切片（Tracer Bullets）拆票
将工作拆成“一票一文件”（`.scratch/<feature>/issues/01-xxx.md`），遵循四条原则：

- **垂直切，不水平切**：每张票切一条窄但完整的端到端路径（Schema + API + UI + 测试），做完即可演示验证；拒绝按技术层水平切分。
- **前置重构优先（Prefactoring）**：先把妨碍新功能落地的旧结构清理排成第 1 张票（*“先让改动变容易，再做容易的改动”*）。
- **单上下文窗口体量**：每张票刚好能在一个全新会话里干净做完，显式标注前置阻塞边（`Blocked by`）。
- **宽重构例外**：全仓改名/改公共类型这种高爆破半径改动，不硬切垂直片，改按 **Expand（新旧并存）→ 分批 Migrate（每批保绿）→ Contract（删旧）** 拆票。

---

### 阶段 4：干净会话执行（`implement` = TDD + 单票双轴 Review + Commit）

> [!IMPORTANT]
> **务实的会话管理策略（“2 会话制”，别盲目开一堆会话）**：
> - **规划完切 1 次新会话**：从 `grill-me` / `to-spec` 的探索会话切到 1 个**新的执行会话**，甩掉前面被否决的讨论噪音（这一刀性价比最高）。
> - **执行期复用同一个会话逐票推进**：在同一个执行会话里按切片依次完成——做完票 1 → 测试 + Review + 你确认 + Commit → 再继续票 2，既省冷启动 Token，又避免侧边栏会话爆炸。
> - **只在 2 种信号出现时才 `/compact` 或再换新会话**：① 上下文明显变重（连做多张大票或调试刷了满屏报错日志）；② 当前票写歪回滚了，需要彻底清掉脏记忆。

每张切片按 4 步走：
1. **拉票确认**：读入单张无前置阻塞的 Ticket，先报标题核对目标。
2. **高层 Seam TDD（红 → 绿垂直循环）**：
   - 只在预确认的公开接缝（Seam）上测**对外可观察行为**，绝不测私有方法、绝不 Mock 自己的内部模块（只 Mock 第三方支付/邮件/时间等真正系统边界）；
   - 后端测公开接口/用例入口；前端优先测状态机/纯逻辑与关键交互流，不测 CSS 细节和展示型小组件；
   - 编码中高频跑 `typecheck` 和单测文件，红绿循环里**不顺手大重构**，全部做完跑一次全量测试。
3. **自动单票双轴 `code-review`**（Matt Pocock 套件内置）：起两个独立子 Agent 并行审查 **Standards 轴**（项目规范 + 代码坏味道基线）和 **Spec 轴**（对照 Spec/Ticket 查漏项与多余功能），在这里顺手做重构收尾。
4. **一票一 Commit**：单票通过后立即提交到当前 feature 分支，留下干净的 Git 存档点。

---

### 阶段 5：整单验收与收尾（必过基线 + 三项按需增强）

所有切片完成后，**每次必过的最小基线**只有一项：跑通 **`lint / format + typecheck + 全量测试 + production build`**，加你本人 2 分钟黑盒确认主流程。

至于下面三个扩展 Skill，都属于**耗时且偏费 Token 的重武器，严格按需挂载，不要逢改必跑**：

#### 5a. 深度审查（按需）：`/open-code-review`
- **何时值得开**：大改动分支、核心后端/安全/资金逻辑、或准备发正式 PR 想做跨模型交叉排雷时（普通小需求靠阶段 4 自带的轻量 `code-review` 即可）。
- **带着业务上下文审查**：直接把 `.scratch/<feature>/spec.md` 作为 `--background-file` 传给 OCR，让它真正理解“为什么要这么改”。
- **双模式按需选**：
  - **原生模式（`/open-code-review`）**：支持独立配置的 LLM Provider（甚至指定**另一个模型**做跨模型交叉审查，打破单模型盲区），并且默认开启 **`--analysis` 行为与影响面分析**——不仅给行级 Bug/安全问题，还会明确告诉你这次改动会影响哪些现有用户流程和上游调用方。
  - **委托模式（`open-code-review-delegate`）**：不想单独配 API Key 时，由 OCR CLI 负责精准选文件、解析项目自定义规则（`.opencodereview/rule.json`）并强制保证文件覆盖率，复用当前宿主 Agent 的模型完成审查。
- **先核实再修复**：把每条 Review 意见当作待验证断言，复现确认后再动手修，不盲目乱改。

#### 5b. 真实浏览器运行时 QA（按需）：`/ego-browser`
- **何时值得开**：重交互前端、多页面前后端联调、需要复用真实登录态走完整流程，或想自动化复现疑难页面 Bug 时（简单页面改动自己顺手点两下反而更快更省 Token）。
- 启动本地或测试环境服务，对照 `spec.md` 的 `User Stories` 逐条**真实点击操作、填表单、截屏验看**；
- 核对 **Console 零报错 + Network 零异常 4xx/5xx**；
- **刻意测 3 类坏路径（Unhappy Path）**：空数据/首次进入态、非法输入/接口报错时的提示与降级、操作中途刷新页面后状态是否丢失；
- 遇到需要登录授权或人眼确认的节点，因为共享浏览器上下文，你可以直接在界面里顺手接力。

#### 5c. UI 视觉抛光（按需）：`/unslop`
- **何时值得开**：面向真实用户的核心页面、落地页或重展示界面，觉得有明显“AI 模板味”时；纯后台工具或小逻辑改动直接跳过。
- **先定 5 行专属视觉方向**：从产品本身提炼 `Product / Character / World / Moments / Signature`（拒绝空洞的“现代、高级、简洁”模板词），确认方向后再动手；
- **按 9 个 Pass 顺序系统精修**：`Spacing（4px 网格）→ Color（克制中性阶 + 单一强调色，去紫蓝渐变/发光）→ Icons（去 Emoji，统一线性图标）→ Copy（去 AI 营销腔）→ Type → Layout → Details → Visuals → Motion`。

---

## 四、按任务规模剪裁（拒绝过度工程化）

| 任务规模与场景 | 推荐链路 | 可跳过的环节 |
| :--- | :--- | :--- |
| **小需求 / Bug 修复**（30 分钟内） | `grill-me`（1~2 轮） → 直接编码/`tdd` → 单票 `code-review` → Build & 人工确认 | 跳过 `prototype`、`to-spec`、`to-tickets` 及所有阶段 5 扩展项 |
| **中型功能，边界复杂但代码量适中** | `grill-me` → `to-spec` → **切 1 次新会话** `implement` → Build & 人工确认 | 跳过 `to-tickets`；按复杂度决定是否加 `/open-code-review` 或 `/ego-browser` |
| **中型功能，需求已清但工作量大** | `grill-me` → `to-tickets` → **同执行会话逐票确认** `implement` → Build & 人工确认 | 跳过 `to-spec`；上下文变重时再 `/compact` 或换会话 |
| **陌生品类 / 重 UI 大项目** | `grill-me` → `prototype` → `to-spec` → `to-tickets` → **新执行会话逐票** `implement` → 按需挂载 `/open-code-review` / `/ego-browser` / `/unslop` | 按页面重要度按需挑选阶段 5 工具 |
| **全仓破坏性重构 / 核心后端 PR** | `grill-me` → `to-tickets`（Expand–Contract） → **分批** `implement` → `/open-code-review`（含 `--analysis` 影响面分析） | 跳过 `prototype`、`/ego-browser`、`/unslop` |

---

## 五、实战防翻车手册

### 1. 中途 AI 写歪了怎么处理与撤销？

> **核心心法：Git Commit 是存档点，Spec/Ticket 是真相源，对话上下文是一次性耗材。**

- **局部小偏差（未 Commit）**：喊停，指出具体偏差就地修正。
- **单票方向写歪（未 Commit）**：**立刻放弃脏工作区，绝不在原会话里反复拉扯**。
  - 执行 `git checkout -- .` 和 `git clean -fd -e .scratch/`（注意保护未提交的 `.scratch/` 规格与任务票）；
  - 把这次暴露出的隐含约束补 1~2 句话写回该 Ticket / Spec；
  - **关掉脏会话，新开干净会话重跑 `implement`**。
- **已 Commit 才发现埋坑**：依托“一票一 Commit”，未推远端用 `git reset` 回退存档点，已推协作分支用 `git revert`；底层架构错了则先切备份分支存底再回退重做。
- **发现原需求/设计本身有问题**：立刻停下后续 Ticket，**先改 Spec 和剩余 Ticket，再动代码**。

### 2. 人类高杠杆 Code Review 清单（单票 2~3 分钟）

不逐行当人肉编译器，也不看测试绿了就盲信，只盯 AI 最容易翻车的 **5 个高风险区**：

1. **改动边界**：扫一眼 `git diff --stat` 和 `package.json`——有没有误改无关文件、偷偷引入多余依赖？
2. **测试真伪（性价比最高）**：核对 `test("...")` 是否覆盖验收标准；检查 `expect(...)` 是否为明确写死的真实预期（防同义反复假测试）；严查有没有删弱旧断言或加 `.skip`。
3. **不可逆契约（必须精读）**：数据库 Schema / Migration、API 入参出参、公共接口与类型定义（严查 `as any`、`@ts-ignore`、空 `catch {}` 吞错）。
4. **安全与并发边界**：后端是否真校验权限（不只靠前端藏按钮）、输入校验、幂等防重复提交、失败回滚。
5. **结构复杂度**：警惕简单需求里突然冒出多层抽象工厂或无用封装，果断要求删减写直白。

> [!TIP]
> **越用越省心的正循环**：每次人工 Review 抓到 AI 的典型坏习惯（如吞错、乱用 `any`、样式硬编码），顺手沉淀进仓库的 `CODING_STANDARDS.md`、`AGENTS.md` 或 `.opencodereview/rule.json`——后续每一轮 `code-review` 和 `/open-code-review` 都会自动替你拦截。

---

## 六、一句话速记口诀

**基于 `mattpocock/skills` 搭脊柱：先拷问定边界，拿不准出原型；跨会话写 Spec、垂直拆小票；切新执行会话逐票确认跑 TDD（上下文过长再 `/compact` 或换会话），写歪就回滚补文档；合并前守住 Build/测试基线，按需挂载 `/open-code-review`、`/ego-browser` 和 `/unslop`。**
