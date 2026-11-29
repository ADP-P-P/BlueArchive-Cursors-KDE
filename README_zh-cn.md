## [EN](README.md) ❙ 中文 ❙ [日本語](https://github.com/makipom/BlueArchive-Cursors/blob/main/README_jp.md)

### KDE Plasma / Linux 移植版（`BlueArchive-Cursors-KDE`）

本仓库为 [`makipom/BlueArchive-Cursors`](https://github.com/makipom/BlueArchive-Cursors) 的 KDE Plasma / XCursor 移植版本。所有 Windows `.cur` 和 `.ani` 光标（含动画帧、帧延迟、热点坐标以及 `24 / 32 / 48 / 64` 多尺寸）均已转换为原生 X11/Wayland `Xcursor` 主题并放置在 `kde/` 目录下：

* `kde/BlueArchive` — **Blue Archive**（普通版）
* `kde/BlueArchive-Mini` — **Blue Archive Mini**（迷你版）
* `kde/BlueArchive-Millennium` — **Blue Archive (Millennium Edition)**（千年版）
* `kde/extras/` — 额外转换的可选/实验性光标（`Experimental/`、`Millennium-Optional/`）

#### KDE 安装方法
1. 克隆本仓库后直接运行安装脚本：
   ```bash
   ./install-kde.sh
   ```
   也可手动将 `kde/BlueArchive`、`kde/BlueArchive-Mini`、`kde/BlueArchive-Millennium` 复制到 `~/.local/share/icons/`（如需系统级安装到 `/usr/share/icons/`，可加 `--system` 参数；卸载使用 `./install-kde.sh --uninstall`）。
2. 在 **KDE 系统设置 → 外观 / 颜色和主题 → 光标** 中选择对应主题，或在终端中运行：
   ```bash
   plasma-apply-cursortheme BlueArchive
   # 或 BlueArchive-Mini / BlueArchive-Millennium
   ```
3. *（可选）* 如需从原始 `.cur`/`.ani` 文件重新生成全部 KDE 光标主题（需要 Python 3 和 Pillow）：
   ```bash
   python3 scripts/build_kde_cursors.py
   ```

---

![cursorshoukai-github2 2_20230814](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/0bd49a85-cecb-4559-b06d-7b1e3f43427c)

### <p align="center"> <b> 普通版 </b> </p>
#### 最新发布 ▷ [Blue Archive Cursor Set v0.4.1](https://github.com/makipom/BlueArchive-Cursors/releases/tag/v0.4.1)
这些光标旨在补充手机游戏 [`《碧蓝档案》`](https://bluearchive-cn.com/)的设计风格，以及与其相关的其他官方资源。

从版本号可以看出，这是一个早期版本；可能需要在适当的时候从头开始重新设计其中的一些。


![millenniumshort](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/d90c5c6c-01a4-4f19-b8c2-f6332d2ee39a)
### <p align="center"> <b> 千年版 </b> </p>
#### 最新发布 ▷ [Blue Archive Cursor Set (Millennium Edition) v1.3](https://github.com/makipom/BlueArchive-Cursors/releases/tag/millennium-1.3)
这些光标大致基于官方中文网站的原始设计，以及千年科学学园的学生和图像。

### 安装
* 右键点击 `Install.inf` 文件，并在上下文菜单中选择安装选项;
* 在 Windows 光标设置中选择光标集。

#### 致谢
* [《蔚蓝档案》手游官方网站-与你的日常，就是奇迹](https://bluearchive-cn.com) - 感谢游戏的官方中文网站提供的创意和成为本光标集设计基调的基础。 
* [Cursor Installer Wizard](https://github.com/iamtalhaasghar/windows-mouse-cursor-installer-wizard) - 安装文件是使用此软件创建的。
