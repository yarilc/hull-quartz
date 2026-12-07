# Pi agent part for the shared launcher core (launcher/core.sh). It mirrors
# agent/profile.json and agent/policies/default.json; tests/test_alignment.py
# compares them. See docs/launcher-contract.md in hull-core.
# The core sources this file: it reads the AGENT_* data and hook outputs and
# defines script_dir.
# shellcheck shell=bash disable=SC2034,SC2154
AGENT_NAME=hull-quartz
AGENT_DISPLAY_NAME=Pi
AGENT_WRAPPER=hull-quartz.sh
AGENT_ENV_PREFIX=HULL_QUARTZ
AGENT_LABEL_NAMESPACE=io.hull-quartz
AGENT_IMAGE=localhost/hull-quartz
AGENT_PROXY_IMAGE=localhost/hull-quartz-egress
AGENT_HOME=/hull-home
AGENT_COMMAND=pi
AGENT_EXEC=/usr/local/bin/pi
AGENT_CONFIG_DIR_ENV=HULL_QUARTZ_CONFIG_DIR
AGENT_CONFIG_HOME=.pi
AGENT_SHARED_DIRS=(.agents)
AGENT_PRIVATE_SHARED_DIRS=1
AGENT_APPROVAL_BYPASS_ENV=HULL_QUARTZ_YOLO
AGENT_EXEC_TMP=0
# .version selects the Pi release (agent_build_args) and joins the build-inputs hash.
AGENT_INSTALL_FILES=(.version)
AGENT_CREDENTIALS=(pi=)
AGENT_POLICY_HOSTS=("pi=ai-gateway.vercel.sh api.ant-ling.com api.anthropic.com api.cerebras.ai api.cloudflare.com api.deepseek.com api.fireworks.ai api.groq.com api.kimi.com api.meta.ai api.minimax.io api.minimaxi.com api.mistral.ai api.moonshot.ai api.moonshot.cn api.openai.com api.together.ai api.typesafe.ai api.x.ai api.xiaomimimo.com api.z.ai gateway.ai.cloudflare.com generativelanguage.googleapis.com inference.baseten.co integrate.api.nvidia.com open.bigmodel.cn opencode.ai openrouter.ai radius.pi.dev router.huggingface.co token-plan-ams.xiaomimimo.com token-plan-cn.xiaomimimo.com token-plan-sgp.xiaomimimo.com token-plan.maas.qianwenaiapi.com token-plan.maas.qwencloudapi.com")
AGENT_SESSION_ENV=()
# Pi's optional traffic stays off in restricted sessions. The core sets
# these after toolchain and forwarded variables and reserves them in those modes.
AGENT_RESTRICTED_ENV=(PI_OFFLINE=1 PI_SKIP_VERSION_CHECK=1 PI_TELEMETRY=0)
AGENT_PROVIDER_ENV=()
AGENT_UNSET_ENV=()
AGENT_RESERVED_ENV=()

# The physical ~/.gitconfig, set by agent_validate with the exact opt-in.
pi_gitconfig=''

# The variables one HULL_QUARTZ_PROVIDER value forwards (the provider
# metadata of the pinned Pi release; see docs/providers.md).
# Pass mode as $2; base-URL overrides are only forwarded in unrestricted mode.
pi_provider_names() {
    local provider=$1 mode=${2:-unrestricted}
    case "$provider" in
        anthropic) printf '%s\n' ANTHROPIC_API_KEY ANTHROPIC_OAUTH_TOKEN ANTHROPIC_AUTH_TOKEN ;;
        ant-ling) printf '%s\n' ANT_LING_API_KEY ;;
        openai)
            printf '%s\n' OPENAI_API_KEY
            [[ "$mode" != unrestricted ]] || printf '%s\n' OPENAI_BASE_URL
            ;;
        deepseek) printf '%s\n' DEEPSEEK_API_KEY ;;
        nvidia) printf '%s\n' NVIDIA_API_KEY ;;
        google) printf '%s\n' GEMINI_API_KEY ;;
        mistral) printf '%s\n' MISTRAL_API_KEY ;;
        groq) printf '%s\n' GROQ_API_KEY ;;
        cerebras) printf '%s\n' CEREBRAS_API_KEY ;;
        xai) printf '%s\n' XAI_API_KEY ;;
        openrouter) printf '%s\n' OPENROUTER_API_KEY ;;
        vercel-ai-gateway) printf '%s\n' AI_GATEWAY_API_KEY ;;
        zai) printf '%s\n' ZAI_API_KEY ;;
        zai-coding-cn) printf '%s\n' ZAI_CODING_CN_API_KEY ;;
        opencode|opencode-go) printf '%s\n' OPENCODE_API_KEY ;;
        radius) printf '%s\n' RADIUS_API_KEY ;;
        typesafe) printf '%s\n' TYPESAFE_API_KEY ;;
        huggingface) printf '%s\n' HF_TOKEN ;;
        fireworks) printf '%s\n' FIREWORKS_API_KEY ;;
        together) printf '%s\n' TOGETHER_API_KEY ;;
        baseten) printf '%s\n' BASETEN_API_KEY ;;
        kimi-coding) printf '%s\n' KIMI_API_KEY ;;
        meta) printf '%s\n' META_API_KEY ;;
        minimax) printf '%s\n' MINIMAX_API_KEY ;;
        minimax-cn) printf '%s\n' MINIMAX_CN_API_KEY ;;
        moonshotai|moonshotai-cn) printf '%s\n' MOONSHOT_API_KEY ;;
        qwen-token-plan) printf '%s\n' QWEN_TOKEN_PLAN_TEAM_API_KEY QWEN_TOKEN_PLAN_API_KEY ;;
        qwen-token-plan-cn) printf '%s\n' QWEN_TOKEN_PLAN_TEAM_CN_API_KEY QWEN_TOKEN_PLAN_CN_API_KEY ;;
        qwen-token-plan-individual) printf '%s\n' QWEN_TOKEN_PLAN_INDIVIDUAL_API_KEY QWEN_TOKEN_PLAN_API_KEY ;;
        qwen-token-plan-individual-cn) printf '%s\n' QWEN_TOKEN_PLAN_INDIVIDUAL_CN_API_KEY QWEN_TOKEN_PLAN_CN_API_KEY ;;
        xiaomi) printf '%s\n' XIAOMI_API_KEY ;;
        xiaomi-token-plan-cn) printf '%s\n' XIAOMI_TOKEN_PLAN_CN_API_KEY ;;
        xiaomi-token-plan-ams) printf '%s\n' XIAOMI_TOKEN_PLAN_AMS_API_KEY ;;
        xiaomi-token-plan-sgp) printf '%s\n' XIAOMI_TOKEN_PLAN_SGP_API_KEY ;;
        cloudflare-workers-ai) printf '%s\n' CLOUDFLARE_API_KEY CLOUDFLARE_ACCOUNT_ID ;;
        cloudflare-ai-gateway) printf '%s\n' CLOUDFLARE_API_KEY CLOUDFLARE_ACCOUNT_ID CLOUDFLARE_GATEWAY_ID ;;
        amazon-bedrock) printf '%s\n' AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_REGION \
            AWS_DEFAULT_REGION AWS_BEARER_TOKEN_BEDROCK ;;
        azure)
            printf '%s\n' AZURE_OPENAI_API_KEY AZURE_OPENAI_RESOURCE_NAME \
                AZURE_OPENAI_DEPLOYMENT_NAME_MAP AZURE_OPENAI_API_VERSION
            [[ "$mode" != unrestricted ]] || printf '%s\n' AZURE_OPENAI_BASE_URL
            ;;
        google-vertex) printf '%s\n' GOOGLE_CLOUD_API_KEY GOOGLE_CLOUD_PROJECT GCLOUD_PROJECT GOOGLE_CLOUD_LOCATION ;;
        none) ;;
        *) return 1 ;;
    esac
}

# Runs before any engine query or state operation.
agent_validate() {
    local mode=$1
    if [[ -n "${HULL_QUARTZ_PROVIDER+x}" ]]; then
        pi_provider_names "$HULL_QUARTZ_PROVIDER" "$mode" >/dev/null || {
            printf '%s: HULL_QUARTZ_PROVIDER must be one of: anthropic, ant-ling, openai, deepseek, nvidia, google, mistral, groq, cerebras, xai, openrouter, vercel-ai-gateway, zai, zai-coding-cn, opencode, opencode-go, radius, typesafe, huggingface, fireworks, together, baseten, kimi-coding, meta, minimax, minimax-cn, moonshotai, moonshotai-cn, qwen-token-plan, qwen-token-plan-cn, qwen-token-plan-individual, qwen-token-plan-individual-cn, xiaomi, xiaomi-token-plan-cn, xiaomi-token-plan-ams, xiaomi-token-plan-sgp, cloudflare-workers-ai, cloudflare-ai-gateway, amazon-bedrock, azure, google-vertex, none\n' \
                "$AGENT_NAME" >&2
            return 1
        }
    fi
    pi_gitconfig=''
    if [[ "${HULL_QUARTZ_GITCONFIG:-}" == 1 ]]; then
        local path=${HOME:-}/.gitconfig
        pi_gitconfig=$(readlink -f -- "$path" 2>/dev/null) && [[ -f "$pi_gitconfig" && ! -L "$pi_gitconfig" ]] \
            || { printf '%s: HULL_QUARTZ_GITCONFIG=1 requires a regular file: %s\n' "$AGENT_NAME" "$path" >&2; return 1; }
        [[ "$pi_gitconfig" != *[:$'\n'$'\r']* ]] \
            || { printf '%s: HULL_QUARTZ_GITCONFIG=1: the gitconfig path must not contain colon, CR or LF: %s\n' \
                "$AGENT_NAME" "$pi_gitconfig" >&2; return 1; }
    fi
    [[ "${HULL_QUARTZ_NPM_CACHE_SIZE:-256M}" =~ ^[1-9][0-9]{0,5}[kmgKMG]$ ]] \
        || { printf '%s: HULL_QUARTZ_NPM_CACHE_SIZE must be a positive size with a unit k, m or g, for example 256M\n' \
            "$AGENT_NAME" >&2; return 1; }
}

# The npm cache in every session; ~/.gitconfig read-only with the exact opt-in.
agent_mounts() {
    local home=$2
    agent_mount_specs=("tmpfs:$home/.npm:${HULL_QUARTZ_NPM_CACHE_SIZE:-256M}")
    [[ -z "$pi_gitconfig" ]] || agent_mount_specs+=("ro:$pi_gitconfig:$home/.gitconfig")
}

# In provider and unrestricted modes, forward the selected HULL_QUARTZ_PROVIDER
# variable set by name when set. Offline and mirror modes forward no provider variable.
agent_environment() {
    local mode=$1 name
    agent_env=()
    if [[ "$mode" == provider || "$mode" == unrestricted ]] && [[ -n "${HULL_QUARTZ_PROVIDER:-}" ]]; then
        while IFS= read -r name; do
            agent_env+=("$name")
        done < <(pi_provider_names "$HULL_QUARTZ_PROVIDER" "$mode")
    fi
}

# Every build installs the Pi release named by the first line of .version.
agent_build_args() {
    local version=''
    [[ -f "$script_dir/.version" ]] && IFS= read -r version <"$script_dir/.version" || true
    version=${version//[[:space:]]/}
    [[ -n "$version" ]] || { printf '%s: .version is missing or empty\n' "$AGENT_NAME" >&2; return 1; }
    agent_build_args=("PI_VERSION=$version")
    agent_build_inputs=(network/revisions.py)
}

# Pi runs its tools without approval prompts: there is nothing to bypass.
agent_approval_bypass() {
    printf '%s: HULL_QUARTZ_YOLO has no effect: Pi has no tool-approval layer and the container is the only boundary\n' \
        "$AGENT_NAME" >&2
}

agent_help() {
    printf '  HULL_QUARTZ_YOLO       accepted (1, true or yes, case-insensitive; default:\n'
    printf '                          disabled) but has no effect: Pi has no tool-approval\n'
    printf '                          layer, so the container is the only boundary around\n'
    printf "                          Pi's tools. Pi's --approve trusts project-local files;\n"
    printf '                          it does not approve tools\n'
    printf '  HULL_QUARTZ_PROVIDER   forward one provider'"'"'s API-key variables by name in\n'
    printf '                          provider and unrestricted sessions: anthropic, ant-ling,\n'
    printf '                          openai, deepseek, nvidia, google, mistral, groq,\n'
    printf '                          cerebras, xai, openrouter, vercel-ai-gateway, zai,\n'
    printf '                          zai-coding-cn, opencode, opencode-go, radius, typesafe,\n'
    printf '                          huggingface, fireworks, together, baseten, kimi-coding,\n'
    printf '                          meta, minimax, minimax-cn, moonshotai, moonshotai-cn,\n'
    printf '                          qwen-token-plan, qwen-token-plan-cn,\n'
    printf '                          qwen-token-plan-individual,\n'
    printf '                          qwen-token-plan-individual-cn, xiaomi,\n'
    printf '                          xiaomi-token-plan-cn, xiaomi-token-plan-ams,\n'
    printf '                          xiaomi-token-plan-sgp, cloudflare-workers-ai,\n'
    printf '                          cloudflare-ai-gateway, amazon-bedrock, azure,\n'
    printf '                          google-vertex or none (default; OPENAI_BASE_URL and\n'
    printf '                          AZURE_OPENAI_BASE_URL are forwarded only in unrestricted\n'
    printf '                          mode; offline and mirror modes forward no provider variable)\n'
    printf '  HULL_QUARTZ_GITCONFIG  exactly 1 mounts ~/.gitconfig read-only at\n'
    printf '                          /hull-home/.gitconfig (default: not mounted; it may hold\n'
    printf '                          credential helpers or tokens)\n'
    printf '  HULL_QUARTZ_NPM_CACHE_SIZE       noexec tmpfs size of /hull-home/.npm (default: 256M)\n'
    printf '\nProvider authentication: the unified pi profile covers 38 fixed-host HTTPS\n'
    printf 'Pi providers across 35 hosts (see docs/providers.md). Store keys interactively\n'
    printf 'with `/login` inside Pi, list variables in HULL_QUARTZ_ENV_VARS, or select one\n'
    printf 'variable set with HULL_QUARTZ_PROVIDER.\n'
    printf '\nRestricted sessions set PI_OFFLINE=1, PI_SKIP_VERSION_CHECK=1 and\n'
    printf 'PI_TELEMETRY=0; forwarded variables and Pi settings cannot override them.\n'
}
