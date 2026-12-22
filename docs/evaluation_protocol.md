# Evaluation protocol

**Author:** Reese (Reezy) Hudson

## Original experiment

- Model: Qwen/Qwen2.5-1.5B-Instruct; prompted, not fine-tuned.
- Intent task: select six test messages per mapped category (five categories), random state 0. Use training examples for the few-shot prompt. Report overall accuracy and rounded per-category precision, recall, and F1.
- Prompt comparison: full category definitions, reduced category list, and full prompt plus one training example per category. Prompt token counts were recorded only for the full and few-shot versions on the first test message.
- Reasoning task: five GSM8K test problems. Compare final integer extraction and total generated tokens; the heuristic is sensitive to response truncation and irrelevant trailing numbers.
- JSON task: ten responses checked for parsability, exact keys, and enumerated category/urgency. The notebook retained one individual ticket; the remaining aggregate checks cannot be retrospectively audited for semantic accuracy.
- Policy task: four answerable and two unanswerable questions against a fictional bank policy, each with and without explicit abstention instruction.

## Offline extension

The audit verifies recorded metric consistency, rebuilds charts, aggregates reviewed policy outcomes, and applies a stricter ticket validator. Schema validity requires a JSON object with exactly three unique keys, allowed category and urgency, and a nonempty summary. A reference-category check is separate. Fenced JSON may pass a cleaned check but fail raw parsing. Policy outcomes were manually categorized by comparing the saved responses against the fictional policy; they are not outputs of a new language model or an automated factual-grading system.

## Limits

The experiment is small and exploratory. Labels were reduced to five categories, which is not a benchmark on all 77 fine-grained intents. Sample accuracy is not a reliable estimate of general performance; pretraining overlap is unknown. Original output-level checks do not evaluate factual accuracy, summary completeness, or appropriateness of urgency. No real financial policy, client information, external actions, or decision systems were used. All live generation is optional and has not been rerun for this repository package.
