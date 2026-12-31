# 街景素材（原创生成版）

本目录的素材全部为原创、程序生成，不含原项目的现场录音、广告图像、
商标图形或第三方作品，可以随 MIT 代码一起重新发布。

- `screens/` 的 16 幅广告大屏 / 灯箱画面全部由
  [`tools/generate_screens.py`](../tools/generate_screens.py) 用 Pillow
  程序绘制：渐变、几何图形与虚构品牌名（LUMINA、AURORA、星空茶等），
  没有使用任何照片或第三方广告图。文字用系统 Noto Sans CJK 字体渲染
  （SIL Open Font License）。仓库不存这些二进制 JPG（见 `.gitignore`），
  它们已内嵌进 `docs/index.html`；本地重新构建前先运行
  `python3 tools/generate_screens.py` 生成到 `assets/screens/`
  （需要 Pillow 与 Noto Sans CJK 字体，可用 `SCREEN_FONT` /
  `SCREEN_FONT_BOLD` 指定路径），再运行 `python3 build.py`。
  替换屏幕时请沿用文件名、尺寸和拼排方式。
- 声音没有任何音频文件：人声、车流、脚步与过街提示音全部由
  `src/sound.js` 用 Web Audio 在浏览器里实时合成。
- 代码里绘制的招牌文字也已换成虚构或通用名称；保留的只有地名、
  车站名等事实性文字（如「渋谷駅」「渋谷区」）。
- 游戏画面截图等二进制图片不存仓库，页面不依赖任何外部图片文件。

上游项目 [Asagawa-jp/shibuya-crossing](https://github.com/Asagawa-jp/shibuya-crossing)
的原始素材（现场录音、实拍校正的广告画面等）不在其代码的 MIT 许可
范围内，本版本没有使用那些素材，相关权利仍归各自权利人所有。
