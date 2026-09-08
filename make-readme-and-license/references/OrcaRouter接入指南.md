# OrcaRouter 接入指南

本项目支持在兼容 OpenAI API 的宿主环境中，将 OrcaRouter 作为**可选模型 Provider** 使用。OrcaRouter 不是运行 `make-readme-and-license` 的强制依赖，用户仍可继续使用原有 Provider。

## 1. 注册或登录 OrcaRouter

建议通过本项目的合作伙伴推荐入口进入：

https://www.orcarouter.ai/ref/ref_60b50ca05f6173c6a780

进入后由用户自行注册或登录 OrcaRouter。

## 2. 创建并保管自己的 API Key

登录 OrcaRouter 控制台后，进入 **API 密钥** 页面创建密钥。

每位用户应使用自己的 API Key。请勿：

- 将 API Key 提交到 GitHub；
- 将 API Key 写入公开配置文件；
- 将 API Key 打包进本 Skill；
- 与其他用户共享 API Key。

建议将密钥保存为环境变量：

```text
ORCAROUTER_API_KEY
```

## 3. 配置 OpenAI-compatible Provider

OrcaRouter API Base URL：

```text
https://api.orcarouter.ai/v1
```

在支持自定义 OpenAI-compatible Provider 的 Codex、Agent 或其他宿主环境中：

1. 新增一个 OrcaRouter Provider；
2. 将 Base URL 设置为 `https://api.orcarouter.ai/v1`；
3. 将 API Key 来源设置为用户自己的 `ORCAROUTER_API_KEY`；
4. 按宿主支持情况选择 OrcaRouter 可用模型；
5. 保存配置并重新启动或重新加载宿主环境。

宿主完成 Provider 配置后，仍按原方式调用本 Skill：

```text
$make-readme-and-license
```

## 4. 使用说明

OrcaRouter 仅负责宿主侧的大模型推理路由，不改变本 Skill 的 README / LICENSE 模板规则、证据校验、隐私扫描、校验和打包流程。

本 Skill 的 `scripts/` 辅助脚本不需要写入 OrcaRouter API Key，也不应硬编码任何用户密钥。

## 5. 推荐关系说明

建议用户通过以下入口注册或登录 OrcaRouter：

https://www.orcarouter.ai/ref/ref_60b50ca05f6173c6a780

本项目维护者可能根据 OrcaRouter 合作伙伴计划，获得由该推荐关系产生的收益。该推荐关系不会改变用户使用本项目时适用的许可证和项目规则。
