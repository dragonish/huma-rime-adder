# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['ssl', '_ssl', '_hashlib', 'PyQt6.QtNetwork', 'PyQt6.QtSvg', 'tkinter', 'unittest'],
    noarchive=False,
    optimize=0,
)


def _keep_binary(entry):
    name = entry[0].replace('\\', '/').lower()
    base = name.rsplit('/', 1)[-1]
    # 纯 QtWidgets 栅格渲染，不需要软件 OpenGL 兜底库
    if base == 'opengl32sw.dll':
        return False
    # 未使用网络与 SVG 模块
    if 'qt6network' in base or 'qt6svg' in base:
        return False
    # 未使用 SVG 图标引擎
    if '/plugins/iconengines/' in name:
        return False
    # 未使用触摸设备插件
    if '/plugins/generic/' in name:
        return False
    # 桌面程序不需要最小/离屏平台插件，保留当前平台窗口插件
    if '/plugins/platforms/' in name and ('qminimal' in base or 'qoffscreen' in base):
        return False
    # 图标为内置 PNG，仅保留 ico 插件兜底
    if '/plugins/imageformats/' in name and 'qico' not in base:
        return False
    return True


def _keep_data(entry):
    name = entry[0].replace('\\', '/').lower()
    base = name.rsplit('/', 1)[-1]
    # 只保留中文界面翻译（QMessageBox 标准按钮中文化）
    if '/translations/' in name and base.endswith('.qm'):
        return base in ('qtbase_zh_cn.qm', 'qt_zh_cn.qm')
    # 类型存根运行时无用
    if (name.startswith('pypinyin/') or '/pypinyin/' in name) and base.endswith('.pyi'):
        return False
    return True


a.binaries = [b for b in a.binaries if _keep_binary(b)]
a.datas = [d for d in a.datas if _keep_data(d)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='huma-rime-adder',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='huma-rime-adder',
)
