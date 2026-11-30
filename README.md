## EN ❙ [中文](README_zh-cn.md) ❙ [日本語](README_jp.md)

### KDE Plasma / Linux Port (`BlueArchive-Cursors-KDE`)

This repository is the KDE Plasma / XCursor port of [`makipom/BlueArchive-Cursors`](https://github.com/makipom/BlueArchive-Cursors). All Windows `.cur` and `.ani` cursors (including animations, frame timings, and hotspots) have been converted into KDE Plasma cursor themes under `kde/`:

* **SVG Vector + High-DPI Editions (Recommended for KDE Plasma 6 / HiDPI):**
  * `kde/BlueArchive-SVG` — **Blue Archive (SVG)** (`cursors_scalable/` vector + `24 / 32 / 48 / 64 / 96` Xcursor)
  * `kde/BlueArchive-Mini-SVG` — **Blue Archive Mini (SVG)** (`cursors_scalable/` vector + `24 / 32 / 48 / 64 / 96` Xcursor)
* **Original Bitmap Editions:**
  * `kde/BlueArchive` — **Blue Archive** (converted from original 32px `.cur`/`.ani`)
  * `kde/BlueArchive-Mini` — **Blue Archive Mini** (converted from original 32px `.cur`/`.ani`)
  * `kde/BlueArchive-Millennium` — **Blue Archive (Millennium Edition)** (64px)
* `kde/extras/` — Converted optional & experimental cursors (`Experimental/`, `Millennium-Optional/`)

#### KDE Installation
1. Clone this repository and run the trilingual (EN/ZH/JA) interactive installer (`↑`/`↓` to navigate, `Space` to toggle, `l` to switch language, `Enter` to confirm):
   ```bash
   ./install-kde.sh
   ```
   Useful options:
   * `./install-kde.sh --all` — install all 5 themes non-interactively
   * `./install-kde.sh --theme BlueArchive-SVG` — install specific theme(s)
   * `./install-kde.sh --lang <en|zh|ja>` — force UI language (auto-detected by default)
   * `./install-kde.sh --system` — target `/usr/share/icons/` instead of `~/.icons/`
   * `./install-kde.sh --uninstall` — interactive (or `--all` / `--theme`) uninstall
2. Select the theme in **KDE System Settings → Appearance / Colors & Themes → Cursors**, or apply from the terminal:
   ```bash
   plasma-apply-cursortheme BlueArchive-SVG
   # or BlueArchive-Mini-SVG / BlueArchive / BlueArchive-Mini / BlueArchive-Millennium
   ```
3. *(Optional)* Rebuild the themes from source:
   ```bash
   python3 scripts/build_kde_cursors.py                      # Original bitmap themes + extras (requires Pillow)
   QT_QPA_PLATFORM=offscreen python3 scripts/build_svg_cursors.py  # SVG vector + HiDPI themes (requires PySide6)
   ```

---

![cursorshoukai-github2 2_20230814](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/0bd49a85-cecb-4559-b06d-7b1e3f43427c)

### <p align="center"> <b> Regular Edition </b> </p>
#### Latest Release ▷ [Blue Archive Cursor Set v0.4.1](https://github.com/makipom/BlueArchive-Cursors/releases/tag/v0.4.1)
Cursors made to complement the design tones of the smartphone game [`Blue Archive`](https://en.wikipedia.org/wiki/Blue_Archive), as well as other official sources connected to it.

As you can see from the version number - this is an early release; probably will have to rework some of them from the ground up when time comes.


![millenniumshort](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/d90c5c6c-01a4-4f19-b8c2-f6332d2ee39a)
### <p align="center"> <b> Millennium Edition </b> </p>
#### Latest Release ▷ [Blue Archive Cursor Set (Millennium Edition) v1.3](https://github.com/makipom/BlueArchive-Cursors/releases/tag/millennium-1.3)
Cursors made loosely based on the original designs from the official Chinese website, as well as Millennium Science School students and imagery.

### Installation
* Right click the `Install.inf` file and choose `Install` option in the context menu;
* Choose the cursor set in the Windows cursor settings.

#### Credits
* [《蔚蓝档案》手游官方网站-与你的日常，就是奇迹](https://bluearchive-cn.com) - official Chinese site of the game for the idea, and cursor design tones that became the base for this set.
* [Cursor Installer Wizard](https://github.com/iamtalhaasghar/windows-mouse-cursor-installer-wizard) - installation file was created using this software.
