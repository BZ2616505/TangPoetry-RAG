# 唐诗知识库统一数据标准（草案 V0.2）

## 1. 设计原则

1. 原始数据不可覆盖：保留来源文件、原始字形、原始行序和原始字段。
2. 来源可追溯：每条诗歌记录必须知道来自哪个数据集、哪个版本、哪个原始记录。
3. 原文与检索文本分离：繁简转换、标点归一化和空白清理只能生成派生字段。
4. 不推断出处：没有来源依据的卷次、典籍、作者和网页链接必须留空或标记待核验。
5. 一条来源记录对应一条主记录：组诗分篇、联句和同名作品不得被简单合并。
6. 先结构化存储，再生成 TXT 和检索 Chunk。JSONL 是规范化主数据交换格式；TXT 是便于阅读和检查的导出格式。
7. 评估测试集与知识库数据分离，避免将测试问答答案混入检索索引而造成数据泄漏。

## 2. 主记录格式：poems.jsonl

每行一个 JSON 对象。推荐字段如下：

| 字段 | 类型 | 必需 | 说明 |
|---|---|---:|---|
| schema_version | string | 是 | 本项目数据结构版本 |
| poem_id | string | 是 | 本项目稳定唯一 ID |
| source_dataset | string | 是 | 如 OpenQTS |
| source_dataset_version | string | 是 | DOI、发布版本或 Git commit |
| source_record_id | string | 是 | 来源数据集原始 UID/ID |
| title | string | 是 | 来源记录中的原始题名 |
| author_canonical | string/null | 否 | 规范作者名，按来源字段保存 |
| author_recorded | string/null | 否 | 原始记录显示的作者名 |
| author_metadata | object | 否 | 作者扩展元数据及字段来源 |
| collection | string/null | 否 | 如《全唐诗》，有依据才填写 |
| volume | integer/null | 否 | 来源记录中的卷次 |
| poem_lines_original | array[string] | 是 | 原始诗句数组，保持顺序和字形 |
| poem_text_original | string | 是 | 原始诗句以换行连接，不改写 |
| poem_text_simplified | string/null | 否 | 由原文转换得到的简体派生文本 |
| retrieval_text | string/null | 否 | 为检索生成的规范化文本，不作展示原文 |
| part_index | integer/null | 否 | 组诗分篇序号 |
| total_parts | integer/null | 否 | 组诗总篇数 |
| preface | string/null | 否 | 来源中的序文 |
| notes | array | 否 | 来源中的注释 |
| variants | array | 否 | 来源中记录的异文 |
| source_work | string/null | 否 | 原始底本/典籍名称 |
| source_locator | object | 否 | 卷次、篇目等定位信息 |
| source_url | string/null | 否 | 仅填写实际核验过的具体来源链接 |
| source_license | string/null | 是 | 来源数据许可标识 |
| validation_status | string | 是 | pending / checked / disputed |
| validation_notes | array[string] | 否 | 质量检查说明 |

### ID 规则

OpenQTS 记录优先使用：

- poem_id：openqts:<原始 uid>
- source_record_id：原始 uid
- source_dataset_version：zenodo:10.5281/zenodo.21333337

辅助来源记录可使用：

- poem_id：chinese-poetry:<稳定文件路径>:<来源记录 ID>

若来源没有稳定 ID，先由导入脚本生成可复现的内部 ID，并记录生成规则。不得仅以题名作为唯一 ID。不同来源的记录先分别保留，后续建立 crosswalk，不自动覆盖。

## 3. JSONL 示例（字段示意，非已导入的真实记录）

```json
{
  "schema_version": "0.2",
  "poem_id": "openqts:QTS_001_003_01",
  "source_dataset": "OpenQTS",
  "source_dataset_version": "zenodo:10.5281/zenodo.21333337",
  "source_record_id": "QTS_001_003_01",
  "title": "示例题名",
  "author_canonical": "示例作者",
  "author_recorded": "示例作者",
  "author_metadata": {},
  "collection": "全唐诗",
  "volume": 1,
  "poem_lines_original": ["原始诗句一", "原始诗句二"],
  "poem_text_original": "原始诗句一\n原始诗句二",
  "poem_text_simplified": null,
  "retrieval_text": null,
  "part_index": null,
  "total_parts": null,
  "preface": null,
  "notes": [],
  "variants": [],
  "source_work": "中国维基文库《全唐诗》",
  "source_locator": {"collection": "全唐诗", "volume": 1},
  "source_url": null,
  "source_license": "CC BY-SA 4.0",
  "validation_status": "pending",
  "validation_notes": []
}
```

## 4. TXT 导出规范

每条主记录导出一个 UTF-8 TXT 文件。推荐文件名：

`<source_uid>__<作者>__<题名>.txt`

例如：

`QTS_001_003_01__李世民__帝京篇十首-其一.txt`

文件名中的斜杠、冒号、问号、星号等非法字符必须替换；若仍有重名，以 UID 保证唯一。

TXT 内容建议包含：

1. 记录 ID、来源数据集及版本；
2. 诗名、作者原始记录、卷次；
3. 原始诗句（原样保留）；
4. 简体检索文本（如生成，明确标注为派生文本）；
5. 序、注、异文（如来源有提供）；
6. 来源定位、核验状态和许可说明。

TXT 是便于人工阅读、抽查和展示的派生文件，不是主数据。所有程序处理以 JSONL 主记录为准。

## 5. Chunk 数据单独保存

不要把 Chunk 直接写回原始诗歌记录。后续另行生成 chunks.jsonl，至少包含：

- chunk_id
- poem_id（必须能回溯主记录）
- chunk_level（poem / couplet / line / metadata）
- chunk_text
- line_start
- line_end
- source_dataset
- source_record_id
- title
- author_canonical
- collection
- volume

对于不规则古体诗、长篇诗和组诗，不得一律按固定两行切分。分块策略应保留原始行序，并在实验中比较整诗、联级和句级粒度。

## 6. 数据质量校验

导入阶段至少统计：

- 总记录数、唯一 poem_id 数、唯一 source_record_id 数；
- 空题名、空作者、空正文数量；
- 空行、异常字符、重复 UID；
- 完全重复正文和疑似重复正文；
- 卷次范围及缺失卷次；
- 组诗记录数及 part_index/total_parts 异常；
- 异文、序文、注释字段覆盖率；
- 原文与简体派生文本的记录对应率。

不得仅凭相同题名或作者判定重复；同名诗、组诗分篇、异文版本均应保留待核验。

## 7. 数据划分原则

- 全量知识库用于检索。
- 测试问题及标准答案单独存放于 data/benchmark。
- 若构造问答测试集，按问题类型分层，并保留人工核验记录。
- 训练、开发、测试划分应按诗歌 ID 或作品组进行，避免同一首诗的不同分块同时泄漏到不同集合。
- 课程要求的 5000 条领域文档数量，以清洗后有效、唯一且可追溯的诗歌记录数报告；实际是否达到要求，以运行统计为准。
