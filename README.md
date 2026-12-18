# 株式会社Rim 企業サイト

静的サイトです。公開するのは `docs/` の中身だけです。

公開URL: https://rimworks.jp/ （電子公告: https://rimworks.jp/notice ）

GitHub Pagesで `main` ブランチの `docs/` を公開しています。反映するには変更をコミットして `main` にpushします。

| ページ | URLのパス |
|---|---|
| トップ | `/` |
| 会社概要 | `/about.html`（旧 `/company` から誘導） |
| 事業内容 | `/business.html` |
| 電子公告 | `/notice` |

## 公告PDFの掲載手順

1. PDFを `docs/documents/notices/` に置く（ファイル名は半角英数字・`-`・`_`。例: `kessan-01.pdf`）
2. `content/notices.json` に追記する

```json
{
  "notices": [
    {
      "category": "financial",
      "title": "第1期決算公告",
      "published_on": "YYYY-MM-DD",
      "file": "kessan-01.pdf"
    }
  ]
}
```

- `category`: `financial`（決算公告）または `other`（その他の公告）
- `published_on`: 実際に掲載する日

3. `python3 build.py` を実行する（入力に不備があるとエラーで停止し、HTMLは変わりません）
4. `python3 serve.py` を起動し、 http://127.0.0.1:8947/notice で確認する
5. コミットして `main` にpushし、公開ページで表示を確認する

`docs/notice.html` は自動生成されるため、直接編集しないでください。公告テンプレートは `content/notice-template.html` です。それ以外のサイト本文は `docs/` の各ページを編集します。
掲載中の公告がない場合は「現在掲載中の公告はございません」が自動表示されます。期間による自動削除はしません。

## 運用上の注意（法務は専門家に確認してください）

- 電子公告ページのURLは登記事項です。変えると変更登記が必要になるため、ドメイン `rimworks.jp`（契約の更新を含む）と `notice` のパスは変更しないでください。GitHubのリポジトリ `rim` の削除、非公開化、Pagesの停止、独自ドメイン設定の解除もしないでください。
- 決算公告を電子公告で行う場合、掲載は定時株主総会の終結の日後5年を経過する日まで継続します（会社法940条1項2号）。期間内は削除や差し替えをしないでください。
- 決算公告以外の法定公告は、原則として電子公告調査機関の調査が必要です（会社法941条）。掲載前に依頼してください。
- 掲載中に閲覧できない状態が続くと公告の効力に影響することがあります（会社法940条3項）。ドメインとGitHubの公開設定を維持してください。

## 会社サイトの更新

SEO・LLMO向けに6つのサービスページ、固有canonical、構造化データ、サイトマップを用意。会社情報と問い合わせ窓口を確認して更新してください。

## 日本語・英語

日本語は `docs/`、英語は `docs/en/` にあります。ヘッダーの言語切り替えは、同じページの別言語版へ移動します。本文を変更する場合は両言語を更新し、canonical・hreflangと `docs/sitemap.xml` を維持してください。画像・CSS・JavaScriptは `docs/assets/` で共有します。

`python3 build.py` は `content/notice-template.html` と `content/notice-template.en.html` から両言語の公告ページを生成します。公告原文・PDFは共通の `content/notices.json` と `docs/documents/notices/` を使用します。
