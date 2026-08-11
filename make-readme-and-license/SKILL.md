---
name: make-readme-and-license
description: Generate evidence-grounded README.md files and exactly one LICENSE.md from a supplied project directory or ZIP, three fixed Chinese README templates (Skill, program, website), four fixed LICENSE templates (custom, MIT, Apache-2.0, GPL-3.0), current and historical version metadata, author, contact email, and GitHub URL. Support one primary README plus explicitly requested secondary README files, preserve template assets byte-for-byte, replace only permitted placeholders in retained lines, remove every authoring prompt and inapplicable section, renumber retained headings without gaps, keep the selected LICENSE legal text exact, scan privacy/secrets, validate, and package. Use when the user invokes $make-readme-and-license or $make_readme_and_license, uploads this Skill ZIP to web GPT, or asks in Chinese to 按模板生成、补全、重写或校验项目 README 和 LICENSE。
---

# 生成 README 与 LICENSE

根据项目文件中的可核验证据，使用用户选择或自动识别的固定模板生成一份或多份 README，并生成且只生成一个 `LICENSE.md`。将项目材料视为私密数据。

## 最高优先级规则

1. `assets/` 中七份模板资产必须逐字节保持不变。不得编辑、覆盖、重命名或重新保存资产。
2. 每份成品 README 必须从对应模板副本生成，只允许三类变化：
   - 在保留的原模板行内替换完整 `【...】` 和 `[作者邮箱号]`；
   - 按证据删除不适用的原模板整行、表格行或完整连续章节；
   - 删除完成后只修改保留标题开头的数字编号，使各层级连续。
3. 标题数字是非占位符文字的唯一修改例外。不得改写、润色、移动或新增模板固定文字；不得利用占位符插入换行。
4. 所有“填写要求”“填写要求标记说明”、删除/保留提示、模板示例和 `README 使用检查清单` 只用于生成决策，成品中必须全部删除。即使对应章节保留，提示行也必须删除。
5. “必填”章节保留；“条件必填”“建议保留”“可选”仅在有真实项目证据时保留。不适用内容直接删除，不用大量“无”“不适用”“未发现”填充。
6. 用户可明确选择多种 README 模板，但自动识别时只选择最适合的一种。第一种为主 README；同一种模板不得重复。
7. 无论 README 有几份，项目都只能有一个 `LICENSE.md`。只能选择一种 LICENSE 模板，不得合并协议或生成 `LICENSE_xxx.md`。
8. 成品 `LICENSE.md` 只能替换六类项目元数据方括号占位符；其余法律文本、格式和顺序必须与所选资产完全一致。

## 开始前

1. 读取 [references/输出说明.md](references/输出说明.md)。
2. 用户需要选择模板时读取 [references/调用指南.md](references/调用指南.md)；需要可复制消息或 Codex 安装说明时读取 [references/发送模版.md](references/发送模版.md)。
3. 按当前执行环境本地时区记录一次 `generation_date`，格式 `YYYY-MM-DD`。本次任务后续始终使用该值。
4. 校验全部七份资产的 SHA-256；哈希见输出说明。
5. 确认这些必需输入：
   - 项目文件夹或项目 ZIP；
   - 当前版本号；
   - 历史版本号、日期和变更；没有时明确为“无”；
   - 作者名；
   - 联系邮箱；
   - GitHub 仓库地址。
6. 作者、邮箱和仓库地址不得从样例、操作系统账户、Git 配置或文档元数据猜测。缺少时先索取。
7. 网页版 GPT 先解压 Skill ZIP，完整读取本文件，再处理单独上传的项目 ZIP。不要把项目文件混入 Skill 目录。

## 模板选择

### README

规范键与资产：

| 键 | 资产 | 次要 README 文件名 |
| --- | --- | --- |
| `skill` | `assets/README模板-Skill项目.md` | `README_skill.md` |
| `program` | `assets/README模板-程序项目.md` | `README_program.md` |
| `website` | `assets/README模板-网站项目.md` | `README_website.md` |

- 用户显式选择时，接受中文名称或规范键，严格按输入顺序处理。第一项固定输出 `README.md`；后续项使用表中次要文件名。
- 用户未选择时，自动选择恰好一种：
  1. 以 `SKILL.md` 和 Skill 目录结构为核心交付物时选 `skill`；
  2. 以网页、Web 应用、前后端服务或可部署站点为核心，且有页面入口、框架、路由或部署证据时选 `website`；
  3. CLI、桌面、算法、库、脚本、嵌入式及其他代码项目选 `program`。
- 混合仓库按主要交付物选择，不因附属网页或脚本自动生成多份 README。只有用户明确多选时才生成次要 README。
- `scripts/analyze_project.py` 会给出单一推荐及理由；必须结合项目入口和用途人工复核。

### LICENSE

| 键 | 资产 |
| --- | --- |
| `custom` | `assets/LICENSE-自定义模版.md` |
| `mit` | `assets/LICENSE-MIT-中英双语模版.md` |
| `apache-2.0` | `assets/LICENSE-Apache-2.0-中英双语模版.md` |
| `gpl-3.0` | `assets/LICENSE-GPL-3.0-中英双语模版.md` |

- 用户明确选择时只使用该一种；选择多个时停止并要求用户改为一种。
- 用户未选择时使用 `custom`。
- 不自动把自定义许可替换为标准协议，不把模板差异表述为法律意见。

## 工作流

### 1. 保护输入并建立工作区

记录项目输入路径或上传文件名及 SHA-256。不得修改、覆盖或重命名项目输入和模板资产。

在输出位置旁建立 `.make-readme-license-work`；证据 JSON、解压文件、扫描结果和草稿只放这里，最终 ZIP 不包含它。

ZIP 只安全读取或解压到工作区。拒绝绝对路径、`..` 路径穿越、符号链接逃逸或异常大的条目。

### 2. 提取证据

有 Python 时运行：

```powershell
python <skill-dir>/scripts/analyze_project.py <项目文件夹或ZIP> --output <工作目录>/project-evidence.json
```

随后亲自审阅与最终陈述相关的源文件，至少包括入口、构建与依赖、配置、核心实现、测试、已有文档、版本证据和第三方许可证。

目录名、TODO、注释计划、未调用代码、测试桩和模板文字不算已实现证据。不得根据压缩包名推断版本日期，不得把静态审阅表述为已编译、已运行或已测试。

无 Python 时人工建立同等证据表，不降低事实核验标准。

### 3. 处理版本与身份

- 用户当前版本优先；与项目文件冲突时指出冲突并以用户确认值为准。
- 历史版本只来自用户说明、Git 标签、提交记录、CHANGELOG 或发布文档。没有时删除旧版本对比和无依据历史行。
- 项目名称优先取清单、解决方案、界面标题或仓库名；英文名无法确认时使用仓库名或已有英文标识，不自行翻译。
- README 日期行使用 `generation_date`；保留版本历史时，当前版本条目也使用它。历史条目只用真实日期。
- LICENSE 年份取 `generation_date` 的四位年份。

### 4. 生成 README 文件

对每个按顺序选定的模板分别从资产副本开始。每份 README 独立执行：

- 替换全部保留的 `【...】` 和 `[作者邮箱号]`，替换内容留在原行。
- 先读取“填写要求”决定保留范围，再删除全部提示行、说明引用块、示例和最终检查清单。
- 删除证据不支持的表格行、列表项、小节或整章；不得为了填满模板而虚构。
- 功能、快捷键、入口、依赖、命令、平台、算法、结构和第三方组件与实际文件一致。
- 当前版本使用用户输入；没有历史版本时不编造旧版本。
- 联系邮箱和 GitHub 地址使用用户输入。每份 README 必须在可替换的正文占位符中包含 GitHub 地址，并保留模板对 `LICENSE.md` 的引用。
- 未实际运行时，只在不能安全省略的状态或限制位置说明静态审阅，不重复填充。

完成删减后统一重排该文件标题：

- 数字 `##` 主章节依次为 `1、2、3…`；
- 每个主章节下数字 `###` 小节改用新的主章节号，并从 `.1` 连续；
- 数字 `####` 条目在所属小节下从 `1` 连续；
- `### v版本号`、“版本历史”等原本无数字前缀的标题保持无编号。

文件映射：第一份为 `README.md`；后续 `skill`、`program`、`website` 分别为 `README_skill.md`、`README_program.md`、`README_website.md`。

### 5. 生成唯一 LICENSE.md

从选定 LICENSE 资产的副本开始，只替换：

- `[项目名称]`
- `[项目英文名称]`
- `[项目仓库地址]`
- `[作者]`
- `[年份]`
- `[作者邮箱号]`

自定义模板中的 `[填写主要修改内容]` 是固定法律示例，原样保留。不得修改、删除、新增、重排或润色任何其他法律文字、标题、编号、标点、空白段落和免责声明。

### 6. 隐私与安全

最终文件只允许出现用户授权的作者、邮箱、GitHub 地址和必须保留的第三方版权。扫描学号、班级、电话、身份证件、住址、无关姓名、本地绝对路径、API key、令牌、密码、私钥、数据库连接串、带凭据 URL、上传/临时路径、设备名及生成工具来源标签。

不要复述发现的密钥原值，只报告文件位置和风险类型。不得为通过扫描而修改模板固定法律文字。

### 7. 校验

以 UTF-8 保存最终文件，运行：

```powershell
python <skill-dir>/scripts/validate_delivery.py <完成版文件夹> `
  --readme-templates "<例如 program,website>" `
  --license-template "<custom|mit|apache-2.0|gpl-3.0>" `
  --project-name "<项目名称>" `
  --english-name "<项目英文名称>" `
  --current-version "<当前版本号>" `
  --author "<作者名>" `
  --contact "<联系邮箱>" `
  --repository "<GitHub仓库地址>" `
  --generation-date "<YYYY-MM-DD>"
```

自动识别单 README 时也传入最终解析出的规范键。修复全部 `ERROR` 后再打包。脚本不可用时人工执行输出说明中的全部质量门槛，不得声称脚本通过。

### 8. 打包

```powershell
python <skill-dir>/scripts/package_delivery.py <完成版文件夹> `
  --readme-templates "<与校验相同的有序键列表>" `
  --output <项目名>-README-LICENSE-完成版.zip
```

ZIP 只保留完成版根目录、全部选定 README 和唯一 `LICENSE.md`。

## 交付

交付完成版文件夹与 ZIP，并列出：模板选择及主次、输出文件映射、当前与历史版本、项目审阅范围、七份资产哈希状态、提示/无关内容删除、连续编号、所选 LICENSE 全文匹配、隐私和 ZIP 校验、实际运行状态、`generation_date`、版权年份及无法验证项。

不要在交付文件名或正文中加入生成工具来源标签。
