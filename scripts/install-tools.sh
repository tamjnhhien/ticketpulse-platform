#!/usr/bin/env bash
# Install pinned CI/verification CLI binaries with mandatory SHA-256 verification.
# Used by both GitHub Actions workflows and local `make verify` so versions never drift.

set -euo pipefail

ACTIONLINT_VERSION="1.7.12"
ZIZMOR_VERSION="1.33.1"
GITLEAKS_VERSION="8.30.1"

TOOLS_BIN_DIR="${TOOLS_BIN_DIR:-.tools/bin}"
mkdir -p "${TOOLS_BIN_DIR}"

detect_platform() {
  local os arch
  os="$(uname -s)"
  arch="$(uname -m)"

  case "${os}" in
    Linux)  OS="linux" ;;
    Darwin) OS="darwin" ;;
    *)
      echo "Unsupported OS: ${os}" >&2
      exit 1
      ;;
  esac

  case "${arch}" in
    x86_64|amd64)  ARCH="amd64" ;;
    arm64|aarch64) ARCH="arm64" ;;
    *)
      echo "Unsupported architecture: ${arch}" >&2
      exit 1
      ;;
  esac
}

verify_sha256() {
  local file="$1"
  local expected="$2"
  local actual

  if command -v sha256sum >/dev/null 2>&1; then
    actual="$(sha256sum "${file}" | awk '{print $1}')"
  elif command -v shasum >/dev/null 2>&1; then
    actual="$(shasum -a 256 "${file}" | awk '{print $1}')"
  else
    echo "Neither sha256sum nor shasum is available to verify ${file}" >&2
    exit 1
  fi

  if [ "${actual}" != "${expected}" ]; then
    echo "SHA-256 mismatch for ${file}!" >&2
    echo "  expected: ${expected}" >&2
    echo "  actual:   ${actual}" >&2
    exit 1
  fi
}

CURRENT_TMPDIR=""
cleanup() {
  if [ -n "${CURRENT_TMPDIR}" ] && [ -d "${CURRENT_TMPDIR}" ]; then
    rm -rf "${CURRENT_TMPDIR}"
  fi
}
trap cleanup EXIT

install_from_tarball() {
  local name="$1"
  local version="$2"
  local url="$3"
  local expected_sha="$4"
  local binary_in_tar="$5"

  local dest="${TOOLS_BIN_DIR}/${name}"
  local stamp="${TOOLS_BIN_DIR}/.${name}.version"

  if [ -x "${dest}" ] && [ -f "${stamp}" ] && [ "$(cat "${stamp}")" = "${version}" ]; then
    echo "[tools] ${name} v${version} already installed at ${dest}"
    return 0
  fi

  local archive
  CURRENT_TMPDIR="$(mktemp -d)"
  archive="${CURRENT_TMPDIR}/${name}.tar.gz"

  echo "[tools] Downloading ${name} v${version} (${OS}/${ARCH})..."
  curl -fsSL --retry 3 --retry-delay 2 -o "${archive}" "${url}"

  echo "[tools] Verifying SHA-256 for ${name} v${version}..."
  verify_sha256 "${archive}" "${expected_sha}"

  tar -xzf "${archive}" -C "${CURRENT_TMPDIR}"
  if [ ! -f "${CURRENT_TMPDIR}/${binary_in_tar}" ]; then
    echo "Expected binary '${binary_in_tar}' not found in ${url}" >&2
    exit 1
  fi

  install -m 0755 "${CURRENT_TMPDIR}/${binary_in_tar}" "${dest}"
  printf '%s\n' "${version}" > "${stamp}"
  rm -rf "${CURRENT_TMPDIR}"
  CURRENT_TMPDIR=""
  echo "[tools] Installed ${name} v${version} -> ${dest}"
}

install_actionlint() {
  local sha url
  url="https://github.com/rhysd/actionlint/releases/download/v${ACTIONLINT_VERSION}/actionlint_${ACTIONLINT_VERSION}_${OS}_${ARCH}.tar.gz"
  case "${OS}_${ARCH}" in
    linux_amd64)  sha="8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8" ;;
    linux_arm64)  sha="325e971b6ba9bfa504672e29be93c24981eeb1c07576d730e9f7c8805afff0c6" ;;
    darwin_amd64) sha="5b44c3bc2255115c9b69e30efc0fecdf498fdb63c5d58e17084fd5f16324c644" ;;
    darwin_arm64) sha="aba9ced2dee8d27fecca3dc7feb1a7f9a52caefa1eb46f3271ea66b6e0e6953f" ;;
    *) echo "Unsupported platform for actionlint: ${OS}_${ARCH}" >&2; exit 1 ;;
  esac
  install_from_tarball "actionlint" "${ACTIONLINT_VERSION}" "${url}" "${sha}" "actionlint"
}

install_zizmor() {
  local target sha url
  case "${OS}_${ARCH}" in
    linux_amd64)
      target="x86_64-unknown-linux-gnu"
      sha="3e6a301c7a820a2501915f5a9de8c0486da82bdec7965f068477538a98743d43"
      ;;
    linux_arm64)
      target="aarch64-unknown-linux-gnu"
      sha="aa487c792a7cbbe86e4f8dccd3b66de33b3b51813c090aaa0842d7ea08a3fc35"
      ;;
    darwin_amd64)
      target="x86_64-apple-darwin"
      sha="8b609d38243c6dd6ddd29bf93d02d886eb507383fe4735b1cde73e66e4de4f29"
      ;;
    darwin_arm64)
      target="aarch64-apple-darwin"
      sha="68516d45723aac36e9c87c47d56e8418009fcb919c6ceb44514d85b9d0c1c011"
      ;;
    *) echo "Unsupported platform for zizmor: ${OS}_${ARCH}" >&2; exit 1 ;;
  esac
  url="https://github.com/zizmorcore/zizmor/releases/download/v${ZIZMOR_VERSION}/zizmor-${target}.tar.gz"
  install_from_tarball "zizmor" "${ZIZMOR_VERSION}" "${url}" "${sha}" "zizmor"
}

install_gitleaks() {
  local gl_arch sha url
  case "${OS}_${ARCH}" in
    linux_amd64)
      gl_arch="x64"
      sha="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
      ;;
    linux_arm64)
      gl_arch="arm64"
      sha="e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080"
      ;;
    darwin_amd64)
      gl_arch="x64"
      sha="dfe101a4db2255fc85120ac7f3d25e4342c3c20cf749f2c20a18081af1952709"
      ;;
    darwin_arm64)
      gl_arch="arm64"
      sha="b40ab0ae55c505963e365f271a8d3846efbc170aa17f2607f13df610a9aeb6a5"
      ;;
    *) echo "Unsupported platform for gitleaks: ${OS}_${ARCH}" >&2; exit 1 ;;
  esac
  url="https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_${OS}_${gl_arch}.tar.gz"
  install_from_tarball "gitleaks" "${GITLEAKS_VERSION}" "${url}" "${sha}" "gitleaks"
}

detect_platform

if [ "$#" -eq 0 ]; then
  set -- actionlint zizmor gitleaks
fi

for tool in "$@"; do
  case "${tool}" in
    actionlint) install_actionlint ;;
    zizmor)     install_zizmor ;;
    gitleaks)   install_gitleaks ;;
    *)
      echo "Unknown tool: ${tool}" >&2
      exit 1
      ;;
  esac
done
