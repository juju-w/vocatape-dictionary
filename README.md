# VocaTape 英汉补充词典

面向中文学习者的英汉词条、例句与媒体数据。收录 [VocaTape](https://vocatape.com/) 内置词表中词光图文词典以外的 7,812 个词头，保留原有词条编号。可独立离线使用，无需网站、账号、模型或联网接口。

| 内容 | 数量 |
| --- | ---: |
| 词头 | 7,812 |
| 常用义项 | 17,673 |
| 双语例句 | 25,485 |
| 英汉搭配 | 33,297 |
| Kokoro 英音、美音 | 15,624 条 MP3 |
| 通过自动初审的插图 | 见[本版清单](manifest.json)中的 images 数量 |

![洗衣机示例](images/df/dfd867b1fb799fb8.webp)

上图对应 *washing machine*（洗衣机）。可分别试听[英音](audio/df/dfd867b1fb799fb8-gb.mp3)和[美音](audio/df/dfd867b1fb799fb8-us.mp3)。每个主义项有两组双语例句和三组搭配，其他常用义项各有一例一搭。

## 离线使用

下载仓库后，在根目录用 Python 3.9 或更高版本执行以下命令。只依赖标准库。

```sh
python3 dictionary.py "washing machine"
python3 dictionary.py used
python3 dictionary.py --verify
```

也可以从 Python 按词头、显示写法或编号查询。一个显示写法可能关联多个原始词头。

```python
from dictionary import ROOT, lookup

for entry in lookup("attic"):
    print(entry["display"], entry["ipa"]["gb"], entry["senses"][0]["zh"])
    print(ROOT / entry["audio"]["gb"]["file"])
    if "image" in entry:
        art = entry["image"]
        print(ROOT / art["file"], entry["senses"][art["sense"] - 1]["zh"])
```

## 数据约定

- [entries.jsonl](entries.jsonl) 和 [media.jsonl](media.jsonl) 用稳定字符串 `id` 一对一关联。两份文件均采用 UTF-8，每行一个 JSON 对象。接入其他项目时按编号合并，行号与难度无关。
- `headword` 保留原词头，`display` 是建议展示写法，`tip` 是学习提示。历史兼容字段 `pack` 只供主站分包。`practice` 等于 `reference` 的 13 个词条适合查阅，默认跳过听写。
- `senses[]` 包含词性 `pos`、中文义 `zh`、英文释义 `en`，可有专属写法 `display`。例句 `ex[]` 含 `en` 和 `zh`，可选 `form` 指出实际词形。搭配 `col[]` 以全角竖线分隔英文和中文。
- `ipa`、`audio` 均有 `gb`、`us` 两个键。每条音频记录仓库相对路径 `file`、音色 `voice`、时长 `seconds` 和 `sha256`。
- `image` 可缺省。只包含通过本轮 A 级自动审核的 1024 × 1024 WebP。`sense` **从 1 开始**，对应当前版本的义项顺序。`sourceSha256` 对应留存的原始 PNG，`sha256` 对应本仓库 WebP。缺图时只展示文字。插图仍在分批补齐。
- [manifest.json](manifest.json) 记录统计、模型和数据摘要。[text-manifest.json](text-manifest.json) 记录文字验收批次与词形。校验命令会检查词条与媒体关联、所有文件摘要、图像尺寸、音频头和孤立资源。

## 编校与维护

图文由 AI 辅助编写、生成与筛选，发音为合成音。自动验收仍可能遗漏含义、读音或画面错误。修订时请记录词条编号、具体义项与问题，调整义项顺序后须重新核对配图。

维护者可用 `python3 tools/import_vocatape.py /path/to/vocatape` 从主站工作区更新本仓库。主站需具备本轮已审插图清单及本地高清 WebP。导入会比对文本版本、词条编号、音轨清单、原图摘要与网页版本的审核记录。完成后运行 `python3 dictionary.py --verify`。正常查询和校验均无需主站工作区。

本仓库暂为私有。自编内容尚未选定单独的开放许可。详见[来源与署名](SOURCES.md)。
