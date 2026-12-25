#!/usr/bin/env bash
# Set the signing secrets on several repositories at once (needs: gh auth login).
# usage: set-secrets.sh KEYSTORE ALIAS OWNER/REPO...
set -euo pipefail
[ $# -ge 3 ] || { echo "usage: $0 KEYSTORE ALIAS OWNER/REPO..."; exit 1; }
ks=$1; alias=$2; shift 2
read -rsp "Keystore password: " pass; echo
for repo in "$@"; do
  base64 < "$ks" | tr -d '\n' | gh secret set KEYSTORE_BASE64 -R "$repo"
  printf '%s' "$pass"  | gh secret set KEYSTORE_PASSWORD -R "$repo"
  printf '%s' "$alias" | gh secret set KEY_ALIAS -R "$repo"
  printf '%s' "$pass"  | gh secret set KEY_PASSWORD -R "$repo"
  echo "OK $repo"
done
