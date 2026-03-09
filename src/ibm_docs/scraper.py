"""Generic web scraper for IBM Documentation
IBM製品ドキュメント用汎用Webスクレイパー
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import re
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
import asyncio

from .config_loader import ConfigLoader
from .i18n import get_messages


class IBMDocsScraper:
    """Generic scraper for IBM Documentation with configuration-based approach
    設定ベースアプローチによるIBM製品ドキュメント用汎用スクレイパー
    """

    def __init__(self, config_loader: Optional[ConfigLoader] = None):
        """Initialize scraper
        スクレイパーを初期化

        Args:
            config_loader: Configuration loader instance. If None, creates a new one.
                          設定ローダーインスタンス。Noneの場合は新規作成。
        """
        self.config = config_loader if config_loader else ConfigLoader()
        self.msg = get_messages()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def get_product_config(self, product_id: str) -> Dict:
        """Get product configuration and validate
        製品設定を取得して検証

        Args:
            product_id: Product identifier / 製品識別子

        Returns:
            Product configuration dictionary / 製品設定辞書

        Raises:
            ValueError: If product not found or not enabled
                       製品が見つからないか有効化されていない場合
        """
        product = self.config.get_product(product_id)
        if not product:
            raise ValueError(self.msg.error("product_not_found", product_id=product_id))

        if not product.get('enabled', False):
            raise ValueError(self.msg.error("product_not_enabled", product_id=product_id))

        return product

    async def fetch_topic_async(self, product_id: str, topic_path: str) -> Dict[str, str]:
        """Fetch a specific topic page from IBM documentation (async version)
        IBM製品ドキュメントから特定のトピックページを取得（非同期版）

        Args:
            product_id: Product identifier (e.g., 'spss-modeler')
                       製品識別子（例: 'spss-modeler'）
            topic_path: The topic path (e.g., 'automation-scripting-scripting-language')
                       トピックパス（例: 'automation-scripting-scripting-language'）

        Returns:
            Dictionary with 'title', 'content', 'url', and 'product'
            'title'、'content'、'url'、'product'を含む辞書
        """
        # Validate topic_path to prevent URL injection
        # URLインジェクションを防ぐためtopic_pathを検証
        if not re.match(r'^[a-z0-9-]+$', topic_path):
            raise ValueError(self.msg.error("invalid_topic_path", topic_path=topic_path))

        product = self.get_product_config(product_id)
        base_url = product['base_url']
        url = f"{base_url}?topic={topic_path}"

        if self.config.use_browser():
            return await self._fetch_topic_with_browser_async(product_id, product, topic_path, url)
        else:
            return self._fetch_topic_via_search(product_id, product, topic_path, url)

    async def _fetch_topic_with_browser_async(
        self,
        product_id: str,
        product: Dict,
        topic_path: str,
        url: str
    ) -> Dict[str, str]:
        """Fetch topic page using Playwright (async version)
        Playwrightを使用してトピックページを取得（非同期版）

        Args:
            product_id: Product identifier / 製品識別子
            product: Product configuration / 製品設定
            topic_path: Topic path / トピックパス
            url: Topic URL / トピックURL

        Returns:
            Dictionary with topic information / トピック情報の辞書
        """
        try:
            async with async_playwright() as p:
                # Launch headless browser
                # ヘッドレスブラウザを起動
                browser = await p.chromium.launch(headless=self.config.is_browser_headless())
                try:
                    page = await browser.new_page()

                    # Access the page
                    # ページにアクセス
                    timeout = self.config.get_timeout() * 1000  # Convert to milliseconds / ミリ秒に変換
                    await page.goto(url, wait_until='networkidle', timeout=timeout)

                    # Wait for content to load
                    # コンテンツが読み込まれるまで待機
                    selectors = product.get('selectors', {})
                    content_selector = selectors.get('content', 'article')

                    try:
                        await page.wait_for_selector(content_selector, timeout=10000)
                    except PlaywrightTimeoutError:
                        # Try fallback selector
                        # フォールバックセレクタを試す
                        fallback_selector = selectors.get('fallback_content', 'main')
                        try:
                            await page.wait_for_selector(fallback_selector, timeout=5000)
                        except PlaywrightTimeoutError:
                            pass  # Continue even if timeout / タイムアウトしても続行

                    # Additional wait time (wait for JavaScript execution to complete)
                    # 追加の待機時間（JavaScriptの実行完了を待つ）
                    await asyncio.sleep(self.config.get_wait_for_content())

                    # Get title
                    # タイトルを取得
                    title = self.msg.message("no_title")
                    title_selector = selectors.get('title', 'h1')
                    fallback_title_selector = selectors.get('fallback_title', 'title')

                    for selector in [title_selector, fallback_title_selector]:
                        try:
                            title_elem = await page.query_selector(selector)
                            if title_elem:
                                title = (await title_elem.inner_text()).strip()
                                if title and title != "IBM Documentation":
                                    break
                        except:
                            continue

                    # Get content
                    # コンテンツを取得
                    content = ""
                    for selector in [content_selector, selectors.get('fallback_content', 'main')]:
                        try:
                            content_elem = await page.query_selector(selector)
                            if content_elem:
                                # Get HTML content and parse with BeautifulSoup
                                # HTMLコンテンツを取得してBeautifulSoupでパース
                                html_content = await content_elem.inner_html()

                                # Remove unnecessary elements with BeautifulSoup
                                # BeautifulSoupで不要な要素を削除
                                soup = BeautifulSoup(html_content, 'lxml')

                                # Remove unwanted elements
                                # 不要な要素を削除
                                for unwanted in soup(['script', 'style', 'header', 'footer']):
                                    unwanted.decompose()

                                # Extract text
                                # テキストを抽出
                                content = soup.get_text(separator='\n', strip=True)
                                # Remove excessive whitespace
                                # 過剰な空白を削除
                                content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)

                                if len(content) > 50:  # If there is sufficient content / 十分なコンテンツがある場合
                                    break
                        except Exception:
                            continue

                    if not content or len(content) < 50:
                        # If browser cannot retrieve, fallback to search API
                        # ブラウザでも取得できない場合、検索APIにフォールバック
                        return self._fetch_topic_via_search(product_id, product, topic_path, url)

                    return {
                        'title': title,
                        'content': content,
                        'url': url,
                        'product': product.get('name', product_id)
                    }
                finally:
                    await browser.close()

        except Exception as e:
            # On error, fallback to search API
            # エラー時は検索APIにフォールバック
            return self._fetch_topic_via_search(product_id, product, topic_path, url)

    def _fetch_topic_via_search(
        self,
        product_id: str,
        product: Dict,
        topic_path: str,
        url: str
    ) -> Dict[str, str]:
        """Alternative method to fetch topic using search API
        検索APIを使用してトピックを取得する代替方法

        Args:
            product_id: Product identifier / 製品識別子
            product: Product configuration / 製品設定
            topic_path: Topic path / トピックパス
            url: Topic URL / トピックURL

        Returns:
            Dictionary with topic information / トピック情報の辞書
        """
        try:
            # Extract keywords from topic path
            # トピックパスからキーワードを抽出
            keywords = topic_path.replace('-', ' ')

            # Execute search
            # 検索を実行
            search_results = self.search_docs(product_id, keywords, max_results=10)

            # Find result matching URL
            # URLが一致する結果を探す
            for result in search_results:
                if topic_path in result.get('url', ''):
                    snippet = result.get('snippet', self.msg.message("content_fetch_failed", url=url))
                    content = f"{snippet}\n\n{self.msg.message('browser_access_prompt', url=url)}"
                    return {
                        'title': result.get('title', self.msg.message("no_title")),
                        'content': content,
                        'url': url,
                        'product': product.get('name', product_id)
                    }

            # If no matching result found
            # 一致する結果がない場合
            return {
                'title': self.msg.error("topic_not_found"),
                'content': self.msg.error("topic_details_unavailable", topic_path=topic_path, url=url),
                'url': url,
                'product': product.get('name', product_id)
            }

        except Exception as e:
            return {
                'title': self.msg.error("error_title"),
                'content': self.msg.error("topic_fetch_error", error=str(e), url=url),
                'url': url,
                'product': product.get('name', product_id)
            }

    def search_docs(
        self,
        product_id: str,
        keyword: str,
        max_results: int = 10
    ) -> List[Dict[str, str]]:
        """Search IBM documentation using IBM Docs search API
        IBM Docs検索APIを使用してIBM製品ドキュメントを検索

        Args:
            product_id: Product identifier / 製品識別子
            keyword: Search keyword / 検索キーワード
            max_results: Maximum number of results to return / 返す最大結果数

        Returns:
            List of dictionaries with 'title', 'snippet', 'url', 'product', etc.
            'title'、'snippet'、'url'、'product'などを含む辞書のリスト
        """
        product = self.get_product_config(product_id)
        scope = product['scope']
        language = product.get('language', 'ja')

        from urllib.parse import quote

        # Encode the search query
        # 検索クエリをエンコード
        encoded_query = quote(keyword)
        search_base_url = self.config.get_search_base_url()
        search_url = f"{search_base_url}/{encoded_query}?scope={scope}"

        # IBM Docs Search API endpoint
        # IBM Docs検索APIのエンドポイント
        api_url = self.config.get_search_api_url()

        params = {
            'query': keyword,
            'products': scope,
            'lang': language,
            'size': max_results
        }

        try:
            # Try API
            # APIを試す
            timeout = self.config.get_timeout()
            response = self.session.get(api_url, params=params, timeout=timeout)

            if response.status_code == 200:
                try:
                    data = response.json()
                    return self._parse_api_response(
                        data,
                        keyword,
                        search_url,
                        max_results,
                        product.get('name', product_id)
                    )
                except ValueError:
                    pass  # If not JSON, fallback to traditional method / JSONでない場合は従来の方法にフォールバック

            # If API fails, return search URL
            # APIが失敗した場合、検索URLを返す
            return [{
                'title': self.msg.output("search_keyword", keyword=keyword),
                'snippet': self.msg.message("search_prompt", keyword=keyword),
                'url': search_url,
                'search_url': search_url,
                'product': product.get('name', product_id)
            }]

        except requests.RequestException as e:
            # On error, return search URL
            # エラー時は検索URLを返す
            return [{
                'title': self.msg.output("search_keyword", keyword=keyword),
                'snippet': self.msg.error("search_api_failed", error=str(e)),
                'url': search_url,
                'search_url': search_url,
                'product': product.get('name', product_id)
            }]

    def _parse_api_response(
        self,
        data: Dict,
        keyword: str,
        search_url: str,
        max_results: int,
        product_name: str
    ) -> List[Dict[str, str]]:
        """Parse API response and extract search results
        APIレスポンスをパースして検索結果を抽出

        Args:
            data: API response data / APIレスポンスデータ
            keyword: Search keyword / 検索キーワード
            search_url: Original search URL / 元の検索URL
            max_results: Maximum number of results / 最大結果数
            product_name: Product display name / 製品表示名

        Returns:
            List of search results / 検索結果のリスト
        """
        results = []

        try:
            # IBM Docs API structure: topics key contains array of search results
            # IBM Docs APIの構造: topicsキーに検索結果の配列
            topics = data.get('topics', [])

            if not topics:
                return [{
                    'title': self.msg.output("search_keyword", keyword=keyword),
                    'snippet': self.msg.message("search_prompt", keyword=keyword),
                    'url': search_url,
                    'search_url': search_url,
                    'product': product_name
                }]

            # Parse results
            # 結果をパース
            for topic in topics[:max_results]:
                try:
                    # Extract title (remove HTML tags)
                    # タイトルの抽出（HTMLタグを除去）
                    title = topic.get('title', self.msg.message("no_title"))
                    title = re.sub(r'<[^>]+>', '', title)

                    # Extract URL
                    # URLの抽出
                    url = topic.get('fullurl', '')

                    # Extract snippet (remove HTML tags)
                    # スニペットの抽出（HTMLタグを除去）
                    snippet = topic.get('snippet', '')
                    snippet = re.sub(r'<[^>]+>', '', snippet)

                    # Product information
                    # 製品情報
                    product_info = topic.get('product', {})
                    product_label = product_info.get('label', product_name)
                    product_breadcrumb = topic.get('productBreadCrumb', '')

                    if title and url:
                        results.append({
                            'title': title,
                            'snippet': snippet[:300] + '...' if len(snippet) > 300 else snippet,
                            'url': url,
                            'search_url': search_url,
                            'product': product_label,
                            'breadcrumb': product_breadcrumb
                        })

                except Exception:
                    continue

            if not results:
                return [{
                    'title': self.msg.output("search_keyword", keyword=keyword),
                    'snippet': self.msg.message("search_prompt", keyword=keyword),
                    'url': search_url,
                    'search_url': search_url,
                    'product': product_name
                }]

            return results

        except Exception as e:
            return [{
                'title': self.msg.output("search_keyword", keyword=keyword),
                'snippet': self.msg.error("search_parse_failed", error=str(e)),
                'url': search_url,
                'search_url': search_url,
                'product': product_name
            }]


# Made with Bob
