# 参与 VocaTape Dictionary

## 报告词条问题

可以直接[提交纠错](https://github.com/juju-w/vocatape-dictionary/issues/new?template=correction.yml)。请附上原词头或编号、义项序号、你看到的内容和建议。发音问题请注明英音或美音。图片问题请描述图中哪个细节会让学习者误解。

## 维护数据

原始数据采用 JSONL。请先修改源记录，再生成派生文件。导出文件里 `sourceId` 对应源数据的 `id`。校订内容后，维护者需要复核文字、图片义项和验收摘要。请勿手动更改审核等级来绕过复核。

- 阅读 [字段约定](docs/dataset.md) 和 [编校流程](docs/pipeline.md)。
- 完整源数据包或克隆仓库均可运行 `python3 dictionary.py --verify`。使用 Python 3.9 或更新版本。
- 在仓库根目录运行以下命令，验证全部下载格式并生成压缩包。验证现有版本无需安装模型、前端框架或图像编码工具。

```sh
python3 tools/build_atlas.py check
python3 tools/test_distribution.py
python3 tools/package_public.py
```

发行文件位于 `dist/`。可通过 `--out` 指定新的导出目录。打包工具只选择清单指定的文件，拒绝覆盖包含其他文件或已有下载包被改动的目录。压缩包包含许可和来源说明。

## 重新构建

只有从源数据重新编码网页图片时才需安装 [cwebp](https://developers.google.com/speed/webp/docs/cwebp)。运行 `python3 tools/build_atlas.py build` 会重写 `data/` 的三个导出文件和 `public/atlas/` 中的派生数据。编码器版本可能影响 WebP 摘要。请检查差异后再提交。

`tools/import_vocatape.py` 是主站维护者的上游导入工具。它需要主站工作区和已通过审核的高清素材。独立读取、构建及打包本仓库均无需上游工作区。独立版可用 `--standalone` 对照完整审核清单，在主站插图更新之前发布。

推送和拉取请求会运行完整性检查。维护者在主分支验证通过之后创建 `v*` 标签，由工作流发布三个 ZIP 包与 `SHA256SUMS`。如有统计变化，请同步修订首页、生成流程及 [发行说明](docs/release.md)。

## 来源和授权

代码按 [MIT](LICENSE) 贡献。词条和媒体请附来源及可在 [CC BY 4.0](CONTENT_LICENSE.md) 下共享的依据。请勿提交不明来源的词典摘录、第三方录音、账号资料、密钥或本机审核日志。
