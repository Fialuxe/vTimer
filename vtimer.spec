import sys

a = Analysis(["main.py"], datas=[("LICENSE", ".")])
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, a.scripts, exclude_binaries=True, name="vTimer", console=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="vTimer")
    app = BUNDLE(
        coll,
        name="vTimer.app",
        bundle_identifier="local.vtimer",
        info_plist={
            "NSCameraUsageDescription": "仮想カメラにタイマーを映すために使用します。",
            "NSHighResolutionCapable": True,
        },
    )
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, name="vTimer", console=False)
