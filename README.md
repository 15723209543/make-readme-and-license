# make-readme-and-license / README 与 LICENSE 生成 Skill

一个基于 **Python 3、支持 Skill 机制的宿主环境和Python 标准库** 开发的README 与 LICENSE 自动生成 Skill。项目主要实现了根据项目真实证据填写固定模板、按填写标记删减内容并生成可交付文档，并支持项目证据索引、README 模板约束校验、LICENSE 精确替换、隐私与密钥扫描等功能，适合作为开源参考。

> **特别说明：**两份模板资产逐字节保持不变；新 README 模板中的“填写要求”和标记说明仅用于生成决策，最终文件会全部删除这些提示，并仅执行占位符替换、整行或整节删减与标题数字重排。  

---

## 1. 版本与项目信息

| 项目 | 内容 |
| --- | --- |
| 中文名称 | README 与 LICENSE 生成 Skill |
| 英文名称 | make-readme-and-license |
| 整体项目版本 | **v1.3** |
| 当前发布版本 | **v1.3** |
| 代码写作日期 | 2026-07-23 |
| 发布日期 | 2026-07-23 |
| 项目类型 | README 与 LICENSE 自动生成 Skill |
| 开发环境 | 支持 Skill 机制的宿主环境与 Python 3 |
| 编程语言 | Python 3 |
| 核心算法 | 项目证据索引、填写提示过滤、模板有序子序列校验与隐私模式扫描 |
| 运行平台 | 支持 Skill 机制的宿主环境与 Python 3 环境 |
| 字符集 | UTF-8 |
| 程序入口 | `SKILL.md` |
| 当前状态 | 已完成主要功能 |

---

## 2. Codex 安装与 Skill 调用

### 2.1 安装 Codex CLI

使用 npm 安装 Codex CLI：

```bash
npm install -g @openai/codex
```

安装完成后，在项目目录中运行：

```bash
codex
```

首次运行时按提示使用 ChatGPT 账号或其他可用方式登录。

### 2.2 安装本 Skill

推荐将完整的 `make-readme-and-license` 文件夹安装到用户级 Skill 目录，并确保 `SKILL.md` 位于以下路径：

```text
$HOME/.agents/skills/make-readme-and-license/SKILL.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Expand-Archive -Path ".\make-readme-and-license.zip" -DestinationPath "$HOME\.agents\skills" -Force
```

macOS 或 Linux：

```bash
mkdir -p "$HOME/.agents/skills"
unzip make-readme-and-license.zip -d "$HOME/.agents/skills"
```

安装后重新启动 Codex；也可以在仓库根目录的 `.agents/skills/` 中安装本 Skill，仅供该仓库使用。

### 2.3 使用 Codex 网页版

打开 Codex 网页版并使用 ChatGPT 账号登录：

```text
https://chatgpt.com/codex
```

首次使用时，根据页面提示连接 GitHub，并授权 Codex 访问需要处理的仓库。为了让云端任务能够读取本 Skill，推荐将完整的 `make-readme-and-license` 文件夹放入目标仓库并提交到以下位置：

```text
<目标仓库>/.agents/skills/make-readme-and-license/SKILL.md
```

在 Codex 网页版中选择目标仓库和分支后，直接发送以下提示词：

```text
请先完整读取并严格执行 `.agents/skills/make-readme-and-license/SKILL.md`。
请根据当前仓库中的真实证据和 Skill 内置模板生成 README.md 与 LICENSE.md，完成全部校验后提供完成版文件夹和 ZIP。不得虚构项目功能、环境、版本、日期、运行结果或第三方许可证。

当前版本号：<当前版本号>
历史版本：<无，或可核验的真实历史版本>
作者名：<作者名>
联系邮箱：<联系邮箱>
GitHub 仓库地址：<GitHub 仓库地址>
```

### 2.4 推荐调用方式

在 Codex CLI 或 IDE 中输入 `/skills`，或输入 `$` 后选择 `make-readme-and-license`，再发送以下推荐提示词：

```text
$make-readme-and-license

请完整读取并严格执行该 Skill。
项目文件：<项目文件夹或项目 ZIP>
当前版本号：<当前版本号>
历史版本：<无，或可核验的真实历史版本>
作者名：<作者名>
联系邮箱：<联系邮箱>
GitHub 仓库地址：<GitHub 仓库地址>

请根据项目中的真实证据和 Skill 内置模板生成 README.md 与 LICENSE.md，完成校验后提供完成版文件夹和 ZIP。不得虚构项目功能、环境、版本、日期、运行结果或第三方许可证。
```

---

## 3. 项目简介

本项目实现了一个在支持 Skill 机制的宿主环境中运行的README 与 LICENSE 自动生成 Skill。程序启动后，用户首先进入任务输入界面，可以设置或选择：

- 项目文件夹或项目 ZIP；
- 当前版本号与历史版本信息；
- 作者名与联系邮箱；
- GitHub 地址与输出位置。

---

## 4. 已实现功能

### 4.1 基础功能

- 支持对项目文件夹或 ZIP 建立证据索引；
- 支持从固定模板副本生成 README.md；
- 支持读取“必填/条件必填/建议保留/可选”标记并删除全部填写提示；
- 支持按六类项目元数据生成 LICENSE.md；
- 支持扫描隐私信息、密钥、本地路径与来源标签；
- 支持校验 UTF-8 编码、固定文字、标题编号与交付结构；
- 支持完成版文件夹与 ZIP 打包交付。

### 4.2 设置与配置

- 支持设置项目文件夹或项目 ZIP；
- 支持设置当前版本号与历史版本；
- 支持设置作者名、联系邮箱与 GitHub 地址；
- 默认设置为固定模板哈希、UTF-8 编码与本地生成日期；
- 支持Skill 提示词或命令行参数修改设置；
- 对非法设置进行错误提示并停止交付。


### 4.3 核心规则或业务功能

- 安全读取项目目录或 ZIP 并提取可核验证据；
- README 仅执行允许的占位符替换、整行删减与标题数字重排；
- 新模板中的“填写要求”、标记说明条目、示例和日期提示不进入最终 README；
- 删除无关章节后按层级连续重排数字标题；
- LICENSE 仅替换六类项目元数据占位符；
- 检查路径穿越、未解析占位符、隐私、密钥、编码与 ZIP 结构；
- 仅输出包含 README.md 与 LICENSE.md 的完成版文件夹和 ZIP。

---

## 5. 运行环境

运行本项目需要以下环境：

1. 支持 Skill 机制的宿主环境；
2. Python 3；
3. Python 标准库；
4. 可读写 UTF-8 Markdown 与 ZIP 文件的文件系统；
5. 支持Python 3.x的编译器或解释器；
6. 项目文件夹或项目 ZIP、版本与作者元数据。

---

## 6. 运行方法

### 6.1 使用命令行运行

```bash
python scripts/analyze_project.py <项目文件夹或ZIP> --output <工作目录>/project-evidence.json
python scripts/validate_delivery.py <完成版文件夹> --project-name "<项目名称>" --english-name "<项目英文名称>" --current-version "<当前版本号>" --author "<作者名>" --contact "<联系邮箱>" --repository "<GitHub地址>" --year "<年份>" --generation-date "<YYYY-MM-DD>" && python scripts/package_delivery.py <完成版文件夹> --output <项目名>-README-LICENSE-完成版.zip
```

### 6.2 常见运行问题

#### 1. 中文乱码

检查源码字符集、执行字符集、日志编码和控制台编码是否一致。

---

## 7. 项目结构

```text
make-readme-and-license/
├─ README.md                    # 项目说明
├─ LICENSE.md                   # 版权与使用许可
├─ scripts/
│  └─ analyze_project.py、validate_delivery.py、package_delivery.py
├─ assets/                      # 图片、音频、字体或资源
```

---

## 8. 主要算法与实现思路

### 8.1 项目证据提取与模板约束校验

该流程读取项目文件夹或 ZIP，建立证据索引，并在固定模板允许的修改范围内生成和校验交付文件。

算法流程：

```text
安全读取项目目录或 ZIP 并建立证据索引
    ↓
从固定模板副本替换允许占位符并删除不适用内容
    ↓
删除全部填写要求、标记说明条目和模板示例
    ↓
校验固定文字、标题编号、隐私信息与交付结构
    ↓
生成 README.md、LICENSE.md 与完成版 ZIP
```

时间复杂度：`O(n)`  
空间复杂度：`O(n)`

### 8.2 隐私、密钥与路径模式扫描

遍历可解码文本并使用预定义模式检查邮箱、电话号码、本地路径、访问凭据、私钥和带凭据 URL，同时核对最终文件中的授权联系邮箱。

---

## 9. 当前版本说明

### v1.3

当前版本已经完成：

- 项目目录与 ZIP 证据索引；
- 固定 README 模板约束生成；
- 新版 README 模板迁移与填写提示彻底过滤；
- 固定 LICENSE 模板精确替换；
- 标题连续编号与保留行校验；
- 隐私、密钥与本地路径扫描；
- 确定性完成版 ZIP 打包；
- 异常处理、UTF-8 解码检查与 ZIP 结构校验。

### 版本历史

| 版本 | 日期 | 主要更新 |
| --- | --- | --- |
| v1.3 | 2026-07-23 | 更新 README 通用模板，增加填写标记决策、提示彻底删除、连续编号与新版哈希校验 |

---

## 10. 已知限制

- 当前版本仅保证在Python 3.13 标准库环境运行；
- 当前未实现自动化测试文件；
- 项目仍可能存在未发现的 bug；
- 本项目主要用于学习、技术实践和交流，不建议直接用于生产环境。

---

## 11. 第三方组件与许可证

本项目自身的授权方式见：[`LICENSE.md`](./LICENSE.md)

> README 仅作简要提示，具体授权范围、使用限制和免责声明以 [`LICENSE.md`](./LICENSE.md) 为准。

---

## 12. 版权与使用声明

本项目的版权归属、授权范围、使用限制和免责声明等内容，以仓库根目录中的 [`LICENSE.md`](./LICENSE.md) 为准。

使用、复制、修改或分发本项目内容前，请先阅读并遵守 `LICENSE.md`；项目所使用的第三方组件仍分别遵循其各自的许可证。

---

## 13. 隐私说明

公开仓库建议只保留：

- 项目源码；
- 必要工程文件；
- README 和 LICENSE.md；
- 必要资源与第三方许可文件；
- 匿名测试数据；
- 少量不含个人信息的运行日志。

不建议公开：

- 学号；
- 班级名单；
- 电话号码；
- 身份证件信息；
- 个人地址；
- 账号密码；
- 本地绝对路径；
- 完整课程提交记录；
- 与项目无关的个人信息。

---

## 14. 联系方式

如需交流项目实现思路或反馈问题，可通过以下邮箱联系：

```text
联系邮箱：15723209543@163.com
```

GitHub：

```text
https://github.com/15723209543
```

---

## 15. 结语

v1.3的重点不只是增加项目证据索引与交付校验，还完成了新版 README 通用模板迁移。现在，Skill 会先读取“必填、条件必填、建议保留、可选”标记决定内容取舍，再删除全部填写提示，最后通过同一套证据核验与模板校验接口完成交付。

本次更新还完善了提示残留检测、异常处理、隐私扫描、模板校验与 ZIP 打包。其中，README 保留行固定文字、提示删除与连续编号校验解决了模板提示进入成品、固定内容被误改和标题编号跳号问题；LICENSE 精确模板比较则使项目在稳定性、可维护性和可验证性方面得到提升。

通过本项目，可以练习Python 标准库、证据索引与 JSON 数据结构、字符串、正则表达式与哈希校验、命令行工具、模板约束、ZIP 安全处理、隐私扫描与文件资源管理以及自动化交付校验等内容。希望本项目能为软件文档生成、项目发布与开源许可管理提供参考。

---
