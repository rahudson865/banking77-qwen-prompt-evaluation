# BANKING77 — Qwen Prompt Engineering and Output Evaluation

**Author:** Reese (Reezy) Hudson  
**Tools:** Python, Hugging Face Transformers, Qwen2.5, JSON, pandas, scikit-learn, Matplotlib

## Project overview

This project evaluates how prompt design influences the quality and reliability of language-model output in a simulated banking customer-support environment. It compares different levels of instruction and contextual detail, examines the cost of providing examples, evaluates structured support-ticket responses, and investigates whether an explicit abstention instruction helps an assistant avoid unsupported policy answers.

The original study was completed as undergraduate Applied AI coursework at the University of Tennessee, Knoxville. The repository preserves the recorded model results and adds a reproducible offline audit that separates output formatting, classification accuracy, and policy grounding. No real financial services or customer accounts are accessed.

## Model and datasets

- **Language model:** [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).
- **Intent classification:** [BANKING77](https://huggingface.co/datasets/legacy-datasets/banking77), an English-language banking support intent dataset. The original notebook mapped ten fine-grained intents into five categories, sampling six messages per category from both the training and test splits (30 in each).
- **Numerical reasoning:** [GSM8K](https://huggingface.co/datasets/openai/gsm8k), with five randomly selected test problems.
- **Policy grounding:** six instructor-provided questions based on a fictional Northside Bank policy, including two whose answers are not specified in that policy.

| Category | Included intent types |
|---|---|
| card_problem | Card not working; lost or stolen card |
| transfer | Pending transfer; failed transfer |
| top_up | Failed top-up; pending top-up |
| pin_and_identity | Blocked PIN; identity verification |
| fees | Transfer fee; card payment fee |

The original language model was not fine-tuned. Its behavior was evaluated using different prompts and the sampled test cases. Few-shot demonstration messages were drawn from the training split.

## Recorded findings

### 1. Prompt completeness and few-shot classification

| Prompt strategy | Correct out of 30 | Accuracy | Tokens for first test message |
|---|---:|---:|---:|
| Full instruction with category definitions | 29 | 96.7% | 127 |
| Reduced instruction without definitions | 26 | 86.7% | Not recorded |
| Full instruction with five examples | 28 | 93.3% | 276 |

![Recorded BANKING77 prompt accuracy](figures/intent_accuracy.png)

The full instruction prompt achieved the best observed classification accuracy. The reduced prompt produced three additional errors, including confusion between fees, transfers, card problems, and top-ups. The few-shot prompt used more than twice as many tokens for the representative message but did not improve the observed accuracy.

These findings describe a single small, balanced sample. They do not establish statistically significant superiority, full BANKING77 performance, or generalized production reliability.

### 2. Numerical reasoning and response length

| Method | Correct out of 5 | Total reply tokens |
|---|---:|---:|
| Zero-shot step-by-step instruction | 2 | 1,313 |
| Few-shot worked example | 1 | 1,369 |

![Recorded reasoning accuracy and token counts](figures/math_tradeoff.png)

Adding an example did not improve the recorded math result. The final-number heuristic can be unreliable for incomplete responses; in the saved example, the few-shot reply stopped mid-equation at the generation token limit. The final-integer extraction heuristic is not a full verification of mathematical reasoning.

### 3. Structured support tickets

The original prompt required responses in JSON with exactly three fields:

```json
{
  "category": "transfer",
  "summary": "Customer reports a delayed bank transfer.",
  "urgency": "medium"
}
```

Ten out of ten ticket replies passed all four recorded checks: JSON parsing, parsing after optional cleanup, expected keys, and allowed category and urgency values. However, these checks assessed formatting, not correctness.

The saved notebook also contains an illustrative ticket about a lost card that is assigned to `pin_and_identity` rather than the expected `card_problem`. The new audit confirms that this example passes the schema check but fails the category-reference check. The original archive did not retain all ten individual ticket responses, so it is not possible to retrospectively compute a ten-ticket semantic accuracy score.

### 4. Policy-grounded responses

The fictional policy exercise compared prompts with and without an explicit instruction to abstain when a question could not be answered.

| Outcome | Rule off | Rule on |
|---|---:|---:|
| Correct answer to an answerable question | 3 | 3 |
| Incorrect answer to an answerable question | 1 | 1 |
| Acknowledged missing information without exact abstention format | 1 | 0 |
| Explicit abstention | 0 | 1 |
| Unsupported policy claim | 1 | 1 |

These counts are derived from a manual review of the saved responses and the fictional policy, not automatic factual grading. Both prompts incorrectly answered a replacement-card question because they overlooked the stated stolen-card exception. The abstention instruction improved the handling of one missing-policy question but did not prevent an unsupported answer about another. The explicit abstention reply included ending punctuation; the review treats it as a semantic abstention, not as an exact string match.

The result illustrates why valid JSON and fluent answers do not guarantee factual correctness or policy compliance.

## Reproducible offline audit

The default workflow uses the recorded benchmark data and does not download a model. It checks consistency of recorded counts, produces summary charts, aggregates the manually coded policy outcomes, and validates saved or supplied ticket responses using stricter JSON checks.

Use Python 3.11–3.13:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python audit.py
```

Run the validation tests:

```bash
python -m unittest discover -s tests
```

You can also test new JSONL responses without running the language model:

```bash
python audit.py --tickets my_responses.jsonl
```

Each JSONL record contains an `id`, a model `response` string, and an optional `expected_category`. The validator rejects malformed JSON, duplicate keys, extra or missing fields, invalid enum values, and empty summaries. It separately records whether the category matches the supplied reference.

## Optional live reproduction

The original notebook in `notebooks/` contains the complete prompts and inference workflow. Open it in a GPU-enabled Colab environment to regenerate the original experiments. The notebook's setup and device detection have been updated to make CUDA optional, but CPU inference is likely to be slow. The model, datasets, and optional deep-learning dependencies are downloaded only when the notebook is run. The optional `requirements-live.txt` lists the packages for a compatible local notebook environment.

The offline audit and live benchmark are distinct: the offline script evaluates archived results and ticket structure without generating new LLM responses. It does not claim to have rerun the language model.

## Business application and limitations

This proof of concept demonstrates how prompt design, structured output validation, uncertainty handling, and evaluation can support customer-service automation research. Reliable deployment would additionally require larger independent test samples, human review of classifications and summaries, robust grounding and policy versioning, adversarial testing, privacy controls, and a safe escalation path.

The experiments use public benchmark samples and a fictional policy. They are not a deployed banking assistant, and the fictional fee answers should not be used as actual financial guidance.

## Repository structure

| Path | Content |
|---|---|
| `notebooks/qwen_prompt_engineering.ipynb` | Original coursework prompts and recorded results |
| `records/` | Original numerical metrics, recorded ticket example, and reviewed policy answers |
| `figures/` | Charts reconstructed from recorded metrics |
| `audit.py` | Offline evaluation and strict ticket validator |
| `docs/evaluation_protocol.md` | Data, evaluation, and limitations |
| `tests/` | JSON and semantic-label validation tests |
| `requirements.txt` | Lightweight offline dependencies |
| `requirements-live.txt` | Optional full-model dependencies |
| `results/` | Generated audit files, excluded from Git |

## References

- [Qwen2.5-1.5B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)
- Casanueva et al. (2020). [Efficient Intent Detection with Dual Sentence Encoders](https://arxiv.org/abs/2003.04807).
- Cobbe et al. (2021). [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168).
- Wei et al. (2022). [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903).
- Original lab objectives, instructor guidance, and the author's AI-assistance acknowledgments are retained in the notebook.

The repository does not distribute model weights or full datasets. Saved training-message listings and obsolete widget outputs were removed from the archived notebook.
