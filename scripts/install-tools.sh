#!/usr/bin/env bash
# Install pinned actionlint and gitleaks into .tools/. CI and `make verify` both use this script,
# so they always run the same versions. Checksums come from the release checksum files.
set -euo pipefail

ACTIONLINT=1.7.12
GITLEAKS=8.30.1

cd "$(dirname "$0")/.."
platform="$(uname -s)-$(uname -m)"
case "$platform" in
  Linux-x86_64)
    actionlint_asset=linux_amd64 actionlint_sha=8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8
    gitleaks_asset=linux_x64 gitleaks_sha=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb ;;
  Linux-aarch64)
    actionlint_asset=linux_arm64 actionlint_sha=325e971b6ba9bfa504672e29be93c24981eeb1c07576d730e9f7c8805afff0c6
    gitleaks_asset=linux_arm64 gitleaks_sha=e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080 ;;
  Darwin-arm64)
    actionlint_asset=darwin_arm64 actionlint_sha=aba9ced2dee8d27fecca3dc7feb1a7f9a52caefa1eb46f3271ea66b6e0e6953f
    gitleaks_asset=darwin_arm64 gitleaks_sha=b40ab0ae55c505963e365f271a8d3846efbc170aa17f2607f13df610a9aeb6a5 ;;
  *) echo "unsupported platform: $platform" >&2; exit 1 ;;
esac

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }

# install NAME VERSION URL SHA256
install_tool() {
  local target=".tools/$1-$2" archive
  if [ ! -x "$target" ]; then
    mkdir -p .tools
    archive="$(mktemp)"
    curl -sSfL --retry 3 -o "$archive" "$3"
    if [ "$(sha256 "$archive")" != "$4" ]; then
      echo "$1 $2: checksum mismatch" >&2
      rm -f "$archive"
      exit 1
    fi
    tar -xzf "$archive" -C .tools "$1"
    mv ".tools/$1" "$target"
    rm -f "$archive"
  fi
  ln -sf "$1-$2" ".tools/$1"
}

github=https://github.com
install_tool actionlint "$ACTIONLINT" \
  "$github/rhysd/actionlint/releases/download/v$ACTIONLINT/actionlint_${ACTIONLINT}_$actionlint_asset.tar.gz" "$actionlint_sha"
install_tool gitleaks "$GITLEAKS" \
  "$github/gitleaks/gitleaks/releases/download/v$GITLEAKS/gitleaks_${GITLEAKS}_$gitleaks_asset.tar.gz" "$gitleaks_sha"
