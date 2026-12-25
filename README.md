# vTimer

発表用のタイマーを仮想カメラに映すアプリです（Mac / Windows）。
Zoomなどのビデオ会議で、自分のカメラ映像の代わりにタイマーを表示できます。

![操作画面](docs/window.png)

- カウントダウン（残り時間）とカウントアップ（経過時間）を切り替え可能
- 終了が近づくと黄色、発表時間を過ぎると赤に変わり、そのまま計測を続ける
- 設定は次回起動時も残る

![通常・終了間近・時間超過の表示](docs/states.png)

## 必要なもの

[OBS Studio](https://obsproject.com/) の**インストール**が必要です。OBSに付属する仮想カメラのドライバを使うためで、使用時にOBSを起動する必要はありません。

| OS | 条件 |
| --- | --- |
| Mac | macOS 13以降、OBS 30以降 |
| Windows | 64bit版、OBS 26以降 |

配布用ファイルは [Actions](../../actions/workflows/build.yml) の成功したビルドを開き、Artifactsからダウンロードします（GitHubへのログインが必要で、保存期間は既定で90日です）。Mac版は、ビルドしたMacと同じ種類のCPU（Actionsの場合はAppleシリコン）専用です。

## 初回の準備

1. OBS Studioをインストールする。
2. Macのみ: OBSで「仮想カメラ開始」を一度押し、システム設定でカメラ機能拡張を許可する。その後OBSは終了してよい。
3. vTimerを開く。未署名のため、初回は警告が出る。
   - Mac: 一度開こうとした後、「システム設定 → プライバシーとセキュリティ」で「このまま開く」を選ぶ。
   - Windows: 「詳細情報 → 実行」を選ぶ。

## 使い方

1. vTimerをダブルクリックする。
2. 表示・発表時間・終了前のお知らせを確認する。
3. 「仮想カメラを ON にする」を押す。
4. Zoomなどのカメラで「OBS Virtual Camera」を選ぶ。
5. 発表に合わせてタイマーを操作する。

| 操作 | キー |
| --- | --- |
| スタート / 一時停止 / 再開 | `Space` |
| リセット（次の人へ） | `R` |

キー操作は、vTimerのウィンドウが手前にあるときに使えます。

## 困ったとき

- **仮想カメラをONにできない:** OBSなど、ほかのアプリが仮想カメラを使っていないか確認してください。
- **カメラ一覧に出てこない:** 会議アプリを再起動してください。
- **文字が左右反転して見える:** 自分の画面だけの表示で、通常、相手には正しく見えています。

## 開発

[uv](https://docs.astral.sh/uv/) を使います。

```sh
uv sync
uv run python main.py                         # 起動
uv run pytest                                 # テスト
uv run pyinstaller --noconfirm vtimer.spec    # dist/ に作成
```

ビルドは実行したOS向けのみ作られます。GitHubにpushすると、ActionsがMac版とWindows版の両方をビルドします。

## ライセンス

[GPL-2.0-only](LICENSE)。GPLv2の [pyvirtualcam](https://github.com/letmaik/pyvirtualcam) を利用しているためです。
