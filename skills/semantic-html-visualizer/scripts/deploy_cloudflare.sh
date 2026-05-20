#!/usr/bin/env bash
# deploy_cloudflare.sh — Optional deployment to Cloudflare Pages Direct Upload.
# Usage:
#   bash scripts/deploy_cloudflare.sh output.html my-project-name
#   bash scripts/deploy_cloudflare.sh ./site-folder my-project-name
set -euo pipefail
RED='\033[0;31m'; GREEN='\033[0;32m'; CYAN='\033[0;36m'; YELLOW='\033[1;33m'; NC='\033[0m'
info(){ echo -e "${CYAN}i${NC} $*"; }
ok(){ echo -e "${GREEN}ok${NC} $*"; }
warn(){ echo -e "${YELLOW}warn${NC} $*"; }
err(){ echo -e "${RED}error${NC} $*" >&2; }
if [[ $# -lt 1 ]]; then
  err "Usage: bash scripts/deploy_cloudflare.sh <output.html|site-folder> [project-name]"
  exit 1
fi
INPUT="$1"
PROJECT_NAME="${2:-}"
CLEANUP_TEMP=false
if [[ -f "$INPUT" && "$INPUT" == *.html ]]; then
  DEPLOY_DIR=$(mktemp -d)
  cp "$INPUT" "$DEPLOY_DIR/index.html"
  PARENT_DIR=$(dirname "$INPUT")
  python3 - "$INPUT" "$PARENT_DIR" "$DEPLOY_DIR" <<'PY'
import os, re, shutil, sys
html_path, parent_dir, deploy_dir = sys.argv[1:4]
text = open(html_path, encoding='utf-8').read()
refs = set()
patterns = [r'(?:src|href)=["\']([^"\']+)["\']', r'url\(["\']?([^"\')]+)["\']?\)']
for pat in patterns:
    refs.update(re.findall(pat, text))
for ref in sorted(refs):
    if not ref or ref.startswith(('http://','https://','data:','#','/')):
        continue
    src = os.path.normpath(os.path.join(parent_dir, ref))
    if not os.path.exists(src):
        continue
    dst = os.path.normpath(os.path.join(deploy_dir, ref))
    if not dst.startswith(os.path.abspath(deploy_dir)):
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.isdir(src):
        if os.path.exists(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
assets = os.path.join(parent_dir, 'assets')
if os.path.isdir(assets):
    dst = os.path.join(deploy_dir, 'assets')
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(assets, dst)
PY
  CLEANUP_TEMP=true
  [[ -z "$PROJECT_NAME" ]] && PROJECT_NAME=$(basename "$INPUT" .html)
elif [[ -d "$INPUT" ]]; then
  if [[ ! -f "$INPUT/index.html" ]]; then err "Folder '$INPUT' must contain index.html"; exit 1; fi
  DEPLOY_DIR="$INPUT"
  [[ -z "$PROJECT_NAME" ]] && PROJECT_NAME=$(basename "$INPUT")
else
  err "'$INPUT' is not an HTML file or directory."
  exit 1
fi
PROJECT_NAME=$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9._-]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//' | cut -c1-100)
if [[ -z "$PROJECT_NAME" ]]; then err "Project name resolved to empty."; exit 1; fi
if ! command -v npx >/dev/null 2>&1; then
  err "Node.js/npx is required. Install Node.js, then run: npx wrangler login"
  exit 1
fi
info "Checking Wrangler login..."
if ! npx --yes wrangler whoami >/dev/null 2>&1; then
  warn "You are not logged in to Cloudflare Wrangler."
  echo "Run: npx wrangler login"
  echo "Then re-run this deploy command."
  exit 1
fi
info "Deploying to Cloudflare Pages project: $PROJECT_NAME"
OUTPUT=$(npx --yes wrangler pages deploy "$DEPLOY_DIR" --project-name "$PROJECT_NAME" 2>&1) || {
  err "Cloudflare deploy failed:"
  echo "$OUTPUT"
  [[ "$CLEANUP_TEMP" == "true" ]] && rm -rf "$DEPLOY_DIR"
  exit 1
}
echo "$OUTPUT"
URL=$(echo "$OUTPUT" | grep -o 'https://[^ ]*\.pages\.dev[^ ]*' | tail -1 || true)
[[ -n "$URL" ]] && ok "Live URL: $URL" || ok "Deployment finished. Check Wrangler output above for URL."
if [[ "$CLEANUP_TEMP" == "true" ]]; then rm -rf "$DEPLOY_DIR"; fi
