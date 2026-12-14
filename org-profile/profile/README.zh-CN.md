<div align="center">

# CalcBasis

**面向 AI agent 的可信工程计算。**

**[English](https://github.com/CalcBasis) · [简体中文](https://github.com/CalcBasis/.github/blob/main/profile/README.zh-CN.md) · [日本語](https://github.com/CalcBasis/.github/blob/main/profile/README.ja.md) · [한국어](https://github.com/CalcBasis/.github/blob/main/profile/README.ko.md) · [Deutsch](https://github.com/CalcBasis/.github/blob/main/profile/README.de.md) · [Français](https://github.com/CalcBasis/.github/blob/main/profile/README.fr.md) · [Español](https://github.com/CalcBasis/.github/blob/main/profile/README.es.md)**

</div>

> [!NOTE]
> CalcBasis 处于**早期开发阶段**，尚无可用版本；PyPI 和 npm 上的包目前只是名称占位。欢迎 Star 或 Watch 本组织关注进展。

## 我们在做什么

CalcBasis 是一个开源的工程计算引擎，并提供 [MCP](https://modelcontextprotocol.io) 服务，让 AI agent 运行可核查的工程计算，而不是凭记忆套公式。

我们从**机械工程与制造**起步：螺纹紧固件与螺栓连接、焊接、管道。

## 为什么可信

- **强制单位**：每个输入输出都带单位，单位不匹配直接拒绝。
- **适用条件检查**：每种方法都写明适用范围，输入超出范围时给出警告。
- **标注出处**：每个结果都注明所依据的标准或参考方法。
- **验证算例**：每种方法都附带算例，并在 CI 中自动运行。
- **公开勘误**：错误公开记录，写明修复内容和受影响的版本。

## Open core 模式

- 核心引擎采用 **AGPL-3.0** 许可，自托管永久免费。
- 计划提供按调用量计费的云端托管服务。
- 欢迎贡献；贡献者需签署 CLA。

## 链接

- 网站：[calcbasis.com](https://calcbasis.com)
- 主仓库：[CalcBasis/calcbasis](https://github.com/CalcBasis/calcbasis)
- 包（目前为占位）：PyPI 和 npm 上的 `calcbasis`、`calcbasis-mechanical`
