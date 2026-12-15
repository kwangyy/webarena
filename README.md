# webarena

Runs WebArena and VisualWebArena tasks with the openJiuwen agent-core browser agent, scored by the official evaluators.

- `jiuwen_arena/`: the harness (`orchestrate.py`, `run_agent.py`, `task_env.py`). See its README.
- `Running WebArena & VisualWebArena with openJiuwen agent-core.md`: background, setup steps and open questions.
- `webarena-grading-explained.html`: how WebArena splits and grades its tasks.
- `other_agents/`: the same WebArena testing as the `jiuwen-agent` branch's `jiuwen_arena/`, for three other
  computer-use agents (Agent S3, VLAA-GUI, OS-Symphony). See its README.
- `setup_server.sh`: clones the upstream repos and the three agents at pinned commits.

## On the server

```bash
git clone git@github.com:kwangyy/webarena.git && cd webarena
./setup_server.sh
cp jiuwen_arena/.env.example .env   # fill in, then: source .env
```

Site images are not in this repo. On the DO host they are in `/home/kwangyang/webarena/images/`.
