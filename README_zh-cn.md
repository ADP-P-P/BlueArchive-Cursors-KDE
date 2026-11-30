## [EN](README.md) ❙ 中文 ❙ [日本語](README_jp.md)

### KDE Plasma / Linux 移植版（`BlueArchive-Cursors-KDE`）

本仓库为 [`makipom/BlueArchive-Cursors`](https://github.com/makipom/BlueArchive-Cursors) 的 KDE Plasma / XCursor 移植版本。所有 Windows `.cur` 和 `.ani` 光标（含动画帧、帧延迟与热点坐标）均已转换为 KDE Plasma 光标主题并放置在 `kde/` 目录下：

* **SVG 矢量 + 高清位图版（推荐 KDE Plasma 6 / 高分屏使用）：**
  * `kde/BlueArchive-SVG` — **Blue Archive (SVG)**（`cursors_scalable/` 矢量 + `24 / 32 / 48 / 64 / 96` 多尺寸 Xcursor）
  * `kde/BlueArchive-Mini-SVG` — **Blue Archive Mini (SVG)**（`cursors_scalable/` 矢量 + `24 / 32 / 48 / 64 / 96` 多尺寸 Xcursor）
* **原版位图转换版：**
  * `kde/BlueArchive` — **Blue Archive**（由原版 32px 位图转换）
  * `kde/BlueArchive-Mini` — **Blue Archive Mini**（由原版 32px 迷你版转换）
  * `kde/BlueArchive-Millennium` — **Blue Archive (Millennium Edition)**（千年版 64px）
* `kde/extras/` — 额外转换的可选/实验性光标（`Experimental/`、`Millennium-Optional/`）

#### KDE 安装方法
1. 克隆本仓库后运行中/英/日三语交互式安装脚本（支持 `↑`/`↓` 移动、`空格` 选择、`l` 切换语言、`Enter` 确认）：
   ```bash
   ./install-kde.sh
   ```
   常用参数：
   * `./install-kde.sh --all` — 非交互直接安装全部 5 套主题
   * `./install-kde.sh --theme BlueArchive-SVG` — 仅安装指定主题（可多次传入）
   * `./install-kde.sh --lang <zh|en|ja>` — 指定界面语言（默认随系统区域自动识别）
   * `./install-kde.sh --system` — 安装到 `/usr/share/icons/`（默认安装到 `~/.icons/`）
   * `./install-kde.sh --uninstall` — 交互式（或配合 `--all` / `--theme`）卸载
2. 在 **KDE 系统设置 → 外观 / 颜色和主题 → 光标** 中选择对应主题，或在终端中运行：
   ```bash
   plasma-apply-cursortheme BlueArchive-SVG
   # 或 BlueArchive-Mini-SVG / BlueArchive / BlueArchive-Mini / BlueArchive-Millennium
   ```
3. *（可选）* 重新构建全部光标主题：
   ```bash
   python3 scripts/build_kde_cursors.py                      # 原版位图主题与 extras（需要 Pillow）
   QT_QPA_PLATFORM=offscreen python3 scripts/build_svg_cursors.py  # SVG 矢量与高清主题（需要 PySide6）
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
