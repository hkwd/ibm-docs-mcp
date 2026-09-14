"""MCP Server for IBM Documentation (Configuration-based) — mcp v2 / FastMCP"""

from mcp.server.mcpserver import MCPServer as FastMCP

from .scraper import IBMDocsScraper
from .config_loader import ConfigLoader
from .i18n import get_messages

# サーバーインスタンスを作成
mcp = FastMCP("ibm-docs")

# 設定ローダーとスクレイパーを作成
config = ConfigLoader()
scraper = IBMDocsScraper(config)

# メッセージインスタンスを取得
msg = get_messages()


@mcp.tool(description="IBM 製品ドキュメントをキーワードで検索します / Search IBM product documentation by keyword")
async def search_ibm_docs(
    product_id: str,
    keyword: str,
    max_results: int = 5,
) -> str:
    """IBM ドキュメントをキーワード検索する"""
    try:
        product = scraper.get_product_config(product_id)
        product_name = product.get('name', product_id)
    except ValueError as e:
        return f"{msg.error('error_title')}: {str(e)}\n\n{msg.error('check_products')}"

    try:
        results = scraper.search_docs(product_id, keyword, max_results)
    except Exception as e:
        return msg.error("search_failed", error=str(e))

    if not results:
        return msg.message("no_results", product_name=product_name, keyword=keyword)

    response = msg.output("search_results_title", keyword=keyword)
    response += msg.output("search_product", product=product_name)
    response += msg.output("search_count", count=len(results))

    for i, result in enumerate(results, 1):
        product_info = msg.output("result_product", product=result.get('product', 'N/A')) if result.get('product') else ""
        breadcrumb_info = msg.output("result_breadcrumb", breadcrumb=result.get('breadcrumb', 'N/A')) if result.get('breadcrumb') else ""
        response += msg.output("result_number", number=i, title=result['title'])
        response += msg.output("result_url", url=result['url'])
        response += product_info
        response += breadcrumb_info
        response += msg.output("result_snippet", snippet=result['snippet'])

    return response


@mcp.tool(description="IBM 製品ドキュメントの特定トピックページを取得します / Retrieve a specific topic page from IBM product documentation")
async def get_ibm_topic(
    product_id: str,
    topic_path: str,
) -> str:
    """IBM ドキュメントのトピックを取得する"""
    try:
        scraper.get_product_config(product_id)
    except ValueError as e:
        return f"{msg.error('error_title')}: {str(e)}\n\n{msg.error('check_products')}"

    try:
        result = await scraper.fetch_topic_async(product_id, topic_path)
    except Exception as e:
        return msg.error("topic_fetch_failed", error=str(e))

    response = msg.output("topic_title", title=result['title'])
    response += msg.output("topic_product", product=result['product'])
    response += msg.output("topic_url", url=result['url'])
    response += msg.output("topic_content", content=result['content'])
    return response


@mcp.tool(description="利用可能な IBM 製品の一覧を取得します / Get a list of available IBM products")
def list_ibm_products() -> str:
    """利用可能な IBM 製品一覧を返す"""
    products = config.list_products()

    if not products:
        return msg.error("no_products_configured")

    response = msg.output("product_list_title")
    enabled_products = [p for p in products if p['enabled']]
    disabled_products = [p for p in products if not p['enabled']]

    if enabled_products:
        response += msg.output("enabled_products")
        for product in enabled_products:
            response += msg.output("product_header", name=product['name'], version=product['version'])
            response += msg.output("product_id", id=product['id'])
            response += msg.output("product_description", description=product['description'])
            response += msg.output("product_status_enabled")

    if disabled_products:
        response += msg.output("disabled_products")
        for product in disabled_products:
            response += msg.output("product_header", name=product['name'], version=product['version'])
            response += msg.output("product_id", id=product['id'])
            response += msg.output("product_description", description=product['description'])
            response += msg.output("product_status_disabled")

    response += "\n---\n\n"
    response += msg.output("total_products", count=len(enabled_products))
    response += msg.output("usage_instruction")
    return response


def main():
    """サーバーを起動"""
    mcp.run()


if __name__ == "__main__":
    main()


# Made with Bob
