[English](README.md) | [中文](README_CN.md)

# 🌍 Orbiter

**一键多平台内容分发工具** — 一次撰写，通过 AI 优化格式后发布到所有平台。

Orbiter 使用 Claude AI 将你的内容转换为适合每个平台独特风格、受众和格式要求的版本，然后生成封面图并输出可直接发布的版本。

## 功能特性

- 🧠 **AI 智能转换** — Claude 为每个平台的最优风格重写内容
- 🎨 **自动生成封面** — 生成符合各平台尺寸要求的封面图
- 📱 **支持 6 个平台** — 微信公众号、小红书、Twitter/X、知乎、LinkedIn、Reddit
- 👀 **实时预览** — 发布前可在终端和 HTML 中预览
- 🔧 **可配置** — 每个平台可单独设置长度、风格、标签等
- 📦 **结构化输出** — 每个平台版本输出 Markdown + JSON

## 支持的平台

| 平台 | 风格 | 最大长度 | 特性 |
|------|------|---------|------|
| 💬 微信公众号 | 专业、SEO 优化 | 20,000 字符 | HTML 输出、封面、摘要 |
| 📕 小红书 | 吸引人、表情丰富 | 1,000 字符 | 标签、图片建议 |
| 🐦 Twitter/X | 简洁、支持长推文 | 280 字符/条 | 长推文模式、标签 |
| 🔵 知乎 | 分析性强、深入 | 10,000 字符 | Markdown、参考文献 |
| 💼 LinkedIn | 专业、有吸引力 | 3,000 字符 | 标签、开头吸引 |
| 📖 Reddit | 轻松、直接 | 10,000 字符 | Markdown、TL;DR、子版块 |

## 快速开始

### 安装

```bash
# 使用 pipx 安装（推荐）
pipx install https://github.com/Jaxz714/orbiter/archive/main.zip

# 或使用 pip 安装
pip install https://github.com/Jaxz714/orbiter/archive/main.zip
```

### 配置

```bash
# 初始化配置
orbiter init

# 设置 API 密钥
export ANTHROPIC_API_KEY=sk-ant-...
```

### 使用方法

```bash
# 将文章转换为所有平台版本
orbiter distribute --file article.md

# 指定目标平台
orbiter distribute --file article.md -p weixin -p xiaohongshu -p twitter

# 覆盖标题
orbiter distribute --file article.md --title "我的好文章"

# 跳过封面生成
orbiter distribute --file article.md --no-covers

# HTML 预览
orbiter distribute --file article.md --preview-format html

# 列出支持的平台
orbiter platforms

# 启用/禁用平台
orbiter enable xiaohongshu
orbiter enable reddit --disabled

# 检查配置
orbiter doctor
```

## 架构

```
                    ┌──────────────┐
                    │  Input File  │
                    │  (Markdown)  │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   Pipeline   │
                    │  (Orchestr.) │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
     ┌────────▼──┐  ┌──────▼──┐  ┌─────▼─────┐
     │   AI      │  │ Adapters │  │  Cover    │
     │ Transform │  │ (6×)    │  │ Generator │
     │ (Claude)  │  │         │  │  (Pillow) │
     └────────┬──┘  └────┬────┘  └─────┬─────┘
              │          │             │
              └──────────┼─────────────┘
                         │
                  ┌──────▼───────┐
                  │   Output     │
                  │ • Preview    │
                  │ • MD + JSON  │
                  │ • Covers     │
                  └──────────────┘
```

## 示例：输入 → 输出

### 输入 (article.md)
```markdown
# How AI Agents Are Changing Software Development

AI agents like Claude Code and Cursor are transforming how developers write software...
```

### 小红书输出
```
🔥 程序员必看！AI Agent 正在改变写代码的方式

姐妹们！最近发现了一个超厉害的东西❗
就是 AI Agent 写代码 💻

它到底能干嘛？👇
✅ 自动写代码，还能帮你改bug
✅ 一行命令搞定整个项目
✅ 不会写代码也能做开发

你们觉得AI会取代程序员吗？评论区聊聊~

#AI编程 #程序员 #科技 #效率工具 #Claude
```

### Twitter/X 输出
```
🧵 AI Agents are quietly revolutionizing software development.

Here's what I've learned using Claude Code daily for 3 months:

1/ It's not just autocomplete anymore...
```

## 环境变量

| 变量 | 说明 |
|------|------|
| `ANTHROPIC_API_KEY` | Anthropic API 密钥（必填） |

## 许可证

MIT
