#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KDE_DIR="${SCRIPT_DIR}/kde"

THEME_NAMES=(
    "BlueArchive-SVG"
    "BlueArchive-Mini-SVG"
    "BlueArchive"
    "BlueArchive-Mini"
    "BlueArchive-Millennium"
)

# Default selection for install mode: SVG themes + Millennium
DEFAULT_SELECTED=(1 1 0 0 1)

TARGET_DIR="${HOME}/.icons"
UNINSTALL=0
INSTALL_ALL=0
SHOW_HELP=0
EXPLICIT_THEMES=()

detect_locale() {
    local raw="${LC_ALL:-${LC_MESSAGES:-${LANG:-en}}}"
    raw="${raw,,}"
    case "${raw}" in
        zh*) echo "zh" ;;
        ja*) echo "ja" ;;
        *) echo "en" ;;
    esac
}

normalize_lang() {
    local raw="${1,,}"
    case "${raw}" in
        zh|cn|zh-cn|zh_cn|zh-hans|zh_hans) echo "zh" ;;
        en|en-us|en_us|en-gb|en_gb) echo "en" ;;
        ja|jp|ja-jp|ja_jp) echo "ja" ;;
        *) return 1 ;;
    esac
}

UI_LANG="$(detect_locale)"

THEME_DESCS=()
MSG_LANG_BADGE=""
MSG_TITLE_INSTALL=""
MSG_TITLE_UNINSTALL=""
MSG_TARGET_LABEL=""
MSG_CONTROLS=""
MSG_BADGE_INSTALLED=""
MSG_SELECTED_COUNT=""
MSG_WARN_EMPTY=""
MSG_CANCELED=""
MSG_NON_TTY=""
MSG_REMOVED=""
MSG_SKIPPED=""
MSG_INSTALLED=""
MSG_MISSING_DIR=""
MSG_REBUILD_HINT=""
MSG_DONE_HEADER=""
MSG_DONE_STEP1=""
MSG_DONE_STEP2=""
MSG_ERR_THEME_ARG=""
MSG_ERR_UNKNOWN_THEME=""
MSG_ERR_VALID_THEMES=""
MSG_ERR_LANG_ARG=""
MSG_ERR_UNKNOWN_LANG=""
MSG_ERR_UNKNOWN_OPT=""

load_locale() {
    case "${UI_LANG}" in
        zh)
            THEME_DESCS=(
                "Blue Archive (SVG 矢量高清版，推荐)"
                "Blue Archive Mini (SVG 迷你矢量版)"
                "Blue Archive (原版位图 32px 转换)"
                "Blue Archive Mini (原版位图迷你)"
                "Blue Archive Millennium (千年版 64px)"
            )
            MSG_LANG_BADGE="[中文]"
            MSG_TITLE_INSTALL="Blue Archive KDE 光标安装工具"
            MSG_TITLE_UNINSTALL="Blue Archive KDE 光标卸载工具"
            MSG_TARGET_LABEL="目标目录"
            MSG_CONTROLS="操作: ↑/↓(j/k) 移动  空格 选择  a 全选  l 语言  Enter 确认  q/Esc 退出"
            MSG_BADGE_INSTALLED="[已安装]"
            MSG_SELECTED_COUNT="已选择 %d / %d 个主题"
            MSG_WARN_EMPTY="请至少选择一个主题（按空格勾选，或按 q 退出）"
            MSG_CANCELED="已取消操作。"
            MSG_NON_TTY="检测到非交互终端，默认执行 --all。"
            MSG_REMOVED="已移除: %s\n"
            MSG_SKIPPED="未找到（跳过）: %s\n"
            MSG_INSTALLED="已安装: %s\n"
            MSG_MISSING_DIR="缺少主题目录: %s\n"
            MSG_REBUILD_HINT="请先运行 'python3 scripts/build_kde_cursors.py' 和 'python3 scripts/build_svg_cursors.py'。"
            MSG_DONE_HEADER="完成！在 KDE Plasma 中启用光标主题："
            MSG_DONE_STEP1="  1. 打开 系统设置 -> 颜色和主题 -> 光标（或 外观 -> 光标）"
            MSG_DONE_STEP2="  2. 或在终端执行以下命令："
            MSG_ERR_THEME_ARG="错误: --theme 需要指定主题名称。"
            MSG_ERR_UNKNOWN_THEME="错误: 未知主题 '%s'。\n"
            MSG_ERR_VALID_THEMES="可选主题: %s\n"
            MSG_ERR_LANG_ARG="错误: --lang 需要指定语言 (zh / en / ja)。"
            MSG_ERR_UNKNOWN_LANG="错误: 不支持的语言 '%s'（支持 zh / en / ja）。\n"
            MSG_ERR_UNKNOWN_OPT="未知参数: %s\n"
            ;;
        ja)
            THEME_DESCS=(
                "Blue Archive (SVG ベクター高画質版・推奨)"
                "Blue Archive Mini (SVG ミニベクター版)"
                "Blue Archive (オリジナル 32px ビットマップ変換)"
                "Blue Archive Mini (オリジナル ミニ変換)"
                "Blue Archive Millennium (ミレニアム版 64px)"
            )
            MSG_LANG_BADGE="[日本語]"
            MSG_TITLE_INSTALL="Blue Archive KDE カーソルインストーラー"
            MSG_TITLE_UNINSTALL="Blue Archive KDE カーソルアンインストーラー"
            MSG_TARGET_LABEL="対象フォルダ"
            MSG_CONTROLS="操作: ↑/↓(j/k) 移動  Space 選択  a 全選択  l 言語  Enter 確定  q/Esc 終了"
            MSG_BADGE_INSTALLED="[インストール済]"
            MSG_SELECTED_COUNT="選択中: %d / %d テーマ"
            MSG_WARN_EMPTY="1つ以上のテーマを選択してください（Space で選択、q で終了）"
            MSG_CANCELED="操作をキャンセルしました。"
            MSG_NON_TTY="非対話型端末を検出しました。--all で実行します。"
            MSG_REMOVED="削除しました: %s\n"
            MSG_SKIPPED="見つかりません（スキップ）: %s\n"
            MSG_INSTALLED="インストール完了: %s\n"
            MSG_MISSING_DIR="テーマディレクトリが見つかりません: %s\n"
            MSG_REBUILD_HINT="先に 'python3 scripts/build_kde_cursors.py' と 'python3 scripts/build_svg_cursors.py' を実行してください。"
            MSG_DONE_HEADER="完了しました！KDE Plasma でカーソルテーマを適用するには："
            MSG_DONE_STEP1="  1. システム設定 -> 色とテーマ -> カーソル（または 外観 -> カーソル）から選択"
            MSG_DONE_STEP2="  2. または端末で以下のコマンドを実行："
            MSG_ERR_THEME_ARG="エラー: --theme にはテーマ名を指定してください。"
            MSG_ERR_UNKNOWN_THEME="エラー: 不明なテーマ '%s'。\n"
            MSG_ERR_VALID_THEMES="利用可能なテーマ: %s\n"
            MSG_ERR_LANG_ARG="エラー: --lang には言語 (zh / en / ja) を指定してください。"
            MSG_ERR_UNKNOWN_LANG="エラー: 未対応の言語 '%s' です（zh / en / ja を指定してください）。\n"
            MSG_ERR_UNKNOWN_OPT="不明なオプション: %s\n"
            ;;
        *)
            THEME_DESCS=(
                "Blue Archive (SVG vector HiDPI, recommended)"
                "Blue Archive Mini (SVG mini vector)"
                "Blue Archive (original 32px bitmap conversion)"
                "Blue Archive Mini (original mini bitmap)"
                "Blue Archive Millennium (64px edition)"
            )
            MSG_LANG_BADGE="[EN]"
            MSG_TITLE_INSTALL="Blue Archive KDE Cursor Installer"
            MSG_TITLE_UNINSTALL="Blue Archive KDE Cursor Uninstaller"
            MSG_TARGET_LABEL="Target"
            MSG_CONTROLS="Keys: ↑/↓(j/k) Move  Space Toggle  a All  l Lang  Enter Confirm  q/Esc Quit"
            MSG_BADGE_INSTALLED="[Installed]"
            MSG_SELECTED_COUNT="Selected %d / %d themes"
            MSG_WARN_EMPTY="Select at least one theme (Space to toggle, q to quit)"
            MSG_CANCELED="Canceled."
            MSG_NON_TTY="Non-interactive terminal detected; defaulting to --all."
            MSG_REMOVED="Removed: %s\n"
            MSG_SKIPPED="Not found (skipped): %s\n"
            MSG_INSTALLED="Installed: %s\n"
            MSG_MISSING_DIR="Missing theme directory: %s\n"
            MSG_REBUILD_HINT="Run 'python3 scripts/build_kde_cursors.py' and 'python3 scripts/build_svg_cursors.py' first."
            MSG_DONE_HEADER="Done! To apply a cursor theme in KDE Plasma:"
            MSG_DONE_STEP1="  1. Open System Settings -> Colors & Themes -> Cursors (or Appearance -> Cursors)"
            MSG_DONE_STEP2="  2. Or apply via CLI:"
            MSG_ERR_THEME_ARG="Error: --theme requires a theme name."
            MSG_ERR_UNKNOWN_THEME="Error: Unknown theme '%s'.\n"
            MSG_ERR_VALID_THEMES="Valid themes: %s\n"
            MSG_ERR_LANG_ARG="Error: --lang requires a language code (zh / en / ja)."
            MSG_ERR_UNKNOWN_LANG="Error: Unsupported language '%s' (supported: zh / en / ja).\n"
            MSG_ERR_UNKNOWN_OPT="Unknown option: %s\n"
            ;;
    esac
}

load_locale

usage() {
    case "${UI_LANG}" in
        zh)
            cat <<'EOF'
用法: ./install-kde.sh [选项]

Blue Archive KDE Plasma 光标主题交互式 / 命令行安装工具。

可用主题:
  BlueArchive-SVG         Blue Archive (SVG 矢量高清版，推荐)
  BlueArchive-Mini-SVG    Blue Archive Mini (SVG 迷你矢量版)
  BlueArchive             Blue Archive (原版位图 32px 转换)
  BlueArchive-Mini        Blue Archive Mini (原版位图迷你)
  BlueArchive-Millennium  Blue Archive Millennium (千年版 64px)

交互模式按键 (在终端直接运行且未指定 --all/--theme 时):
  ↑ / ↓ 或 k / j   上下移动光标
  空格 (Space)     勾选 / 取消勾选
  a                全选 / 取消全选
  l                实时切换语言 (中文 / EN / 日本語)
  Enter            确认并执行
  q / Esc          取消退出

选项:
  --all            非交互安装全部主题（配合 --uninstall 时卸载全部）
  --theme <名称>   非交互指定单个主题（可重复传入）
  --system         安装/卸载目标改为 /usr/share/icons/（默认 ~/.icons/）
  --uninstall      进入卸载模式
  -l, --lang <语言> 指定界面语言: zh / en / ja（默认随系统区域自动识别）
  -h, --help       显示此帮助信息
EOF
            ;;
        ja)
            cat <<'EOF'
使い方: ./install-kde.sh [オプション]

Blue Archive KDE Plasma カーソルテーマの対話型 / CLI インストーラー。

利用可能なテーマ:
  BlueArchive-SVG         Blue Archive (SVG ベクター高画質版・推奨)
  BlueArchive-Mini-SVG    Blue Archive Mini (SVG ミニベクター版)
  BlueArchive             Blue Archive (オリジナル 32px ビットマップ変換)
  BlueArchive-Mini        Blue Archive Mini (オリジナル ミニ変換)
  BlueArchive-Millennium  Blue Archive Millennium (ミレニアム版 64px)

対話モード操作 (--all / --theme なしで端末から実行時):
  ↑ / ↓ または k / j   カーソル移動
  Space                選択 / 解除
  a                    全選択 / 全解除
  l                    表示言語を切替 (中文 / EN / 日本語)
  Enter                確定して実行
  q / Esc              キャンセル

オプション:
  --all                全テーマを非対話でインストール（--uninstall 時は全削除）
  --theme <テーマ名>   特定テーマを非対話で指定（複数回指定可）
  --system             ~/.icons/ の代わりに /usr/share/icons/ を対象にする
  --uninstall          選択したテーマをアンインストール
  -l, --lang <言語>    表示言語を指定: zh / en / ja（未指定時はシステム設定から自動判定）
  -h, --help           このヘルプを表示
EOF
            ;;
        *)
            cat <<'EOF'
Usage: ./install-kde.sh [OPTIONS]

Interactive or CLI installer for Blue Archive KDE Plasma cursor themes.

Available themes:
  BlueArchive-SVG         Blue Archive (SVG vector HiDPI, recommended)
  BlueArchive-Mini-SVG    Blue Archive Mini (SVG mini vector)
  BlueArchive             Blue Archive (original 32px bitmap conversion)
  BlueArchive-Mini        Blue Archive Mini (original mini bitmap)
  BlueArchive-Millennium  Blue Archive Millennium (64px edition)

Interactive controls (when run in a terminal without --all/--theme):
  ↑ / ↓ or k / j   Move cursor
  Space            Toggle selection
  a                Select all / Deselect all
  l                Cycle UI language (中文 / EN / 日本語)
  Enter            Confirm and execute
  q / Esc          Cancel

Options:
  --all            Install (or with --uninstall, remove) all themes non-interactively
  --theme <name>   Select a specific theme non-interactively (can be repeated)
  --system         Target /usr/share/icons/ instead of ~/.icons/
  --uninstall      Uninstall selected themes from the target directory
  -l, --lang <lang> Set UI language: zh / en / ja (auto-detected by default)
  -h, --help       Show this help message
EOF
            ;;
    esac
}

is_valid_theme() {
    local candidate="$1"
    for name in "${THEME_NAMES[@]}"; do
        if [[ "$name" == "$candidate" ]]; then
            return 0
        fi
    done
    return 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --all)
            INSTALL_ALL=1
            shift
            ;;
        --theme)
            if [[ $# -lt 2 ]]; then
                echo "${MSG_ERR_THEME_ARG}" >&2
                exit 1
            fi
            if ! is_valid_theme "$2"; then
                printf "${MSG_ERR_UNKNOWN_THEME}" "$2" >&2
                printf "${MSG_ERR_VALID_THEMES}" "${THEME_NAMES[*]}" >&2
                exit 1
            fi
            EXPLICIT_THEMES+=("$2")
            shift 2
            ;;
        -l|--lang)
            if [[ $# -lt 2 ]]; then
                echo "${MSG_ERR_LANG_ARG}" >&2
                exit 1
            fi
            if ! UI_LANG="$(normalize_lang "$2")"; then
                printf "${MSG_ERR_UNKNOWN_LANG}" "$2" >&2
                exit 1
            fi
            load_locale
            shift 2
            ;;
        --system)
            TARGET_DIR="/usr/share/icons"
            shift
            ;;
        --uninstall)
            UNINSTALL=1
            shift
            ;;
        -h|--help)
            SHOW_HELP=1
            shift
            ;;
        *)
            printf "${MSG_ERR_UNKNOWN_OPT}" "$1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

if [[ "${SHOW_HELP}" -eq 1 ]]; then
    usage
    exit 0
fi

CURSOR_HIDDEN=0
cleanup() {
    if [[ "${CURSOR_HIDDEN}" -eq 1 ]]; then
        printf '\033[?25h'
        CURSOR_HIDDEN=0
    fi
}
trap cleanup EXIT
trap 'cleanup; exit 130' INT TERM

cycle_language() {
    case "${UI_LANG}" in
        zh) UI_LANG="en" ;;
        en) UI_LANG="ja" ;;
        *) UI_LANG="zh" ;;
    esac
    load_locale
}

run_tui_select() {
    local count=${#THEME_NAMES[@]}
    local cursor=0
    local selected=()
    local installed_flags=()
    local warn_msg=""

    for ((i = 0; i < count; i++)); do
        if [[ -e "${TARGET_DIR}/${THEME_NAMES[$i]}" || -L "${TARGET_DIR}/${THEME_NAMES[$i]}" ]]; then
            installed_flags+=(1)
        else
            installed_flags+=(0)
        fi

        if [[ "${UNINSTALL}" -eq 1 ]]; then
            selected+=("${installed_flags[$i]}")
        else
            selected+=("${DEFAULT_SELECTED[$i]}")
        fi
    done

    local c_reset=$'\033[0m'
    local c_bold=$'\033[1m'
    local c_cyan=$'\033[36m'
    local c_green=$'\033[32m'
    local c_yellow=$'\033[33m'
    local c_dim=$'\033[2m'

    printf '\033[?25l'
    CURSOR_HIDDEN=1

    local lines_drawn=9
    local first_draw=1

    while true; do
        if [[ "${first_draw}" -eq 0 ]]; then
            printf '\033[%dA' "${lines_drawn}"
        fi
        first_draw=0

        local title="${MSG_TITLE_INSTALL}"
        if [[ "${UNINSTALL}" -eq 1 ]]; then
            title="${MSG_TITLE_UNINSTALL}"
        fi

        printf '\033[2K%s%s%s %s%s%s  %s(%s: %s)%s\n' \
            "${c_bold}${c_cyan}" "${title}" "${c_reset}" \
            "${c_yellow}" "${MSG_LANG_BADGE}" "${c_reset}" \
            "${c_dim}" "${MSG_TARGET_LABEL}" "${TARGET_DIR}" "${c_reset}"
        printf '\033[2K%s%s%s\n' "${c_dim}" "${MSG_CONTROLS}" "${c_reset}"
        printf '\033[2K\n'

        local sel_count=0
        for ((i = 0; i < count; i++)); do
            local pointer="  "
            local row_style=""
            if [[ "$i" -eq "$cursor" ]]; then
                pointer="${c_cyan}> ${c_reset}"
                row_style="${c_bold}"
            fi

            local box="[ ]"
            if [[ "${selected[$i]}" -eq 1 ]]; then
                box="${c_green}[x]${c_reset}"
                sel_count=$((sel_count + 1))
            fi

            local badge=""
            if [[ "${installed_flags[$i]}" -eq 1 ]]; then
                badge=" ${c_yellow}${MSG_BADGE_INSTALLED}${c_reset}"
            fi

            printf '\033[2K%s%s %s%-22s%s %s%s\n' \
                "${pointer}" "${box}" "${row_style}" "${THEME_NAMES[$i]}" "${c_reset}" "${THEME_DESCS[$i]}" "${badge}"
        done

        if [[ -n "${warn_msg}" ]]; then
            printf '\033[2K%s%s%s\n' "${c_yellow}" "${warn_msg}" "${c_reset}"
        else
            local count_line=""
            printf -v count_line "${MSG_SELECTED_COUNT}" "${sel_count}" "${count}"
            printf '\033[2K%s%s%s\n' "${c_dim}" "${count_line}" "${c_reset}"
        fi

        warn_msg=""

        local key=""
        IFS= read -rsn1 key || break

        if [[ -z "${key}" ]]; then
            if [[ "${sel_count}" -eq 0 ]]; then
                warn_msg="${MSG_WARN_EMPTY}"
                continue
            fi
            SELECTED_THEMES=()
            for ((i = 0; i < count; i++)); do
                if [[ "${selected[$i]}" -eq 1 ]]; then
                    SELECTED_THEMES+=("${THEME_NAMES[$i]}")
                fi
            done
            break
        elif [[ "${key}" == " " ]]; then
            if [[ "${selected[$cursor]}" -eq 1 ]]; then
                selected[$cursor]=0
            else
                selected[$cursor]=1
            fi
        elif [[ "${key}" == "k" || "${key}" == "K" ]]; then
            cursor=$(((cursor - 1 + count) % count))
        elif [[ "${key}" == "j" || "${key}" == "J" ]]; then
            cursor=$(((cursor + 1) % count))
        elif [[ "${key}" == "a" || "${key}" == "A" ]]; then
            local new_val=1
            if [[ "${sel_count}" -eq "${count}" ]]; then
                new_val=0
            fi
            for ((i = 0; i < count; i++)); do
                selected[$i]="${new_val}"
            done
        elif [[ "${key}" == "l" || "${key}" == "L" ]]; then
            cycle_language
        elif [[ "${key}" == "q" || "${key}" == "Q" ]]; then
            printf '\033[?25h'
            CURSOR_HIDDEN=0
            echo "${MSG_CANCELED}"
            exit 0
        elif [[ "${key}" == $'\x1b' ]]; then
            local seq1=""
            local seq2=""
            if IFS= read -rsn1 -t 0.05 seq1; then
                if [[ "${seq1}" == "[" || "${seq1}" == "O" ]]; then
                    if IFS= read -rsn1 -t 0.05 seq2; then
                        case "${seq2}" in
                            A) cursor=$(((cursor - 1 + count) % count)) ;;
                            B) cursor=$(((cursor + 1) % count)) ;;
                            [0-9])
                                local _drain=""
                                while IFS= read -rsn1 -t 0.01 _drain; do
                                    [[ "${_drain}" == "~" || "${_drain}" =~ [A-Za-z] ]] && break
                                done
                                ;;
                        esac
                    fi
                fi
            else
                printf '\033[?25h'
                CURSOR_HIDDEN=0
                echo "${MSG_CANCELED}"
                exit 0
            fi
        fi
    done

    printf '\033[?25h'
    CURSOR_HIDDEN=0
}

SELECTED_THEMES=()

if [[ "${#EXPLICIT_THEMES[@]}" -gt 0 ]]; then
    SELECTED_THEMES=("${EXPLICIT_THEMES[@]}")
elif [[ "${INSTALL_ALL}" -eq 1 ]]; then
    SELECTED_THEMES=("${THEME_NAMES[@]}")
elif [[ -t 0 ]]; then
    run_tui_select
else
    echo "${MSG_NON_TTY}"
    SELECTED_THEMES=("${THEME_NAMES[@]}")
fi

if [[ "${UNINSTALL}" -eq 1 ]]; then
    for theme in "${SELECTED_THEMES[@]}"; do
        dst="${TARGET_DIR}/${theme}"
        if [[ -e "${dst}" || -L "${dst}" ]]; then
            rm -rf "${dst}"
            printf "${MSG_REMOVED}" "${dst}"
        else
            printf "${MSG_SKIPPED}" "${dst}"
        fi
    done
    exit 0
fi

for theme in "${SELECTED_THEMES[@]}"; do
    if [[ ! -d "${KDE_DIR}/${theme}" ]]; then
        printf "${MSG_MISSING_DIR}" "${KDE_DIR}/${theme}" >&2
        echo "${MSG_REBUILD_HINT}" >&2
        exit 1
    fi
done

mkdir -p "${TARGET_DIR}"

for theme in "${SELECTED_THEMES[@]}"; do
    src="${KDE_DIR}/${theme}"
    dst="${TARGET_DIR}/${theme}"
    rm -rf "${dst}"
    cp -a "${src}" "${dst}"
    printf "${MSG_INSTALLED}" "${dst}"
done

echo ""
echo "${MSG_DONE_HEADER}"
echo "${MSG_DONE_STEP1}"
echo "${MSG_DONE_STEP2}"
for theme in "${SELECTED_THEMES[@]}"; do
    echo "     plasma-apply-cursortheme ${theme}"
done
