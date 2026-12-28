"""Build a pinned Blockintosh UI with external language lookup sites."""

import hashlib, json, os, platform, shutil, subprocess as sp, sys, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
TAG = "v0.7.1-beta.85"
COMMIT = "8ec4479cb4cba55f0f7003d634df17c95b911b14"
URL = "https://github.com/multision/BedrockOnMacOS.git"


def check_dict(path):
    def unique(items):
        d = dict(items)
        if len(items) != len(d):
            raise ValueError("存在重复的英文键")
        return d

    data = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)
    if (
        not isinstance(data, dict)
        or not data
        or not all(isinstance(v, str) and v.strip() for v in data.values())
        or path.stat().st_size >= 2000000
    ):
        raise ValueError("语言包格式错误")
    return data


def prepare(source, out):
    lang = check_dict(BASE / "zh-Hans.json")
    files = json.loads((BASE / "sites.json").read_text())
    out.mkdir()
    used = set()
    for name, (digest, sites) in files.items():
        f = source / "native/BedrockOnMacOS/Sources/BedrockOnMacOS" / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError("源码不匹配 " + name)
        text = f.read_text()
        if name in ("LauncherUpdater.swift", "UpdateSheet.swift"):
            shutil.copy2(BASE / name, out / name)
            continue
        for start, size in reversed(sites):
            key = text[start : start + size]
            if key != "rawValue":
                en = json.loads(key)
                if en not in lang:
                    raise ValueError("缺少译文 " + en)
                used.add(en)
            text = text[:start] + "biText(" + key + ")" + text[start + size :]
        # Translate runtime status and multiline help at the point of display.
        if name == "LauncherDiscord.swift":
            text = text.replace("presence.status", "biText(presence.status)")
        if name == "LauncherPages.swift":
            text = text.replace("more: SettingsHelp.backgroundCap", "more: biText(SettingsHelp.backgroundCap)")
        (out / name).write_text(text)
    shutil.copy2(BASE / "Language.swift", out / "Language.swift")
    print(f"已检查 {len(files)} 个源码文件，接入 {len(used)} 条静态译文。", flush=True)


def build(directory, source=None):
    if platform.machine() != "arm64":
        raise SystemExit("仅支持 Apple 芯片 Mac")
    if source is None:
        source = directory / "source"
        sp.run(["git", "clone", "--depth=1", "--branch", TAG, URL, source], check=True)
        if (
            sp.check_output(
                ["git", "-C", source, "rev-parse", "HEAD"], text=True
            ).strip()
            != COMMIT
        ):
            raise ValueError("上游标签已变化")
    ui = directory / "ui"
    prepare(source, ui)
    sdk = Path(
        os.environ.get(
            "BLOCKINTOSH_SDK", "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"
        )
    )
    if not sdk.is_dir():
        raise SystemExit("请指定 BLOCKINTOSH_SDK，指向 macOS 26.5 SDK。")
    binary = directory / "BedrockOnMacOS"
    sp.run(
        [
            "swiftc",
            "-sdk",
            sdk,
            "-j",
            "5",
            "-module-name",
            "BedrockOnMacOS",
            "-parse-as-library",
            "-swift-version",
            "5",
            "-target",
            "arm64-apple-macos15.0",
            *sorted(ui.glob("*.swift")),
            "-o",
            binary,
        ],
        check=True,
    )
    if "Sparkle.framework" in sp.check_output(["otool", "-L", binary], text=True):
        raise ValueError("更新组件仍被链接")
    return binary


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
        print("编译通过，未修改已安装应用。")
