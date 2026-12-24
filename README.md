# 星夜拾光 · Merry Christmas

一个**单文件、可离线运行**的互动圣诞树网页：拖动光色为圣诞树逐层叠色，放上顶星触发穿越树心与烟花，轻点树身展开可旋转、可牵引的银河，漂浮的星云卡片组成光影相册，并内置 33 秒横版演示。

> **隐私说明**：本开源版**不含任何个人照片或可识别个人信息**。相册中的 12 张星云图由 `tools/build_open_source.py` 程序生成，可直接替换为你自己的照片。

## 特性

- **单文件自包含**：HTML + CSS + Canvas JavaScript + 内嵌字体与图片，双击即可运行，无需构建或联网
- **拖拽叠色**：把月银、烟粉、杏桃、琥珀拖到不同高度，颜色逐层叠加；轻点也能添加
- **顶星与烟花**：放上顶星后穿越树心，随后绽放烟花；右下角回转箭头清除装饰
- **银河展开**：轻点树身展开银河，拖动旋转，长按后移动牵引星光，轻点空白处收回
- **光影相册**：轻点漂浮照片或顶部相册按钮浏览，支持滑动、缩略图与左右方向键翻页
- **横版演示**：顶部播放键启动 33 秒演示，左栏实时展示本页核心源码；结束后恢复之前的装饰
- **响应式**：适配桌面横屏与手机竖屏

## 快速开始

直接用 Chrome / Edge / Safari 等现代浏览器打开 `index.html` 即可。

若想启用 `photos.json` 替换照片，请通过本地静态服务打开（浏览器在 `file://` 下会阻止读取本地 JSON）：

```bash
python -m http.server 8000
# 然后访问 http://localhost:8000
```

> 部分手机聊天窗口和文件预览器会阻止脚本运行，请使用浏览器打开。

## 换成自己的照片

### 方式一：photos.json（推荐）

在同目录创建 `photos.json`，格式为 `[["标题", "图片路径或 data URL"], ...]`，参考 `photos.example.json`。通过 HTTP 服务打开页面时会自动加载并重建相册与缩略图；文件不存在时静默使用内嵌星云占位图。

### 方式二：直接改 HTML

用文本编辑器打开 `index.html`，修改 `<script type="application/json" id="assets">` 中的 `photos` 数组，每项为 `["标题", "data:image/webp;base64,..."]`（也支持相对图片路径）。背景图位于同对象的 `night`（横版）与 `tall`（竖版）字段。

### 重新生成占位图

```bash
python tools/build_open_source.py <原始HTML路径>
```

脚本会重新生成 12 张程序化星云占位图并写入 `index.html`（需要 Pillow）。

## 文件结构

```text
.
├── index.html             # 单文件完整作品（开源版）
├── photos.example.json    # 自定义照片示例
├── LICENSE                # MIT 许可证
└── tools/
    └── build_open_source.py  # 星云占位图生成脚本
```

## 许可

- 本项目代码与星云占位图采用 [MIT License](LICENSE)。
- 内嵌字体 **Great Vibes Pro** 遵循 SIL Open Font License 1.1，完整许可文本保留在 `index.html` 文件末尾。
- 内嵌雪夜极光背景插画为数字插画，不含人物或个人信息，随本项目一并按 MIT 提供。
