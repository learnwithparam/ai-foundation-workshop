# AI foundation workshop

Teaching notebooks for Python developers who are new to model APIs. A learner must be able to clone and run them.

## Commands

```bash
make setup    # install packages and create .env
make run      # open JupyterLab
make check    # writing, code and settings rules
make test     # every notebook and the tool loop with a fake model, no key
make verify   # every notebook on real models, costs money
```

## Layout

- `01-*.ipynb` to `06-*.ipynb`: the lessons, in order.
- `llm.py`: the only place that calls a model.
- `claude_strict.py`: makes strict tool schemas reach Claude.
- `mcp_weather.py` and `mcp_agent.py`: the tool server and client for lesson 5.
- `images/`: pictures for lesson 2, drawn by `scripts/draw_images.py`.
- `tests/`: offline tests with a fake model.

## Rules

- `llm.py`, `scripts/check.py`, `scripts/verify.py` and `.github/workflows/check.yml` are copies from the workshop kit. Do not edit them here.
- Notebook outputs in git come only from `make verify`. Clear the outputs of any cell you run by hand.
- Plain English: short sentences, everyday words, no em dashes.
- Never break the first run. Run `make check` and `make test` after a change.
