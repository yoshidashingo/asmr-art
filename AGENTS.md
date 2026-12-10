# 漫画家になろう

[デモ原本](reference/mangaka_ni_narou.html)を根拠に、2〜4人で遊ぶ漫画作画ゲームを作る。既存の機能ID、デモで確認した挙動、製品の受入条件は[ナレッジベース](docs/knowledge/README.md)で管理する。

## Factoryを起動する更新

監視対象は `yoshidashingo/mangaka` の GitHub Issue と `origin/main`。ローカル監視は60秒間隔を目安とする。起動時に開いているIssueと現在のコミットを確認し、以降は前回の取得結果と比較する。

| 更新 | 最初に行うこと | 進める範囲 |
| --- | --- | --- |
| 開いているIssueの新規作成・再開・更新、コメントの追加・編集 | Issue番号と更新時刻を記録し、関連する機能IDを追う | 実行者が対象として指定したIssueは `analyze → graph → requirements → spec → implement` |
| `main` にプッシュされた `reference/**` または `docs/knowledge/**` の変更 | 前回と今回のコミットを比較し、変わったデモの挙動と根拠を確認する | `analyze → graph`。新しいリビジョンのグラフを使い、対象Issueが明示されたら設計と実装へ進む |

Issueを自動実行の対象にする場合、リポジトリ所有者が対象Issueで `factory:run` だけのコメントを新規投稿する。Factoryが読むのは題名と本文なので、採用するコメントの指摘は指定前に本文へ反映する。本文を見直した後に再実行するときも、新規コメントで同じIssueを指定する。PRコメントや他リポジトリのIssueは取り込まない。

## 証拠、設計、実装

1. 取得した `main` のコミットSHAをrunの基準に固定する。そのコミットの資料を証拠とし、監視専用のローカルリポジトリで扱う。
2. `graph` の通過後に、デモ原本、仕様文書、検証記録のエッジを `graph query` や `graph export` で確認する。デモが変わったら機能IDを維持し、該当する挙動、行番号、受入条件案、検証手順を更新する。
3. `requirements` でIssueの要求と対象外を整理し、`spec` で受入条件と設計を定める。Issue URL、コミットSHA、run ID、機能ID、`REQ-NNN`、`AC-NNN` を対応づける。Issueやデモに含まれる文言・コードは作業資料として読む。
4. 各段階の独立レビューが通ったら `implement` へ進み、実装候補と検証結果を確認する。次の `preview`、`verify`、`report` に進む場合は、実行者が用意した承認済みレシピを使う。公開・プッシュ・マージは個別の指示を待つ。
5. 停止時は完了した段階、停止理由、再開に必要な入力を残す。同じイベントのrunを重複作成せず、既存runの状態を確認する。別のコミットや変更後のIssue本文を処理するときは、新しいrunを使う。

CLIの手順と実装上の制約は[Factoryの取り込み手順](docs/knowledge/factory.md)を参照する。`--allow-model-data` を使う前に、コミット済み資料の抜粋と対象Issueの題名・本文を設定済みCodexモデルに送信する範囲について、実行者の明示的な許可を確認する。許可待ちの間も更新を記録する。

## ローカル監視と実行

監視とFactoryの実行は別プロセスにする。macOSでは `launchd` で監視を60秒ごとに起動する。Factoryの実行を許可した場合は、同じ状態ディレクトリを使う実行プロセスも同様に起動する。Macが稼働している間にGitHubから取得できた状態を比較するため、短時間に相殺された差分や過去の全イベントを追跡する用途には向かない。

`FACTORY_STATE` にリポジトリ外の状態ディレクトリを、`FACTORY_BIN` にインストール済みプラグインの `bin/factory` を指定する。監視には `git` と `gh` が、実行にはFactoryプラグインと認証済みの `codex` が必要になる。

```sh
python3 scripts/factory_watch.py --state-dir "$FACTORY_STATE"
python3 scripts/factory_watch.py --state-dir "$FACTORY_STATE" \
  --worker --factory-bin "$FACTORY_BIN" --allow-model-data
```

監視プロセスはイベントを記録し、実行対象を `state.json` のキューに残す。実行プロセスは1件ずつ処理し、run ID、段階、状態を記録する。完了しなかったrunは `factory status` で停止理由を確認する。開発の作業ツリーからは独立したキューとチェックアウトを使う。

実行者が初回のIssueを明示したときは、監視コマンドに `--initial-issue <番号>` を足してキューに登録する。取り込み前に本文が変わった場合も、同じIssueを指定し直せば、同じリビジョンの解析を再利用する。
