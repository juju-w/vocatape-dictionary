# 数据来源与署名

本仓库是 [VocaTape](https://github.com/juju-w/vocatape) 的独立补充词典。词头沿用主站编号，收录自编的释义、例句、搭配、学习提示、项目合成的语音及通过筛选的自制插图。未打包词光的成品图文与语音、ECDICT 全库、模型权重、用户记录或密钥。

## 文本与选词

- [VocaTape 自编词典](https://github.com/juju-w/vocatape/tree/main/data/vocatape) 使用 Sol 辅助起草与复核。最早两千词经四轮处理后逐条复审，其余 5,712 词及最初 100 个试验词按主稿、主稿校对、补义、补义校对、整条验收五个步骤处理。详见[批次记录](https://github.com/juju-w/vocatape-dictionary/blob/main/text-manifest.json)。
- 词头和音标来自主站[词汇索引与来源记录](https://github.com/juju-w/vocatape/blob/main/SOURCES.md)。音标由工具生成或经项目编校，仅供参考。各分类和参考资料沿用[上游文件清单](https://github.com/juju-w/vocatape/blob/main/data/source-files.json)。
- 使用 [skywind3000/ECDICT](https://github.com/skywind3000/ECDICT/tree/39cfb9672c0906b63569e0453c2e6abfb9ab182a) 的考试标签、词头和词形线索，见 [MIT 许可](licenses/ECDICT.txt)。小学、专四、专八词头选自 [mikigo/english-chinese-words](https://github.com/mikigo/english-chinese-words/tree/1dc3ea383c11f8d2862233a745ba48018c65f573)，完成合并、去重及拼写校订，见 [Apache 2.0 许可](licenses/english-chinese-words.txt)。
- PET 选词对照 [Cambridge B1 Preliminary 词表](https://www.cambridgeenglish.org/Images/506887-b1-preliminary-vocabulary-list.pdf)。dioxide 词义范围参考 [Collins](https://www.collinsdictionary.com/dictionary/english/dioxide)，Cance 姓氏参考 [Filae](https://www.filae.com/nom-de-famille/CANCE.html)。本数据集未获考试机构认证。

## 发音和配图

- 英美发音由 [Kokoro-82M v1.0](https://huggingface.co/hexgrad/Kokoro-82M) 在本地生成，采用 [kokoro-onnx 模型文件](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)。默认音色为 bm_fable 和 af_bella，逐条音色与摘要见 [media.jsonl](https://github.com/juju-w/vocatape-dictionary/blob/main/media.jsonl)。沿用[主站音轨](https://github.com/juju-w/vocatape/blob/main/data/音轨清单.csv)，未二次编码。
- 鸣谢 [词光 · Word Atlas contributors](https://github.com/designfuchen/word-atlas) 的词典设计和插画脚本。词光原有内容采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，见[上游说明](licenses/Word-Atlas.md)。补充词典按各自义项重新设计场景，风格提示参考该脚本。
- 画面采用 [Qwen-Image 2.1 FP8](https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized)，文本编码器和 VAE 来自 [Comfy-Org](https://huggingface.co/Comfy-Org/Qwen-Image-2.1)。在 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 上生成 512 像素方图，采样 16 步，经 [waifu2x-ncnn-vulkan](https://github.com/nihui/waifu2x-ncnn-vulkan) 放大两倍，用 [sharp](https://sharp.pixelplumbing.com/) 转为 WebP。Terra 对照词性、中英文义项及画面进行自动筛选。仅收入 A 级图像，仍需人工校订。

## 文件组织与许可

数据导出参考 [Word Atlas 数据格式](https://github.com/designfuchen/word-atlas/blob/main/docs/dataset.md)，保留多义项的例句与搭配，分类取自主站练习词库。通过 [WebP 工具](https://developers.google.com/speed/webp/docs/cwebp) 将高清插图另行导出为 512 和 256 像素版本。封面与示例使用本仓库已收录的插画。

代码采用 [MIT](LICENSE)，词典内容在可授权的范围内采用 [CC BY 4.0](CONTENT_LICENSE.md)。上游资料保留各自的许可和署名。
