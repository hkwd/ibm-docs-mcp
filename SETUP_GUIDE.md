# IBM Docs MCP Server - セットアップガイド

このガイドでは、IBM Docs MCPサーバーのインストールと設定方法を説明します。

## 📋 前提条件

- Python 3.12以上
- pip
- Git（オプション）

## 🚀 インストール手順

### ステップ1: プロジェクトディレクトリに移動

```powershell
cd "C:\Users\<ユーザー名>\.mcp-servers\ibm-docs-mcp"
```

### ステップ2: 依存パッケージのインストール

開発モードでインストール（推奨）:

```powershell
py -m pip install -e .
```

または、requirements.txtから直接インストール:

```powershell
py -m pip install -r requirements.txt
```

### ステップ3: Playwrightブラウザのインストール

```powershell
py -m playwright install chromium
```

### ステップ4: 設定ファイルの確認

`config/products.yaml`を開いて、使用したい製品が有効になっているか確認します：

```yaml
products:
  spss-modeler:
    # ... 設定 ...
    enabled: true  # ← これがtrueになっているか確認
```

## 🧪 動作確認

### テストスクリプトの実行

```powershell
py test_server.py
```

期待される出力:
```
================================================================================
 IBM Docs MCP Server - テストスイート
================================================================================

================================================================================
 設定ファイルのテスト
================================================================================

✓ 成功: 設定ファイルの読み込み
ℹ 登録製品数: 3
  - IBM SPSS Modeler (v19.0.0) [spss-modeler] ✅ 有効
  - IBM Watson Studio (v4.8.0) [watson-studio] ❌ 無効
  - IBM Cloud Pak for Data (v4.8.0) [cloud-pak-data] ❌ 無効
...
```

### MCPサーバーの起動確認

```powershell
py -m ibm_docs.server
```

サーバーが起動すると、標準入出力でMCPプロトコルの通信を待機します。
`Ctrl+C`で終了できます。

## 🔧 Bobへの登録

### ステップ1: MCP設定ファイルを開く

```powershell
notepad C:\Users\<ユーザー名>\.bob\settings\mcp_settings.json
```

### ステップ2: 設定を追加

```json
{
  "mcpServers": {
    "ibm-docs": {
      "command": "python",
      "args": ["-m", "ibm_docs.server"],
      "cwd": "C:\\Users\\<ユーザー名>\\.mcp-servers\\ibm-docs-mcp"
    }
  }
}
```

**重要**: `cwd`パスは実際のプロジェクトディレクトリに合わせて変更してください。

### ステップ3: Bobを再起動

Bobを完全に終了して再起動します。

### ステップ4: 動作確認

Bobで以下のように質問してみます：

```
利用可能なIBM製品を教えて
```

Bobが`list_ibm_products`ツールを使用して製品一覧を表示すれば成功です。

## 📝 製品の追加

### 新しい製品を追加する手順

1. `config/products.yaml`を開く
2. 新しい製品セクションを追加:

```yaml
products:
  # 既存の製品...
  
  # 新しい製品
  your-product-id:
    name: "製品名"
    base_url: "https://www.ibm.com/docs/ja/your-product/1.0.0"
    scope: "YOUR_SCOPE_ID"
    language: "ja"
    version: "1.0.0"
    description: "製品の説明"
    selectors:
      title: "h1"
      content: "article"
      fallback_title: "title"
      fallback_content: "main"
    enabled: true
```

3. スコープIDの調べ方:
   - IBM Docsで製品ページを開く
   - ブラウザの開発者ツール（F12）を開く
   - Networkタブを選択
   - 検索を実行
   - `api/v1/search`へのリクエストを確認
   - `products`パラメータの値がスコープID

4. 設定を保存してBobを再起動

## 🔍 トラブルシューティング

### インストールエラー

**エラー**: `ModuleNotFoundError: No module named 'mcp'`

**解決策**:
```powershell
py -m pip install --upgrade pip
py -m pip install -e .
```

### Playwrightエラー

**エラー**: `playwright._impl._api_types.Error: Executable doesn't exist`

**解決策**:
```powershell
py -m playwright install chromium
```

### 設定ファイルエラー

**エラー**: `Configuration file not found`

**解決策**:
- `config/products.yaml`が存在するか確認
- ファイルパスが正しいか確認
- YAMLの構文エラーがないか確認

### MCPサーバーが起動しない

**チェックリスト**:
1. Pythonバージョンを確認: `py --version` (3.10以上)
2. 依存パッケージを再インストール: `py -m pip install -e .`
3. MCP設定ファイルのパスを確認
4. Bobのログを確認

### 検索結果が表示されない

**原因と解決策**:
- 製品が無効: `config/products.yaml`で`enabled: true`に設定
- スコープIDが間違っている: 正しいスコープIDを確認
- ネットワークエラー: インターネット接続を確認

## 📚 使用例

### 製品一覧の取得

```
ユーザー: 利用可能なIBM製品を教えて
Bob: list_ibm_products()を使用...
```

### ドキュメント検索

```
ユーザー: SPSS Modelerでストリームを保存する方法を教えて
Bob: search_ibm_docs(product_id="spss-modeler", keyword="stream save")を使用...
```

### トピック取得

```
ユーザー: SPSS Modelerのスクリプト言語について詳しく教えて
Bob: get_ibm_topic(product_id="spss-modeler", topic_path="automation-scripting-scripting-language")を使用...
```

## 🔄 アップデート

### 最新版への更新

```powershell
cd "C:\Users\<ユーザー名>\.mcp-servers\ibm-docs-mcp"
git pull  # Gitを使用している場合
py -m pip install -e . --upgrade
```

## 📞 サポート

問題が解決しない場合は、以下を確認してください：

1. `test_server.py`の実行結果
2. Bobのログファイル
3. `config/products.yaml`の内容
4. Pythonとpipのバージョン

---

Made with Bob 🤖