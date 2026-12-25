#!/usr/bin/env bash
# Create your personal signing key once. Run on your own computer (needs a JDK).
# Keep the .jks file and password safe and private: losing them means apps cannot be updated.
set -euo pipefail
out="${1:-$HOME/android-signing.jks}"
[ -e "$out" ] && { echo "$out already exists; not overwriting"; exit 1; }
keytool -genkeypair -v -keystore "$out" -alias personal -keyalg RSA -keysize 4096 -validity 10000
echo "Created $out (alias: personal). Next: scripts/set-secrets.sh $out personal owner/repo..."
