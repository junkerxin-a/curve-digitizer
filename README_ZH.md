# Curve Digitizer（曲线数字化工作台）

[![License: MIT](https://img.shields.io/badge/License-MIT-087d73.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

[English](README.md) | **简体中文**

**Curve Digitizer** 是一款轻量、离线优先的桌面曲线数字化工作台，用于从图片和 PDF 器件/材料手册（Datasheet）中精确提取曲线数据，尤其面向电机、磁性材料与电力电子工程师。

无需上传云端、无需注册账号、无 NumPy/SciPy 体积包袱。打开截图或 PDF，标定线性或 Log10 坐标轴，即可自动追踪黑/灰或浅色曲线（支持彩色网格纸背景），配合保形 PCHIP 局部残差校正与示波器双游标裁剪，一键导出 **CSV**、**ANSYS Maxwell `.tab`** 或 **原图叠加 PNG**。

![Curve Digitizer 完整操作演示动图](docs/assets/demo-workflow.gif)

| Apple Graphite 暗色工作台（English · 4× 十字放大镜） | Silver Porcelain 亮色工作台（简体中文 · 双游标裁剪） |
| :---: | :---: |
| ![Curve Digitizer 暗色主题工作台](docs/assets/workbench-dark.png) | ![Curve Digitizer 亮色中文工作台](docs/assets/workbench-light-zh.png) |

---

## 核心特性

- **离线优先与零 NumPy 包袱**：基于纯 Python + Pillow C 底层原语 + `pypdfium2`（Apache-2.0 / BSD-3-Clause）+ 原生 WebView 桌面壳（`pywebview>=6.0`），保密 Datasheet 绝不离开本机。
- **暗/亮双主题精密工作台与实时中英文切换**：支持 Apple Graphite 暗色与 Silver Porcelain 亮色双主题（含 Windows DWM 标题栏颜色同步）、3 档画布衬底色切换、HiDPI 4× 十字放大镜，以及右上角一键实时切换中文 / 英文而不丢失当前进度。
- **图片与多页 PDF 支持**：支持 PNG、JPG、BMP、TIFF（含 LAB TIFF）与多页 PDF 导入，支持原生文件对话框、画布拖放或剪贴板直接粘贴（`Ctrl+V` / `Cmd+V`），并内置矢量渲染的 B-H 磁化曲线示例图。
- **线性与对数坐标标定**：支持 X/Y 任意组合的线性或 Log10 坐标轴，在 Log Y 场景下自动于对数空间插值重采样（消除线性空间插值的弓形偏差），鼠标悬停实时显示物理 `(X, Y)` 坐标与像素坐标。
- **引导式集束搜索自动追踪**：
  - **黑 / 灰曲线模式**：适用于常规 B-H 曲线与黑白手册图，支持引导点压在水平网格线交点时的双侧离网格切线恢复。
  - **彩色 / 浅色模式**：基于去亮度色度正交投影抑制彩色网格纸，稳定提取浅粉、浅蓝等淡色曲线。
  - 支持沿目标曲线放置多个绿色引导点穿越交叉点与短缺口，并可选“仅在首末引导点间提取”。
- **可逆有界亚像素平滑**：在不移动引导点、位移严格不超过 `0.75 px` 的前提下抑制像素阶梯锯齿，可随时无损开关。
- **可选局部残差校正与示波器双游标裁剪（第 03 步）**：
  - 采用残差/增量叠加式 PCHIP 局部校正：原位锚点零位移严格保持原始曲线特征，远距锚点簇互不干扰；也支持对长断点虚线进行纯手工 PCHIP 重建。
  - 支持画布拖拽起点/终点游标或输入精确数值裁剪首尾 X 区间。
  - 自动提取结果已足够干净时，可从第 02 步直接跳至第 04 步导出。
- **所见即所导**：
  - 可折叠实时数据预览抽屉支持自定义点数（`2～1000` 点，自适应高精度保障 X 严格单调不重复），与导出文件共用同一校验与格式化链路。
  - 支持 **CSV**（UTF-8 with BOM，Excel 直接打开不乱码）、**ANSYS Maxwell B-H `.tab`**（两列纯 ASCII 数值 `H\tB`，CRLF，无 BOM、无表头、不暗中换算单位、不伪造原点）、**原图分辨率叠加 PNG** 及 **一键复制 TSV**。

---

## 快速开始

### 方式一：Windows 便携免安装版（推荐）

从 GitHub Releases 下载最新的 `CurveDigitizer-v1.0.1-Windows-x64-Portable.zip`，完整解压后运行 `CurveDigitizer.exe` 即可（无需安装 Python，使用 Microsoft Edge WebView2 运行时）。

> **说明**：Windows 11 默认内置 Edge WebView2 Runtime，2021 年 4 月后更新的 Windows 10 通常也已预装；由于开源便携版未购买商业代码签名证书，首次双击时 Windows Defender SmartScreen 可能会弹出蓝色提示，核对 `.sha256` 校验值后点击 **更多信息 → 仍要运行** 即可。若较旧或精简系统缺少 WebView2，启动时会弹出明确提示引导安装微软 Evergreen WebView2 Runtime，不会静默回退到不兼容的旧版 MSHTML。

### 方式二：从源码运行（Windows / macOS / Linux）

需要 Python 3.10+ 及对应平台的 `pywebview` 原生浏览器引擎：
- **Windows**：Microsoft Edge WebView2 Runtime（Windows 11 默认内置，2021 年 4 月后更新的 Windows 10 通常已预装；否则安装微软 Evergreen WebView2 Runtime）
- **macOS**：系统自带 WebKit
- **Linux**：GTK + WebKitGTK（如 `python3-gi`、`gir1.2-webkit2-4.1`）或 Qt WebEngine（若选用 PyQt 后端请注意其 GPLv3/商业许可条款）。详见 [pywebview 安装指南](https://pywebview.flowrl.com/guide/installation.html)。

```bash
git clone https://github.com/junkerxin-a/curve-digitizer.git
cd curve-digitizer

python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -e .

curve-digitizer
# 或
python -m curvedigitizer
```

---

## 四步操作流程

1. **打开图片 / PDF**：点击顶部或画布中央的 **打开图纸**（`Ctrl+O`）、**粘贴**（`Ctrl+V`）、将文件直接拖入画布，或载入内置 B-H 示例图。
2. **01 坐标标定**：依次点击绘图区左下角、右上角，填写物理坐标范围并按需开启 `X 对数` / `Y 对数`。
3. **02 曲线提取**：沿目标曲线点选 1 个或多个绿色引导点（交叉前后可补点），点击 **自动提取**。提取满意可直接进入 **04 导出**，或进入 **03 校正裁剪（可选）**。
4. **03 校正裁剪（可选）**：对局部偏差添加/拖动黄色校正点进行残差保形微调，或拖拽画布左右游标/输入数值裁剪首尾 X 范围；虚线或长断点曲线可跳过自动提取，直接在可见虚线段中心放黄色点重建。
5. **04 数据导出**：核对右侧实时预览数据后，导出 **CSV**、**Maxwell TAB**、**叠加 PNG** 或 **复制数据**。

### 常用快捷键

| 快捷键 | 功能 |
| :--- | :--- |
| `Ctrl+O` / `Cmd+O` | 打开图片或 PDF |
| `Ctrl+V` / `Cmd+V` | 粘贴剪贴板图片 |
| `Ctrl+E` / `Cmd+E` | 导出 CSV |
| `Ctrl+0` / `Cmd+0` | 适应窗口 |
| `Ctrl+Z` / `Cmd+Z` | 撤销最近一次引导点或校正点操作 |
| `鼠标滚轮` | 以鼠标位置为中心缩放 |
| `右键 / 中键拖动` | 平移画布 |
| `Delete` / `BackSpace` | 删除选中点 |
| `Esc` | 退出当前选点/平移模式或关闭弹窗 |

---

## 离线与隐私说明

- **应用层零网络请求**：界面资源全部本地 `file://` 加载，无外链字体/CDN、无 HTTP 请求、无任何遥测上报。
- **本地偏好记录**：在 Windows 上界面托管于系统 Edge WebView2 运行时；主题、语言和最近打开文件路径保存在本地 `data/preferences.json`（便携版存在 `portable.flag` 时保存在程序同目录的 `data/` 下；源码安装时保存在系统用户配置目录）。如需向他人分享使用过的便携文件夹，可先删除其中的 `data/preferences.json`。

---

## ANSYS Maxwell `.tab` 导出约定

Maxwell `.tab` 导出器严格遵循工程诚实原则：
- 两列制表符分隔纯 ASCII 数值（`H\tB`），CRLF 换行，无表头、无 UTF-8 BOM。
- 序列化后的 `X` 保证严格单调且互不重复，与右侧实时预览表和 CSV 逐值一致。
- **不暗中换算单位、不交换坐标轴顺序、不自动伪造 `(0, 0)` 原点**——在 ANSYS Maxwell 中按原图物理单位导入即可（`Material > Relative Permeability: Nonlinear > B-H Curve > Import Dataset`）。

---

## 项目架构

```text
curve-digitizer/
├── pyproject.toml                 # PEP 621 包元数据、依赖与工具配置
├── src/curvedigitizer/
│   ├── algorithms.py              # 纯 Python + Pillow C 追踪器、残差 PCHIP、有界平滑
│   ├── app.py                     # 桌面入口、WebView2 渲染器校验与 DWM 标题栏同步
│   ├── backend.py                 # DigitizerController 状态机与白名单 DesktopApi 桥接
│   ├── export.py                  # 原子写入 CSV / Maxwell TAB 与单调 X 格式化器
│   ├── i18n.py                    # 完整中/英文界面文案
│   ├── preferences.py             # 原子写入跨平台 / 便携模式偏好配置
│   ├── runtime_check.py           # 打包成品运行时自检 (--check-runtime)
│   └── web/
│       ├── index.html             # 离线工作台页面结构（零外部资源）
│       ├── style.css              # 暗/亮双主题高对比度样式体系
│       └── app.js                 # HiDPI 画布、4x 放大镜、串行 RPC 队列与交互控制
├── tests/                         # 无第三方版权图的合成真值基准与回归测试套件
├── scripts/
│   └── build_portable.py          # PyInstaller 便携 ZIP 构建器、THIRD_PARTY_NOTICES 与 SHA-256
└── .github/workflows/             # 跨平台 CI 与带版本校验的 Windows Release 构建流
```

---

## 开发与测试

仓库内全部测试均使用程序生成的合成工程曲线（具备精确数学真值，不含第三方版权图）：

```bash
pip install -e ".[dev]"
pytest -v
ruff check src tests scripts
node --check src/curvedigitizer/web/app.js
```

本地构建 Windows 便携压缩包（自动生成 `THIRD_PARTY_NOTICES.txt` 并执行 `--check-runtime` 自检）：

```bash
python scripts/build_portable.py
```

---

## 后续路线图

- [ ] 3 点仿射 / 4 点透视标定（支持倾斜扫描件与拍照图）
- [ ] ROI 标定角点拖拽微调与亚像素选点
- [ ] 同图多曲线管理与 `.cdproj` 工程文件保存/恢复
- [x] 完整中/英文界面切换与暗/亮双主题精密工作台
- [ ] PDF 矢量路径直接解析提取（免光栅化误差）
- [ ] 支持闭合磁滞回线（非单值路径追踪）

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。便携发布包内置 `THIRD_PARTY_NOTICES.txt`，完整列出打包的第三方 Python 库与原生组件许可声明。
