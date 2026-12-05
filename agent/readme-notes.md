## Pi session notes

Pi runs tools without approval prompts. `HULL_QUARTZ_YOLO` is accepted for
compatibility and has no effect on tool approval. Project trust controls
whether Pi loads project resources. Use `--approve` for one run or `/trust`
in Pi to save the decision.

On Linux, Pi reads `~/.pi` and `~/.agents` in shared mode. On desktop
Podman Machines the shared defaults are `hull-quartz/config` and
`shared/.agents` under the verified host sandbox root. Isolated mode uses
`hull-quartz/state` on desktop. Set `HULL_QUARTZ_CONFIG_DIR` to an
eligible absolute configuration path in shared mode.
