# blender+ps科研绘图skill

从研究问题出发，用 Blender 搭建材料、装置和剖面，用 Photoshop 分层合成。适合机理图、制备流程图、研究型论文图文摘要（GA）和综述 TOC 图。

**收到参考图，先讲科学路线。** 无论图种或使用者，首次来图、补图和更换参考图时，都先说明研究对象、关键关系、变化与结果，区分观察、解释和待核实信息。只要求描述时，到此为止。

**说参考什么，就只参考什么。** 提到“建模感”时，只借鉴材质、光影、体积感和精细程度。示意图用什么对象、视图或符号来表达关系，怎样排版、怎样配色，都可以另外指定。只点名某个细节时，就只借那一处。

**确认后也能随时改。** 例如先指定“布局和建模感都参考图 A”，后来改为“建模感参考图 B”，就保留 A 的布局，按 B 更新模型质感，其他部分照旧。无需重新选择整张图的画法。

**新绘或重绘时，来图用途未明且没有限定参考范围，才先问绘制方式。**

1. **按参考图的风格和布局画**　以指定图片为视觉依据，借鉴画风、分区与阅读顺序，按你的研究内容重绘。
2. **按科学路线画**　保留科学内容和本研究的实测图，另找相近论文，重新设计构图、配色和模型。

**发参考图或直接讲科学路线，都要确认三项。** 依次核对构图布局、建模感、示意图表达方式。每次只问一个尚未确定的问题，三项齐全再画小样。单选绘制方向不会自动决定具体画法。

**在普通聊天框里回答也有效。** 意思说清楚就算回答，不必点选、照抄选项或回到旧问题框。一次说了几项就同时记下，后续只问缺项。主动改口时只更新相应部分。

**显微图等微观结构图像默认保留。** 两种画法都保留你提供的科学图像、标尺和必要色标，按样品对应排放。结构重建与模拟图保留原有说明。只删数据、换底色或重画示意部分时，实测图照常保留。其他论文中仅作风格参考的照片不会混入本研究。

**独立构图时对照三篇文献。** 需要独立设计布局时，展示本题三篇论文 A、B、C 的原图、出处和图号，可组合分区、阅读顺序和对照组的相对位置。示意部分默认统一画风，参考图建模以一幅图为主。选第一种方式则围绕指定参考图确认布局，无需改用三篇论文。两种方式均按研究证据核实材料和机理。

**[下载 Skill v1.5.0](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.5.0/blender-ps-scientific-illustration-skill.zip)**　·　[查看八步流程图](docs/workflow.pdf)　·　[八张测试图](#gallery)　·　[三册 PDF 图集](#atlas)　·　[查看 Skill 全文](skills/blender-ps-scientific-illustration-skill/SKILL.md)

> **实测感受**
>
> 机理图和制备流程图的效果比较好，尤其适合展示剖面、结构变化和传递路径。综述 TOC 图稍弱，应用类别多时容易显得拥挤，通常需要再调整主次、间距和留白。
>
> **比较吃 token。** 文献检索、逐图核对、查看渲染小样和反复修改都会增加消耗。这组图在 Codex **持续模式（`persistent`）** 下完成，测试机器的默认推理强度为 **极高（`xhigh`）**。这是本次使用环境，Skill 本身不强制指定推理档位。想控制消耗，可以先只做文献对照，选定一套构图和画法后再出一版小样。

<a id="gallery"></a>

## 八张测试图

**以下八张图均使用本项目的 Blender + Photoshop 科研绘图 Skill 测试绘制。** 点击图片可查看原始 PNG。科学结论、比例和参数请对照相应论文或实验记录。

[空气过滤与吸附](#pacuf)　·　[碳纳米纤维储钠](#sodium-storage)　·　[硫化氢氧化](#h2s-oxidation)　·　[查看全部原图和尺寸](examples/README.md)

### 01　制备流程与器件装配

从短切碳纤维到导热垫，沿上排看制备步骤。下排用剖面对照氮化硼桥接前后的传热路径，再把导热垫放回散热组件中。

[![碳纤维导热垫的取向、包覆、浸渍、传热对照与装配](examples/thermal-interface-pad.png)](examples/thermal-interface-pad.png)

### 02　相变储热机理

左侧定位多孔骨架中的观察区域，右侧用同一视角对照固态和液态石蜡。石蜡保持相近色系，用表面质感区分状态，红蓝箭头分别表示吸热和放热。

[![石墨纤维与泡沫骨架中石蜡熔化和凝固时的传热示意](examples/phase-change-storage.png)](examples/phase-change-storage.png)

### 03–04　同一成孔假设的两种画法

前驱体的接枝和交联可能怎样影响碳化初始成孔，进而影响水蒸气活化中的扩孔与连通？两张图都把这条关系标成假设，便于比较画法。

**① 三维示意，突出作用路径。** 简化表面纹理，用色彩区分接枝链与交联点，让读者先看清结构变化。

[![三维示意版，接枝与交联对成孔的可能作用及孔壁演变](examples/pore-formation-schematic.png)](examples/pore-formation-schematic.png)

**② 精细建模，突出剖面细节。** 细画切面、孔壁和孔道，适合在正文中放大观察。

[![精细建模版，煤液化沥青碳化与水蒸气活化前后的孔道对照](examples/pore-formation-detailed.png)](examples/pore-formation-detailed.png)

### 05　综述 TOC 图

中央是一根沥青基碳纤维，上方是衍生材料与微观结构，下方是六类应用。整图采用低写实的三维插画。缩到期刊目录尺寸后，重点检查标签密度和主角是否仍然清楚。

[![沥青基碳纤维及其衍生材料的微观结构与六类应用](examples/pitch-carbon-fibers-toc.png)](examples/pitch-carbon-fibers-toc.png)

<a id="pacuf"></a>

### 06　活性炭超细纤维的制备与空气净化

上排从各向同性沥青粉末开始，依次展示激光辅助熔喷、稳定化、碳化和 CO₂ 活化。下排从口罩中展开滤层，分别展示纤维网如何捕集 PM₀.₃ 颗粒，以及甲苯如何在介孔中扩散、在微孔中吸附。

[![PACUF-75 纤维的制备、口罩滤层结构、颗粒捕集与甲苯吸附](examples/pacuf-air-filtration.png)](examples/pacuf-air-filtration.png)

<a id="sodium-storage"></a>

### 07　富硫沥青基碳纳米纤维的制备与储钠

上方展示静电纺丝、预氧化、硫化和碳化过程。两处放大图分别标出复合纤维中的 PMMA 区域和碳化后的轴向孔。右下方并排对比两种纤维中钠离子的扩散路径与碳层间距，左下方展示全电池放电时钠离子和电子的移动方向。

[![富硫沥青基碳纳米纤维的制备、轴向孔与碳层间距对照及全电池放电示意](examples/sulfur-doped-sodium-storage.png)](examples/sulfur-doped-sodium-storage.png)

<a id="h2s-oxidation"></a>

### 08　负载碳酸钠的活性炭纤维与硫化氢氧化

图中展示了 H₂S 在负载 Na₂CO₃ 的活性炭纤维孔壁上可能经历的氧化过程。金色和红色箭头分别指向单质硫和硫酸根。下方的实线表示氧气活化，虚线表示位点再生。

[![负载碳酸钠的活性炭纤维孔壁上的硫化氢氧化与位点再生示意图](examples/activated-carbon-h2s-oxidation.png)](examples/activated-carbon-h2s-oxidation.png)

<a id="atlas"></a>

## 三册 PDF 图集

500 张按论文类型分成两册，另有 100 张综述图。三册合计 **600 张，来自 600 个不同的 DOI**。可以直接下载，也可以先按关键词找图号和页码。

| 图册 | 主要内容 | 在线查图 | 原版下载 |
| --- | --- | --- | --- |
| 综述图集 · 250 篇 | TOC 与摘要 80 张、机理 90 张、制备 80 张 | [R001–R250](atlas/review-atlas-250.md) | [PDF · 75.05 MiB](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.1.0/review-atlas-250.pdf) |
| 研究论文图集 · 250 篇 | TOC 与摘要 70 张、机理 80 张、制备 100 张 | [A001–A250](atlas/research-atlas-250.md) | [PDF · 76.40 MiB](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.1.0/research-atlas-250.pdf) |
| 综述百图精选 · 100 张 | 期刊 TOC、摘要配图、跨尺度结构、机理、制备各 20 张 | [001–100](atlas/review-selection-100.md) | [PDF · 45.38 MiB](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.1.0/review-selection-100.pdf) |

[浏览出处与许可说明](atlas/README.md)　·　[下载 600 条逐图索引 CSV](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.1.0/sources.csv)

图集供非商业学习与检索。选图时仍需按当前课题核对原文，筛除画风不合适或有明确生成式 AI 辅助说明的图。图集中的第三方图件沿用原许可，详见各条记录。

## 在 Codex 中使用

1. 下载 [Skill v1.5.0 安装包](https://github.com/kinli4438-collab/blender-ps-scientific-illustration-skill/releases/download/v1.5.0/blender-ps-scientific-illustration-skill.zip) 并解压。也可以直接使用仓库里的 [Skill 文件夹](skills/blender-ps-scientific-illustration-skill/)。文献图集可按需下载。
2. 将解压出的 `blender-ps-scientific-illustration-skill` 文件夹放到项目的 `.agents/skills/` 目录中。希望跨项目使用时，可放到用户主目录的 `.agents/skills/`。请确认文件夹里能直接看到 `SKILL.md`。详见 [Codex 官方说明](https://developers.openai.com/codex/skills/)。
3. 在 Codex 中输入下面这段话。把主题和研究内容替换成自己的即可。

```text
用 $blender-ps-scientific-illustration-skill 画一张机理图。
我想说明多孔骨架中的石蜡如何储热与放热，科学内容以我提供的论文为准。
请用中文沟通，图内用英文。来图先讲科学路线。未限定参考范围且方向未定时，再让我选择按参考图的风格和布局画，
还是按科学路线画。按科学路线独立构图时，请比较三篇其他论文的示意图并标明借鉴范围。
保留图中体现微观结构的原始图像和标尺。按构图布局、建模感、示意图表达方式的顺序逐项核对，聊天里答过的直接沿用，只补问缺项。
布局可以组合，示意画风统一。只借建模感时，保留已定的示意表达、布局与配色。换色先用位图试，定稿后再渲染调色。
```

只想找参考时，可以直接说「先给我三篇真实文献的图号、原图链接和可借鉴的画法，暂时不建模」。已经有底稿时，可以指定要保留的内容和要修改的局部。

## 从研究问题到交付

| 阶段 | 完成什么 |
| --- | --- |
| 01　确认图种和来源 | 有参考图先说科学路线，分清观察结果与机理解释。再补充缺少的图种与内容依据。 |
| 02　选择绘制方式 | 来图用途未定且未限定范围时二选一。用户直接给出科学路线时，先核对研究关系。 |
| 03　确定视觉依据 | 分开记录示意表达、布局、建模质感和配色的来源。独立构图时另找三篇文献。 |
| 04　分轮确认 | 依次确认构图布局、建模感、示意图表达方式。合并普通聊天和问题框里的答案，只问未定项。 |
| 05　核实材料画法与配色 | 画小样前主动对照同类论文，核实各阶段的材料形貌、分布与图例。不同材料尽量异色，同一材料跨分图保持主色。 |
| 06　连接尺度 | 保留来图中的微观结构图像及标尺，核对对应样品。修改颜色时先在位图副本上试色，保护原图。 |
| 07　建模与合成 | 用 Blender 做原创小样，定稿后再渲染调色。用 Photoshop 分层处理主体、阴影、箭头和文字。 |
| 08　核对与交付 | 对照最新要求检查借鉴范围和修改结果，复核科学性、缩图可读性和工程依赖。保留 PNG，同批可编辑工程归为一个压缩包。 |

**确定示意图表达方式后，Skill 会主动核实材料细节。** 先看同类论文的原图和图例，再按本研究的方法与表征决定能画哪些细节。如果只确认了某组分负载在载体上，就直接标注组分和载体名称，避免画出未经证实的颗粒或涂层。补查文献不改变构图。详见[材料画法与证据](skills/blender-ps-scientific-illustration-skill/references/03-paper-mechanism.md)。

### 绘图前确认哪些问题

1. **构图布局。** 各部分怎样排，读者先看哪一处？按参考图画时只补充未定的安排。独立构图时，比较三篇文献的阅读顺序和主次，可组合不同布局。
2. **建模感。** 材质、光影、立体感和精细程度想怎样处理？默认单选① 三维示意、② 精细建模或③ 参考图建模。只参考质感时，不自动借用具体形态和剖切方式。
3. **示意图表达方式。** 用什么对象、视图、剖面或符号，让人看懂关键关系和变化？结合科学问题给出具体画法，也可以直接描述想法、指明参考部位或委托构思。

每轮最多三个选项，也可用自己的话回答。已说明或委托的部分直接沿用。等待中的题目不会重复发送。若回答只覆盖其中一部分，只澄清影响画面的缺口。颜色试调和定稿也沿用同样的答复规则。

### 怎样控制细节和文字

先分清科学内容、示意表达、构图、建模质感和配色的来源。借鉴参考图时考虑它的形态、尺度和读图目的，按当前材料重新设计模型。整体保留辨识特征，局部细画能解释变化的结构与过程。把小样和参考图缩到同一展示宽度，检查第一眼的重点，核对形态、材质与主体比例。

**先用位图试色，定稿后再渲染调色。** 在位图副本上局部换色，保护实测图。试色期间不为改色启动渲染。选定颜色后，按确认版完成正式渲染和分层校色。只改背景或图文时，可继续使用原来的主体渲染。

- **制备与机理**　保留必要材料名和工艺名，标清作用物种、位置、转化方式和去向。外形看不出变化时，用简短状态标签说明。
- **结果与应用**　保留本研究的微观结构实测图，其他结果按任务取舍，保留读数所需的坐标、单位与组别。详细测试体系放图外。应用图展示材料在器件中的位置和工作路径，默认省去装置名称及无关测试仪器。

详见[参考图的取舍与图内文字](skills/blender-ps-scientific-illustration-skill/references/04-layouts.md)和[整体与局部](skills/blender-ps-scientific-illustration-skill/references/05-scale-and-detail.md)。

### 需要哪些工具

- 查阅文献需要联网能力，或提供可读的论文与图注。默认用中文沟通，图内用英文。
- 执行完整制图流程需要可用的 Blender 和 Photoshop 及相应的操作权限。仓库提供流程、参考说明与辅助脚本，软件需自行准备。
- [示范工程与运行说明](skills/blender-ps-scientific-illustration-skill/references/tools.md)介绍如何生成 Blender 示例、打包 PNG 图层和核对交付文件。打包脚本生成像素图层，需要可编辑文字和形状时要在合成软件里单独制作。

## 建模与合成实操

- [建模与材质](skills/blender-ps-scientific-illustration-skill/references/modeling.md)　球杆阵列去重、纤维截面、曲面贴合、孔道剖切与非写实材质。
- [布光与分层合成](skills/blender-ps-scientific-illustration-skill/references/compositing.md)　锁定机位、控制高光、分离接触影、处理遮罩与可编辑标注。
- [常见绘图问题](skills/blender-ps-scientific-illustration-skill/references/recipes.md)　检查薄膜剥离、颗粒内部、局部取样、装置光路和多状态对照。

## 许可

Skill、辅助脚本和项目自编说明采用 [MIT 许可证](LICENSE)。[八张测试图](examples/README.md)均使用本 Skill 测试绘制，图片的使用说明见示例目录。第三方论文图件的署名和使用条件见[逐图索引](atlas/sources.csv)，不随代码改授 MIT 许可。
