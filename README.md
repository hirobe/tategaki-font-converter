# tategaki-font-converter

縦字形を元の符号位置へ焼き込んだ、縦書き専用の派生フォントを作るコマンドです。

## 何をするものか

OpenType フォントの縦字形（GSUB テーブルの `vert` / `vrt2` 機能による置換先の字形）には、文字コードがありません。そのため、縦書きの shaping を適用しない描画環境（WebKit の SVG テキストなど）では、縦字形を出すことができません。

このコマンドは元のフォントのコピーを作り、縦字形がある文字について `cmap` が指す字形を縦字形へ差し替えます。元の符号位置のまま縦字形が出るので、表示する文字列は書き換えずに済みます。

あわせて、行メトリクスが文字の間隔を広げるフォントでは、行メトリクスも直します。`hhea` の (ascent − descent) が unitsPerEm と異なり、OS/2 の typo 値の合計が unitsPerEm と一致する場合に限り、`hhea` の ascent / descent と OS/2 の usWinAscent / usWinDescent を typo 値に書き換えます。

変換の範囲は `cmap` と、必要な場合だけ行メトリクスに限ります。フォント全体を再保存はせず、作り直した `cmap` テーブルのバイト列だけを元のファイルへ移植するので、字形データなどほかのテーブルは元のバイト列のままです。

差し替えには例外があります。縦書きで表示エンジンが字形を90度回転させる決まりの文字（Unicode の縦書き方向クラスが R / Tr のもの。長音などが該当します）は差し替えません。縦字形を焼き込むと回転で横に戻ってしまうため、元の字形のままエンジンの回転に任せます。判定には UAX #50（Unicode 18.0.0）の範囲表を使います。

## 注意

このフォントは縦書き専用です。元の符号位置で縦字形が出るため、横書きに使うと句読点が縦書きの位置に出ます。縦書きの要素にだけ割り当ててください。

元のフォントファイルは変更しません。同じ入力からは同じバイト列が出ます（決定的な変換です）。

## インストール

uv を使う場合

```sh
uv tool install git+https://github.com/hirobe/tategaki-font-converter
```

pipx を使う場合

```sh
pipx install git+https://github.com/hirobe/tategaki-font-converter
```

依存は fontTools だけです。

## 使い方

```sh
tategaki-font-converter path/to/font.otf
```

元のフォントと同じディレクトリに `<名前>.vertbake.otf` を書きます。

```sh
$ tategaki-font-converter SourceHanSans.otf
wrote SourceHanSans.vertbake.otf
```

リポジトリを clone して、インストールせずに実行することもできます。

```sh
uv run --with fonttools python -m tategaki_font_converter path/to/font.otf
```

Python のライブラリとして使う場合は、`tategaki_font_converter.worker.build_vert_derived(元フォントのパス, 出力先のパス)` を呼びます。

## 背景

漫画編集ツール comicllm の editor で、Safari（WebKit）の SVG 縦書き表示を直すために作った変換です。症状と原因、表示側の対処は technote にまとめています。

- technote/001「Safari（WebKit）の SVG 縦書きでフォントと縦字形が効かない問題と対処」（comicllm リポジトリ内）

元は comicllm の `editor/make_vert_font.py`（コマンドライン）と `editor/vert_font_worker.py`（変換本体）で、このリポジトリはその2ファイルを単独のコマンドとして切り出したものです。対応は次のとおりです。

| このリポジトリ | comicllm |
|---|---|
| `tategaki_font_converter/cli.py` | `editor/make_vert_font.py` |
| `tategaki_font_converter/worker.py` | `editor/vert_font_worker.py` |
