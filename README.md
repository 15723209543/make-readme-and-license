# make-readme-and-license / 生成 README 与 LICENSE

[![Powered by OrcaRouter](https://img.shields.io/badge/Powered_by-OrcaRouter-2563eb)](https://www.orcarouter.ai/ref/ref_60b50ca05f6173c6a780)

一个用于 **基于项目可核验证据，按固定模板生成并校验 README 与唯一 LICENSE** 的 Skill。它面向需要为真实项目规范生成、补全、重写或校验 README 与 LICENSE 的开发者、学生与项目维护者，主要接收项目文件夹或 ZIP、版本信息、作者、联系邮箱、GitHub 仓库地址及可选模板选择，按照证据提取、模板选择、受限占位符替换、证据化删减、连续编号、许可证精确替换、隐私扫描、校验与打包进行处理，并输出完成版 README 文件、唯一 LICENSE.md 与可交付 ZIP。

Skill 标识：`make-readme-and-license`

> **特别说明：**assets/ 中七份模板资产必须逐字节保持不变；README 只允许完整占位符替换、证据化整行/整节删除和数字标题重排，LICENSE 除六类项目元数据外不得改动法律文本。

---

## 1. 版本与项目信息

| 项目           | 内容                                                         |
| -------------- | ------------------------------------------------------------ |
| 中文名称       | 生成 README 与 LICENSE                                       |
| 英文名称       | make-readme-and-license                                      |
| Skill 标识     | `make-readme-and-license`                                    |
| 当前版本       | **v2.1**                                                     |
| 发布日期       | 2026-08-11                                                   |
| 项目类型       | Agent Skill                                                  |
| 目标环境       | 支持 Skill 机制的宿主环境，以及按调用指南使用的 Codex / GPT 网页版流程 |
| 编程语言       | Python 3（辅助脚本，仅使用标准库）                           |
| Skill 入口     | `SKILL.md`                                                   |
| 辅助脚本       | `scripts/analyze_project.py、scripts/validate_delivery.py、scripts/package_delivery.py` |
| 配置或参考资料 | `agents/openai.yaml、assets/、references/`                   |
| 输出类型       | Markdown 文件、完成版文件夹与 ZIP；工作阶段可生成证据 JSON 和校验报告 |
| 当前状态       | 可用                                                         |

---

## 2. Skill 简介

本 Skill 用于把项目真实文件、版本与身份信息转换为受固定模板约束的 README 与 LICENSE 交付物。它把证据提取、模板选择、许可证选择、隐私扫描、校验和打包统一到同一流程，减少一次性提示词容易出现的功能虚构、模板漂移、许可证重复和日期失真；项目仓库：https://github.com/15723209543/make-readme-and-license。

### 2.1 适用场景

典型场景包括：为 Skill 仓库生成 README；为程序项目生成 README；为网站项目生成 README；显式生成主 README 与次 README；从自定义、MIT、Apache-2.0、GPL-3.0 中选择唯一许可证；校验已有 README / LICENSE 是否符合固定模板；对项目目录或 ZIP 建立证据索引后再交付文档。

### 2.2 不适用场景与能力边界

不应用目录名、TODO、未调用代码、测试桩或模板文字当作已实现功能证据；静态审阅不能写成已编译、已运行或已测试。标准许可证选择只说明模板差异，不构成法律意见；历史版本缺少可核验日期或变更时应删除无依据内容，项目事实与第三方许可仍应由维护者复核。

### 2.3 本次版本重点

v2.1 当前包重点覆盖三类固定 README 模板与四类固定 LICENSE 模板、显式多 README 与唯一 LICENSE 映射、全部编写提示彻底删除、七份模板 SHA-256 固定校验，以及证据分析、隐私扫描、交付校验和确定性 ZIP 打包。

---

## 3. 安装方法

### 3.1 本地或用户级安装

Codex 用户级安装可放到 Windows `%USERPROFILE%\.codex\skills\make-readme-and-license\`，macOS/Linux `$HOME/.codex/skills/make-readme-and-license/`；部分支持通用 Agent Skills 的环境可使用 `.agents/skills/`，但只应安装到当前宿主实际扫描的一个目录，根目录下应直接存在 `SKILL.md`。

### 3.2 项目级或仓库级安装

宿主支持项目级 Agent Skills 时，可将完整目录放到 `<项目根目录>/.agents/skills/make-readme-and-license/`，适合随仓库共享固定 README / LICENSE 生成规则；应避免出现重复嵌套的 `make-readme-and-license/make-readme-and-license/SKILL.md`。

### 3.3 平台安装或上传

GPT 网页版按调用指南一次上传完整 `make-readme-and-license.zip` 与待处理项目 ZIP，再要求先读取 Skill 规则后处理项目；该方式不依赖把项目文件混入 Skill 目录。

### 3.4 安装验证

安装后应能在 Skill 根目录看到 `SKILL.md`、`agents/`、`assets/`、`references/`、`scripts/`；在支持的 Codex 环境中输入 `$make-readme-and-license` 应能选择该 Skill，若宿主提供 `/skills` 也可用于检查识别状态。

### 3.5 OrcaRouter 可选接入

本 Skill 支持在兼容 OpenAI API 的宿主环境中使用 OrcaRouter 作为可选模型 Provider。OrcaRouter 并非使用本 Skill 的强制依赖，用户可以继续使用原有模型 Provider。

通过本项目的 OrcaRouter 推荐入口注册或登录：

https://www.orcarouter.ai/ref/ref_60b50ca05f6173c6a780

OrcaRouter API Base URL：

```text
https://api.orcarouter.ai/v1
```

API Key 由用户在 OrcaRouter 中自行创建和保管，请勿将 API Key 写入项目文件或提交至 GitHub。

详细配置说明见：

[`make-readme-and-license/references/OrcaRouter接入指南.md`](./make-readme-and-license/references/OrcaRouter接入指南.md)

> 本项目维护者可能根据 OrcaRouter 合作伙伴计划获得由上述推荐关系产生的收益。

---

## 4. 调用方式

### 4.1 最简调用

```text
$make-readme-and-license
```

至少提供项目文件夹或项目 ZIP、当前版本号、历史版本信息或明确“无”、作者名、联系邮箱和 GitHub 仓库地址；README 模板与 LICENSE 模板可以按规则留空自动处理。

### 4.2 推荐调用模板

```text
$make-readme-and-license｜检查项目真实文件并按固定模板生成完成版文件夹 + ZIP；当前版本：<版本>；历史版本：<版本/日期/变化或无>；作者：<作者>；联系邮箱：<邮箱>；GitHub：<仓库地址>；README 模板：<可留空或 Skill项目/程序项目/网站项目>；LICENSE 模板：<可留空或自定义/MIT/Apache-2.0/GPL-3.0>
```

### 4.3 不同平台的调用差异

Codex 侧以 `$make-readme-and-license` 调用并提供可访问项目路径或附件；GPT 网页版侧上传完整 Skill ZIP 与项目 ZIP 后发送同等输入信息。三个 Python 脚本也可在本地分别用于证据分析、交付校验和 ZIP 打包，但脚本本身不替代 Skill 的人工证据复核。

---

## 5. 输入要求

### 5.1 必需输入

必需输入包括：项目文件夹或 ZIP（事实来源）；当前版本号（当前版本字段）；历史版本号、日期与变化或明确“无”（版本历史）；作者名（许可证权利人）；联系邮箱（模板联系与授权字段）；GitHub 仓库地址（README 与 LICENSE 项目来源）。

### 5.2 可选输入

可选输入包括中文项目名、英文项目名、显式 README 模板顺序、唯一 LICENSE 模板、发布/运行/部署环境说明和输出位置；未指定项目名称时按项目证据规则解析，未指定模板时按主要交付物自动选择。

### 5.3 支持的文件或数据格式

正式项目入口支持目录与 ZIP；证据分析脚本会索引常见源码、Markdown、文本、JSON、YAML、工程与配置文件，并对超出文本读取上限或不适合作为文本解析的文件只登记元数据。ZIP 会检查绝对路径、`..` 路径穿越等不安全成员。

### 5.4 输入不足时的处理

作者、联系邮箱、GitHub 地址等必需身份信息缺失时先索取；同时选择多个 LICENSE 时停止并要求改为一种；历史版本或功能证据不足时删除相关行或章节而不是虚构，模板资产哈希异常时停止生成。

---

## 6. 输出说明

### 6.1 主要输出

最终交付为一个完成版文件夹和同名 ZIP：包含一份或显式请求的多份 README，以及且仅有一个根目录 `LICENSE.md`；工作目录中的证据 JSON、扫描结果、模板和脚本不会进入最终 ZIP。

### 6.2 输出格式与命名

第一项 README 固定为 `README.md`，后续 Skill / 程序 / 网站模板分别为 `README_skill.md`、`README_program.md`、`README_website.md`；许可证固定且唯一为 `LICENSE.md`。最终 Markdown 使用 UTF-8，ZIP 只保留同名完成版根目录与这些最终文件。

### 6.3 结果解释与人工复核

通过模板、编号、许可证精确比较、隐私和 ZIP 结构校验后的文件可作为交付候选；项目功能事实仍应以项目源文件和可核验运行证据为准，静态索引不证明功能实际运行，标准许可证与第三方许可兼容性需要维护者自行确认。

---

## 7. 工作流程与核心规则

### 7.1 工作流程

记录生成日期 → 校验七份模板哈希 → 安全读取项目目录或 ZIP → 运行证据分析并人工审阅入口/依赖/实现/测试/版本/许可证 → 选择 README 与唯一 LICENSE 模板 → 从模板副本替换允许占位符并删除提示与无证据内容 → 连续重排数字标题 → 扫描隐私和密钥 → 校验交付 → 打包 ZIP。

### 7.2 核心规则

模板资产逐字节不变；README 只允许模板定义的完整占位符替换、整行/表格行/连续章节删除和数字标题重排；所有编写提示必须删除；自动识别只生成最适合的一份 README，显式多选按顺序映射文件名；项目始终只有一个 LICENSE；LICENSE 只替换六类元数据；日期、版本、功能和第三方内容必须有证据。

### 7.3 异常与失败处理

ZIP 路径不安全、模板哈希不一致或 LICENSE 多选时停止；证据不足时删减而非填充；脚本失败时不能声称通过脚本校验，应改为人工执行同等质量门槛并明确状态；校验发现错误时先修复，额外文件或第二份 LICENSE 会被打包脚本拒绝。

### 7.4 安全、隐私或公平性规则

项目材料按私密数据处理；最终文件只保留用户授权的作者、联系邮箱、GitHub 地址和必须保留的第三方版权。扫描邮箱、电话、本地用户路径、私钥、凭据赋值和带凭据 URL 等风险迹象；发现密钥只报告位置和风险类型，不复述原值，工作证据与临时目录不进入交付 ZIP。

---

## 8. 已实现能力

### 8.1 核心能力

已实现：按主要交付物自动识别 Skill / 程序 / 网站 README；按显式顺序生成主次 README；从四类固定许可证中生成唯一 LICENSE；基于项目证据删除无依据功能与章节；统一生成日期和版权年份；按层级连续重排标题；保证所有 README 引用同一 `LICENSE.md`。

### 8.2 辅助能力

辅助能力包括项目文件与 ZIP 证据索引、语言/扩展名统计、模板推荐、版本线索提取、隐私/密钥迹象扫描、安全 ZIP 成员检查、七份资产 SHA-256 校验、README 保留行与编号校验、LICENSE 精确模板比较、交付目录检查和确定性 ZIP 打包。

### 8.3 多角色或多模式支持

支持自动单 README 与显式多 README 两种 README 选择模式；显式多选时第一项始终输出 `README.md`，后续按类型映射次要 README。LICENSE 独立选择且只能为 `custom`、`mit`、`apache-2.0`、`gpl-3.0` 中一种，不随 README 数量增加。

---

## 9. 配置、参考资料与资源

### 9.1 配置文件

`agents/openai.yaml` 定义 `display_name`、`short_description` 与 `default_prompt`，用于宿主界面展示和默认提示；修改这些字段只影响接口元数据/默认调用提示，不改变 `SKILL.md` 中的模板、证据与许可证核心规则。

### 9.2 模板或参考资料

`assets/` 保存三份 README 与四份 LICENSE 固定模板，七份资产哈希在 `references/输出说明.md` 中锁定，生成流程不得编辑、覆盖、重命名或重新保存这些模板；`references/调用指南.md` 负责模板选择，`references/输出说明.md` 负责输出与质量门槛，`references/发送模版.md` 提供 Codex / GPT 网页版调用消息，`references/OrcaRouter接入指南.md` 提供 OrcaRouter 可选 Provider 的注册、API 地址与安全配置说明。

### 9.3 外部依赖

Skill 需要支持 Skill 机制或可按上传流程读取 Skill ZIP 的宿主环境；三个辅助脚本需要 Python 3，但只使用 Python 标准库。OrcaRouter 为可选 Provider，不是运行本 Skill 的必要依赖；使用 OrcaRouter 时由用户自行创建并保管 API Key。

---

## 10. 脚本与实现说明

### 10.1 主要脚本

`scripts/analyze_project.py` 建立隐私友好的项目证据索引并给出单一 README 模板推荐；`scripts/validate_delivery.py` 校验七份模板哈希、README 模板子序列与连续编号、提示删除、日期、隐私、唯一 LICENSE 和许可证全文；`scripts/package_delivery.py` 拒绝额外文件并生成条目顺序固定的最终 ZIP。

### 10.2 核心实现思路

证据分析器对目录或 ZIP 建立文件索引，识别入口候选、工程/清单、文档、语言、版本线索和敏感模式；README 校验器把数字标题前缀标准化后检查成品是否仍是模板行的有序子序列，并单独检查核心章节、提示残留、日期与隐私；LICENSE 则通过六类字段替换后的全文精确比较验证。

### 10.3 自动化校验或测试

推荐自检顺序为：先运行 `analyze_project.py <项目> --output <证据JSON>`，完成 README / LICENSE 后运行 `validate_delivery.py <完成版文件夹> --readme-templates <选择> --license-template <选择> ...`，修复错误后再运行 `package_delivery.py <完成版文件夹> --readme-templates <选择> --output <ZIP>`；缺少 Python 时只能人工执行同等检查。

---

## 11. 项目结构

`make-readme-and-license/` 下包含 `SKILL.md`、`agents/openai.yaml`、`assets/`（7 份固定模板）、`references/`（发送模版、调用指南、输出说明、OrcaRouter接入指南）和 `scripts/`（analyze_project.py、validate_delivery.py、package_delivery.py）。

---

## 12. 使用示例

### 12.1 基础示例

基础示例：提供一个项目 ZIP、当前版本、作者邮箱和 GitHub 地址，README / LICENSE 模板留空；Skill 根据主要交付物自动选择一份 README 模板、使用自定义 LICENSE，并输出 `README.md`、`LICENSE.md` 与完成版 ZIP。

### 12.2 完整示例

完整示例：项目为同时包含程序主体和配套网站的仓库时，可显式指定“README 模板：程序项目（主）、网站项目（次）；LICENSE 模板：Apache-2.0”，最终得到 `README.md`、`README_website.md` 和唯一 `LICENSE.md`，两份 README 均引用该许可证。

## 13. 测试、验证与可复核性

### 13.1 测试或实战情况

本次对项目 ZIP 实际执行 `analyze_project.py`：共索引 15 个文件并解码 15 个文本文件，README 模板推荐为 `skill` 且置信度为 high，隐私/密钥指示数量为 0，不安全 ZIP 成员数量为 0；该结果属于证据索引与静态检查，不等同于宿主端功能运行测试。

### 13.2 结果可复核性

证据 JSON 会记录源文件 SHA-256、文件计数、模板推荐、版本线索、隐私指示与安全 ZIP 检查结果；最终校验报告会逐项列出模板哈希、保留行比较、连续编号和 LICENSE 全文比较结果。维护者可用相同脚本和同一项目输入重新生成并逐项复核。

---

## 14. 当前版本说明

### v2.1

v2.1 按用户确认版本生成；当前项目文件可核验三类 README、四类 LICENSE、多 README 单 LICENSE、证据分析、校验与打包流程。本次已实际运行项目证据分析；最终 README / LICENSE 还需以本次交付校验结果为准，不把静态审阅表述为宿主端运行测试。

### 版本历史

v2.1｜2026-08-11｜当前版本按用户确认值，当前包可核验三类 README、四类 LICENSE、多 README 单 LICENSE、模板哈希与交付校验流程；v1.3.1｜2026-07-23｜GitHub 提交说明“v1.3.1 修改README模版”。

---

## 15. 已知限制

证据索引用于静态审阅，不证明项目已编译、运行或测试；大型或二进制文件可能只登记而不解码；宿主环境是否识别 Skill 取决于其 Skill 机制与目录扫描方式；模板资产固定，不能为满足个别项目任意改写固定文案；当前 `validate_delivery.py` 的大陆手机号正则会把恰好符合 11 位手机号格式的授权邮箱用户名或 GitHub 用户名误报为电话；标准许可证与第三方内容的法律兼容性需要维护者自行复核。

---

## 16. 版权与使用声明

- 本 Skill 及其随仓库提供的脚本、模板、规则和文档，仅可在仓库根目录 [`LICENSE.md`](./LICENSE.md) 允许的范围内使用、复制、修改、发布或传播。
- 不得删除、隐瞒或篡改项目来源及版权信息，不得将本 Skill 或其主要内容直接冒充为自己的原创 Skill、比赛作品、课程成果或商业成果。
- 对本 Skill 进行修改、二次发布、商业使用、集成到其他工作流或再次分发时，应遵守 `LICENSE.md` 中的授权要求；需要另行授权的，应事先取得许可。
- 本 Skill 按现状提供，不保证在所有宿主环境、输入材料或任务场景下均能得到完全正确、完整或稳定的结果。使用者应根据任务性质进行必要复核，并自行承担使用、修改或二次开发产生的风险。
- 第三方脚本、模型、组件、数据或服务仍分别遵循其各自的许可证、版权声明和服务条款。

以上仅为 README 中的通用提示。具体版权归属、授权范围、使用限制、免责声明及其他约定，均以仓库根目录中的 [`LICENSE.md`](./LICENSE.md) 为准。

---

## 17. 隐私与安全说明

Skill 会读取项目目录或 ZIP、版本信息、作者、联系邮箱和仓库地址，并在工作目录写入证据 JSON、扫描结果或草稿；这些工作文件不会进入最终 ZIP。公开前应移除与项目无关的个人信息、本地路径、密钥、Token、密码、私钥和带凭据 URL，只保留授权公开的联系信息及依法必须保留的第三方版权。核心事实与敏感内容仍需人工复核。

---

## 18. 联系方式

如需交流 Skill 使用方式、实现思路或反馈问题，可通过以下邮箱联系：

```text
15723209543@163.com
```

---