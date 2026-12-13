# Product Motion Film · 通用视频制作 Skill

一个面向不同 AI Agent 的通用视频制作 Skill，专长是产品动效短片。可以让 Agent 拆解参考视频、设计分镜、编排镜头与声音，也可以在具备渲染工具的环境中制作成片，逐镜对照并改进。

[让 Agent 安装](#让-agent-安装) · [查看 Skill](skills/product-motion-film/SKILL.md) · [镜头与动效规范](skills/product-motion-film/references/style.md) · [制作与验收指南](skills/product-motion-film/references/workbench.md)

## 让 Agent 安装

在目标项目中，把下面整段发给你使用的 AI Agent。

```text
请帮我在当前项目安装通用视频制作 Skill「product-motion-film」v1.0.1。
先确认当前 Agent 支持的项目级 Skill 安装方式和目录。不要更改全局设置。
从下面的地址下载 ZIP 并核对 SHA-256，校验不通过就停止。
https://github.com/111Xinghen-Star111/product-motion-film/releases/download/v1.0.1/product-motion-film.zip
SHA-256  d1f8838501716e57b689bdaf2a60ec20775282221b2b604a755771ecc06adeaf

将包内的 product-motion-film 文件夹完整安装到适合当前项目的位置。
若已有同名目录，内容相同就复用，有差异先问我，不要覆盖。
如果当前环境没有项目级安装机制，就把它保存为项目内的参考资料，
告诉我如何通过 SKILL.md 使用它，并说明它不会自动加载。

核对所有文件，分别说明文件是否完整、当前 Agent 能否识别此 Skill。
最后告诉我实际路径和一句适合当前 Agent 的调用示例。
```

### 试用

> 请用 product-motion-film 为一款音乐应用设计 15 秒的产品短片，先给我分镜和节拍表。

如果 Agent 能读取项目文件，但没有自动发现 Skill，可以直接让它读取解压目录中的 `product-motion-film/SKILL.md`，再描述你想做的视频。分析、运行脚本和渲染分别取决于当前环境提供的工具。

<details>
<summary>手动安装或导入 AI Hub</summary>

- **手动安装**　下载 [v1.0.1 安装包](https://github.com/111Xinghen-Star111/product-motion-film/releases/download/v1.0.1/product-motion-film.zip)，解压后将完整的 `product-motion-film` 文件夹放入当前 Agent 支持的项目级技能目录。入口文件为 `product-motion-film/SKILL.md`。
- **AI Hub**　在 Skill 市场导入上面的 ZIP，按需安装到目标客户端。
- **目录说明**　`references/` 存放指南与样例，`scripts/` 提供可选工具，`agents/openai.yaml` 是可选界面配置。核心流程写在 `SKILL.md` 中。

</details>

## 同一个问题，两种画面

左边的 Pulse 用波形表现松开琴键后声音仍在持续。右边的 Afterglow 用翻页计数器表现限额 30 人却放进第 31 人。修复后，两支短片都回到相同机位，让观众直接比较结果。

<img src="skills/product-motion-film/references/frames.jpg" width="760" alt="Pulse 与 Afterglow 六组画面对照，依次为开场、请求、异常、复验、成果与穿越转场">

## 试一个新主题

> 使用 product-motion-film，为一款自动排版工具制作 30 秒中文产品短片。用户把横版封面改为竖版时，标题末字被裁掉了。用裁切框引导视线，重排后回到原机位，让观众看清文字完整落在安全区内。先做分镜，再渲染初版，逐镜对照改进后交付 1080p60 成片和可编辑工程。

可以单独要求参考片拆解、动效规范或分镜。制作成片时，需要在运行环境中提供合适的渲染工具、字体和有权使用的素材。

## 随附工具

| 工具 | 用途 | 依赖 |
| --- | --- | --- |
| [beat_sheet.py](skills/product-motion-film/scripts/beat_sheet.py) | 把节拍表转换为连续的帧区间与音频采样点 | Python 3 标准库 |
| [accents.py](skills/product-motion-film/scripts/accents.py) | 查找音频脉冲候选并测量重音偏移 | NumPy 1.20+，24 kHz 单声道 PCM16 WAV |
| [compare_cuts.py](skills/product-motion-film/scripts/compare_cuts.py) | 按对应动作对齐两到三条恒帧率视频，输出对照图及索引 | OpenCV、NumPy |

在仓库根目录试算附带的 30 拍分镜即可检查拍表工具。

```sh
python skills/product-motion-film/scripts/beat_sheet.py skills/product-motion-film/references/plan.csv timeline.csv --fps 60 --bpm 900/7
```

结果应为 8 个镜头、840 帧、14 秒。再次运行请使用不同的输出文件名。其他命令、FFmpeg 预处理和逐镜验收方法见[制作与验收指南](skills/product-motion-film/references/workbench.md)。

## 素材与使用范围

两组画面取自非官方产品概念短片，用于说明镜头方法。安装包只含 Skill、文档、样张和辅助脚本。没有附带第三方参考视频、完整影片或配乐。仓库未另行授予开源许可。
