# 运行包

各平台可执行文件目录：

| 目录 | 说明 | 运行方式 |
|------|------|----------|
| `macos/` | macOS 应用 | 双击 `Pdf2Word.app` |
| `windows/` | Windows 程序 | 运行 `Pdf2Word/Pdf2Word.exe` 或单文件 `Pdf2Word.exe` |
| `linux/` | Linux 程序 | 运行 `Pdf2Word/Pdf2Word` |

## 如何生成

在 **对应操作系统** 上执行：

```bash
python scripts/build_all.py
```

或在项目根目录：

```bash
./scripts/build_all.sh      # macOS / Linux
scripts\build_all.bat      # Windows
```

## 在 Mac 上获取 Windows / Linux 包

本地无法交叉编译，请用 **GitHub Actions** 在云端打包后下载。

**详细步骤：** [docs/从Mac获取Windows运行包.md](../docs/从Mac获取Windows运行包.md)

1. 把项目 `git push` 到 GitHub  
2. 仓库 → **Actions** → **build-packages** → **Run workflow**  
3. 下载 **运行包-windows**（或 **运行包-全平台**）解压到 `windows/`、`linux/`  

已安装 `gh` 时可：

```bash
brew install gh && gh auth login
gh workflow run build-packages.yml
gh run watch
./scripts/download_packages.sh
```
