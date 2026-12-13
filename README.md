# 基于RAG的唐诗原文与出处问答系统

TangPoetry-RAG — 南京航空航天大学《大模型原理与技术》2026年秋季学期课程综合实践项目（01-NLP）。

## 项目目标

构建面向唐诗原文、作者、诗名及出处的检索增强生成问答系统，计划支持多粒度混合检索、多轮对话、超过32K tokens的长上下文、引用溯源和不确定性拒答，并开展基线与优化方案的对比实验。

## 当前状态

工程骨架和第一轮数据源审计已完成。当前本地审计记录数：OpenQTS 48,300 条、chinese-poetry B1 57,607 条、B2 43,103 条。以上均为来源记录数，不等同于独立作品数。已完成《江行无题一百首》四来源候选映射试验（400 条来源单元、205 个候选文本簇），尚未裁决历史作者归属。统一数据模型 V1.0 规范与9个 JSON Schema 已合并到 main；V1.0 统一导入程序、Schema 验证器和《江行无题》回归测试正在功能分支开发，尚未在用户本地原始数据上实际运行。全量统一导入、检索索引、模型推理、评估及 Web Demo 尚未完成。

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

第一条命令下载或复核 OpenQTS.zip，并刷新 Zenodo 元数据 sidecar（若本地压缩包已通过校验则不会重复下载）；第二条命令检查压缩包目录和 JSON 样例。完成后再运行 python scripts\\audit_openqts_dataset.py 进行记录质量审计并生成 JSON 和 Markdown 报告。以上脚本均不修改原始压缩包。

原始数据和全量派生数据默认保存在本地，不直接提交到 GitHub。实际诗歌数量、作者数量和字段覆盖率以本地检查结果为准。


## OpenQTS 数据核验进度（V0.3）

本地首次下载及压缩包检查已完成：ZIP 为 15,082,187 bytes，MD5 校验通过；压缩包含 904 个文件、903 个 JSON 文件；主文件 `output/all_poems.json` 报告 48,300 条来源记录，并含作者、统计和900个分卷 JSON 文件。该数字是来源记录数，尚未等同于去重后的独立作品数。

下一步执行：

```bat
python scripts\audit_openqts_dataset.py
```

该脚本将生成完整质量审计报告。详细口径见 [docs/openqts_audit.md](docs/openqts_audit.md)。

当前已确认的原始数据规模是 48,300 条来源记录，不等同于去重后的独立作品数量。审计结果以本地实际运行报告为准。

## 旧版 OpenQTS 导出工具（V0.3，非 V1.0 正式入口）

完成 OpenQTS 数据质量审计后，在项目根目录运行：

```bat
python scripts\build_poetry_corpus.py
```

该脚本仅用于旧版 OpenQTS 单数据源导出，生成旧结构 JSONL、TXT 和重复候选清单。它不符合 V1.0 的 SourceRecord / SourceOccurrence / TextVersion 分层要求，不再作为统一知识库正式构建入口。旧版处理规则见 [docs/corpus_build.md](docs/corpus_build.md)。


## 统一数据模型（V1.0）

统一数据模型规范见 [docs/data_schema.md](docs/data_schema.md)。该规范将 SourceDataset、SourceRecord、SourceOccurrence、TextVersion、WorkCandidate、WorkEntity、AuthorEntity、Evidence 和 RAGDocument 分开建模。

对应的 JSON Schema 位于 `schemas/`。其中 SourceRecord 表示来源数据中的原始顶层记录，SourceOccurrence 表示记录内的诗歌单元或候选文本单元；两者不能默认视为一一对应。算法生成的 WorkCandidate 也不等同于已经核验的历史作品实体 WorkEntity。

V1.0 规范与 Schema 已合并到 main。统一导入程序正在 feature/unified-ingestion-v1 分支实现，需先通过《江行無題一百首》400来源单元回归，再进行小规模冒烟测试和全量导入。JSON Schema 约束数据结构，不替代文献考证和人工审核。


## V1.0 统一导入与验证

统一导入说明见 [docs/data_import_v1.md](docs/data_import_v1.md)。先安装依赖并运行《江行無題一百首》专项回归：

```bat
python -m pip install -r requirements.txt
python scripts\\import_sources_v1.py --jiangxing-regression --out-dir data\\processed\\v1_regression
python scripts\\validate_v1_schema.py --data-dir data\\processed\\v1_regression
```

回归通过后，先运行每个来源最多1000条顶层记录的冒烟测试，再执行全量导入。全量 JSONL 和报告只保存在本地，不提交到 GitHub。
