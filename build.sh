#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# 1) 生成 face_v42/ 下的 219 个 PNG 与 daymatter.lua / aod_overlay.lua
python3 build_face_v42.py

# 2) 用 lua5.3 读取 Lua 场景并导出正常屏 / AOD 预览图（也是 bin 的缩略图来源）
python3 make_preview_v42.py

# 3) 打成 S5 双屏 bin
python3 pack_v42.py

echo "OK: dist/watchface-s5-v42-garmin.bin"
