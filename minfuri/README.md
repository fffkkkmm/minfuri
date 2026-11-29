# みんふり
Netflix非公式の同時視聴番組表。映像の配信や自動同期は行いません。

## 公開手順
1. GitHubで公開リポジトリ minfuri を作成し、ZIP内の全ファイル（隠しフォルダ .github を含む）を main ブランチへアップロード。
2. Settings → Pages → Source を GitHub Actions に設定。
3. TMDBで非商用API利用登録を行い、API Read Access Tokenを取得。https://www.themoviedb.org/settings/api
4. Settings → Secrets and variables → Actions → New repository secret に TMDB_TOKEN として登録。トークンを公開ファイルに書かないこと。
5. Actions → Update program → Run workflow。Deploy Pages が続けて動く。必要なら手動実行。
6. https://ユーザー名.github.io/minfuri/ を開く。

毎日日本時間0:15頃に当日・翌日分を作成。翌日分を事前作成するため通常は0時から閲覧可能。Actionsの遅延はあり得ます。選出はTMDB/JustWatchの日本Netflix定額配信情報に基づくランダム選出（人気作品候補、過去紹介を除外）。Netflixでの配信を保証しません。検索リンクを使用し、直接の作品IDは未取得。ポスターは外部CDN。公開前にTMDBの最新利用条件・指定ロゴ表記を確認してください。https://developer.themoviedb.org/docs/faq

データ未作成の日は明示されたサンプルを表示します（画像なし）。正式データは data/YYYY-MM-DD.json。日付選択で過去・翌日へ移動。端末の時計が正確である必要があります。SNS投稿は利用者が確定します。FacebookはURL共有のみ。API未接続のため実際の取得・公開・SNS連携は未検証です。
