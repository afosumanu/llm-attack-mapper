# LLM → MITRE ATT&CK Mapper
 
**Question:** Can a free, local large language model (LLM) map public threat reports to MITRE ATT&CK techniques accurately?
 
**Answer:** Not a small one. On 20 CISA cybersecurity advisories (530 expert-labeled techniques), the best setup (Llama 3.1 8B plus a grounding filter) reached a **strict F1 of 0.163**: about 1 in 6 techniques it named was correct, and it found about 1 in 6 of the real ones. Two fixes each helped in a different way. A **grounding filter raised precision 45%**, and a **candidate shortlist (RAG) raised recall 55%**. Combining them made results worse, not better.
 
Everything runs locally on a laptop with Ollama. No data leaves the machine, and the project costs $0.
 
**Scope:** this tests small (3–8B) models that anyone can run on a laptop, not the large cloud models (such as Claude or GPT) that many companies use. Those are far larger and likely more accurate. Measuring that gap is the planned next step.
 
---
 
## Results
 
| Run | What changed | Strict P | Strict R | Strict F1 | Parent F1 | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| grounded | baseline + drop fake IDs and unfound quotes | 0.157 | 0.170 | **0.163** | 0.261 | Best overall; filter removed 348 answers, 97% of them wrong |
| rag25 | 25-candidate shortlist | 0.108 | 0.289 | 0.157 | 0.285 | Highest strict recall; over-names (1,418 answers vs 530 in key) |
| chunk200_grounded | 200-word chunks + filter | 0.135 | 0.181 | 0.155 | 0.264 | Filter helps consistently |
| rag10 | 10-candidate shortlist | 0.113 | 0.215 | 0.148 | 0.281 | Fewer answers than rag25, lower recall |
| rag50 | 50-candidate shortlist | 0.102 | 0.268 | 0.148 | **0.294** | Best parent F1 |
| rag10_grounded | rag10 + filter | 0.117 | 0.187 | 0.144 | 0.269 | |
| rag25_grounded | rag25 + filter | 0.104 | 0.225 | 0.142 | 0.266 | Shortlist + filter don't stack: filter removed correct answers |
| baseline | Llama 3.1 8B, 350-word chunks | 0.108 | 0.187 | 0.137 | 0.258 | Starting point |
| rag50_grounded | rag50 + filter | 0.099 | 0.219 | 0.136 | 0.279 | |
| chunk200 | 200-word chunks | 0.095 | 0.196 | 0.128 | 0.273 | More answers, no gain |
| qwen7b | Qwen 2.5 7B instead of Llama | 0.114 | 0.134 | 0.123 | 0.258 | More cautious, lower recall |
| qwen7b_grounded | qwen7b + filter | 0.174 | 0.077 | 0.107 | 0.207 | Highest precision (parent P 0.476); filter cuts Qwen's paraphrased quotes |
| chunk600_grounded | 600-word chunks + filter | 0.119 | 0.091 | 0.103 | 0.140 | |
| chunk600 | 600-word chunks | 0.089 | 0.102 | 0.095 | 0.156 | Long chunks hurt badly |
| small_grounded | small + filter | 0.128 | 0.053 | 0.075 | 0.135 | Filter removed 490 answers, 98% of them wrong |
| small | Llama 3.2 3B | 0.052 | 0.070 | 0.060 | 0.147 | 3B too small; 7–8B is the practical floor |
 
*Scored against 20 CISA advisories (530 Enterprise techniques). P = precision (share of the model's answers that were right), R = recall (share of real techniques it found). Strict = exact technique ID; Parent = right technique family (T1059.001 and T1059.003 both count as T1059). Scores are totals across all 20 reports.*
 
---
 
## Key findings
 
1. **A simple grounding check is the best single fix.** Requiring every answer to use a real ATT&CK ID and quote text that actually appears in the report raised strict precision from 0.108 to 0.157. Of the 348 answers it removed, 97% were wrong. For Llama models of both sizes, a made-up quote reliably signaled a wrong answer.
 
2. **Showing the model real candidates raises recall, but it over-picks.** Giving the model the 25 ATT&CK techniques most similar to each passage raised strict recall from 0.187 to 0.289 and parent recall from 0.238 to 0.430. It then named 1,418 techniques against 530 real ones.
 
3. **The two fixes don't stack.** Filtering the shortlist runs lowered their F1 every time (rag25: 0.157 → 0.142). With a shortlist, the model paraphrases evidence more often, so correct answers fail the exact-quote check.
 
4. **Chunk size matters.** At 350 words, the model did best. At 600 words, it skimmed (strict F1 0.095). At 200 words, it produced more answers without more correct ones.
 
5. **Model size has a floor.** The 3B model scored less than half of the 8B (strict F1 0.060 vs 0.137). Qwen 2.5 7B was more cautious than Llama: it gave fewer answers, and after filtering nearly half were in the right technique family (parent precision 0.476), but it found very few techniques.
 
6. **Bottom line for a CTI team:** a small, free local model can help an analyst by flagging candidate passages with supporting quotes, but every tag needs human review. It cannot replace manual ATT&CK mapping.
 
---
 
## Where it works and where it fails
 
| Best report: AA24-038A (Volt Typhoon) | Worst report: AA26-237A ([title from reports.csv]) |
| --- | --- |
| ![AA24-038A heatmap](docs/navigator_aa24-038a.svg) | ![AA26-237A heatmap](docs/navigator_aa26-237a.svg) |
| Strict F1 0.288: found 20 of 66 techniques | Strict F1 0.051: found 2 of 25 techniques, with 52 wrong answers |
 
Best and worst are ranked within the `grounded` run, among reports whose answer key holds at least 10 techniques.
 
Green = found by both the model and CISA · Orange = model only · Gray = in CISA's list, missed by the model. Heatmaps are from the `grounded` run, built with [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/).
 
### How it fails: three patterns
 
- **Counting instead of reading.** On one ICS-focused advisory, the model returned T1216, T1218, T1219, T1220, T1221 and T1222, consecutive IDs half-remembered rather than read from the text. These passed the grounding filter because the quotes were real. The filter checks that a quote *exists*, not that it *matches* the technique.
- **Falling back on common techniques.** With little to go on, the model defaults to frequent techniques such as command shells (T1059) and phishing (T1566), whatever the report says.
- **Mismatched ID, name and evidence.** Example: `T1059.001` (PowerShell), labeled "Command and Control Server Infrastructure," for a sentence about external remote services (actually T1133).
 
---
 
## Method
 
- **Test set:** 20 public CISA cybersecurity advisories (2023–2026), listed in [`reports.csv`](reports.csv). Ransomware, state-actor and other advisories.
- **Answer key:** each advisory's own MITRE ATT&CK tables, typed by hand into [`data/gold/`](data/gold/). Keys are Enterprise-only. 15 ATT&CK for ICS techniques were set aside in [`data/gold_ics/`](data/gold_ics/), because the pipeline maps to the Enterprise matrix only.
- **No answer leakage:** before the model sees a report, the text is cut at the ATT&CK tables, and every technique ID (`T1566`) and tactic ID (`TA0001`) is deleted from the body.
- **Model setup:** Ollama on a MacBook Air, temperature 0, forced JSON output (technique ID, name and a supporting quote). Reports are split into 350-word chunks. Output is capped at 12 techniques and 1,024 tokens per chunk, with a 3-minute timeout, to stop repetition loops.
- **Candidate shortlist (RAG):** technique descriptions are embedded with `nomic-embed-text`. For each chunk, the top-k most similar techniques are added to the prompt.
- **Grounding filter:** keeps only answers whose ID exists in ATT&CK and whose quote appears in the chunk.
- **Scoring:** precision, recall and F1, summed across all reports, at strict (exact ID) and parent (technique family) level.
- **Versions:** MITRE ATT&CK Enterprise v[XX]; models `llama3.1:8b`, `llama3.2:3b`, `qwen2.5:7b`.
 
---
 
## Limitations
 
- **Small models only.** Large cloud models (Claude, GPT and others) weren't tested and would likely score higher. These results describe what a free, local model can do, not AI in general.
- **CISA's tables aren't exhaustive.** Some "wrong" answers describe real behavior CISA didn't list, so strict precision understates the model somewhat.
- **Small test set.** 20 reports and one annotator; the answer keys were typed by hand.
- **The exact-match quote check is strict.** It throws out correct answers with paraphrased evidence, which affects some models (Qwen) more than others.
- **Enterprise matrix only.** ICS techniques are out of scope.
- **Caps change behavior.** Output limits that stop loops may also cut long but valid answer lists.
- **Not tested on vendor reports,** which are written differently from CISA advisories.
 
---
 
## Repository structure
 
```
llm-attack-mapper/
├── data/
│   ├── gold/            # answer keys (Enterprise techniques)
│   └── gold_ics/        # ICS techniques set aside
├── results/             # every run: model outputs, config, scores
├── src/
│   ├── attack_data.py   # loads ATT&CK into a technique table
│   ├── extract_text.py  # PDF → text, removes ATT&CK tables and IDs
│   ├── map_report.py    # asks the model for techniques
│   ├── candidates.py    # builds the RAG shortlist
│   ├── filter_run.py    # grounding filter
│   ├── evaluate.py      # precision, recall, F1
│   ├── compare_runs.py  # ranks all runs (source of the results table)
│   ├── rank_reports.py  # ranks reports within a run (best/worst)
│   ├── navigator_layer.py # ATT&CK Navigator heatmaps
│   ├── check_headings.py  # diagnostic: where ATT&CK headings sit in each PDF
│   └── debug_chunk.py     # diagnostic: raw model output for one chunk
├── reports.csv          # the 20 advisories and their links
└── requirements.txt
```
 
Report PDFs and extracted text aren't included. Download the advisories from the links in `reports.csv`.
 
---
 
## Run it yourself
 
```
# 1. Models and libraries
ollama pull llama3.1:8b
ollama pull nomic-embed-text
pip install -r requirements.txt
 
# 2. ATT&CK data
mkdir -p data/attack
curl -L -o data/attack/enterprise-attack.json https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
 
# 3. Put the advisory PDFs in data/raw/, then:
python3 src/extract_text.py
python3 src/map_report.py --run baseline
python3 src/filter_run.py --src baseline --dst grounded
python3 src/evaluate.py --run grounded
 
# Optional: candidate shortlist
python3 src/map_report.py --run rag25 --candidates 25
 
# Compare all runs, then pick best/worst reports and build heatmaps
python3 src/compare_runs.py
python3 src/rank_reports.py --run grounded
python3 src/navigator_layer.py --run grounded --report aa24-038a
```
 
A full run of 20 reports takes about 1.5–3 hours on a MacBook Air.
 
---
 
## Author
 
Augustine Fosu Manu · [GitHub](https://github.com/afosumanu) · [LinkedIn](https://www.linkedin.com/in/augustinefmanu)
 
Built with public data only. MIT License.
 