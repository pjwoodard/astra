#!/bin/bash
# Build the patched HaLowLink 2 firmware and the test program.
set -euo pipefail

OPENWRT_COMMIT=e0a4d4e301a3bdb422c1bec5cc35bc93c20e12b6 # MorseMicro/openwrt, 3.4-dev

here=$(cd "$(dirname "$0")" && pwd)
work=${1:?usage: build.sh <empty folder>}

mkdir -p "$work"
cd "$work"
git init -q openwrt
cd openwrt
git fetch -q --depth 1 https://github.com/MorseMicro/openwrt "$OPENWRT_COMMIT"
git checkout -q FETCH_HEAD

./scripts/morse_setup.sh -i -b halowlink2
cp "$here"/openwrt/driver-patch/*.patch feeds/morse/essentials/morse_driver/patches/mm81x/
cp -r "$here"/openwrt/halow-linktest package/
echo CONFIG_PACKAGE_halow-linktest=y >> .config
make defconfig
make -j"$(nproc)"

echo "Firmware: $PWD/bin/targets/ramips/mt7621/"
echo "Test program: $(ls $PWD/build_dir/target-*/halow-linktest-*/halow_linktest)"
