# Blockintosh 简体中文语言包

为 Apple 芯片 Mac 上的 [Blockintosh](https://github.com/multision/BedrockOnMacOS) 提供简体中文界面。覆盖首次设置、账号、游戏导航、《我的世界：地下城》安装管理、模组、常规设置与部分图形设置。英文原文没有对应译文时会原样显示。

**仅适配 [Blockintosh 0.7.1 Beta · Build 85](https://github.com/multision/BedrockOnMacOS/releases/tag/v0.7.1-beta.85)。** 这是社区维护的非官方源码补丁。上游没有提供本项目所需的语言包接口，因此安装时会在本机重新编译启动器主程序，并用本机临时签名替换原厂签名。请在安装前了解以下限制。

- 汉化模式停用 Sparkle 应用内更新。升级 Blockintosh 前请先[恢复原版](#恢复原版)。
- macOS 可能要求你重新登录。若系统拒绝打开，请恢复官方应用。无需关闭 Gatekeeper 或 SIP。
- 部分动态提示、日志、在线内容和微软登录页面仍是英文。语言包只修改启动器界面，不翻译游戏本体，也不提供游戏、账号或授权。

## 安装前检查

| 项目 | 要求 |
| --- | --- |
| 设备 | Apple 芯片 Mac。已在 M1 Pro、macOS 27.3 上测试主要界面 |
| 原版 | 将官方 Apple 芯片版放在 `/Applications/Blockintosh.app`，先确认能正常启动 |
| 构建工具 | Git、Python 3.9+、Swift 编译器和 macOS 26.5 SDK。测试使用 Swift 6.4.2 |
| 磁盘与网络 | 需要从 GitHub 拉取上游源码，建议至少预留 5 GB，并在本机 APFS 卷上操作 |

在终端检查工具和默认 SDK 路径。

```sh
git --version
/usr/bin/python3 --version
swiftc --version
ls -d /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk
```

若缺少命令行工具，可运行 `xcode-select --install`。安装最新版工具不保证附带 26.5 SDK。若 26.5 SDK 位于其他位置，可先在同一终端设置 `export BLOCKINTOSH_SDK="/实际路径/MacOSX26.5.sdk"`。本项目尚未验证其他 SDK。

## 安装

1. 在本仓库点 **Code → Download ZIP**，解压后用终端进入包含 `install.command` 的目录。先查看脚本内容，确认接受本地编译和签名。
2. 等待正在进行的下载结束，退出游戏，再按 **⌘Q** 完全退出 Blockintosh。
3. 运行以下命令。构建会核对[上游提交](https://github.com/multision/BedrockOnMacOS/commit/8ec4479cb4cba55f0f7003d634df17c95b911b14)和源码指纹，并备份将被替换的文件。

   ```sh
   zsh install.command
   ```

4. 成功后访达会选中生成的 Blockintosh。按 **⌘C**，再按 **⇧⌘A** 打开“应用程序”，按 **⌥⌘V** 移入，选择**替换**。如果没有出现替换提示，请先核对目标目录。
5. 打开 Blockintosh。选择“我的世界：地下城”，顶部应显示“开始游戏”“模组”“管理安装”“设置”。

> 脚本不会直接覆盖正在使用的应用。编译失败或没有在访达中替换时，原应用保持不变。若已安装汉化，只需调整译文，请直接编辑运行时词典。

## 恢复原版

退出游戏和启动器，在项目目录运行以下命令，然后按安装步骤 4 替换应用。

```sh
zsh restore.command
```

脚本检查当前主程序和备份的 SHA-256，在临时副本上恢复原始文件并验证原厂签名。若提示备份不符，请勿强行覆盖，改用上面的官方发布页重新安装。恢复后词典和备份仍保留在本机。

## 编辑译文

在访达按 **⇧⌘G**，输入以下路径。

```text
~/Library/Application Support/Blockintosh-Languages/
```

编辑其中的 `zh-Hans.json`，保存为 UTF-8 后重启启动器。安装时只补充缺失的词条，保留个人改动。更新旧版汉化时，请先恢复原版，再运行新版安装脚本。请保留同目录的 `original-85` 和 `installed.sha256`，恢复原版要用到它们。

```json
{
  "PLAY": "开始游戏",
  "Manage installation": "管理安装",
  "Settings": "设置"
}
```

## 参与贡献

**修订已有翻译**时，修改仓库的 [zh-Hans.json](zh-Hans.json) 并提交 PR。保留英文键、换行和拼接用的前后空格。请附上页面位置，截图中遮住账号、邮箱、个人路径和验证码。

**新增翻译位置**时，先确认目标是显示文字。不要改动路径、枚举值、环境变量、命令参数或认证字段。[sites.json](sites.json) 按文件记录源码 SHA-256 和一组 `[起始字符位置, 字符数]`，位置按 Python 字符串从 0 开始计算，字符串字面量包含两侧引号。按位置升序记录，构建时倒序插入 `biText(...)`。仅在词典里添加新键不会自动接入新的界面位置。

[prepare.py](prepare.py) 在临时目录中处理源码，并将更新组件替换为禁用状态。[Language.swift](Language.swift) 启动时读取外置词典。[plugin.py](plugin.py) 负责备份、签名、生成安装包和恢复原版。

```sh
# 无需下载上游即可检查词典与位置表
python3 -m unittest -v

# 拉取固定版本并试编译，不安装、不替换应用
python3 prepare.py
```

## 许可与致谢

本项目采用 [GNU AGPL v3](LICENSE)，基于 [multision/BedrockOnMacOS](https://github.com/multision/BedrockOnMacOS) 的 Build 85 开发。仓库仅提供补丁、词典和构建脚本，未附带上游应用、游戏文件或微软凭据。Blockintosh、Minecraft 及相关商标归各自权利人所有。本项目与原作者、Microsoft 和 Mojang 无隶属关系。
