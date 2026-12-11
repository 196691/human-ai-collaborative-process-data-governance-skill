# Human-AI Collaborative Process Data Governance (APDG)｜人机协同过程数据自动化治理（APDG）｜中英对照

---

> Suzhou Guocheng Siwei Data Technology Co., Ltd., China　Qinghua Huang　｜　MIT License
> 苏州过程思维数据科技有限公司　皇清华　｜　MIT License
>
> Note: paragraph-by-paragraph, not sentence-by-sentence. Institutions, places and competitions carry "China" so international readers can place them.
> 译文说明：按段对照，不逐句对照；机构名、地名、赛事名均加 China，便于国际读者识别国别。

## What data this tool is for: human-AI collaborative creation process data｜0. 本工具适用于什么数据：人机协同创作过程数据

Human-AI collaborative creation process data refers to data formed in the course of a human and an AI agent working together on a creative task and converging on a final output — where human intelligence is substantively involved and the whole process is captured natively. "Creation" is used broadly: any open-ended intellectual task without a fixed answer counts — writing, design, R&D, analysis and judgment, solution argumentation.

人机协同创作过程数据，指人与 AI 智能体协同完成创作任务、收敛出最终成果的过程中，人类智力实质参与、全过程原生留存所形成的数据。这里的"创作"取广义——凡无固定答案的开放性智力任务皆属创作：写作、设计、研发、研判、方案论证。

- **Different from the explicit output**: a final draft records only "what it is"; process data records one more layer — "why": the reasons behind judgments, trade-offs, trial and error, and revisions.
- **Different from machine logs**: what is preserved is the human's judgment process; the AI is a collaborator and a recorder.
- **Different from reverse reconstruction**: this is native capture, not a "looks like thinking" trajectory constructed after the fact from the final draft.
- **Different from closed tasks**: there is no fixed answer; the value lies in the judgment itself.

- **区别于显性成果**：定稿只记"是什么"，过程数据多记一层"为什么"——判断、取舍、试错、修正的理由；
- **区别于机器日志**：留存的是人的判断过程，AI 是协同者与记录者；
- **区别于逆向复原**：原生捕获，不是拿定稿事后构造"看起来像"的思考轨迹；
- **区别于封闭任务**：无固定答案，价值在判断本身。

This kind of data is scarce because it **cannot be reproduced natively** (redoing it degrades into after-the-fact rationalization), **cannot be back-filled in time**, and the highest-quality interaction traces sit inside leading platforms, used in a closed loop. Its production model is extremely light: a **minimal "one person + AI" production unit**, captured while doing real work; apart from time, the direct cost is close to zero.

这类数据稀缺，因为**原生不可复做**（重做即退化为事后合理化）、**时间不可回溯补造**、质量最高的交互轨迹握在头部平台手里闭环自用。它的生产方式极轻：**"单人＋AI"最小生产单元**，真实任务中边干边留，除时间外直接成本近乎为零。

According to public records: between May and July 2026, **the first such data in China** obtained a provincial data intellectual property certificate (Qinghua Huang, Suzhou, Jiangsu Province, China); in May 2026, **the first such case in China** reached commercial listing (Qinghua Huang, Suzhou, Jiangsu Province, China). Compliance registration and commercial listing were both completed, together forming a full path of "compliant registration + commercial listing". Category: human-AI interaction data → human-AI collaborative process data → text-based human-AI collaborative creation process data.

据公开检索：2026 年 5–7 月，全国首个此类数据取得省级数据知识产权证书（江苏苏州皇清华）；2026 年 5 月，全国首例达成商业化上架的此类数据（江苏苏州皇清华）。合规确权与商业上架两件事先后走通，共同构成「合规确权＋商业上架」的完整路径。分类属：人机交互数据 → 人机协同过程数据 → 文本类人机协同创作过程数据。

**Language scope**: best suited to Chinese-language data. Candidate matching, segment definition and version identification are designed around Chinese expressions and Chinese deliverables, and all measurements were made on Chinese corpora; conversations in other languages can be processed, but judgment accuracy has not been validated.

**语言适用范围**：最佳适用中文语料。资格判定（圈候选、定片段、辨版本）依据中文表达与中文成品设计，实测也全部在中文语料上完成；其他语言的对话可以处理，但判断准确率未经验证。

## 1. What this tool does｜一、这个工具做什么

After you finish creating with AI, you are left with dozens or hundreds of chat sessions. APDG traces, out of those logs, the creation process belonging to each piece of work: from the round where it was first proposed, to the round where the whole draft was written out, how many versions it went through, which sentences were added later — every round can be traced back to its source file and round number, with a governance report attached.

在你和 AI 交互创作完成后，你手上有几十上百个会话窗口。APDG 把这些聊天记录里属于每一部作品的创作过程捋出来：从哪一轮第一次提出，到哪一轮整篇写出，中间改过几版、哪几句是后来补的——每一轮都能追回原始文件和轮次，并附一份治理报告。

**What it governs is not the chat logs themselves, but the correspondence between each piece of work and its creation process.**

**它治理的不是聊天记录本身，而是每一部作品与它的创作过程的对应关系。**

It answers four pain points:

四个痛点，它逐一回应：

1. A work is finished, but it is impossible to tell which version was written with AI and which parts were added by hand — **the evidence chain is missing**.
2. Dozens of sessions and thousands of rounds are interwoven with multiple works — **manual search is a needle in a haystack**.
3. Downstream annotation, research and auditing need "final draft + the corresponding process segment" — **clean input is missing**.
4. The same work is pushed forward across dozens of parallel sessions, early versions often change names, and pasted drafts are mixed with written drafts — **an engineering difficulty**, solved by a fixed procedure plus scripts plus sampled auditing.

1. 作品写完了，说不清哪一版是与 AI 协同写的、哪些是自己补的——**证据链缺失**；
2. 几十个窗口、数千轮对话交织着多份作品——**手工翻等于大海捞针**；
3. 下游标注、研究、审计要的是「定稿＋对应过程片段」——**缺干净输入**；
4. 同一件事散在几十个窗口并行推进、早期版本常换名字、贴稿与写稿混在一起——**工程困难**，靠固定流程＋脚本＋抽样审计解决。

## 2. How it governs: ten judgment steps｜二、怎么治理：判断十步

```
Read the final draft → Find candidate sessions → Coarse screening → Fine screening and segmenting
→ Segment review → Fix the end point → Write the judgment → Audit and redact
→ Generate and slice → Delivery self-check
```

```
读成品 → 圈候选 → 初筛 → 细筛定片段 → 片段复核 → 定终点
        → 写判定 → 审计＋脱敏 → 生成＋切片 → 交付自查
```

| Step | What to do | Key criterion |
|---|---|---|
| 1 | **Read the final draft** | The only thing read in full; chat logs are never read in full except the final-draft round |
| 2 | **Find candidates** | Judge whether the plan itself is the same work (same object / same hard specs / same setting); **never judge identity by coverage**; a renamed work is still the same work — trace the version chain backwards |
| 3 | **Coarse screening** | 3 random rounds × 300 characters per candidate session (first 100 by the author + first 100 and last 100 of the AI reply), three passes, no repeats |
| 4 | **Fine screening** | Read 1 in every 3 / 5 / 10 rounds depending on session length; define segments; fix the final-draft round on the way |
| 5 | **Segment review** | Read 3 rounds beyond each end (97–103, 197–203, etc.) |
| 6 | **Fix the end point** | Blocks present in the final draft but missing at the final-draft round are searched back in the library; afterwards keep only the two most recent related sessions |
| 7 | **Write the judgment** | Scope ≠ inclusion; select round by round; if a whole session is excluded, state what that round was building |
| 8 | **Audit and redact** | 3 rounds × 300 characters per segment per session, recorded in `sampling_log.csv`; redaction applied directly by standard |
| 9 | **Generate** | Extract, redact (equal-length masking), compute effort; auto-slice beyond 100 rounds |
| 10 | **Self-check** | Round counts align, every round traceable, read-only, report readable |

| 步 | 做什么 | 关键判据 |
|---|---|---|
| 1 | **读成品** | 唯一全读的东西；聊天记录除定稿外一律不全读 |
| 2 | **圈候选** | 看方案本身是不是同一件作品（同对象／同硬指标／同设定）；**别拿覆盖率判身份**；名字换过不算换作品，往前倒推版本链 |
| 3 | **初筛** | 候选每窗随机抽 3 轮 × 300 字（作者前 100＋AI 回答头 100＋尾 100），连筛三遍、不重复 |
| 4 | **细筛** | 按窗口总轮次每 3／5／10 轮读 1；定片段；顺手定成稿轮 |
| 5 | **片段复核** | 片段首尾各外读 3 轮（97–103、197–203 这种） |
| 6 | **定终点** | 定稿有、成稿轮没有的块回库搜；之后只留最近两个相关窗口 |
| 7 | **写判定** | 范围 ≠ 收录，逐轮挑；整窗排除要写清「这一轮在造什么」 |
| 8 | **审计＋脱敏** | 每片段每窗抽 3 轮 × 300 字，落 `抽样记录.csv`；脱敏按标准直接遮 |
| 9 | **生成** | 抽取、脱敏（等长遮蔽）、算工时；超 100 轮自动切片 |
| 10 | **自查** | 轮数三对齐、每轮可追、只读、报告能读懂 |

Three hard rules:

三条最硬的规矩：

- **Source files are read-only**: no renaming, no moving, no writing.
- **Scope ≠ inclusion**: rounds are still selected one by one inside a session.
- **If it cannot be proven, say so**: chat logs prove only "consistent with a certain version", not "no manual edits in between".

- **原始文件只读**：不改名、不移动、不写入；
- **范围 ≠ 收录**：窗口里还要逐轮挑；
- **证不了就写证不了**：聊天记录只证明「和某一版一致」，证明不了「中间有没有手工改过」。

**A human does only the first two things** (export the logs, prepare the deliverables); the rest is done by the agent plus scripts, with at most one question: "All of them, or just one?" (No question at all if there is only one deliverable.)

**人只做开头两件**（导出记录、备齐成品），其余由 agent＋脚本完成，全程最多问人一句话：「全都做，还是只做某一份？」（只有一件成品时连这句都不用）。

If the source corpus exceeds 5,000 rounds, run it three times or more and align the three results: what all three agree on is basically trustworthy; the disagreements are where a human should look.

母本超过 5000 轮，建议跑三遍及以上、三份互相对齐：三份都同意的部分基本可信，分歧处才是要人看的地方。

**What you need**: chat logs (JSON or other common formats, exported as-is from the platform) + deliverable files (docx / md / txt) + two folder paths. **Not needed**: manual organizing, pre-numbering, data cleaning — not a single character of the source files is touched.

**需要什么材料**：聊天记录（JSON 等常见格式，平台导出原样即可）＋成品文件（docx／md／txt 都行）＋两个文件夹路径。**不需要**：手工整理、预先编号、数据清洗——原始文件一个字都不用动。

## 3. Output｜三、产出

**One deliverable → a simple directory:**

**1 份成品 → 简单目录：**

```
产出/
├── 00_索引.md              Index: rounds, start/end, location
├── 01_治理后数据/          Governed data: full creation-process JSON + 定稿/ (final drafts)
├── 02_治理报告.md          Governance report: all explanations (procedure and parameters at the end)
├── 03_转译表.csv           Translation table: each round ↔ round number in the source file
├── 04_字段表.csv           Field table: characters, time, AI-thinking presence per round
└── 05_待标注/              To be annotated: full version, no slicing needed (if >100 rounds: full + sliced) + final drafts
```

**Two or more deliverables → a collection directory:**

**2 份及以上 → 合集目录：**

```
产出/
├── 1_索引与总报告/         Index and master report
├── 2_治理后数据/           Governed data: 作品NN_标题/ ← process, final draft, report, translation table, field table
├── 3_字段转译总表/         Master translation and field tables
├── 4_待标注（适配…skills）/  To be annotated: 作品NN_标题_待标注/
└── 5_母本数据治理版/       Governed source corpus (X1…Xn) + master translation table, field table, report
```

Conventions: **W** = work ID (co-authored works written as W05-06); **X** = source-session ID; the final draft is stored twice (governed data + to-be-annotated); anything over 100 rounds is sliced automatically, each slice ≤100 rounds.

约定：**W**＝作品编号（合定写 W05-06）；**X**＝母本窗口编号；定稿放两份（治理后数据＋待标注）；超过 100 轮自动切片，每片 ≤100 轮。

**What each table looks like (real samples):**

**每张表长什么样（真实样例）：**

`00_索引.md` (English headings: work / rounds / start / end / sliced? / data file):

```
| 作品 | 轮数 | 起点 | 终点 | 是否切片 | 数据文件 |
|---|---|---|---|---|---|
| 作品17_超级城市计划 | 47 | 2026-05-26 22:02:41 | 2026-05-27 18:09:19 | 不切（≤100 轮） | 作品17_…_完整创作过程.json |
```

`03_转译表.csv` (first two rows of Work 17: work / index / time / source session / original round / note):

```
| W17 | 1 | 2026-05-26 22:02:41 | X455 | 第1轮 | |
| W17 | 2 | 2026-05-26 22:07:41 | X455 | 第2轮 | |
```

`04_字段表.csv` (first row of Work 17: work / index / time / author characters / AI-thinking characters / AI-reply characters / total / has AI thinking / source session / original round):

```
| W17 | 1 | 2026-05-26 22:02:41 | 22 | 609 | 1,684 | 2,315 | 是 | X455 | 第1轮 |
```

Source-corpus translation table (477 rows: session ID / file / rounds / start / end):

```
| X1 | 皇清华原创思想确权分析.json | 77 | 2026-02-24 19:26:25 | 2026-02-26 10:08:16 |
```

Source-corpus field table (477 rows):

```
| X1 | 77 | 9,929 | 57,959 | 193,924 | 261,812 | 73 | 2026-02-24 19:26:25 |
```

Structure of `02_治理报告.md`:

```
What this is → Overview → One section per deliverable (scope taken / what was not included / notes / redaction and compliance review / how far it can be proven)
→ Verification → Governance procedure and parameters (including effort and time span)
```

Sampling log (`work/sampling_log.csv`): session | sampled round | hit or not | one-line judgment — the audit trail. Without this table, no sampling happened.

**Governance is non-intrusive**: not a single character of the source corpus is changed; all work is done on copies — cross-session aggregation, chronological alignment, boundary notes, necessary redaction, indexing and on-demand annotation. Once the corpus is altered, a client re-checking against it will always find a few characters off.

**治理非侵入**：母本一个字不改，全部工作在副本上完成——跨窗口归集、时序对应、边界说明、必要脱敏、索引、按需标注。母本一改，客户拿它复核你就永远差几个字。

**Two levels of redaction**: deliverable data is substantively redacted (equal-length masking, character counts unchanged, still alignable round by round with the corpus); the corpus itself is only numbered, never altered (transparent review). One sentence in the report is enough — no tables, no original text: **written means done; not written means not done.**

**脱敏两级**：作品数据实质脱敏（等长遮蔽，字数不变，遮了仍能和母本逐轮对上）；母本只编号不改内容（透明审查）。报告里写一句就够，不列表格、不列原文——**写了代表做了，没写代表没做**。

## 4. Evidence｜四、实证

- Dozens of runs at scale; the governance line has processed **over 100 million Chinese characters**; average agreement **92.7%** (90% for start point and final-draft round).
- The method comes from governing 477 real sessions and about 46.16 million characters of real process data; this tool was built on that practice and productized into the ten-step judgment.
- R&D effort (governance and annotation lines combined): about half a month, roughly 10 billion tokens consumed.

- 数十次规模实测，治理线累计处理文本 **1 亿字以上**；平均一致率 **92.7%**（起点、成稿轮判断一致率 90%）；
- 方法源自 477 个窗口、约 4,616 万字真实过程数据的治理实践，本工具基于此研发，工具化后即为判断十步；
- 研发投入（治理、标注两线合计）：周期约半个月，累计消耗约 100 亿 token。

## 5. Relation to APDA｜五、与人机协同过程数据自动化标注（APDA）的关系

APDG is upstream: it governs chat logs into **round-based process data** (each round = one user message + AI reasoning + AI reply); its output is APDA's input.

APDG 是上游：它把聊天记录治理成**轮次化的过程数据**（每轮＝用户说的一段＋AI 思考＋AI 回答），产出即 APDA 的输入。

APDA extracts event signals round by round from governed data and assigns labels (inspiration introduction / hypothetical reasoning / correction / hesitation and trade-off / decision), with a short event summary and a labeling rationale, plus an APDE quality reference evaluation. Annotation is likewise **non-intrusive** — labels live in a separate table and are never written into the source text. Annotation and evaluation are **optional value-added steps**, **not prerequisites for rights registration**: data production → export → one-click governance → rights registration; once that path is complete, the data can be registered and circulated. Whether to annotate, and whether to evaluate, depends on the intended use.

APDA 给治理后的数据逐轮提取事件信号、打标签（灵感引入／假设推演／纠错纠偏／犹豫权衡／决策定论），注明事件简介与标注理由，并附 APDE 质量参考评定。标注同样**非入侵**——标签单独成表，不写进原文。标注与评定是**可选的增值环节**——**不是确权的前置条件**：数据生产 → 导出 → 一键化治理 → 确权，这条路走完即可登记流通；要不要标注、要不要评定，按使用目的选择。

The two tools work independently, and can also be chained into one pipeline.

两个工具各自独立可用，也可串成一条管线。

## 6. How this data category came about｜六、适用数据的品类经历

- **From February 2026**: started building and defining this data category with a minimal "one person + AI" production unit — clarifying the term, drawing four boundaries (different from explicit outputs, from machine logs, from reverse reconstruction, from closed tasks), and natively preserving 477 sessions and about 46.16 million characters of process data in real creation work.
- **March 2026**: wrote to **China's National Development and Reform Commission (NDRC)**, submitting "A Proposal to Bring Creation-Process Data into the Institutional System and Advance Market-Based Allocation Reform", setting out the value of this data, methods for rights registration, and circulation arrangements.
- **17 April 2026**: received a written reply from **China's NDRC**, stating that "AI creation-process data is a type of object of data property rights and an important scenario for data property rights allocation".
- **May–July 2026**: obtained two data intellectual property certificates. According to public records, this is **the first such data in China** to obtain a provincial data intellectual property certificate.
- **Late May 2026**: commercially listed on the "High-Quality AI Datasets" section of **Juhe Data, China**, and received the "Selected" mark. According to public records, this is **the first such case in China** to reach commercial listing; together with the provincial certificate it forms a closed loop of "compliant registration + commercial listing".
- **May–August 2026**: ran multiple rounds of controlled experiments at scale (the 8·23 nine-group equal-size comparison: the native-process group scored 24.3 percentage points higher than the equal-size final-draft group, winning 35 out of 35; blind review by five independent large models gave a Kendall's W of 0.923; 2,925 scoring points were recomputed and archived one by one), providing initial evidence that this kind of data improves model training.
- **August 2026**: open-sourced three complete creation-process samples and the full experimental records (via **ModelScope, China** and Zenodo).
- **May–August 2026**: entered the **"Data Elements ×" Competition (Beijing Division, China)**, Science and Technology Innovation track, won an Excellence Award and reached the final (award announced on 1 September, public notice closed on 5 September) — the only one-person OPC startup and the only non-Beijing company among the 18 finalist teams.
- **September 2026**: on the recommendation of the data service team attached to the competition, applied through the green channel for data property rights registration and a data asset certificate at the **Beijing International Data Exchange (BIDE), China** ("one registration, two certificates"); the application is in progress.
- **Late November 2026**: **China's National Data Administration (NDA)** publicly solicited comments on "Several Opinions on Improving Data Rules to Empower AI Innovation and Development" (26 November – 6 December); on 30 November submitted a proposal, "From Creation Process to Data Elements: Bringing AI Creation-Process Data into Registration, Circulation and Trial Systems", highlighting practical difficulties such as platform agreements, data export, registration services and fees, and proposing pilot programs for inclusive registration and circulation of individual creators' process data.
- **12 December 2026**: distilled two reusable tools — governance (Human-AI Collaborative Process Data Governance, APDG) and annotation (Human-AI Collaborative Process Data Annotation, APDA) — and open-sourced them (ModelScope, China, and GitHub).

- **2026 年 2 月起**：以「单人＋AI」最小生产单元开始构建并定义此类数据——明确词条、划出四条边界（区别于显性成果、机器日志、逆向复原、封闭任务），在真实创作中完成 477 个窗口、约 4,616 万字过程数据的原生留存。
- **2026 年 3 月**：向国家发展和改革委员会致信，提交《创作过程数据纳入制度体系推动市场化配置改革的建议》，就该类数据的价值、确权方法、流通安排提出主张。
- **2026 年 4 月 17 日**：获国家发改委书面回函，明确「人工智能创作过程数据是数据产权的一种客体类型，也是数据产权配置的重要场景」。
- **2026 年 5–7 月**：先后取得两张数据知识产权证书。据公开检索，为全国首个取得省级数据知识产权证书的此类数据。
- **2026 年 5 月下旬**：商业化上架聚合数据平台「高质量 AI 数据集」板块并获「精选」标识。据公开检索，为全国首例达成商业化上架的此类数据；与省级证书共同构成「合规确权＋商业化上架」的闭环。
- **2026 年 5–8 月**：开展多轮规模性对照实验（8·23 九组等量对照：原生过程组比等量定稿组高 24.3 个百分点、35 场全胜；五家独立大模型盲评，一致性 W＝0.923；2,925 个评分点逐分复算归档），初步验证此类数据对模型训练的增益。
- **2026 年 8 月**：对外开源三份完整创作过程样例与完整实验记录（魔搭社区、Zenodo 双渠道）。
- **2026 年 5–8 月**：参加数据要素×大赛北京分赛·科技创新赛道，斩获优秀奖并入围决赛（9 月 1 日获奖公示、9 月 5 日公示结束），为 18 支决赛队伍中唯一的 OPC 单人创业公司、唯一非在京企业。
- **2026 年 9 月**：经赛事获奖配套数据服务团推荐，通过绿色通道办理北京国际大数据交易所数据产权登记与数据资产凭证（「一登双证」），目前办理中。
- **2026 年 11 月下旬**：国家数据局就《关于完善数据规则 赋能人工智能创新发展的若干意见》公开征求意见（11 月 26 日—12 月 6 日）；11 月 30 日提交建议稿《从创作过程到数据要素：让人工智能创作过程数据进入确权、流通与试用体系》，集中反映平台协议、数据导出、登记服务与费用等现实困难，并提出开展自然人创作过程数据普惠登记与流通试点的建议。
- **2026 年 12 月 12 日**：沉淀出治理（人机协同过程数据自动化治理 APDG）、标注（人机协同过程数据自动化标注 APDA）两套可复用工具并开源（魔搭社区与 GitHub 社区）。

## 7. License｜七、许可

This project, "Human-AI Collaborative Process Data Governance (APDG)", is open-sourced under the MIT License.
Copyright (c) 2026 Suzhou Guocheng Siwei Data Technology Co., Ltd., China; Qinghua Huang.

本项目「人机协同过程数据自动化治理（APDG）」使用 MIT License 开源。
Copyright (c) 2026 苏州过程思维数据科技有限公司 皇清华

Under the MIT License, users may freely use, modify, merge, publish, distribute, sublicense and commercially use this software.
When distributing the software (source code or packages), the above copyright notice and the MIT license text must be retained.

依据 MIT 协议，使用者可自由使用、修改、合并、发布、分发、再许可、商用本软件。
分发本软件（源码、程序包）时，应当保留上述版权声明与 MIT 许可文本。

[Author's request] When publishing or circulating governance or annotation outputs produced with this tool, please credit the tool and its source.

【作者倡议】使用此工具产出治理、标注成果对外发布/流通时，请注明治理工具与来源。

Contact: huangqinghua1997@foxmail.com

联系：huangqinghua1997@foxmail.com

---

*Human-AI Collaborative Process Data Governance (APDG) · Suzhou Guocheng Siwei Data Technology Co., Ltd., China · Qinghua Huang*

*人机协同过程数据自动化治理（APDG）· 苏州过程思维数据科技有限公司　皇清华*
