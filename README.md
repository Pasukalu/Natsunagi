# 夏凪郵便局 · Natsunagi

沿海边电车线走进邮局，给散步帖盖章，在浅滩看潮水，入夜后到灯塔看烟花。这个仓库收录了 CapeLite 版 VRChat 世界的 Unity 场景、UdonSharp 交互、着色器和 Python 岛屿生成器。

![灯塔与海岬](QA/CapeLite/106%20Cape.jpg)

## 打开工程

1. 克隆仓库，将 [island.zip](https://github.com/Pasukalu/Natsunagi/releases/download/CapeLite/island.zip) 解压到仓库根目录，确认生成 `Work/island.nagi`。模型 SHA256 为 `6BFFB1B1D9A7938FC24E8C304FDF222074B024660EE31D1F91657C283A462984`。
2. 在首次启动 Unity 前准备放映室字体。可将自己有权使用的中文 TrueType 字体放到 `Natsunagi/Assets/Nagi/Art/NagiCinema.ttf`，保留配套 .meta。Windows 安装了 NotoSansSC-VF.ttf 和 Python fonttools 时，也可从仓库根目录运行 `python Tools/cinema_font.py`。
3. 用 VRChat Creator Companion 添加 `Natsunagi/` 工程并恢复 VRChat Base 和 Worlds 3.10.7。原工程使用 Unity 2022.3.22f1c1，目标为 Windows x64。
4. 打开 `Assets/Nagi/Natsunagi.unity`，待 UdonSharp 编译完成后用 ClientSim 试玩。公开场景已清空原世界 ID。配乐 SummerLetters.wav 为一秒静音占位，可自行替换并保留 .meta。

## 从源码探索

- `Natsunagi/Assets/Nagi/Runtime` 包含饮料、刨冰、放映室和其他交互。场景装配、网格导入与检查脚本位于同级 Editor 目录。
- `Tools/island.py` 是模型生成入口。先创建 Work 目录并安装 numpy 和 embreex（原环境使用 4.4.0.post1），再从仓库根目录运行 `python Tools/island.py`。重新生成会覆盖模型和部分生成资源，请在独立副本里操作。
- 关闭 Unity 后可从 PowerShell 运行 `./Tools/Unity.ps1 Check`。原工程的配乐检查、影音处理和部分历史验收脚本依赖未公开的素材及本地工具，无法直接复现全部验收结果。

![傍晚](QA/CapeLite/92%20Evening%20watch.jpg)

## 许可

[MIT](LICENSE) 仅适用于本仓库原创程序代码，包括脚本、着色器和生成器。场景、模型、贴图、插画、音效、截图及其他非代码资源保留版权，未授予再发布或上传世界的许可。第三方组件遵循各自许可。仓库不含 Unity 编辑器、VRChat SDK、原配乐、字体文件或打包世界。
