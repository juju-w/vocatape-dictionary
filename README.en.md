<div align="center">

<a href="https://vocatape.com/latest#dictionary/owl"><img src="docs/assets/cover.jpg" width="100%" alt="VocaTape Dictionary · cello, owl and cactus"></a>

# VocaTape Dictionary

**7,812 headwords · 17,673 senses · 5,186 illustrations · UK and US audio**

[Look up a word](https://vocatape.com/latest#dictionary/seagull)　 /　 [Downloads](https://github.com/juju-w/vocatape-dictionary/releases/latest)　 /　 [简体中文](README.md)

</div>

An English–Chinese learning dictionary for dictation, vocabulary cards and offline readers. These entries cover the portion of VocaTape's vocabulary outside the Word Atlas collection. The two datasets can be used independently.

| Download | What you get |
| --- | --- |
| [Text](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-data.zip) | JSON with all senses, plus a CSV for each headword and a CSV for each sense |
| [Web assets](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-atlas.zip) | A Word Atlas-style index, 79 chunks, 512 and 256 px WebP images, and UK and US MP3 files |
| [Source data](https://github.com/juju-w/vocatape-dictionary/releases/latest/download/vocatape-source.zip) | Original JSONL, 1,024 px WebP files, audio, checksums and a Python lookup tool |

## Using the data

Extract the text package and run this example with Python.

```python
import json
from pathlib import Path

words = json.loads(Path("data/vocatape.json").read_text(encoding="utf-8"))
entry = next(w for w in words if w["id"] == "used")
for sense in entry["senses"]:
    print(sense.get("display", entry["w"]), sense["zh"], sense["ex"][0]["en"])
```

Each sense has its own examples and collocations. The 25,485 examples include Chinese translations. The optional one-based `imageSense` points to the illustrated sense. The `books` array records vocabulary lists, and `topic` is the primary list for browsing. Levels are study estimates. Audio covers headwords only.

For the web edition, each row of `public/atlas/index.json` has a media bitmask in column 7. Bits 1, 2 and 4 indicate an illustration, UK audio and US audio respectively. Lookup row `i` in `entries/<i // 100>.json` at offset `i % 100`. See the [schema](docs/dataset.md) and [contributing guide](CONTRIBUTING.md).

## Attribution

Thanks to [Word Atlas](https://github.com/designfuchen/word-atlas) for the format and publishing approach. This supplement has its own content and media. Text and illustrations are AI-assisted and automatically screened. The recordings are synthesized with Kokoro. Human review is incomplete. Corrections are welcome.

Code is licensed under [MIT](LICENSE). Dictionary content is licensed under [CC BY 4.0](CONTENT_LICENSE.md) to the extent of the rights the maintainers can grant. Credit [VocaTape Dictionary contributors](https://github.com/juju-w/vocatape-dictionary), link to the license and indicate any changes. See [sources and third-party notices](SOURCES.md).
