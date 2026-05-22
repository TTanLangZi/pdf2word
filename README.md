# 批量 PDF 转 Word

基于 Python + Tkinter 的桌面小工具，支持多文件/文件夹批量将 PDF 转为 `.docx`。

## 环境要求

- Python 3.9+
- macOS / Windows / Linux

## 安装与运行

```bash
cd /Users/apple2090/PycharmProjects/pdf2word
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 使用说明

1. 点击「添加 PDF 文件」或「添加文件夹」加入待转换列表。
2. 选择输出目录（默认在用户文档目录）。
3. 点击「开始转换」，在日志区查看每个文件的结果。

## 说明

- 转换引擎使用 [pdf2docx](https://github.com/dothinking/pdf2docx)，适合文字版 PDF；扫描件/图片型 PDF 效果有限。
- 同名输出会覆盖已有 `.docx` 文件。

## 打包分发（运行包）

可执行文件统一输出到 **`运行包/`** 目录：

```
运行包/
├── README.md
├── macos/      ← Pdf2Word.app
├── windows/    ← Pdf2Word/Pdf2Word.exe
└── linux/      ← Pdf2Word/Pdf2Word
```

### 本机一键打包（当前系统）

```bash
chmod +x scripts/build_all.sh
./scripts/build_all.sh
```

Windows: `scripts\build_all.bat`

### 单平台打包

```bash
python scripts/build.py --clean          # → 运行包/macos|windows|linux/
python scripts/build.py --spec --clean   # macOS 生成 .app
```

### 在 Mac 上获取 Windows / Linux 包

PyInstaller 不能在 Mac 上直接打 `.exe`，请用 GitHub Actions：

**完整教程：** [docs/从Mac获取Windows运行包.md](docs/从Mac获取Windows运行包.md)

或分别在 macOS / Windows / Linux 上执行 `./scripts/build_all.sh`。
