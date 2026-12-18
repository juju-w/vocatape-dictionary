# 文件格式 · Dataset format

以下路径均相对仓库根目录或对应压缩包的解压目录。纯数据、网页资源与完整源数据可以分别使用。各版本与 SHA-256 摘要见[发行页](https://github.com/juju-w/vocatape-dictionary/releases)。

## 纯数据包

`data/vocatape.json` 是 UTF-8 词条数组。按估计难度、显示词头和编号排序。一个显示写法可能关联多个原始词条，请按编号关联资源。

| 字段 | 含义 |
| --- | --- |
| `id` | 适合 URL 和文件名的编号。与网页图片、音频同名 |
| `sourceId`、`headword`、`w` | 原始编号、原词头、建议显示写法。原始编号用于关联源数据与既有学习进度 |
| `uk`、`us` | 英音与美音 IPA，含斜杠 |
| `senses[]` | 每义含词性 `pos`、中文义 `zh`、英文定义 `en`、双语例句 `ex`、英汉搭配 `col`。特定用法可有独立写法 `display` |
| `senses[].ex[]` | 英文 `en`、译文 `zh`，可选 `form` 指出句中实际词形 |
| `senses[].col[]` | 英文搭配与中文意思以全角竖线 `｜` 分隔 |
| `ex`、`col` | 首个义项的两组例句、三组搭配，便于兼容旧版阅读器。统计时只数 `senses` 内的数据 |
| `tip`、`note` | 学习提示、额外说明。13 个 `practice="reference"` 的词条建议仅供查阅 |
| `cefr` | 主站估算的 A1 至 C2 难度，不代表官方评级 |
| `topic`、`books`、可选 `scene` | 主要词库、全部词库编号及已有的听力场景。词库可重叠 |
| `imageSense` | 存在时指向配图义项，从 **1** 开始。缺省时无可用配图 |
| `fam`、`syn`、`ant` | 兼容字段。当前尚未系统编写词族、近义词与反义词，返回空数组 |

`data/vocatape.csv` 的 17 列沿用词光表头。多义项用 ` | ` 连接，搭配用 ` ; ` 连接。各义项的完整表格在 `data/senses.csv`，用 `id` 和 `sense` 联合定位，`illustrated=1` 表示有图。两表均采用 UTF-8 BOM 和 CRLF，可能触发表格公式的开头加单引号，例如后缀 `-facing`。需要原字符串请读 JSON。

## 网页资源包

`public/atlas/index.json` 保存 `topics`、`cefr`、`chunk` 和 `words`。每行与词光的八列顺序一致。

```text
[id, word, zh, ipa, cefrIndex, topicIndex, media, more]
```

`zh` 为首义，`more` 用半角竖线连接其余义项。难度和分类下标从零开始。在本词典中，`topics` 表示实际词库，包含小学、初中、高中、PET、雅思听力与考试词汇、牛津、四六级和专四专八。不能将分类下标直接当作词光的 19 个语义话题。索引的 `examples` 统计所有义项里的例句。

| 位值 | 文件 | 说明 |
| ---: | --- | --- |
| 1 | `img/<id>.webp`、`thumb/<id>.webp` | 512 像素与 256 像素两档，按需选择 |
| 2 | `audio/uk/<id>.mp3` | 英音 |
| 4 | `audio/us/<id>.mp3` | 美音 |
| 8、16 | 预留 | 本版没有例句朗读，均为 0 |

位标记为 7 的词提供图和两种口音，为 6 的词仅有两种口音。以下示例按需读取一个词条，路径相对站点的 `public/` 根目录。

```js
const read = async path => (await fetch('./atlas/' + path)).json()
const {words, chunk} = await read('index.json')
const i = words.findIndex(row => row[0] === 'attic')
if (i < 0) throw new Error('Unknown word')
const [id, , , , , , media] = words[i]
const entries = await read('entries/' + Math.floor(i / chunk) + '.json')
const entry = entries[i % chunk]
if (media & 1) console.log('atlas/img/' + id + '.webp', entry.senses[entry.imageSense - 1].zh)
```

索引与分包按同一顺序构建，每 100 词一包，最后一包 12 词。同名编号在两套词典间不保证唯一，请保留各自的资源根目录和索引。将两套索引合并时要重新映射难度、分类和分包下标。

## 完整源数据包

`entries.jsonl` 与 `media.jsonl` 通过 `id` 一对一关联。源词头在 `headword`，显示写法在 `display`。`pack` 是主站旧音频编号，与网页分包无关。`catalog.json` 提供难度和词库归属。媒体记录的 `ipa.gb` 和 `audio.gb` 对应网页包的 `uk`，`us` 保持不变。每条音频记录 `file`、`voice`、`seconds` 和 `sha256`。可选的 `image` 记录 1,024 像素 WebP 的路径、义项序号、审核批次和摘要。文件名取原始编号 SHA-256 的前 16 位，直接读记录中的 `file` 即可。

网页导出对标点与保留字做了处理。例如 `no.` 导出为 `no-abbr`，`no` 保持原样，`con` 导出为 `vt-con`。源编号没有变化。

[内容许可](../CONTENT_LICENSE.md) · [来源与鸣谢](../SOURCES.md)
