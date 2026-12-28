#!/usr/bin/env bash
# 一键构建 macOS 桌面应用「聘策.app」以及 zip / dmg 分发包。
# 需要：macOS（arm64 或 x86_64）、python3、首次构建可联网安装构建依赖。
# 用法：bash packaging/build_macos.sh
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
echo "项目目录：$ROOT"

# 1) 构建虚拟环境（PyInstaller + pywebview，仅构建期需要，不打进运行时依赖以外的东西）
if [ ! -d .build-venv ]; then
  python3 -m venv .build-venv
  .build-venv/bin/python -m pip install -q --upgrade pip
fi
.build-venv/bin/python -m pip install -q pyinstaller pywebview

# 2) 图标：packaging/icon.html → AppIcon.icns（需要 node + playwright-core + 本机 Chrome）
if [ ! -f packaging/AppIcon.icns ] || [ packaging/icon.html -nt packaging/AppIcon.icns ]; then
  node packaging/render_icon.mjs
fi

# 3) 打包 .app
.build-venv/bin/python -m PyInstaller --noconfirm --clean packaging/pince.spec

# 4) 分发包：zip + dmg
VERSION="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' 'dist/聘策.app/Contents/Info.plist')"
ARCH="$(uname -m)"
NAME="聘策-${VERSION}-macOS-${ARCH}"
ditto -c -k --sequesterRsrc --keepParent "dist/聘策.app" "dist/${NAME}.zip"
rm -f "dist/${NAME}.dmg"
hdiutil create -volname "聘策" -srcfolder "dist/聘策.app" -ov -format UDZO "dist/${NAME}.dmg" >/dev/null

echo "构建完成："
du -sh "dist/聘策.app" "dist/${NAME}.zip" "dist/${NAME}.dmg"
