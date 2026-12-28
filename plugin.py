"""Prepare a Finder replacement. Never write inside the installed app."""

import argparse, hashlib, json, plistlib, shutil, subprocess as sp, tempfile
from pathlib import Path
from prepare import BASE, build, check_dict

APP = Path("/Applications/Blockintosh.app")
HOME = Path.home() / "Library/Application Support/Blockintosh-Languages"
BACKUP = HOME / "original-85"
EXE = "MacOS/BedrockOnMacOS"
FILES = (EXE, "_CodeSignature/CodeResources", "CodeResources", "Info.plist")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(app, original=False):
    sp.run(["/usr/bin/codesign", "--verify", "--strict", app], check=True)
    if original:
        info = sp.check_output(
            ["/usr/bin/codesign", "-dv", app], stderr=sp.STDOUT, text=True
        )
        if "TeamIdentifier=TQK8H7V7RP" not in info:
            raise ValueError("无法验证原厂签名")


def save_backup(contents):
    hashes = {f: sha(contents / f) for f in FILES}
    if not BACKUP.exists():
        with tempfile.TemporaryDirectory(dir=HOME) as tmp:
            folder = Path(tmp) / "original"
            for f in FILES:
                (folder / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(contents / f, folder / f)
            (folder / "hashes.json").write_text(json.dumps(hashes))
            folder.rename(BACKUP)
    if json.loads((BACKUP / "hashes.json").read_text()) != hashes or any(
        sha(BACKUP / f) != hashes[f] for f in FILES
    ):
        raise ValueError("已有备份与原版不符，停止安装")


def restore(app):
    hashes = json.loads((BACKUP / "hashes.json").read_text())
    for f in FILES:
        if sha(BACKUP / f) != hashes[f]:
            raise ValueError("备份校验失败")
        shutil.copy2(BACKUP / f, app / "Contents" / f)
    verify(app, True)


def ensure_idle():
    if (
        sp.run(["/usr/bin/pgrep", "-x", "BedrockOnMacOS"], stdout=sp.DEVNULL).returncode
        != 1
    ):
        raise SystemExit("请先退出 Blockintosh（⌘Q）。")


def merge_language(lang, defaults):
    """Only fill missing keys; preserve local translation changes."""
    existing = check_dict(lang) if lang.exists() else {}
    merged = {**check_dict(defaults), **existing}
    if merged == existing:
        return
    with tempfile.TemporaryDirectory(dir=lang.parent) as folder:
        new = Path(folder) / lang.name
        new.write_text(json.dumps(merged, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        check_dict(new)
        if lang.exists():
            shutil.copystat(lang, new)
        new.replace(lang)


def stage(target, directory, binary=None):
    app = directory / target.name
    sp.run(["/bin/cp", "-cR", target, app], check=True)
    if binary is None:
        restore(app)
    else:
        verify(app, True)
        save_backup(app / "Contents")
        lang = HOME / "zh-Hans.json"
        merge_language(lang, BASE / lang.name)
        shutil.copy2(binary, app / "Contents" / EXE)
        sp.run(
            [
                "/usr/bin/codesign",
                "--force",
                "--sign",
                "-",
                "--options",
                "runtime",
                app,
            ],
            check=True,
        )
        verify(app)
        (HOME / "installed.sha256").write_text(sha(app / "Contents" / EXE))
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["install", "restore"])
    install = parser.parse_args().mode == "install"
    ensure_idle()
    if APP.resolve() != APP or not APP.is_dir():
        raise SystemExit("请将 Blockintosh.app 安装到 /Applications")
    info = plistlib.loads((APP / "Contents/Info.plist").read_bytes())
    if (
        info["CFBundleIdentifier"],
        info["CFBundleShortVersionString"],
        info["CFBundleVersion"],
    ) != ("dev.bedrockonmacos.launcher", "0.7.1", "85"):
        raise SystemExit("仅支持 Blockintosh 0.7.1 Build 85")
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    if install:
        verify(APP, True)
    elif sha(APP / "Contents" / EXE) != (HOME / "installed.sha256").read_text().strip():
        raise SystemExit("主程序已更改，停止还原")
    with tempfile.TemporaryDirectory() as tmp:
        binary = build(Path(tmp)) if install else None
        ensure_idle()
        directory = Path(tempfile.mkdtemp(prefix="Blockintosh-", dir=HOME))
        app = stage(APP, directory, binary)
    print("已生成并校验更新包。请在访达中将选中的应用移入“应用程序”，选择“替换”。")
    sp.run(["/usr/bin/open", "-R", app], check=True)


if __name__ == "__main__":
    main()
