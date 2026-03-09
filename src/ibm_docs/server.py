"""MCP Server for IBM Documentation (Configuration-based)
IBM製品ドキュメント用MCPサーバー（設定ベース）
"""

import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .scraper import IBMDocsScraper
from .config_loader import ConfigLoader
from .i18n import get_messages

# Create server instance
# サーバーインスタンスを作成
app = Server("ibm-docs")

# Create configuration loader and scraper
# 設定ローダーとスクレイパーを作成
config = ConfigLoader()
scraper = IBMDocsScraper(config)

# Get messages instance (initialized by config loader)
# メッセージインスタンスを取得（設定ローダーで初期化済み）
msg = get_messages()


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools
    利用可能なツールをリスト
    """
    # Get descriptions in current language
    # 現在の言語で説明文を取得
    search_desc = msg.get_tool_description("search_ibm_docs")
    topic_desc = msg.get_tool_description("get_ibm_topic")
    list_desc = msg.get_tool_description("list_ibm_products")

    # Add bilingual comments for clarity
    # 明確性のためにバイリンガルコメントを追加
    return [
        Tool(
            name="search_ibm_docs",
            description=f"{search_desc}\n# EN: Search IBM product documentation by keyword\n# JA: IBM製品ドキュメント内をキーワードで検索します",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": msg.get_tool_param_description("search_ibm_docs", "product_id")
                    },
                    "keyword": {
                        "type": "string",
                        "description": msg.get_tool_param_description("search_ibm_docs", "keyword")
                    },
                    "max_results": {
                        "type": "integer",
                        "description": msg.get_tool_param_description("search_ibm_docs", "max_results"),
                        "default": 5
                    }
                },
                "required": ["product_id", "keyword"]
            }
        ),
        Tool(
            name="get_ibm_topic",
            description=f"{topic_desc}\n# EN: Retrieve a specific topic page from IBM product documentation\n# JA: 特定のIBM製品ドキュメントのトピックページを取得します",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": msg.get_tool_param_description("get_ibm_topic", "product_id")
                    },
                    "topic_path": {
                        "type": "string",
                        "description": msg.get_tool_param_description("get_ibm_topic", "topic_path")
                    }
                },
                "required": ["product_id", "topic_path"]
            }
        ),
        Tool(
            name="list_ibm_products",
            description=f"{list_desc}\n# EN: Get a list of available IBM products\n# JA: 利用可能なIBM製品の一覧を取得します",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls
    ツール呼び出しを処理
    """

    if name == "list_ibm_products":
        # Get product list
        # 製品一覧を取得
        products = config.list_products()

        if not products:
            return [TextContent(
                type="text",
                text=msg.error("no_products_configured")
            )]

        # Format response
        # レスポンスをフォーマット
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

        return [TextContent(type="text", text=response)]

    elif name == "get_ibm_topic":
        product_id = arguments.get("product_id")
        topic_path = arguments.get("topic_path")

        if not product_id:
            error_msg = msg.error("product_id_required") + "\n\n" + msg.error("check_products")
            return [TextContent(
                type="text",
                text=error_msg
            )]

        if not topic_path:
            return [TextContent(
                type="text",
                text=msg.error("topic_path_required")
            )]

        # Validate product
        # 製品の検証
        try:
            product = scraper.get_product_config(product_id)
        except ValueError as e:
            error_msg = f"{msg.error('error_title')}: {str(e)}\n\n{msg.error('check_products')}"
            return [TextContent(
                type="text",
                text=error_msg
            )]

        # Fetch topic (using async version)
        # トピックを取得（非同期版を使用）
        try:
            result = await scraper.fetch_topic_async(product_id, topic_path)
        except Exception as e:
            return [TextContent(
                type="text",
                text=msg.error("topic_fetch_failed", error=str(e))
            )]

        # Format response
        # レスポンスをフォーマット
        response = msg.output("topic_title", title=result['title'])
        response += msg.output("topic_product", product=result['product'])
        response += msg.output("topic_url", url=result['url'])
        response += msg.output("topic_content", content=result['content'])

        return [TextContent(type="text", text=response)]

    elif name == "search_ibm_docs":
        product_id = arguments.get("product_id")
        keyword = arguments.get("keyword")
        max_results = arguments.get("max_results", 5)

        if not product_id:
            error_msg = msg.error("product_id_required") + "\n\n" + msg.error("check_products")
            return [TextContent(
                type="text",
                text=error_msg
            )]

        if not keyword:
            return [TextContent(
                type="text",
                text=msg.error("keyword_required")
            )]

        # Validate product
        # 製品の検証
        try:
            product = scraper.get_product_config(product_id)
            product_name = product.get('name', product_id)
        except ValueError as e:
            error_msg = f"{msg.error('error_title')}: {str(e)}\n\n{msg.error('check_products')}"
            return [TextContent(
                type="text",
                text=error_msg
            )]

        # Search docs
        # ドキュメントを検索
        try:
            results = scraper.search_docs(product_id, keyword, max_results)
        except Exception as e:
            return [TextContent(
                type="text",
                text=msg.error("search_failed", error=str(e))
            )]

        if not results:
            return [TextContent(
                type="text",
                text=msg.message("no_results", product_name=product_name, keyword=keyword)
            )]

        # Format response
        # レスポンスをフォーマット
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

        return [TextContent(type="text", text=response)]

    else:
        return [TextContent(
            type="text",
            text=msg.error("unknown_tool", tool_name=name)
        )]


async def main():
    """Main entry point for the server
    サーバーのメインエントリーポイント
    """
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())


# Made with Bob
