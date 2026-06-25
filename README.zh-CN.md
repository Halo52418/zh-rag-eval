<!-- sync:langtoggle -->
[English](README.md) | **简体中文**

<!-- sync:title -->
# zh-rag-eval

<!-- sync:tagline -->
> 一个小而**可复现**的**中文 RAG** 评测框架与基准。所有数字都由一条命令 `make bench` 生成，并且在笔记本、CI 和 Docker 上复现结果完全一致：**不需要 GPU、不需要 API Key、不需要下载模型。**

<!-- sync:demo -->
## 演示

```console
$ make bench

## zh-rag-eval — tag: accessible
| metric             | value |
| ------------------ | ----- |
| recall@1           | 0.867 |
| recall@3           | 1.000 |
| mrr                | 0.933 |
| answer_hit         | 0.900 |
| faithfulness_proxy | 1.000 |
| cost_per_query_usd | 0.0   |
```

<!-- TODO(维护者)：录制 docs/demo.gif（约 10 秒、`make bench` 的终端录屏），
     再把上面的代码块替换成 ![demo](docs/demo.gif)——首屏之上的动图是 README 最大的转化杠杆。 -->

<!-- sync:badges -->
[![CI](https://github.com/Halo52418/zh-rag-eval/actions/workflows/ci.yml/badge.svg)](https://github.com/Halo52418/zh-rag-eval/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)

<!-- sync:why -->
## 为什么做这个

大多数中文 RAG 项目给了你一条流水线，却没有一套诚实的方式去**度量**它，于是"召回更高""成本更低"这类说法无从验证。`zh-rag-eval` 反其道而行：一条不依赖框架的最小检索流水线，真正的交付物是一个**可复现的基准**——公开的中文 QA 集、脚本化的指标、入库的结果表，以及一条可以重跑整个流程的命令。如果这里有哪个数字是错的，任何人都能在 30 秒内复现并指出来。这正是重点。

<!-- sync:features -->
## 特性

| | |
| --- | --- |
| **天生可复现** | 确定性、核心零依赖。"accessible"档无需 GPU/API/下载，逐字节复现（有测试断言这一点）。 |
| **诚实、可脚本化的指标** | `recall@k`、`MRR`、`answer_hit`、faithfulness 代理、延迟（p50/p95）与每问成本——每个都在 [`docs/how-it-was-measured.md`](docs/how-it-was-measured.md) 中定义。 |
| **从零实现的流水线** | Okapi BM25、句子级分块器、重排器与抽取式回答器——纯 Python，无 LangChain 抽象，完全可跟读。 |
| **中文优先的检索** | 默认零依赖的字符二元组（bigram）分词；可选 `jieba` 词级分词。 |
| **两档配置** | 离线的 *accessible* 档（免费、CI 友好）与可选的 *dense* / *API* 档以获得更强质量。 |
| **内置难负样本** | 干扰性的"概述"段落让基准不会轻易饱和，因此不同配置之间能真正拉开差距。 |

<!-- sync:quickstart -->
## 快速开始（5 分钟内）

```bash
git clone https://github.com/Halo52418/zh-rag-eval
cd zh-rag-eval
pip install -e .          # 核心安装零运行时依赖
make bench                # 或：python -m zh_rag_eval.run
```

换一种配置试试：

```bash
python -m zh_rag_eval.run --rerank overlap --tag rerank-overlap
python -m zh_rag_eval.run --top-k 1 --tag topk1
```

<!-- sync:results -->
## 结果（种子集 `zh_qa`，30 个问题，41 段语料）

用 `make compare` 复现。质量列是确定性的；延迟是墙钟时间、与机器相关（见[测量说明](docs/how-it-was-measured.md)）。

| 配置 | recall@1 | recall@3 | MRR | answer_hit | faithfulness | 每问成本 |
| --- | --- | --- | --- | --- | --- | --- |
| accessible — BM25（bigram）、top-5、抽取式 | 0.867 | 1.000 | 0.933 | 0.900 | 1.000 | $0.00 |
| + overlap 重排器 | **0.900** | 1.000 | **0.950** | 0.900 | 1.000 | $0.00 |
| 仅 top-1 上下文 | 0.867 | 0.867 | 0.867 | 0.867 | 1.000 | $0.00 |

解读：难负样本让约 13% 的问题里黄金文档掉出第 1 名（recall@1 = 0.867），但仍在前 3 名内（recall@3 = 1.000）；一个廉价的 overlap 重排器能挽回一部分差距。faithfulness 为 1.0 是因为抽取式基线直接从检索文本里复制答案——只有在生成式档下它才成为有区分度的指标。

<!-- sync:how-measured -->
## 测量说明

每个指标的定义、数据集、相关性约定、两档模型、用于测延迟的参考硬件，以及生成 `results/results.csv` 的确切命令，都写在 **[docs/how-it-was-measured.md](docs/how-it-was-measured.md)** 里。假设有一位挑剔的读者会来挑你数字的毛病——这份文档就是他用来核对的依据。

<!-- sync:metrics -->
## 指标一览

- **recall@k** —— 黄金文档出现在检索前 k 名内的问题占比（文档级相关性）。
- **MRR** —— 第一个黄金文档的平均倒数排名。
- **answer_hit** —— 黄金答案片段是否作为子串出现在生成答案中（严格、可复现）。
- **faithfulness_proxy** —— 答案中有多少 token 能在检索上下文中找到（一个词法层面的幻觉信号；真正基于模型的评判在 API 档）。
- **latency** —— 每问的 mean / p50 / p95 墙钟时间。
- **cost_per_query_usd** —— 离线档为 0；API 档按 token 用量 × 可配置单价计算。

<!-- sync:design -->
## 设计

```
问题 ──▶ 分块器 ──▶ BM25 检索 ──▶ 重排器 ──▶ 回答器 ──▶ 指标
         (按句)     (Okapi、      (none |     (抽取式 |
                     从零实现)     overlap)    生成式)
```

每个阶段都是 [`src/zh_rag_eval/`](src/zh_rag_eval/) 下一个小而可独立测试的模块。设计决策与取舍记录在 [`DECISIONS.md`](DECISIONS.md)。

<!-- sync:extend -->
## 扩展基准

- **添加问题/段落：** 往 [`data/zh_qa/`](data/zh_qa/) 里放 JSONL（schema 见其 README）。保持每条 `answer` 都是其黄金文档中的逐字片段。
- **用同一语料评测新的问题集：** `python -m zh_rag_eval.run --questions path/to/questions.jsonl`。
- **接入稠密检索或 LLM 回答器：** 安装 `dense` / `api` 额外依赖并替换对应阶段——指标保持不变。

<!-- sync:roadmap -->
## 路线图

- [ ] 稠密向量检索档（`sentence-transformers`），并在难负样本上做 BM25 vs 稠密的对比。
- [ ] API 档中基于模型的 RAGAS 式 faithfulness 评判。
- [ ] 一个更大、由社区贡献、provenance 清晰的中文 QA 集。

<!-- sync:contributing -->
## 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。本仓库以**教学清晰度与基准可信度**优先于功能广度，因此一些扩大范围的 PR 可能会被礼貌地婉拒——请先开 issue 讨论。

<!-- sync:credits -->
## 致谢

本项目重新实现了标准算法（Okapi BM25），并受到既有评测工作的启发（RAGAS 式 faithfulness）。完整署名见 [CREDITS.md](CREDITS.md) 与 [NOTICE](NOTICE)。

<!-- sync:license -->
## 许可证

代码采用 [Apache-2.0](LICENSE) 许可。`data/zh_qa/` 中的种子数据集以 CC0-1.0 发布（见其 README）。
