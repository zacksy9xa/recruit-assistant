#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""聘策 · 智能招聘辅助系统 —— 桌面应用启动器。

两种用法：
  1. 源码运行：  python3 desktop.py [--browser] [--port 8765]
  2. 打包运行：  PyInstaller 以 desktop.py 为入口打成 macOS 应用「聘策.app」

启动流程：
  - 计算可写数据目录（打包后为 ~/Library/Application Support/PinCe，源码运行为项目内 data/）
  - 在 8765 起寻找可用端口启动内置 HTTP 服务；若端口上已有一个聘策服务在跑，则直接复用它（单实例）
  - 用原生桌面窗口（pywebview / WKWebView）打开界面；若原生窗口不可用则回退到系统默认浏览器
  - 关闭窗口即退出进程
"""
import json
import os
import socket
import sys
import threading
import time
import traceback
import urllib.request
from http.server import ThreadingHTTPServer
from time import perf_counter

APP_TITLE = "聘策 · 智能招聘辅助系统"
APP_STARTED = perf_counter()


def _prepare_log():
    """把运行日志写到数据目录，窗口模式下未捕获的异常也能留痕。"""
    import server  # 延迟导入，确保 server 已完成路径解析

    os.makedirs(server.DATA_DIR, exist_ok=True)
    log_path = os.path.join(server.DATA_DIR, "pince-desktop.log")
    stream = open(log_path, "a", encoding="utf-8", buffering=1)

    def log(msg):
        try:
            stream.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
        except Exception:
            pass

    return log, log_path


def _alert(message):
    """启动失败时在桌面上给出可见提示（仅 macOS）。"""
    if sys.platform != "darwin":
        return
    try:
        import subprocess

        safe = message.replace("\\", "\\\\").replace('"', '\\"')
        subprocess.run(
            ["osascript", "-e", f'display alert "聘策启动失败" message "{safe}" as critical'],
            timeout=60,
            check=False,
        )
    except Exception:
        pass


def _health(port, timeout=0.8):
    """探测端口上是否是聘策服务；是则返回 health JSON。"""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if data.get("status") == "ok" and str(data.get("engine", "")).startswith("offline-multi-agent"):
            return data
    except Exception:
        return None
    return None


def _port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def _find_port(start, span=20):
    """返回 (port, reused)。优先复用已在运行的聘策实例，否则找一个空闲端口。"""
    for port in range(start, start + span):
        if _port_free(port):
            return port, False
        if _health(port):
            return port, True
    raise RuntimeError(f"{start}~{start + span - 1} 端口均被占用，无法启动服务")


def _open_window(url, log, on_close=None):
    """原生窗口优先，失败回退系统浏览器。返回 True 表示走了原生窗口。"""
    try:
        import webview  # pywebview

        window = webview.create_window(
            APP_TITLE,
            url,
            width=1380,
            height=900,
            min_size=(980, 640),
            background_color="#eef2fa",
            text_select=True,
        )
        log("使用原生窗口（pywebview）打开界面")

        def _after_start(*_args):
            """GUI 循环启动后执行：把应用提到最前并显示窗口，避免被 Stage Manager 收进侧边栏。"""
            try:
                from PyObjCTools import AppHelper
                from AppKit import NSApp

                def _activate():
                    try:
                        if hasattr(NSApp, "activateIgnoringOtherApps_"):
                            NSApp.activateIgnoringOtherApps_(True)
                        else:
                            NSApp.activate()
                    except Exception:
                        log("[debug] activate failed: " + traceback.format_exc())
                    try:
                        window.show()
                    except Exception:
                        pass

                AppHelper.callAfter(_activate)
            except Exception:
                log("[debug] activate 不可用：" + traceback.format_exc())

            if os.environ.get("PINCE_DEBUG") == "1":
                try:
                    time.sleep(2.5)
                    import AppKit

                    log(f"[debug] NSApp active={AppKit.NSApp.isActive()}")
                    for w in AppKit.NSApp.windows():
                        log(f"[debug] window title={w.title()!r} frame={w.frame()} visible={w.isVisible()} mini={w.isMiniaturized()}")
                except Exception:
                    log("[debug] inspect failed: " + traceback.format_exc())

        webview.start(_after_start, window)
        log("窗口已关闭")
        if on_close:
            on_close()
        return True
    except Exception as exc:  # 原生窗口不可用就退回浏览器
        log(f"原生窗口不可用，回退系统浏览器：{exc!r}")
        log(traceback.format_exc())

    import webbrowser

    webbrowser.open(url)
    log("已在系统浏览器中打开界面，关闭本应用请在终端按 Ctrl+C 或在 Dock 上退出")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    if on_close:
        on_close()
    return False


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    force_browser = "--browser" in argv
    port_arg = None
    if "--port" in argv:
        try:
            port_arg = int(argv[argv.index("--port") + 1])
        except Exception:
            port_arg = None

    log, log_path = _prepare_log()
    log(f"===== 启动 {APP_TITLE}  pid={os.getpid()}  frozen={getattr(sys, 'frozen', False)} =====")

    try:
        import server

        start_port = port_arg or server.PORT
        port, reused = _find_port(start_port)
        url = f"http://127.0.0.1:{port}/"
        httpd = None

        if reused:
            log(f"端口 {port} 已有聘策实例在运行，直接复用：{url}")
        else:
            server.init_database()
            httpd = ThreadingHTTPServer(("127.0.0.1", port), server.Handler)
            httpd.daemon_threads = True
            threading.Thread(target=httpd.serve_forever, name="pince-http", daemon=True).start()
            log(f"服务已启动：{url}  数据目录：{server.DATA_DIR}  资源目录：{server.RESOURCE_DIR}")

        def on_close():
            if httpd is not None:
                try:
                    httpd.shutdown()
                    httpd.server_close()
                except Exception:
                    pass
            log("服务已停止，进程退出")
            os._exit(0)

        if force_browser:
            import webbrowser

            webbrowser.open(url)
            log("已在系统浏览器中打开界面（在 Dock 上退出或按 Ctrl+C 结束）")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                on_close()
            return 0
        # 原生窗口：正常关闭窗口时 on_close 内部已退出进程
        _open_window(url, log, on_close=on_close)
        return 0
    except Exception as exc:
        log("启动失败：\n" + traceback.format_exc())
        log(f"日志文件：{log_path}")
        _alert(f"{exc}\n\n日志：{log_path}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
