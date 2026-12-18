# VocaTape 英汉补充词典数据

| 文件 | 一行代表 | 适用场景 |
| --- | --- | --- |
| [vocatape.json](vocatape.json) | 整份文件是词条数组 | 保留义项、例句、词形、搭配、词库及配图关系 |
| [vocatape.csv](vocatape.csv) | 一个词头 | 浏览全部释义、首义例句、搭配和提示 |
| [senses.csv](senses.csv) | 一个义项 | 按不同用法制作词卡，保留各义项的例句和搭配 |

两份表格均采用带 BOM 的 UTF-8。请用文本格式导入词头和编号，避免表格软件自行识别日期。大文件可以从[发行页](https://github.com/juju-w/vocatape-dictionary/releases/latest)下载。

[字段说明](../docs/dataset.md) · [内容许可](../CONTENT_LICENSE.md) · [来源与署名](../SOURCES.md)
