# Measured results (real providers)

Quality = token-overlap F1 against gold root cause (a crude metric; see docs). 95% intervals are bootstrap over incidents.

## dev set (reference: react-20b)

| config | model | n | crashed | degraded | F1 [95% CI] | evid. recall | risk acc | false-alarm acc | $/incident | latency s (mean/max) | vs ref (F1 diff, W/T/L) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| react-20b | groq/openai/gpt-oss-20b | 14 | 0 | 5 | 0.228 [0.15,0.30] | 0.204 | 0.333 | 0.889 | 0.00103 | 34.94/85.81 | - |
| react-cascade | cascade:groq/openai/gpt-oss-20b>groq/openai/gpt-oss-120b | 14 | 0 | 1 | 0.261 [0.22,0.30] | 0.154 | 0.692 | 0.846 | 0.00191 | 39.56/63.0 | +0.007 [-0.066,+0.096], 3/2/4 |

**react-cascade (cascade):** 68.5% of calls reached the strong model; cost $0.026728 vs always-strong $0.014427 (saving -85.3%).
A saving only counts if quality is not lower: check the F1 row and the W/T/L column above.

> Sample size 14: differences of a few points are within noise. Treat rankings as indicative, not proven.

## lab set (reference: react-20b)

| config | model | n | crashed | degraded | F1 [95% CI] | evid. recall | risk acc | false-alarm acc | $/incident | latency s (mean/max) | vs ref (F1 diff, W/T/L) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| react-20b | groq/openai/gpt-oss-20b | 5 | 0 | 1 | 0.381 [0.19,0.55] | 0.250 | 0.750 | 1.000 | 0.00130 | 47.86/79.75 | - |
| react-cascade | cascade:groq/openai/gpt-oss-20b>groq/openai/gpt-oss-120b | 5 | 0 | 2 | 0.421 [0.31,0.59] | 0.444 | 0.333 | 1.000 | 0.00195 | 37.2/86.47 | -0.047 [-0.072,-0.022], 0/0/2 |

**react-cascade (cascade):** 8.0% of calls reached the strong model; cost $0.009753 vs always-strong $0.006504 (saving -49.9%).
A saving only counts if quality is not lower: check the F1 row and the W/T/L column above.

> Sample size 5: differences of a few points are within noise. Treat rankings as indicative, not proven.

Costs use the verified price table; models without a verified price are counted as 'unpriced', never as free.
