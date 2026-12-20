#!/bin/bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK_DIR="$(cd "$(mktemp -d /tmp/cs-launch-platform-XXXXXX)" && pwd -P)"
cleanup() {
    rm -rf "$WORK_DIR"
}
trap cleanup EXIT INT TERM

make_pak() {
    local dir="$1"
    mkdir -p "$dir/bin"
    cp "$REPO_ROOT/launch.sh" "$dir/launch.sh"
    chmod 755 "$dir/launch.sh"
    cat >"$dir/bin/central-scrutinizer" <<'EOF'
#!/bin/sh
printf 'PLATFORM=%s\nSDCARD_PATH=%s\n' "${PLATFORM:-}" "${SDCARD_PATH:-}" >"${CS_TEST_CAPTURE:?}"
EOF
    chmod 755 "$dir/bin/central-scrutinizer"
}

# Unset PLATFORM with SDCARD_PATH=/mnt/sdcard must fail, not guess mlp1.
STANDALONE_PAK="$WORK_DIR/standalone/CentralScrutinizer.pak"
make_pak "$STANDALONE_PAK"
LOG_DIR="$WORK_DIR/logs-missing"
CAPTURE="$WORK_DIR/capture-missing"
if env -i PATH="$PATH" SDCARD_PATH=/mnt/sdcard LOGS_PATH="$LOG_DIR" CS_TEST_CAPTURE="$CAPTURE" \
    sh "$STANDALONE_PAK/launch.sh" >/dev/null 2>"$WORK_DIR/stderr-missing"; then
    echo "expected launch.sh to fail without PLATFORM" >&2
    exit 1
fi
[ ! -e "$CAPTURE" ]
grep -q "PLATFORM is not set" "$LOG_DIR/central-scrutinizer.txt"
grep -q "PLATFORM is not set" "$WORK_DIR/stderr-missing"

# Apps/shared/*.pak with SDCARD_PATH=/mnt/sdcard and unset PLATFORM must fail.
SHARED_PAK="$WORK_DIR/card/Apps/shared/CentralScrutinizer.pak"
make_pak "$SHARED_PAK"
LOG_DIR="$WORK_DIR/logs-shared"
if env -i PATH="$PATH" SDCARD_PATH=/mnt/sdcard LOGS_PATH="$LOG_DIR" CS_TEST_CAPTURE="$CAPTURE" \
    sh "$SHARED_PAK/launch.sh" >/dev/null 2>"$WORK_DIR/stderr-shared"; then
    echo "expected Apps/shared launch.sh to fail without PLATFORM" >&2
    exit 1
fi
[ ! -e "$CAPTURE" ]
grep -q "PLATFORM is not set" "$LOG_DIR/central-scrutinizer.txt"

# Explicit PLATFORM=rgdsplus with SDCARD_PATH=/mnt/sdcard works.
LOG_DIR="$WORK_DIR/logs-rgdsplus"
CAPTURE="$WORK_DIR/capture-rgdsplus"
env -i PATH="$PATH" PLATFORM=rgdsplus SDCARD_PATH=/mnt/sdcard \
    USERDATA_PATH="$WORK_DIR/userdata-rgdsplus" LOGS_PATH="$LOG_DIR" \
    CS_TEST_CAPTURE="$CAPTURE" \
    sh "$STANDALONE_PAK/launch.sh"
grep -qx "PLATFORM=rgdsplus" "$CAPTURE"
grep -qx "SDCARD_PATH=/mnt/sdcard" "$CAPTURE"

# Installed under Apps/rgdsplus/*.pak infers rgdsplus without PLATFORM in env.
RGDS_PAK="$WORK_DIR/card/Apps/rgdsplus/CentralScrutinizer.pak"
mkdir -p "$WORK_DIR/card/.system/leaf/platforms/rgdsplus/launcher"
make_pak "$RGDS_PAK"
CAPTURE="$WORK_DIR/capture-inferred"
env -i PATH="$PATH" CS_TEST_CAPTURE="$CAPTURE" \
    sh "$RGDS_PAK/launch.sh"
grep -qx "PLATFORM=rgdsplus" "$CAPTURE"
grep -qx "SDCARD_PATH=$WORK_DIR/card" "$CAPTURE"

# UMRK_ENV_FILE can supply PLATFORM when caller did not set it.
ENV_FILE="$WORK_DIR/env.sh"
cat >"$ENV_FILE" <<'EOF'
export PLATFORM=rgdsplus
EOF
LOG_DIR="$WORK_DIR/logs-envfile"
CAPTURE="$WORK_DIR/capture-envfile"
env -i PATH="$PATH" SDCARD_PATH=/mnt/sdcard UMRK_ENV_FILE="$ENV_FILE" \
    USERDATA_PATH="$WORK_DIR/userdata-envfile" LOGS_PATH="$LOG_DIR" \
    CS_TEST_CAPTURE="$CAPTURE" \
    sh "$STANDALONE_PAK/launch.sh"
grep -qx "PLATFORM=rgdsplus" "$CAPTURE"

echo "PASS tests/smoke/test_launch_platform.sh"
