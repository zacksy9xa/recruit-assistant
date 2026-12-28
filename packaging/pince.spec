# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置：把「聘策」打成 macOS .app（原生窗口 + 内置 Python 服务）
# 构建：.build-venv/bin/python -m PyInstaller --noconfirm --clean packaging/pince.spec
import os
from PyInstaller.utils.hooks import collect_all

ROOT = os.path.abspath(os.path.join(SPECPATH, os.pardir))

wv_datas, wv_binaries, wv_hiddenimports = collect_all("webview")

datas = [
    (os.path.join(ROOT, "web"), "web"),
    (os.path.join(ROOT, "data", "jds.json"), "data"),
    (os.path.join(ROOT, "data", "resumes.json"), "data"),
    (os.path.join(ROOT, "data", "kb.json"), "data"),
] + wv_datas

hiddenimports = [
    "server",
    "pipeline",
    "pipeline.common",
    "pipeline.job_profile",
    "pipeline.multi_agent",
    "webview.platforms.cocoa",
    "objc",
    "Foundation",
    "AppKit",
    "WebKit",
    "Quartz",
] + wv_hiddenimports

a = Analysis(
    [os.path.join(ROOT, "desktop.py")],
    pathex=[ROOT],
    binaries=wv_binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "numpy", "pandas", "PIL", "matplotlib", "pytest", "unittest"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="聘策",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(SPECPATH, "AppIcon.icns"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="聘策",
)

app = BUNDLE(
    coll,
    name="聘策.app",
    icon=os.path.join(SPECPATH, "AppIcon.icns"),
    bundle_identifier="cn.zacksy9xa.pince",
    version="1.2.0",
    info_plist={
        "CFBundleDisplayName": "聘策",
        "CFBundleName": "聘策",
        "CFBundleShortVersionString": "1.2.0",
        "CFBundleVersion": "1.2.0",
        "LSApplicationCategoryType": "public.app-category.productivity",
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "NSPrincipalClass": "NSApplication",
        "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True, "NSAllowsArbitraryLoads": True},
        "NSHumanReadableCopyright": "专业综合实训-2 项目四 · 张兴瑞",
    },
)
