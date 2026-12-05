## Pi session notes

Pi runs tools without approval prompts. `PI_CONTAINER_YOLO` is accepted for
compatibility and has no effect on tool approval. Project trust controls
whether Pi loads project resources. Use `--approve` for one run or `/trust`
in Pi to save the decision.

On Linux, Pi reads `~/.pi` and `~/.agents` in shared mode. On desktop
Podman Machines the shared defaults are `pi-container/config` and
`shared/.agents` under the verified host sandbox root. Isolated mode uses
`pi-container/state` on desktop. Set `PI_CONTAINER_CONFIG_DIR` to an
eligible absolute configuration path in shared mode.
