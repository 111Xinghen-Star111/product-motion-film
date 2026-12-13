# Product Motion Film · 产品动效短片

一个面向 Codex 的中文视频制作 Skill。用一件能在画面里持续追踪的物品，串起产品特写、界面交互和实际结果。

[让 Agent 安装](#让-agent-安装) · [查看 Skill](skills/product-motion-film/SKILL.md) · [镜头与动效规范](skills/product-motion-film/references/style.md) · [制作与验收指南](skills/product-motion-film/references/workbench.md)

## 让 Agent 安装

在目标项目中打开 Codex，把下面整段复制给 Agent。安装范围仅限当前项目。

```text
请帮我在当前项目安装 Codex Skill「product-motion-film」v1.0.0，并验证安装结果。
从下面的 GitHub Release 下载 ZIP 文件，核对 SHA-256，不一致就停止。
https://github.com/111Xinghen-Star111/product-motion-film/releases/download/v1.0.0/product-motion-film.zip
SHA-256  648c436bd3036da894e428cd0a3edec27321dc3755071c4e50741e332e650b66

把包内的 product-motion-film 文件夹完整放到项目根目录的 .agents/skills/ 下。
若已有同名目录，内容相同就复用，有差异先问我，不要覆盖。
核对安装目录与压缩包内的文件，确认入口为 .agents/skills/product-motion-film/SKILL.md。
告诉我实际安装路径、验证结果，以及如何在新会话中调用这个 Skill。
```

安装后，在同一项目的新会话里试一句话。

> 用 $product-motion-film 为一款音乐应用设计 15 秒的产品短片，先给我分镜和节拍表。

<details>
<summary>手动安装或导入 AI Hub</summary>

- **AI Hub**　下载 [v1.0.0 安装包](https://github.com/111Xinghen-Star111/product-motion-film/releases/download/v1.0.0/product-motion-film.zip)，在 Skill 市场选择本地 ZIP 导入。收录后可按需安装到目标客户端。
- **Codex**　解压安装包，将完整的 `product-motion-film` 文件夹放进项目的 `.agents/skills/` 下。确认存在 `.agents/skills/product-motion-film/SKILL.md`，在新会话中调用。

</details>

## 同一个问题，两种画面

左边的 Pulse 用波形表现松开琴键后声音仍在持续。右边的 Afterglow 用翻页计数器表现限额 30 人却放进第 31 人。修复后，两支短片都回到相同机位，让观众直接比较结果。

<img src="skills/product-motion-film/references/frames.jpg" width="760" alt="Pulse 与 Afterglow 六组画面对照，依次为开场、请求、异常、复验、成果与穿越转场">

## 试一个新主题

> 使用 $product-motion-film，为一款自动排版工具制作 30 秒中文产品短片。用户把横版封面改为竖版时，标题末字被裁掉了。用裁切框引导视线，重排后回到原机位，让观众看清文字完整落在安全区内。先做分镜，再渲染初版，逐镜对照改进后交付 1080p60 成片和可编辑工程。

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
