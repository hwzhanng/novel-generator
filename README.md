# Novel Generator / 小说生成器

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/Gemini-API-8E75B2)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A Streamlit-based long-form Chinese novel generator. It supports ideation, outlining, chapter drafting, context summarization, cover generation, and project-based storage for multi-chapter fiction.

一个基于 Streamlit 的中文长篇小说生成器，支持创意发散、大纲生成、章节写作、上下文摘要、封面生成与项目化存档。

## What It Does / 功能

- Brainstorming: turn a seed idea into a stronger premise and story direction.
- Outline builder: create multi-volume or multi-arc outlines.
- Chapter writer: draft chapter text while keeping context continuity.
- Context manager: summarize previous chapters to reduce prompt bloat.
- Cover helper: generate a cover image for a novel project.
- Project archive: stores generated novels under `projects/`.

- 创意发散：把一句想法扩展成更完整的故事方向。
- 大纲生成：支持多卷、多阶段剧情规划。
- 章节写作：连续生成章节正文并尽量保持上下文一致。
- 上下文管理：压缩历史章节，降低长篇写作的上下文压力。
- 封面辅助：为小说项目生成封面图。
- 项目归档：生成内容保存在 `projects/` 下。

## Included Example Novels / 已包含小说样例

This open-source release includes the generated novel projects in `projects/` because the author explicitly chose to publish them with the tool. Archive files and logs were excluded.

本开源版本保留了 `projects/` 中的小说正文与项目元数据，因为作者明确允许小说内容一起开源。压缩包和运行日志已排除。

## Quick Start / 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy apikey.example.txt apikey.txt
streamlit run app.py
```

Put one Google AI Studio API key per line in `apikey.txt`, or set `GOOGLE_API_KEY` in your environment.

在 `apikey.txt` 中每行放一个 Google AI Studio API key，或设置环境变量 `GOOGLE_API_KEY`。

## Project Layout / 目录结构

```text
.
├── app.py                  # Streamlit UI / Web 界面
├── main.py                 # CLI-style pipeline entry / 命令行入口
├── config.py               # Model and API client config / 模型与 API 配置
├── prompts.py              # Prompt templates / 提示词模板
├── modules/
│   ├── brainstorm.py       # Idea expansion / 创意发散
│   ├── outliner.py         # Outline generation / 大纲生成
│   ├── writer.py           # Chapter writing / 章节写作
│   ├── context_manager.py  # Summary memory / 摘要记忆
│   └── illustrator.py      # Cover image generation / 封面生成
└── projects/               # Published generated novels / 已开源小说项目
```

## Security / 安全说明

- `apikey.txt` is ignored by Git.
- Real API keys, logs, caches, and virtual environments are excluded.
- The open-source version reads only local untracked keys or environment variables, not parent-directory shared key files.

- `apikey.txt` 已被 Git 忽略。
- 真实 API key、日志、缓存、虚拟环境不会提交。
- 开源版只读取本仓库本地未跟踪密钥或环境变量，不读取父目录共享密钥文件。

## License / 开源协议

MIT License. See [LICENSE](LICENSE).
