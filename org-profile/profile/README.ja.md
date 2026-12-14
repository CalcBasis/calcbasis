<div align="center">

# CalcBasis

**AI エージェントのための、信頼できる工学計算。**

**[English](https://github.com/CalcBasis) · [简体中文](https://github.com/CalcBasis/.github/blob/main/profile/README.zh-CN.md) · [日本語](https://github.com/CalcBasis/.github/blob/main/profile/README.ja.md) · [한국어](https://github.com/CalcBasis/.github/blob/main/profile/README.ko.md) · [Deutsch](https://github.com/CalcBasis/.github/blob/main/profile/README.de.md) · [Français](https://github.com/CalcBasis/.github/blob/main/profile/README.fr.md) · [Español](https://github.com/CalcBasis/.github/blob/main/profile/README.es.md)**

</div>

> [!NOTE]
> CalcBasis は**開発初期段階**です。利用可能なリリースはまだなく、PyPI と npm のパッケージは名前の確保のみです。進捗は本 Organization の Star / Watch でご確認ください。

## 何を作っているか

CalcBasis はオープンソースの工学計算エンジンと [MCP](https://modelcontextprotocol.io) サーバーです。AI エージェントが公式を推測するのではなく、検証可能な工学計算を実行できるようにします。

まずは**機械工学・製造**から始めます：ねじ締結・ボルト結合、溶接、配管。

## 信頼できる理由

- **単位必須**：すべての入出力に単位があり、単位の不整合はエラーになります。
- **適用範囲チェック**：各手法は適用範囲を明記し、範囲外の入力には警告を出します。
- **出典の明示**：すべての結果に、根拠となる規格・参照手法を示します。
- **検証例題**：各手法に計算例題を付け、CI で自動実行します。
- **正誤表の公開**：誤りは修正内容と影響バージョンとともに公開します。

## オープンコア

- コアエンジンは **AGPL-3.0** ライセンス。セルフホストは永久に無料です。
- 従量課金のクラウドサービスを計画中です。
- コントリビューション歓迎。コントリビューターには CLA への署名をお願いしています。

## リンク

- ウェブサイト：[calcbasis.com](https://calcbasis.com)
- メインリポジトリ：[CalcBasis/calcbasis](https://github.com/CalcBasis/calcbasis)
- パッケージ（現在は名前の確保のみ）：PyPI / npm の `calcbasis`、`calcbasis-mechanical`
