# 046 - Live-model demo GIF (Stage 22m)

`python scripts/make_demo_gif.py --live` runs the demo with the real model from the local `.env` and renders
`docs/demo-live.gif` from its real output. The demo notes under each step are now conditional on the real result
(a model that classifies a risky fix as low risk is shown as such, not as a refusal). Offline output is unchanged.
