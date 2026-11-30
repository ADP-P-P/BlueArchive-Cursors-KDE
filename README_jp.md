## [EN](README.md) ❙ [中文](README_zh-cn.md) ❙ 日本語

### KDE Plasma / Linux 移植版 (`BlueArchive-Cursors-KDE`)

本リポジトリは [`makipom/BlueArchive-Cursors`](https://github.com/makipom/BlueArchive-Cursors) の KDE Plasma / XCursor 移植版です。すべての Windows `.cur` / `.ani` カーソル（アニメーション、フレーム間隔、ホットスポットを含む）を `kde/` 配下の KDE Plasma カーソルテーマに変換しています：

* **SVG ベクター + 高解像度ビットマップ版（KDE Plasma 6 / HiDPI 環境推奨）：**
  * `kde/BlueArchive-SVG` — **Blue Archive (SVG)**（`cursors_scalable/` ベクター + `24 / 32 / 48 / 64 / 96` Xcursor）
  * `kde/BlueArchive-Mini-SVG` — **Blue Archive Mini (SVG)**（`cursors_scalable/` ベクター + `24 / 32 / 48 / 64 / 96` Xcursor）
* **オリジナルビットマップ変換版：**
  * `kde/BlueArchive` — **Blue Archive**（元 32px ビットマップから変換）
  * `kde/BlueArchive-Mini` — **Blue Archive Mini**（元 32px ミニ版から変換）
  * `kde/BlueArchive-Millennium` — **Blue Archive (Millennium Edition)**（ミレニアム版 64px）
* `kde/extras/` — 変換済みの追加・実験的カーソル（`Experimental/`、`Millennium-Optional/`）

#### KDE インストール方法
1. 本リポジトリをクローン後、日/英/中対応の対話型インストーラーを実行します（`↑`/`↓` で移動、`Space` で選択、`l` で言語切替、`Enter` で確定）：
   ```bash
   ./install-kde.sh
   ```
   主なオプション：
   * `./install-kde.sh --all` — 全 5 テーマを非対話でインストール
   * `./install-kde.sh --theme BlueArchive-SVG` — 指定したテーマのみインストール（複数回指定可）
   * `./install-kde.sh --lang <ja|en|zh>` — 表示言語を指定（未指定時は自動判定）
   * `./install-kde.sh --system` — `~/.icons/` の代わりに `/usr/share/icons/` へインストール
   * `./install-kde.sh --uninstall` — 対話型（または `--all` / `--theme`）でアンインストール
2. **KDE システム設定 → 外観 / 色とテーマ → カーソル** からテーマを選択するか、端末で以下を実行します：
   ```bash
   plasma-apply-cursortheme BlueArchive-SVG
   # または BlueArchive-Mini-SVG / BlueArchive / BlueArchive-Mini / BlueArchive-Millennium
   ```
3. *（任意）* ソースからテーマを再生成する場合：
   ```bash
   python3 scripts/build_kde_cursors.py                      # ビットマップ版と extras（Pillow が必要）
   QT_QPA_PLATFORM=offscreen python3 scripts/build_svg_cursors.py  # SVG ベクター・高解像度版（PySide6 が必要）
   ```

---

![cursorshoukai-github2 2_20230814](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/0bd49a85-cecb-4559-b06d-7b1e3f43427c)

### <p align="center"> <b> 通常版 </b> </p>
#### 最新リリース ▷ [Blue Archive Cursor Set v0.4.1](https://github.com/makipom/BlueArchive-Cursors/releases/tag/v0.4.1)
スマートフォンゲーム[`「ブルーアーカイブ」`](https://ja.wikipedia.org/wiki/ブルーアーカイブ_-Blue_Archive-)のデザイントーンやその他の公式リソースに合わせて作られたカーソルです。

バージョン番号からわかるように、これは初期リリースです。将来的には一部をゼロから作り直す必要があるかもしれません。


![millenniumshort](https://github.com/makipom/BlueArchive-Cursors/assets/118981482/d90c5c6c-01a4-4f19-b8c2-f6332d2ee39a)
### <p align="center"> <b> ミレニアム版 </b> </p>
#### 最新リリース ▷ [Blue Archive Cursor Set (Millennium Edition) v1.3](https://github.com/makipom/BlueArchive-Cursors/releases/tag/millennium-1.3)
公式中国サイトのオリジナルデザインや、ミレニアムサイエンススクールの学生やイメージに基づいて作られたカーソルです。

### インストール方法
* `Install.inf` ファイルを右クリックし、コンテキストメニューから`「インストール」`を選択します；    
* Windows のカーソル設定でカーソルセットを選択します。

#### Credits
* [《蔚蓝档案》手游官方网站-与你的日常，就是奇迹](https://bluearchive-cn.com) - 公式中国サイトのアイデアと、このセットの基礎となったカーソルデザイントーンに感謝します。
* [Cursor Installer Wizard](https://github.com/iamtalhaasghar/windows-mouse-cursor-installer-wizard) - インストールファイルはこのソフトウェアを使用して作成されました。
