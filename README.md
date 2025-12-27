<div align="center">

## SPAN: Benchmarking and Improving Cross-Calendar Temporal Reasoning of Large Language Models

Zhongjian Miao<sup>1</sup>, Hao Fu<sup>1</sup>, Chen Wei<sup>1</sup>
<br>

<sup>1</sup>Li Auto Inc.

[![AAAI 2026](https://img.shields.io/badge/AAAI-2026-b31b1b.svg?style=flat-square)](link-to-aaai-paper)
[![arXiv](https://img.shields.io/badge/arXiv-TBA-b31b1b.svg?style=flat-square)](https://arxiv.org/abs/2511.09993)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
</div>

---

<p align="center">
  <img src="img/span_evaluation_protocol.png" width="95%" alt="SPAN Overview" />
</p>

## 📢 News
* **[2025-12]** 🚀 Official release of the source code and benchmark datasets.
* **[2025-10]** 🎉 **SPAN** has been accepted for presentation at **AAAI 2026**.

## 🚀 Key Features
- **Pioneering Benchmark**: The first to specifically target cross-calendar temporal reasoning for LLMs across multiple calendar systems.
- **Time-variant Evaluation Protocol**: We propose a dynamic, template-driven protocol ensuring contamination-free, time-robust evaluation.
- **Extensive Experiments**: Comprehensive evaluations demonstrate significant performance gaps and establish a new research baseline.

## 🛠️ Usage

### 1. Installation

- **Clone the repository**  
```bash
git clone https://github.com/miaozhongjian/span.git
```
- **Install dependencies**
```bash
cd SPAN

python3 -m venv span
source span/bin/activate

pip3 install -r requirements.txt
```

### 2. Evaluation
Run the evaluation script `main.py`.

> **Note**: Before running, you need to customize your model call function in `baseline.py`, which accepts a list of OpenAI chat-format messages as input and returns a string response. Then, register your custom function in the `model_function_map` in `main.py` to enable evaluation with your model.
```bash
system_date_list=(
    "1960-07-01" "1965-07-01" "1970-07-01" 
    "1975-07-01" "1980-07-01" "1985-07-01" 
    "1990-07-01" "1995-07-01" "2000-07-01" 
    "2005-07-01" "2010-07-01" "2015-07-01" 
    "2020-07-01" "2025-07-01" "2030-07-01" 
    "2035-07-01" "2040-07-01" "2045-07-01" 
    "2050-07-01" "2055-07-01" "2060-07-01"
)

gen_model="YOUR_MODEL_NAME"
eval_model="YOUR_MODEL_NAME"

for system_date in ${system_date_list[@]}; do

    python main.py \
        --gen_model $gen_model \
        --eval_model $eval_model \
        --system_date $system_date \
        --day_range_list "1,2,3,4,5,6,7,8,9,10" \
        --week_range_list "1,2,3,4,5,6,7,8,9,10" \
        --year_range_list "1,2,3,4,5" \
        --save_path ./$system_date \
        --bsz 10

done
```
#### Parameters

- `--gen_model`: Model for response generation
- `--eval_model`: Model for evaluation
- `--system_date`: System date for temporal context (default: 2025-7-1)
- `--day_range_list`: Day offset ranges for evaluation (comma-separated)
- `--week_range_list`: Week offset ranges for evaluation (comma-separated)
- `--year_range_list`: Year offset ranges for evaluation (comma-separated)
- `--bsz`: Batch size for processing (default: 10)

## 📝 Citation
If you find this repo useful, please cite our work:
```bibtex
@inproceedings{miao2026span,
  title     = {SPAN: Benchmarking and Improving Cross-Calendar Temporal Reasoning of Large Language Models},
  author    = {Zhongjian Miao and Hao Fu and Wei Chen},
  booktitle = {Proceedings of AAAI},
  year      = {2026}
}

```
