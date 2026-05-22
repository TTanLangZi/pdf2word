# 从 Mac 获取 Windows 运行包（GitHub Actions）

在 Mac 上无法本地生成 `.exe`，但可以把代码推到 GitHub，让云端 **Windows 虚拟机** 自动打包，再把产物下载到本项目的 `运行包/windows/`。

全程在 Mac 上操作即可，**不需要** 自己有一台 Windows 电脑。

---

## 一、准备（只需做一次）

### 1. 注册 / 登录 GitHub

打开 [https://github.com](https://github.com) 注册或登录账号。

### 2. 在 GitHub 上新建仓库

1. 点击右上角 **+** → **New repository**
2. 仓库名例如：`pdf2word`（任意英文名即可）
3. 选择 **Private** 或 **Public**
4. **不要** 勾选 “Add a README”（本地已有代码）
5. 点击 **Create repository**
6. 记下仓库地址，例如：`https://github.com/你的用户名/pdf2word.git`

### 3. 把本地项目推送到 GitHub

在 Mac 终端进入项目目录：

```bash
cd /Users/apple2090/PycharmProjects/pdf2word

git init
git add .
git commit -m "初始提交：PDF 转 Word 工具"

# 把下面地址换成你自己的仓库地址
git remote add origin https://github.com/你的用户名/pdf2word.git
git branch -M main
git push -u origin main
```

首次 `git push` 会要求登录 GitHub（浏览器或 Personal Access Token）。

> 若提示大文件：`.gitignore` 已忽略 `运行包/macos/` 等二进制，一般可直接推送。若仍过大，确认未误提交 `.venv/`。

### 4. 一键初始化（推荐）

若终端报 `not a git repository`，在项目根目录执行（把仓库名换成你的）：

```bash
./scripts/setup_github.sh TTanLangZi/pdf2word
git push -u origin main
```

### 5.（可选）安装 GitHub CLI `gh`

用命令行触发、下载更方便：

```bash
brew install gh
gh auth login
```

按提示在浏览器完成授权。不用 `gh` 也可以，下文有 **网页操作** 方式。

---

## 二、触发云端打包

### 方式 A：网页（不用装 gh）

1. 浏览器打开你的仓库，例如：  
   `https://github.com/你的用户名/pdf2word`
2. 顶部点 **Actions**
3. 左侧选 **build-packages**
4. 右侧点 **Run workflow** → 分支选 **main** → 再点绿色 **Run workflow**
5. 等约 **5～15 分钟**（会同时打 macOS、Windows、Linux 三个包）

### 方式 B：Mac 终端（已安装 gh）

```bash
cd /Users/apple2090/PycharmProjects/pdf2word

gh workflow run build-packages.yml
gh run watch    # 盯着进度，完成后按 Ctrl+C 退出即可
```

---

## 三、下载 Windows 运行包

构建成功后：

### 方式 A：网页下载

1. 仓库 → **Actions** → 点进**最新一条**绿色的 **build-packages** 记录
2. 页面底部 **Artifacts** 区域会看到：
   - **运行包-windows** ← 只要 Windows 选这个
   - **运行包-macos** / **运行包-linux** / **运行包-全平台**（三端一起的 zip）
3. 点击 **运行包-windows** 下载 zip
4. 双击解压，得到文件夹，里面有 `Pdf2Word` 目录（内含 `Pdf2Word.exe`）

### 方式 B：终端下载（gh）

```bash
cd /Users/apple2090/PycharmProjects/pdf2word

# 下载最近一次成功的 Windows 产物到当前目录
gh run download --name 运行包-windows

# 复制到项目的 运行包/windows/（覆盖说明文件即可）
mkdir -p 运行包/windows
cp -R 运行包-windows/* 运行包/windows/
rm -rf 运行包-windows
```

也可一键下载三端：

```bash
./scripts/download_packages.sh
```

---

## 四、在 Windows 电脑上使用

把整个 `Pdf2Word` 文件夹拷到 U 盘或发给 Windows 用户，运行：

```
Pdf2Word\Pdf2Word.exe
```

首次若被 SmartScreen 拦截：点 **更多信息** → **仍要运行**（未签名的自研程序常见提示）。

---

## 五、目录应对关系

| GitHub 产物 | 解压后放到项目 |
|-------------|----------------|
| 运行包-windows | `运行包/windows/Pdf2Word/` |
| 运行包-macos | `运行包/macos/Pdf2Word.app` |
| 运行包-linux | `运行包/linux/Pdf2Word/` |
| 运行包-全平台 | 解压后整个 `运行包/` 目录可覆盖合并 |

---

## 六、常见问题

### Actions 里没有 build-packages？

- 确认已 `git push`，且仓库根目录存在 `.github/workflows/build-packages.yml`

### 构建失败（红色 X）

1. 点进失败记录 → 展开 **build (windows-latest)** 查看日志  
2. 常见原因：依赖安装失败 → 本地先 `pip install -r requirements.txt` 确认能跑  
3. 修好代码后重新 **Run workflow**

### 只想打 Windows，不想等 macOS/Linux？

当前 workflow 会三端一起打。若只要 Windows，下载时只下 **运行包-windows** 即可，不影响使用。

### 多久打一次？

- 每次改代码并 `git push` 后，可手动再点 **Run workflow**
- 打 tag `v1.0.0` 并 push 也会自动触发（见 workflow 配置）

### 私有仓库能用吗？

可以。Actions 对私有仓库有免费额度，个人小项目一般够用。

---

## 七、流程一览

```mermaid
flowchart LR
  A[Mac 写代码] --> B[git push 到 GitHub]
  B --> C[Actions 云端 Windows 打包]
  C --> D[下载 运行包-windows.zip]
  D --> E[解压到 运行包/windows/]
  E --> F[Windows 运行 Pdf2Word.exe]
```

---

## 相关文件

- 工作流配置：`.github/workflows/build-packages.yml`
- 本机 Mac 打包：`./scripts/build_all.sh` → `运行包/macos/`
- 辅助下载脚本：`./scripts/download_packages.sh`
