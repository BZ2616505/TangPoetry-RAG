# 基于RAG的唐诗原文与出处问答系统

TangPoetry-RAG — 南京航空航天大学《大模型原理与技术》2026年秋季学期课程综合实践项目（01-NLP）。

## 项目目标

构建面向唐诗原文、作者、诗名及出处的检索增强生成问答系统，计划支持多粒度混合检索、多轮对话、超过32K tokens的长上下文、引用溯源和不确定性拒答，并开展基线与优化方案的对比实验。

## 当前状态

工程骨架已建立；OpenQTS 原始压缩包已由用户在本地下载并通过校验，初步检查发现主文件含 48,300 条来源记录。当前正在进行数据质量审计，尚未生成标准化 JSONL/TXT 知识库，尚未实现检索、模型推理及评估功能；当前不提供可运行的 Demo。

## 课程要求

- 至少5000条领域文档或QA对，完成清洗、分块与向量索引建设。
- 使用开源大语言模型；微调可选。
- 实际验证多轮对话、长上下文、引用和拒答能力。
- 使用准确率、引用F1、幻觉率等指标评估并比较基线与优化版本。
- 提供可复现脚本、运行说明、实验报告与Web Demo。

## 课程仓库

- [课程要求](https://github.com/CAI-testbooks/LLM-Course/tree/main/LLM-Course-Assignments-2026/01-NLP)
- [课程Fork](https://github.com/BZ2616505/LLM-Course)

## 数据与许可

拟评估 OpenQTS 和 chinese-poetry 等公开数据源。正式导入前记录来源、版本、许可及质量统计。第三方数据遵循其原始许可证。未核验的出处、卷次与异文不得填造。当前尚未确定本仓库自有代码许可证。

## 复现说明

环境依赖和运行命令将在实际开发及测试后补充。禁止将账号密码、API密钥、模型权重或大型生成索引直接提交到Git仓库。


## 数据准备（V0.2）

当前确定的主数据源为 OpenQTS，辅助交叉核验数据源为 chinese-poetry。数据来源、版本差异和许可说明见 [docs/dataset_sources.md](docs/dataset_sources.md)，统一字段标准见 [docs/data_schema.md](docs/data_schema.md)。

在项目根目录运行（Python 3.10+，仅使用标准库）：

```bat
python scripts\download_openqts.py
python scripts\inspect_openqts_archive.py
```

第一条命令下载或复核 OpenQTS.zip，并刷新 Zenodo 元数据 sidecar（若本地压缩包已通过校验则不会重复下载）；第二条命令检查压缩包目录和 JSON 样例；第三条命令进行记录质量审计，生成 JSON 和 Markdown 报告。以上脚本均不修改原始压缩包。

原始数据和全量派生数据默认保存在本地，不直接提交到 GitHub。实际诗歌数量、作者数量和字段覆盖率以本地检查结果为准。


## OpenQTS 数据核验进度（V0.3）

本地首次下载及压缩包检查已完成：ZIP 为 15,082,187 bytes，MD5 校验通过；压缩包含 904 个文件、903 个 JSON 文件；主文件 `output/all_poems.json` 报告 48,300 条来源记录，并含作者、统计和900个分卷 JSON 文件。该数字是来源记录数，尚未等同于去重后的独立作品数。

下一步执行：

```bat
python scripts\audit_openqts_dataset.py
```

该脚本将生成完整质量审计报告。详细口径见 [docs/openqts_audit.md](docs/openqts_audit.md)。

当前已确认的原始数据规模是 48,300 条来源记录，不等同于去重后的独立作品数量。审计结果以本地实际运行报告为准。

## 标准化知识库生成（V0.3）

完成 OpenQTS 数据质量审计后，在项目根目录运行：

```bat
python scripts\build_poetry_corpus.py
```

程序生成 JSONL 主数据、每条来源记录一个 TXT 文件，以及重复候选复核清单和构建报告。全量数据仅保存在本地，不提交到公开仓库。处理规则见 [docs/corpus_build.md](docs/corpus_build.md)。
