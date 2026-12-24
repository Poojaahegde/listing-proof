# Listing Proof

**Would you let an AI publish a product claim just because it found a matching quote?**

[Review one claim](https://poojahegdeportfolio.netlify.app/cases/listing-proof) · [Compare product families](https://poojahegdeportfolio.netlify.app/#evaluation) · [Read the research memo](https://poojahegdeportfolio.netlify.app/artifacts/listing-proof-memo.pdf)

I built a seller review tool after noticing how easy it is to quote the right words about the wrong product. The seller sees the source beside each verdict and keeps the final decision.

## Two different experiments

**First, 12 development claims.** The local assistant got eight right. An exact-phrase baseline got three. In one failure the quote was real but described another variant. [See each decision](benchmark-results.txt).

**Then, 96 held-out synthetic claims.** I tested the same claims with the same facts in two orders. The follow-up uses a separate classification experiment. Its numbers should not be compared directly to the 12-claim development score.

| Specification layout | False approvals | Valid approvals | All correct verdicts |
| --- | ---: | ---: | ---: |
| Mixed | 49 | 18 | 27 |
| Grouped by variant | 42 | 13 | 28 |

Grouping prevented some bad approvals but also withheld good ones. One extra correct verdict across 96 cases is too little evidence for auto-publishing. Claims share specifications, so they are not independent observations.

## Audit the result

Run `python3 verify_results.py` with Python 3.9+ to recalculate the table from [predictions](predictions.csv) and [case labels](cases.json). No model download is needed. [Full metrics](metrics.csv) include the training comparisons. See [reproduction instructions](README.txt), [feature extraction](extract.py) and [training](train.py) for the separate research workflow.

## How the review tool works

Supplier text and claims → local model verdict → quote check → seller review. [Python service](app.py) · [Review interface](web/app.js) · [Sample claims](web/examples.json)

![Listing Proof review workspace](design-preview.png)

## Run locally

From this directory, run `python3 app.py`, then open `http://127.0.0.1:4192`. The insulated bottle example opens automatically with human-labeled results. Pick a product, then select a claim to highlight its evidence in the supplier document. Use **Edit inputs** to try your own text.

For live AI, start [Ollama](https://docs.ollama.com/), run `ollama pull qwen2.5:3b`, and select **Run AI audit**. Set `LISTING_PROOF_MODEL` to use a different locally installed model. The Python app binds to loopback and forwards text only to Ollama on loopback. No API key is required.

## Evaluate

Run `python3 app.py --benchmark` with Ollama running. This compares model verdicts against human labels and an exact-phrase baseline on 12 synthetic development claims. Examples include converted units, conflicting quantities, missing facts, and confusion between product variants. Quote validation checks that the text appears in the document. A human still needs to check that the quote supports the verdict.

Before reporting model performance, freeze a separate set of labeled cases and report per-class accuracy, missed contradictions, quote relevance, and time to review against the seller’s existing workflow. Ask catalog operators where incorrect claims arise and use their feedback to decide which categories to test first. The included examples do not establish adoption, accuracy in production, or time savings.
