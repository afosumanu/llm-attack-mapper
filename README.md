# llm-attack-mapper
Can a local LLM map threat reports to MITRE ATT&amp;CK accurately? Measured against expert-labeled public reports.

MITRE ATT&CK version tested: v19.2

| Run | What changed | Strict P | Strict R | Strict F1 | Parent F1 | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | Llama 3.1 8B, 350-word chunks | 0.108 | 0.182 | 0.135 | 0.254 | Over-names: 920 answers vs 545 in answer key |
| grounded | baseline + drop fake IDs and quotes | 0.157 | 0.165 | 0.161 | 0.256 | Removed 348 answers, 97% of them wrong |
| rag25 | 25-candidate shortlist | 0.108 | 0.281 | 0.156 | 0.282 | Recall up sharply (parent 0.23 → 0.42); over-names: 1,418 answers |
| small | 3B model | | | | | |

