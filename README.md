# NIDS-EFS Selection Tool (web, v4)

A browser tool for choosing a machine learning network intrusion detection
model from measured detection, efficiency and cost. It uses the corrected (v4)
benchmark: 8 models x 4 datasets, preprocessing fitted on training data only,
classical models run with three seeds.

## Files
| File | Purpose |
|---|---|
| `index.html` | The tool. Open it directly or publish with GitHub Pages. |
| `data/web_data.js` | Everything the page needs (generated, do not edit) |
| `data/benchmark.json` | Measured metrics and estimated annual cost per model and dataset profile |
| `data/ahp_scores.json` | AHP scores per model, profile and weight set |
| `data/weights.json` | Criterion definitions and the three weight sets |
| `tco_calculator.py` | Annual cost breakdown from the same data |

## How the recommendation is made
1. Pick the dataset profile closest to your traffic (or ALL, the mean of four).
2. Models are removed if they fail the minimum F1, the per-flow latency limit
   (95th percentile, measured one flow at a time on a CPU-only laptop) or the
   cost cap (a share of the annual budget).
3. The remaining models are ranked by AHP score: C1 macro F1, C2 batch latency,
   C3 model size, C4 peak process memory, C5 training time, each min-max
   normalised within the dataset and weighted by the expert panel
   (37.4 / 15.4 / 17.3 / 10.4 / 19.5 %).
4. The annual cost estimate is shown next to the score; it is not part of it.

The page uses the same logic as the command-line tool (`nids_efs_cli.py`).
"Check web and CLI agree" reruns 240 stored CLI cases in the browser.

## Updating the data
In the main project folder, after `ahp_scorer.py`:
```
python build_web_data.py C:/path/to/this/repo
```

## Limits
Measurements come from one CPU-only laptop; latency and cost will differ on
other hardware. GPU results were not measured. Verify on your own traffic
before deployment.
