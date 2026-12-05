# Measured results (real providers)

Quality = token-overlap F1 against gold root cause (a crude metric; see docs). 95% intervals are bootstrap over incidents.

## dev set (reference: orchestrator-120b)

| config | model | n | crashed | degraded | F1 [95% CI] | evid. recall | risk acc | false-alarm acc | $/incident | latency s (mean/max) | vs ref (F1 diff, W/T/L) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator-120b | groq/openai/gpt-oss-120b | 14 | 0 | 9 | 0.245 [0.18,0.31] | 0.200 | 0.800 | 1.000 | 0.00178 | 39.04/156.37 | - |
| react-120b | groq/openai/gpt-oss-120b | 14 | 0 | 0 | 0.310 [0.26,0.36] | 0.321 | 0.714 | 0.857 | 0.00288 | 47.75/98.03 | +0.096 [-0.026,+0.218], 3/0/2 |
| swarm-120b | groq/openai/gpt-oss-120b | 14 | 0 | 14 | 0.000 [0.00,0.00] | 0.000 | 0.000 | 0.000 | 0.00004 | 7.49/54.76 | +0.000 [+0.000,+0.000], 0/0/0 |

> Sample size 14: differences of a few points are within noise. Treat rankings as indicative, not proven.

## lab set (reference: orchestrator-120b)

| config | model | n | crashed | degraded | F1 [95% CI] | evid. recall | risk acc | false-alarm acc | $/incident | latency s (mean/max) | vs ref (F1 diff, W/T/L) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| orchestrator-120b | groq/openai/gpt-oss-120b | 5 | 0 | 5 | 0.000 [0.00,0.00] | 0.000 | 0.000 | 0.000 | 0.00009 | 0.36/1.78 | - |
| react-120b | groq/openai/gpt-oss-120b | 5 | 0 | 0 | 0.346 [0.25,0.44] | 0.266 | 0.600 | 1.000 | 0.00288 | 42.24/48.65 | +0.000 [+0.000,+0.000], 0/0/0 |
| swarm-120b | groq/openai/gpt-oss-120b | 5 | 0 | 5 | 0.000 [0.00,0.00] | 0.000 | 0.000 | 0.000 | 0.00002 | 11.69/58.45 | +0.000 [+0.000,+0.000], 0/0/0 |

> Sample size 5: differences of a few points are within noise. Treat rankings as indicative, not proven.

Costs use the verified price table; models without a verified price are counted as 'unpriced', never as free.
