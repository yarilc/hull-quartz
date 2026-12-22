#!/usr/bin/env bash
# Execute credential-free acceptance from native Linux volume storage.
set -Eeuo pipefail
root=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
image=${HULL_QUARTZ_IMAGE:-localhost/hull-quartz:latest}
command -v podman >/dev/null || { printf 'Podman is required\n' >&2; exit 1; }
info=$(podman info --format '{{.Host.Security.Rootless}} {{.Host.OS}}')
[[ "$info" == 'true linux' ]] || { printf 'A Linux rootless Podman engine is required\n' >&2; exit 1; }
podman image exists "$image" || { printf 'Build the Pi image first: HULL_QUARTZ_NETWORK=unrestricted HULL_QUARTZ_MAINTENANCE=1 HULL_QUARTZ_IMAGE=%s ./hull-quartz.sh --hull-build\n' "$image" >&2; exit 1; }
# Mode selection: the default runs the unrestricted runtime suite.
pattern=test_runtime.py
selection_env=(--env HULL_RUNTIME_TESTS=1 --env HULL_RUNTIME_TESTS=1)
guard_environment=()
project_mode=ro
case "${1:-}" in
    --wrapper) pattern=test_wrapper.py ;;
    --qualification) pattern=test_qualification.py ;;
    --setup) pattern=test_setup.py; project_mode=rw ;;
    --setup-runtime) pattern=test_setup_runtime.py; project_mode=rw ;;
    --network-feasibility) pattern=test_network_feasibility.py ;;
    --network) pattern=test_network_runtime.py; project_mode=rw ;;
    --network-policy) pattern=test_network_policy.py ;;
    --mux) pattern=test_mux.py ;;
    --guard|--guard-idle)
        pattern=test_guard.py
        guard_toolchain=$(podman image inspect --format '{{.Id}}' \
            "${HULL_GUARD_TOOLCHAIN:-localhost/hull-quartz-guard-toolchain:development}")
        guard_environment=(--env HULL_GUARD_TESTS=1 --env "HULL_GUARD_TOOLCHAIN=$guard_toolchain")
        if [[ "$1" == --guard-idle ]]; then
            guard_environment+=(--env HULL_IDLE_TESTS=1)
            set -- "$1" -k test_guarded_multiplex_idle_resume "${@:2}"
        fi
        ;;
    *) set -- '' "$@" ;;
esac
shift
selection=(discover -s tests -p "$pattern" -v)
# The launch service's socket: a Unix CONTAINER_HOST, else the runtime directory's.
# Host Podman delegation was removed, so no delegation override applies.
socket=''
if [[ "${CONTAINER_HOST:-}" == unix:///?* ]]; then socket=${CONTAINER_HOST#unix://}; fi
socket=${socket:-${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/podman/podman.sock}
response=$(podman --remote --url "unix://$socket" info --format '{{.Host.Security.Rootless}}{{"\n"}}{{.Host.RemoteSocket.Path}}')
selinux=$(podman --remote --url "unix://$socket" info --format '{{.Host.Security.SELinuxEnabled}}')
[[ "$response" == true$'\n'* && "$response" != *$'\r'* ]] || { printf 'An accessible rootless Unix service with an absolute host socket path is required\n' >&2; exit 1; }
host_socket=${response#*$'\n'}
host_socket=${host_socket#unix://}
[[ "$host_socket" == /* && "$host_socket" != *$'\n'* && -n "${host_socket//\//}" ]] || { printf 'An accessible rootless Unix service with an absolute host socket path is required\n' >&2; exit 1; }
runner="localhost/pi-runtime-runner-$(id -u)-$$"
volume=''
runner_created=0
cleanup() {
    status=$?
    [[ -z "$volume" ]] || podman volume rm --force "$volume" >/dev/null || true
    ((runner_created == 0)) || podman rmi "$runner" >/dev/null || true
    return "$status"
}
trap cleanup EXIT
if podman image exists "$runner"; then
    printf 'Refusing to replace existing runner image: %s\n' "$runner" >&2; exit 1
else
    image_status=$?
    [[ "$image_status" == 1 ]] || exit "$image_status"
fi
podman build --tag "$runner" --file "$root/tests/Containerfile.runner" "$root/tests"
runner_created=1
volume=$(podman volume create)
native_root=$(podman volume inspect --format '{{.Mountpoint}}' "$volume")
optional_env=()
for name in HULL_QUARTZ_ENGINE_IMAGE HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do
    [[ -z "${!name:-}" ]] || optional_env+=(--env "$name=${!name}")
done
# The runner needs the engine socket. Containers it starts keep their labels.
runner_security=()
[[ "$selinux" != true ]] || runner_security+=(--security-opt label=disable)
# Wrapper fixtures need private, executable temporary storage: the runner's
# /tmp is world-writable, and the toolchain library refuses such ancestors.
podman run --rm --interactive --userns=keep-id --user "$(id -u):$(id -g)" \
    "${runner_security[@]}" \
    --volume "$root:$root:$project_mode" --volume "$native_root:$native_root:rw" \
    --volume "$host_socket:/run/podman/podman.sock:rw" --workdir "$root" \
    --env CONTAINER_HOST=unix:///run/podman/podman.sock \
    --env "PI_TEST_RUNNER_IMAGE=$runner" "${selection_env[@]}" --env "PI_TEST_ROOT=$native_root" \
    --env "HULL_TEST_STATE_ROOT=$native_root" "${guard_environment[@]}" \
    --env "HULL_QUARTZ_IMAGE=$image" "${optional_env[@]}" \
    --tmpfs /tmp:rw,exec,nosuid,nodev,mode=1777 \
    --mount type=tmpfs,destination=/hull-test-tmp,tmpfs-mode=0700,U=true,tmpfs-size=1g \
    --env HULL_TEST_TMPDIR=/hull-test-tmp \
    --entrypoint python3 "$runner" -B -m unittest "${selection[@]}" "$@"
