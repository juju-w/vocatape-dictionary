<div align="center">

<a href="https://vocatape.com/latest#dictionary/owl"><img src="docs/assets/cover.jpg" width="100%" alt="VocaTape Dictionary 英汉图解词典 · 大提琴、猫头鹰和仙人掌"></a>

# VocaTape 英汉补充词典

**7,812 个词头 · 17,673 个义项 · 5,186 幅插图**

[**在线查词 ↗**](https://vocatape.com/latest#dictionary/seagull)　 /　 [**下载词典**](https://github.com/juju-w/vocatape-dictionary/releases/latest)　 /　 [字段说明](docs/dataset.md)　 /　 [English](README.en.md)

[![Checks](https://github.com/juju-w/vocatape-dictionary/actions/workflows/check.yml/badge.svg)](https://github.com/juju-w/vocatape-dictionary/actions/workflows/check.yml)
[![Code MIT](https://img.shields.io/badge/Code-MIT-16354a?style=flat-square)](LICENSE)
[![Content CC BY 4.0](https://img.shields.io/badge/Content-CC_BY_4.0-b9512d?style=flat-square)](CONTENT_LICENSE.md)

</div>

海鸥从盘里叼走一根薯条，狗把泥脚印带进厨房，旧相册收在屋顶下的阁楼。点一幅图，看看这个词在句子里怎么用。

<table>
<tr>
<td width="33%" valign="top"><a href="https://vocatape.com/latest#dictionary/seagull"><img src="public/atlas/img/seagull.webp" width="100%" alt="海鸥俯冲下来叼走薯条"></a><br><b>seagull</b> 海鸥<br><sub>n. /ˈsiːɡʌl/</sub></td>
<td width="33%" valign="top"><a href="https://vocatape.com/latest#dictionary/muddy"><img src="public/atlas/img/muddy.webp" width="100%" alt="狗爪上沾着泥，身后留下一串脚印"></a><br><b>muddy</b> 泥泞的<br><sub>adj. /ˈmʌdi/</sub></td>
<td width="33%" valign="top"><a href="https://vocatape.com/latest#dictionary/attic"><img src="public/atlas/img/attic.webp" width="100%" alt="阁楼的斜顶下摆着旧相册"></a><br><b>attic</b> 阁楼<br><sub>n. /ˈatɪk/</sub></td>
</tr>
<tr>
<td align="center"><a href="public/atlas/audio/uk/seagull.mp3">英音</a> · <a href="public/atlas/audio/us/seagull.mp3">美音</a></td>
<td align="center"><a href="public/atlas/audio/uk/muddy.mp3">英音</a> · <a href="public/atlas/audio/us/muddy.mp3">美音</a></td>
<td align="center"><a href="public/atlas/audio/uk/attic.mp3">英音</a> · <a href="public/atlas/audio/us/attic.mp3">美音</a></td>
</tr>
</table>

这套词典收录 [VocaTape](https://github.com/juju-w/vocatape) 内置词表中，由项目另外编写的 7,812 个词头。它补充了[词光 · Word Atlas](https://github.com/designfuchen/word-atlas) 的覆盖范围，可独立使用。包含单词、短语和不同词性的常用义，适合制作听写练习、词卡或离线查词工具。

## 选择下载内容

| 我想用它做什么 | 下载 | 包含内容 |
| --- | --- | --- |
| 查看例句、做表格或导入词卡 | [纯数据包 · 8.7 MiB](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-data.zip) | 完整 JSON、按词头和按义项整理的两份 CSV |
| 接入网页或应用 | [网页资源包 · 219 MiB](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-atlas.zip) | 紧凑索引、79 个词条分包、两档 WebP、15,624 条 MP3 |
| 在本地查词或处理高清图 | [完整源数据包 · 383 MiB](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-source.zip) | 原始 JSONL、音轨、1,024 像素 WebP、来源清单和 Python 查询工具 |

各包可独立解压，均附许可与署名。也可以直接查看 [JSON](data/vocatape.json)、[词头表](data/vocatape.csv) 和 [义项表](data/senses.csv)。

[下载 SHA-256 校验值](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/SHA256SUMS) · [浏览全部版本](https://github.com/juju-w/vocatape-dictionary/releases)

## 一个词可以有几种用法

以 [used](https://vocatape.com/latest#dictionary/used) 为例。把释义和对应的例句放在一起，能看出同样的拼写在不同句子里的区别。

| 用法 | 例句 | 译文 |
| --- | --- | --- |
| 二手的 | I bought a **used** bike to get to school. | 我买了一辆二手自行车，打算骑它上学。 |
| 过去常常 | We **used to** walk to school together. | 我们以前常一起走路上学。 |
| 习惯于 | **I’m used to** getting up early. | 我习惯早起。 |
| 逐渐适应 | It took me a week to **get used to** driving on the left. | 我花了一周才习惯靠左行驶。 |

全库有 **25,485 组双语例句**和 **33,297 组英汉搭配**。首个义项配两组例句和三组搭配，其余义项各配一例一搭。图像关联具体义项，缺图的词也有完整文字与两种发音。

## 开始使用

下载纯数据包后，在解压目录读取结构化词典。以下示例用 Python 找出所有含雅思听力标签且有插图的词。

```python
import json
from pathlib import Path

words = json.loads(Path("data/vocatape.json").read_text(encoding="utf-8"))
illustrated = [w for w in words if "listening" in w["books"] and "imageSense" in w]
for word in illustrated[:5]:
    sense = word["senses"][word["imageSense"] - 1]
    print(word["w"], word["uk"], sense["zh"])
```

下载完整源数据包后，用 Python 3.9 或更新版本即可离线查询，不需要安装依赖。

```sh
python3 dictionary.py "washing machine"
python3 dictionary.py --verify
```

[数据与字段](docs/dataset.md)　·　[生成与审核](docs/pipeline.md)　·　[构建和打包](CONTRIBUTING.md)　·　[提交纠错](https://github.com/juju-w/vocatape-dictionary/issues/new?template=correction.yml)

## 来源与许可

感谢 **[词光 · Word Atlas](https://github.com/designfuchen/word-atlas)** 开放词典数据和构建方式。这里参考了它的字段、网页分包和插画风格提示，词条、插图与发音由 VocaTape 另行制作。词头来源、模型、参考资料与第三方许可见[来源及鸣谢](SOURCES.md)。

文字、插图经 AI 辅助制作和自动筛选，尚未逐条人工审校。音频为 Kokoro 合成的词头发音，未包含例句朗读。难度是练习分组的估计值。本项目与考试机构无隶属关系。

代码采用 [MIT](LICENSE)，可授权的词典内容采用 [CC BY 4.0](CONTENT_LICENSE.md)。复用时请附来源和许可链接，按实际情况调整下方的改动说明。

> [VocaTape Dictionary contributors](https://github.com/juju-w/vocatape-dictionary) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 词条已筛选，排版已调整。
