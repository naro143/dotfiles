# iTerm2・tmux・Claude Code の設定

普通の tmux（`tmux -CC` ではない）の中で Claude Code やコマンドを動かし、iTerm2 の縦タブに、タブごとの作業と状態・リポジトリとブランチを出す。Claude の入力は Enter で改行、⌘Enter で送信にする。

別の Mac では、このファイルを Claude に読ませて同じ設定を作る。

確かめた版: iTerm2 3.7.10・tmux 3.8a・Claude Code 2.1.353・zsh・macOS 27（2026-12-21）

## 見え方

タブ 1 つに 2 つの行を出す。

- タイトルの行（3 行まで）: そのタブの tmux セッションの全ペインの作業。1 ペイン 1 行で、28 文字で切る
  - Claude のペイン: 状態の印と会話の題名。⏳ 作業中・🙋 返事待ち（質問・承認）・✅ 終わった・❌ エラーで止まった・💤 待機・✳ 状態なし
  - コマンドのペイン: ▶ 実行中・✔ 成功・✘ 失敗と、打った行。✔・✘ は 10 秒以上かかったコマンドだけ
  - そのペインを見ると、✅・❌ は 💤 になり、✔・✘ は消える。見ている間に終わったものには初めから付けない
  - 待機中のシェルと、tig・vim・less・man・top などのペインは出さない。どのペインも出すものが無ければ、今のディレクトリの名前を出す
- カスタムの行: リポジトリの色の印（`tmux/secret.conf` で決める）と `リポジトリ名 (ブランチ)`。git の外はパス（ホームの下は `~` から）

Claude の通知は macOS のバナーだけにする（ベルの音・タブのベルの印は出さない）。

## 前提

- dotfiles を `~/dotfiles` に clone する。`.tmux.conf`・Claude の hooks・`.zshrc` がこのパスを直接書いている
- Homebrew は `/opt/homebrew`（`zsh/.zshrc` がこの PATH を足してから tmux を起動する）
- zsh を開くと `tmux -u` を起動する（`zsh/.zshrc` の先頭）。iTerm2 のタブ 1 つが tmux のセッション 1 つになる
- tmux の新しいペインは `reattach-to-user-namespace` を通してシェルを起動する（`tmux/mac.conf`）。入っていないと、ペインが開いてすぐ閉じる
- Claude のペインは、プロセスの名前が `claude` であることで見分ける（tmux の `#{pane_current_command}`）。手元はネイティブ版の Claude Code
- 入れないもの: iTerm2 のシェル統合・Claude Code Integration・Python API・`tmux -CC`。iTerm2 3.7 の Claude の状態の表示（Session Status）は `tmux -CC` のペインにしか効かないので、tmux の題名で代わりに出している。`tmux -CC` にすると、tmux のステータスバーと枠の色も出なくなる

## 仕組み

1. zsh の hooks（`zsh/command.zsh` の preexec・precmd）と Claude の hooks（`tmux/claude-state.sh`）が、ペインの変数 `@cmd_state`・`@cmd`・`@claude_state` を書く
2. tmux が `set-titles-string` で題名を組み、変わったときに iTerm2 へ送る。1 回に 3 つ続けて送る
   - `OSC 0`: 作業の一覧（`@tab-items`。各件の後ろに U+2028）→ タブのタイトルの行
   - `OSC 1337;SetUserVar=tabMark=…`: 色の印の HTML を base64 にしたもの（`@tab-mark`）→ iTerm2 の変数 `user.tabMark`
   - `OSC 2`: `tmux/tab-repo.sh` の出力 → iTerm2 の変数 `session.terminalWindowName`（窓の題名にも出る）
3. iTerm2 のタイトルの行は、プロファイルの「タイトル」で何も選ばないと、OSC 0 の文字をそのまま出す。カスタムの行は、2 つの変数を HTML で並べる
4. `pane-focus-in` のフックと `@tab-viewing`（前に出ているタブで今見ているペインか）で、見たペインの印を変える

## ファイル

| ファイル | 中身 | git |
| --- | --- | --- |
| `tmux/.tmux.conf` | 題名（`@tab-*`・`set-titles-string`）、見たら印を変えるフック、`allow-passthrough`・`focus-events`・`extended-keys` | 入れる |
| `tmux/tab-repo.sh` | `リポジトリ名 (ブランチ)` を出す | 入れる |
| `tmux/claude-state.sh` | Claude の hooks から `@claude_state` を書く | 入れる |
| `tmux/secret.conf` | リポジトリごとの色（ステータスバー・枠・タブの印） | 入れない（公開しない名前が入る） |
| `zsh/command.zsh` | コマンドの状態（`@cmd_state`・`@cmd`） | 入れる |
| `zsh/directory.zsh` | 今のディレクトリを OSC 7 で知らせる | 入れる |
| `zsh/secret.zsh` | zsh の公開しない設定 | 入れない |
| `iterm/com.googlecode.iterm2.plist` | iTerm2 の設定のすべて | 入れる |
| `claude/keybindings.json` | Enter で改行・⌘Enter で送信 | 入れる |
| `~/.claude/settings.json` | Claude の hooks・通知 | 入れない（ほかの仕事の設定が入る） |

## 手順

1〜4 は Claude がする。5 はユーザーが iTerm2 の画面でする。5 の途中で iTerm2 を起動し直すので、その中で動いている Claude も終わる。終わった後は tmux の中で Claude を起動し直し、6 の確かめに戻る。

### 1. ツールを入れる

```sh
brew install tmux reattach-to-user-namespace jq
brew install --cask iterm2
```

`bin/init/mac.sh` を流した Mac では、`brewfiles/shell` と `brewfiles/cask` で入っている。

### 2. git に無いファイルを置く

リンクより先に置く。`.zshrc` をリンクすると、開いたシェルがすぐ tmux を起動し、`.zshrc` は `zsh/secret.zsh` を、`.tmux.conf` は `tmux/secret.conf` を読む（どちらも無いとエラーが出る）。

- 元の Mac の `~/dotfiles/zsh/secret.zsh` と `~/dotfiles/tmux/secret.conf` を写すのが確実
- 写せないときは、`zsh/secret.zsh` は空のファイルにする。`tmux/secret.conf` は次の形で書く。リポジトリの場所と色はユーザーに聞き、`<org>`・`<repo-a>`・`<repo-b>` と色を置き換える。色を付けないなら空のファイルでよい

```tmux
set -gu status-bg
set -gu status-fg

set -g @repo_key '#{?#{m/r:/<org>/<repo-a>(/|$),#{pane_current_path}},a,#{?#{m/r:/<org>/<repo-b>(/|$),#{pane_current_path}},b,}}'

set -g status-style '#{?#{==:#{E:@repo_key},a},bg=#0085e8#,fg=#000000,#{?#{==:#{E:@repo_key},b},bg=#0068b5#,fg=#000000,bg=#282c34#,fg=#aab2bf}}'
set -g pane-border-style 'fg=#{?#{==:#{E:@repo_key},a},#004274,#{?#{==:#{E:@repo_key},b},#00345a,themelightgrey}}'
set -g pane-active-border-style 'fg=#{?pane_modal_flag,themeblue,#{?pane_marked,thememagenta,#{?synchronize-panes,themered,#{?pane_in_mode,themeyellow,#{?#{==:#{E:@repo_key},a},#0085e8,#{?#{==:#{E:@repo_key},b},#0068b5,themegreen}}}}}}'

set -g @tab-mark '#{?#{==:#{E:@repo_key},a},<a の印の base64>,#{?#{==:#{E:@repo_key},b},<b の印の base64>,}}'
```

印の base64 は次で作る。色は `#` と小文字の 16 進 6 桁。末尾の空白は、印とリポジトリ名の間になる。

```sh
printf '<font color="#0085e8">■</font> ' | base64
```

- `(/|$)` で、`<repo-a>-2` のような名前の続くリポジトリには当たらない。リポジトリの下のフォルダは同じ扱いになる
- base64 には `,`・`}`・`#` が出ないので、format の条件の中にそのまま書ける
- format の条件の値の中のカンマは `#,` と書く（`bg=#0085e8#,fg=#000000`）。16 進は小文字で書く（大文字だと `#F` などが format の別名として展開される）
- 先頭で `status-bg`・`status-fg` を外すのは、これらがあると `status-style` の色より勝つため（下の「変えるとき・罠」にある、テーマの順番の件を見る）

### 3. リンクを張る

既にファイルがあれば退避してから張る（`bin/init/mac.sh` を流した Mac では張ってある）。

```sh
ln -s ~/dotfiles/zsh/.zshrc ~/.zshrc
ln -s ~/dotfiles/tmux/.tmux.conf ~/.tmux.conf
mkdir -p ~/.claude
ln -s ~/dotfiles/claude/keybindings.json ~/.claude/keybindings.json
```

zsh のほかの準備（プラグイン・プロンプトなど）は、このファイルでは扱わない。

### 4. Claude Code の `~/.claude/settings.json`

次を足す。ファイルは置き換えず、既にあるキーに混ぜる。同じイベントに別の hook があるときは、並べるか置き換えるかをユーザーに聞く。

```json
{
  "preferredNotifChannel": "iterm2",
  "hooks": {
    "SessionStart": [{"matcher":"startup|resume|clear","hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh idle"}]}],
    "UserPromptSubmit": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh working"}]}],
    "PreToolUse": [{"matcher":"AskUserQuestion","hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh waiting"}]}],
    "PermissionRequest": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh waiting"}]}],
    "PostToolUse": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh working"}]}],
    "PostToolUseFailure": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh working"}]}],
    "Stop": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh done"}]}],
    "StopFailure": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh error"}]}],
    "Interrupt": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh idle"}]}],
    "SessionEnd": [{"hooks":[{"type":"command","command":"sh ~/dotfiles/tmux/claude-state.sh"}]}]
  }
}
```

- `preferredNotifChannel` を `iterm2_with_bell` にしない。通知 1 回ごとに、ベルの音・タブのベルの印・iTerm2 の「Bell」のバナーが重なる
- hooks に `async` を付けない。後のイベントと順番が入れ替わる
- settings.json は、保存するとすぐ動いている Claude にも効く

### 5. macOS と iTerm2（ユーザーがする）

1. macOS の設定 → 通知 → iTerm2 で、通知を許可する
2. iTerm2 の設定 → General の「Load settings from a custom folder or URL」を入れて、`~/dotfiles/iterm` を選ぶ。「Save changes」は Manually のままにする（既定。Automatically だと、設定を変えるたびにフォルダの plist を書き換える）。今の設定をフォルダへ書き出す（上書きする）かを聞かれたら、しない。メモ・スニペット・アイコンなどのデータファイルも同期するかを聞かれたら、同期しない（dotfiles は公開で、メモやスニペットにはパスワードなどが入りうる）
3. iTerm2 を終了して起動し直す（フォルダの plist を読む）。iTerm2 の中で動いていた Claude も終わる
4. 新しいタブを開く（zsh が tmux を起動する）。手順を進めていたのと同じディレクトリで `claude -c` を起動し、その会話に戻る

起動し直した後に Claude が確かめる（読むだけ）:

```sh
defaults read com.googlecode.iterm2 LoadPrefsFromCustomFolder                           # 1
defaults read com.googlecode.iterm2 PrefsCustomFolder                                   # ~/dotfiles/iterm の絶対パス
defaults read com.googlecode.iterm2 NoSyncNeverRemindPrefsChangesLostForFile_selection  # 1（Manually）
git -C ~/dotfiles status --short iterm/                                                 # 何も出ない
```

この 3 つのキーは、フォルダの plist ではなく、この Mac の iTerm2 の設定にある。`git status` に plist が出たら、フォルダの plist が書き換わっている。ユーザーに伝えてから `git -C ~/dotfiles checkout -- iterm/` で戻し、iTerm2 を起動し直す。

読み込んだ後の値を、次の表で確かめる。手で設定するときも、この表のとおりにする。プロファイルは `Default` の 1 つ。英語の名前は iTerm2 のソースの表記で、画面が日本語なら、同じ場所の対応する項目。

| 画面の場所 | 項目 | 値 | plist のキー |
| --- | --- | --- | --- |
| 外観 → General | Tab bar location | Left | `TabViewType` = 2 |
| 外観 → タブ | Show tab numbers（タブ番号を表示） | 外す | `HideTabNumber` = true |
| 外観 → タブ | Show activity indicator | 外す | `HideActivityIndicator` = true |
| 外観 → タブ | Show new-output indicator | 外す | `ShowNewOutputIndicator` = false |
| プロファイル → 一般 | タイトル | 何も選ばない | `Title Components` = 0 |
| プロファイル → ウインドウ | リッチタブコンテンツを表示 | 入れる | `Show Rich Tab Content` = true |
| プロファイル → ウインドウ →「リッチタブコンテンツ…」 | 行 | タイトル（行数 3・サイズ 小）と、カスタム行（形式 HTML・サイズ 小）の 2 つ | `Tab Content Layout`・`Tab Content Lines` |
| プロファイル → Keys → Key Mappings | ⌘↩ | Send Escape Sequence で `[27;5;13~` | `Keyboard Map` の `0xd-0x100000-0x24-0x1` |
| プロファイル → ターミナル | Report terminal type | xterm-256color | `Terminal Type` |
| プロファイル → ターミナル | 通知センターの通知（Notification Center Alerts） | 入れる | `BM Growl` = true |
| プロファイル → ターミナル →「アラートをフィルタ」（Filter Alerts） | アクティブなセッションからのアラートを抑制する | 入れる | `Suppress Alerts in Active Session` = true |

タブバーの幅（`LeftTabBarWidth`）などの、ほかの見た目の設定も plist に入っていて、読み込めば同じになる。

カスタム行の中身:

```
\(user.tabMark?)\(iterm2.escape_html(string: session.terminalWindowName?))
```

- `?` は、変数が無いときに空にする
- 後半をエスケープするのは、`&`・`<` を含むブランチ名を文字のまま出すため（HTML の行は、変数の値をエスケープせずに入れる）
- ⌘↩ の `[27;5;13~` は Ctrl+Enter（先頭の ESC は iTerm2 が付ける）。tmux が Ctrl+Enter として Claude に渡し、Claude の keybindings で送信にする

### 6. 確かめる

下の「確かめ方」を、tmux の中の Claude が流し、ユーザーが画面で見る。

## 確かめ方

Claude が tmux のペインで流すもの:

```sh
tmux show -gv allow-passthrough                                   # on
tmux show -sv extended-keys                                       # on
tmux show -gv set-titles-string | grep -c 'SetUserVar=tabMark='   # 1
tmux display -p '#{E:@tab-items}'                                 # このセッションの全ペインの件（各件の後ろに U+2028）
tmux display -p '#{E:@tab-mark}' | base64 -d; echo                # 色を付けたリポジトリの中なら <font color="#…">■</font>、外は空
sh ~/dotfiles/tmux/tab-repo.sh "$PWD"                             # リポジトリ名 (ブランチ)
tmux display -p '#{pane_current_command} #{pane_key_mode}'        # Claude から流すと: claude Ext 2
tmux display -p '#{client_termfeatures}'                          # extkeys を含む
tmux list-panes -a -F '#{session_name}:#{window_index}.#{pane_index} #{pane_current_command} claude=#{@claude_state} cmd=#{@cmd_state}'
jq -r '.preferredNotifChannel' ~/.claude/settings.json            # iterm2
jq -r '.hooks | to_entries[] | .key as $e | .value[] | "\($e) \(.matcher // "") \(.hooks[].command)"' ~/.claude/settings.json | grep -c claude-state.sh   # 10
[ -e ~/.claude/keybindings.json ] && readlink ~/.claude/keybindings.json   # ~/dotfiles/claude/keybindings.json の絶対パス
```

`list-panes` では、Claude に送った後のペインが `claude=working`、別のタブで 10 秒以上のコマンドを終えたペインが `cmd=ok` になる。

ユーザーが画面で見るもの:

- タブのタイトルの行に作業、カスタムの行に印と `リポジトリ名 (ブランチ)` が出る
- Claude に送ると ⏳ になる。別のタブにいる間に終わると ✅ になり、そのタブを開くと 💤 になる
- Enter と Shift+Enter で改行、⌘Enter で送信になる
- 別のタブの Claude が承認を 6 秒ほど待つと、バナーが 1 つ出る（ベルの音・タブの印は無い）。見ているタブからは出ない

## 変えるとき・罠

- 設定を変えたとき、動いている tmux に `.tmux.conf` を丸ごと `source-file` し直さない（テーマのスクリプトが流れ直し、`terminal-features` が重なる）。変えた行だけを `tmux set …` で入れるか、その行だけを書いたファイルを `source-file` する
- 試すときは使い捨てのサーバー（`-L`）で、ペインは `sleep` にする（zsh を起動すると rc と hooks が動く）:

  ```sh
  tmux -L test -f ~/.tmux.conf new -d -s t -c <リポジトリのディレクトリ> 'sleep 60'
  tmux -L test display -p -t t '#{E:@tab-mark}' | base64 -d; echo
  tmux -L test kill-server
  ```

- テーマの順番: `.tmux.conf` は `tmux/secret.conf` を読んだ後に、テーマ（`tmux/color-themes/onedark.tmux`）を流す。テーマが `status-bg`・`status-fg` を設定し直すので、新しく起動した tmux では、ステータスバーがリポジトリの色にならない（tmux 3.8a で確かめた。枠の色とタブの印は影響を受けない）。動いている tmux では `tmux set -gu status-bg` と `tmux set -gu status-fg` で直る
- `extended-keys` を後から on にしても、attach 済みのクライアントには効かない（Shift+Enter・⌘Enter が届かない）。`tmux detach-client -E 'tmux -u attach -t <セッション>'` でつなぎ直す。つなぎ直した直後は、裏のタブも「見ている」扱いになるので、各タブを 1 回開く。届かないときは、確かめ方の `client_termfeatures`（extkeys）と `pane_key_mode`（Claude のペインで Ext 2）を見る
- iTerm2 の「タイトル」を変えても、題名を受け取ったことのあるタブは追従しない（iTerm2 がそのセッションだけの設定を持つ）。開いているタブは「セッション → セッションを編集… → 一般 → タイトル」で 1 つずつ直す。「ジョブ」が残ると、末尾に「(tmux)」が付く
- iTerm2 の「Save Now」で「Overwrite it?」と聞かれたら、フォルダの plist が iTerm2 の起動後に変わっている（git pull など）。上書きすると、その変更が消える
- 「Show tab numbers」を変えても、開いているタブには効かない（番号が変わったタブと新しいタブだけ）。先頭のタブを末尾へドラッグして戻すと、全部に効く
- タイトルの行のサイズは「小」にする。標準だと 1 件目が折り返し、3 件目が隠れる
- 題名に改行は使えない（iTerm2 は OSC 0・1・2 を最初の改行で切る）。件の区切りは U+2028 にする
- Claude は `allow-passthrough` が on のときだけ、通知を tmux の外へ送る。その前から動いている Claude は起動し直す（`/exit` → `claude -c`）
- zsh の hooks を変えたら、開いているシェルは `source ~/.zshrc` するか開き直す

## 使わないことにしたもの

- タブの色（`OSC 1337;SetColors=tab=…`）: 色のあるタブが 1 つでもあると、選んでいないタブの文字が薄くなる（alpha 0.8。macOS 26 以降のタブの見た目で、変える設定は無い）。代わりにカスタムの行に HTML の印を出す
- 印を OSC 2 に入れること: OSC 2 は窓の題名にも出るので、タグがそのまま見える。印は SetUserVar で別に送る（変数の名前に `.` は使えない）
- サブタイトルの行: 題名で付いたセッションだけのサブタイトルは、リッチタブの行に出ない
- 作業中のバー（OSC 9;4）の hooks: iTerm2 は 15 秒報告が無いと消すので、送信のときに 1 回送るだけでは続かない
- タブの右の印（activity・new-output・ベル）: タイトルの行の状態と重なる

## 一次情報

- Claude Code: https://code.claude.com/docs/en/terminal-config.md （tmux）・ https://code.claude.com/docs/en/keybindings
- iTerm2: https://iterm2.com/documentation-session-status.html ・ https://iterm2.com/claude-code-integration.html
- iTerm2 のソース（https://github.com/gnachman/iTerm2 の 3.7.10）: `sources/TerminalView/TabContentModel.swift`（リッチタブの行・HTML）・`sources/Language/BuiltInFunctions/iTermSessionTitleBuiltInFunction.m`（タイトル）・`sources/VT100/VT100Terminal.m`（SetUserVar・題名の改行）・`sources/Settings/iTermPreferences.h`（設定の保存のモード）
