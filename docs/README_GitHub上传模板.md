# GitHub 上传整理说明（可复用模板）

这份文档用于把任意课程/练习文件夹整理后上传到 GitHub。你可以直接复制到下一个文件夹使用。

## 1. 上传前先整理目录

建议先按“作业/项目/复习/杂项”分类，避免一个目录里堆太多文件。

推荐结构（示例）：

```text
你的文件夹/
├─ 01-homework/
├─ 02-projects/
├─ 03-review/
├─ 04-misc/
├─ README.md
└─ .gitignore
```

整理原则：

- 只保留源码、文档、必要资源。
- 不要上传编译产物（如 `.exe`、`.o`）。
- 不要上传编辑器临时文件（如 `tempCodeRunnerFile.c`）。
- 文件名尽量清晰，按章节/日期/主题命名。
- 每个一级目录里都可放一个简短说明（可选）。

## 2. 准备 `.gitignore`

在项目根目录创建 `.gitignore`，最少包含下面内容：

```gitignore
# Build outputs
*.exe
*.out
*.o
*.obj

# VS Code
.vscode/

# Temporary files
tempCodeRunnerFile.*
*.tmp
```

如果你有更多不想上传的文件类型，可以继续补充。

## 3. README 建议写法

根目录 `README.md` 建议包含：

- 项目简介（这是哪门课、哪个学期）
- 目录说明（每个文件夹放什么）
- 运行方式（编译命令示例）
- 提交规范（可选）

可直接用这个最小模板：

```markdown
# 课程名称 / 学期

## 简介
一句话说明仓库用途。

## 目录结构
- 01-homework: 课后作业
- 02-projects: 课程项目
- 03-review: 复习与测试代码
- 04-misc: 其他练习

## 编译运行（C）
```bash
gcc 文件名.c -o 程序名
./程序名
```
```

> Windows PowerShell 下运行可用：
>
> `./程序名.exe`

## 4. 首次上传到 GitHub（新仓库）

先在 GitHub 网站新建一个空仓库，然后在本地根目录执行：

```bash
git init
git add .
git commit -m "init: first upload"
git branch -M main
git remote add origin 你的仓库地址
git push -u origin main
```

如果你本地已经是 git 仓库，只需要从 `git add .` 开始。

## 5. 日常更新上传流程

每次改完代码后，用这四步：

```bash
git add .
git commit -m "feat: 本次修改说明"
git push
```

提交信息建议：

- `feat:` 新增功能或新题目
- `fix:` 修复 bug
- `docs:` 文档更新
- `refactor:` 重构，不改变功能

## 6. 给下一个文件夹复用的方法

你可以把这份文档复制到下一个文件夹，按下面清单改 3 处即可：

- 仓库名称/课程名称
- 目录结构说明
- 远程仓库地址（`origin`）

推荐检查清单（上传前）：

- [ ] `.gitignore` 已生效
- [ ] 没有 `.exe`、临时文件、无关大文件
- [ ] `README.md` 已写清目录和运行方式
- [ ] `git status` 输出符合预期

## 7. 常见问题

### Q1: push 时报错 remote already exists

说明你已经配置过远程仓库，改用：

```bash
git remote set-url origin 新仓库地址
git push -u origin main
```

### Q2: 不小心把 `.exe` 提交了怎么办

1. 先把 `.gitignore` 配好。
2. 删除缓存并重新提交：

```bash
git rm -r --cached .
git add .
git commit -m "chore: clean ignored files"
git push
```

### Q3: 不想传某个大文件

先加到 `.gitignore`，再执行一次 `git rm --cached 文件名`，然后重新提交。

---

如果你愿意，我还可以再给你一版“更简短的一页式模板（只保留最常用命令）”，方便你每次新建仓库直接粘贴。
