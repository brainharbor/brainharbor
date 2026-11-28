#!/usr/bin/env bash
# setup-webui.sh: gives the chat models their settings in Open WebUI. Each
# model in CHAT_MODELS and each ollama/*.Modelfile model gets an entry under
# Admin Panel > Settings > Models, with the Hungarian system prompt and
# read access for every user. Without an entry, Open WebUI shows a model to
# administrators only and sends it no system prompt.
#
# Needs the running stack and the administrator account (the first account
# made in the browser). scripts/pull-models.sh runs it at the end. Safe to
# re-run: models that already have an entry keep their settings and system
# prompt; only a missing system prompt is added, and an entry only the
# administrators can use is shared with every user.

set -euo pipefail

# shellcheck source-path=SCRIPTDIR source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

service_running open-webui || die "Open WebUI is not running. Start the stack first: docker compose up -d"

# modelfile_system FILE: the SYSTEM """...""" text of a Modelfile.
modelfile_system() {
  awk '
    !open && /^SYSTEM """/ { open = 1; sub(/^SYSTEM """/, "") }
    open {
      if (index($0, "\"\"\"")) { sub(/""".*/, ""); printf "%s", $0; exit }
      print
    }' "$1"
}

hu_modelfile="$BH_ROOT/ollama/brainharbor-hu.Modelfile"
hu_system="$(modelfile_system "$hu_modelfile")"
[[ -n $hu_system ]] || die "No SYSTEM prompt in $hu_modelfile"

# Ollama names a model without a tag NAME:latest.
with_tag() { [[ $1 == *:* ]] && printf '%s' "$1" || printf '%s:latest' "$1"; }

args=()
for modelfile in "$BH_ROOT"/ollama/*.Modelfile; do
  [[ -e $modelfile ]] || continue
  system="$(modelfile_system "$modelfile")"
  args+=("$(with_tag "$(basename "$modelfile" .Modelfile)")=$(printf '%s' "${system:-$hu_system}" | base64 -w0)")
done
read -r -a chat_models <<<"$(env_get CHAT_MODELS qwen3.5:35b-a3b)"
for model in "${chat_models[@]}"; do
  args+=("$(with_tag "$model")=$(printf '%s' "$hu_system" | base64 -w0)")
done

step "Open WebUI model settings"
status=0
compose exec -T open-webui python3 - "${args[@]}" <"$BH_ROOT/scripts/lib/webui_models.py" || status=$?
case $status in
  0) ;;
  3) die "Create the administrator account first: open https://$(env_get DOMAIN) in a browser, then run $0 again." ;;
  *) die "Open WebUI model settings failed (exit code $status)." ;;
esac
