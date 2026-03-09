"""Test script for IBM Docs MCP Server"""

from ibm_docs.scraper import IBMDocsScraper
from ibm_docs.config_loader import ConfigLoader
import asyncio
import sys
from pathlib import Path

# プロジェクトのsrcディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent / "src"))


def print_section(title: str):
    """Print a section header"""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def print_success(message: str):
    """Print success message"""
    print(f"✓ 成功: {message}")


def print_error(message: str):
    """Print error message"""
    print(f"✗ エラー: {message}")


def print_info(message: str):
    """Print info message"""
    print(f"ℹ {message}")


def test_config_loader():
    """Test configuration loader"""
    print_section("設定ファイルのテスト")

    try:
        config = ConfigLoader()
        print_success("設定ファイルの読み込み")

        # 製品一覧を取得
        products = config.list_products()
        print_info(f"登録製品数: {len(products)}")

        for product in products:
            status = "✅ 有効" if product['enabled'] else "❌ 無効"
            print(f"  - {product['name']} (v{product['version']}) [{product['id']}] {status}")

        # 有効な製品を取得
        enabled = config.get_enabled_products()
        print_info(f"有効な製品数: {len(enabled)}")

        # グローバル設定を確認
        print_info(f"検索API URL: {config.get_search_api_url()}")
        print_info(f"ブラウザ使用: {config.use_browser()}")
        print_info(f"タイムアウト: {config.get_timeout()}秒")

        return True

    except Exception as e:
        print_error(f"設定ファイルの読み込みに失敗: {str(e)}")
        return False


async def test_search(product_id: str = "spss-modeler"):
    """Test search functionality"""
    print_section(f"検索機能のテスト ({product_id})")

    try:
        config = ConfigLoader()
        scraper = IBMDocsScraper(config)

        # 製品の検証
        try:
            product = scraper.get_product_config(product_id)
            print_success(f"製品の検証: {product['name']}")
        except ValueError as e:
            print_error(f"製品が見つかりません: {str(e)}")
            return False

        # 検索テスト
        keyword = "stream save"
        print_info(f"検索キーワード: '{keyword}'")

        results = scraper.search_docs(product_id, keyword, max_results=3)

        if results:
            print_success(f"検索結果: {len(results)}件")
            for i, result in enumerate(results, 1):
                print(f"\n  {i}. {result['title']}")
                print(f"     URL: {result['url']}")
                print(f"     スニペット: {result['snippet'][:100]}...")
        else:
            print_error("検索結果が見つかりませんでした")
            return False

        return True

    except Exception as e:
        print_error(f"検索に失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_fetch_topic(product_id: str = "spss-modeler"):
    """Test topic fetching"""
    print_section(f"トピック取得のテスト ({product_id})")

    try:
        config = ConfigLoader()
        scraper = IBMDocsScraper(config)

        # トピックパス
        topic_path = "automation-scripting-scripting-language"
        print_info(f"トピックパス: {topic_path}")

        # トピック取得（非同期）
        result = await scraper.fetch_topic_async(product_id, topic_path)

        print_success("トピックの取得")
        print(f"\n  タイトル: {result['title']}")
        print(f"  製品: {result['product']}")
        print(f"  URL: {result['url']}")
        print(f"  コンテンツ長: {len(result['content'])}文字")

        if len(result['content']) > 100:
            print(f"\n  コンテンツプレビュー:\n  {result['content'][:200]}...")

        return True

    except Exception as e:
        print_error(f"トピック取得に失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_product_validation():
    """Test product validation"""
    print_section("製品検証のテスト")

    try:
        config = ConfigLoader()
        scraper = IBMDocsScraper(config)

        # 有効な製品
        enabled_products = config.get_enabled_products()
        for product_id in enabled_products.keys():
            try:
                product = scraper.get_product_config(product_id)
                print_success(f"有効な製品: {product['name']}")
            except ValueError as e:
                print_error(f"製品検証エラー ({product_id}): {str(e)}")

        # 無効な製品
        try:
            scraper.get_product_config("invalid-product")
            print_error("無効な製品が検証を通過しました")
            return False
        except ValueError:
            print_success("無効な製品の検証: 正しくエラーが発生")

        return True

    except Exception as e:
        print_error(f"製品検証に失敗: {str(e)}")
        return False


async def main():
    """Run all tests"""
    print_section("IBM Docs MCP Server - テストスイート")

    results = []

    # 設定ファイルのテスト
    results.append(("設定ファイル", test_config_loader()))

    # 製品検証のテスト
    results.append(("製品検証", test_product_validation()))

    # 検索機能のテスト
    results.append(("検索機能", await test_search()))

    # トピック取得のテスト（オプション - 時間がかかる）
    print_info("\nトピック取得テストをスキップする場合は Ctrl+C を押してください...")
    try:
        await asyncio.sleep(2)
        results.append(("トピック取得", await test_fetch_topic()))
    except KeyboardInterrupt:
        print_info("\nトピック取得テストをスキップしました")

    # 結果サマリー
    print_section("テスト結果サマリー")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ 成功" if result else "✗ 失敗"
        print(f"{status}: {name}")

    print(f"\n合計: {passed}/{total} テスト成功")

    if passed == total:
        print("\n🎉 すべてのテストが成功しました！")
        return 0
    else:
        print(f"\n⚠️  {total - passed}個のテストが失敗しました")
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nテストが中断されました")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n予期しないエラー: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Made with Bob
