# sub2singbox

将机场订阅中的 VLESS 节点转换为 [sing-box](https://sing-box.sagernet.org/) 可用的出站配置。

## 功能

- 交互式选择支持的订阅提供商
- 自动获取并缓存 Base64 编码的订阅内容（缓存至 `subscription/<提供商>.raw`）
- 按节点标题中的地区信息过滤、分组并去重
- 支持解析 VLESS 节点：
  - VLESS + TCP + Reality（`xtls-rprx-vision`）
  - VLESS + WebSocket + TLS
- 为每个地区生成 `urltest` 出站，并汇总到 `proxy-out` 的 `selector` 出站
- 基于 `templates/config.json` 生成完整的 sing-box 配置文件，输出到 `subscription/<提供商>.json`

## 环境要求

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/)

## 安装

```bash
uv sync
```

## 使用

在项目根目录运行：

```bash
uv run subgen
```

运行后按提示选择提供商编号；首次使用时会要求输入订阅链接，订阅会缓存在 `subscription/` 目录中：

```text
支持的提供商:
1. 良心云(https://良心云.cc/#/dashboard)
请选择提供商编号: 1
请输入良心云提供的订阅链接: https://example.com/subscription
获取订阅中...
获取成功, 已将订阅保存至: subscription\良心云.raw
加载订阅中...
加载成功
解析订阅中...
解析成功, 已将配置写入: subscription\良心云.json
```

生成的 `subscription/<提供商>.json` 是完整的 sing-box 配置，可复制或指定为 sing-box 的配置文件使用。`subscription/` 目录已在 `.gitignore` 中忽略，避免订阅链接和节点信息被提交。

## 项目结构

```text
.
├── pyproject.toml          # 项目配置与依赖
├── templates/
│   └── config.json         # sing-box 配置模板
├── src/subgen/
│   ├── __init__.py         # CLI 入口
│   ├── provider.py         # 订阅获取、过滤与配置生成
│   ├── outbound.py         # 出站模型与节点链接解析
│   └── config.py           # TLS / Reality / Transport 等配置模型
└── subscription/           # 本地订阅缓存与生成结果（已忽略）
```

## 支持的地区与出站标签

目前内置以下地区与出站标签映射：

| 地区 | 出站标签 |
| --- | --- |
| 香港 | `proxy-hk-out` |
| 新加坡 | `proxy-sg-out` |
| 日本 | `proxy-jp-out` |
| 美国 | `proxy-us-out` |
| 英国伦敦 | `proxy-uk-out` |
| 台湾 | `proxy-tw-out` |

聚合后的选择器标签为 `proxy-out`，直连出站标签为 `direct-out`。

## 注意事项

- 目前仅支持 VLESS 协议，后续可扩展其他协议和提供商。
- 节点的地区过滤依赖订阅标题格式，若标题格式不符合 `Provider.pattern` 规则，节点会被忽略。
- 如果订阅中出现未在 `outbound_tag_mapping` 中配置的地区名称，解析可能抛出 `KeyError`，需要补充映射或调整过滤规则。
- 生成的配置模板默认包含 TUN 入站、DNS、路由规则等设置，请根据实际运行环境调整 `templates/config.json`。
- 本项目仅用于学习和个人订阅格式转换，请遵守相关服务提供商的条款与当地法律法规。
