"""Configuration loader for IBM Docs MCP Server
IBM Docs MCPサーバー用設定ローダー
"""

import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional
import os

from .i18n import get_messages, set_language


class ConfigLoader:
    """Load and manage product configurations from YAML file
    YAMLファイルから製品設定を読み込んで管理
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration loader
        設定ローダーを初期化

        Args:
            config_path: Path to products.yaml file. If None, uses default location.
                        products.yamlファイルへのパス。Noneの場合はデフォルト位置を使用。
        """
        if config_path is None:
            # Search order / 探索順:
            #   1. IBM_DOCS_CONFIG environment variable / 環境変数 IBM_DOCS_CONFIG
            #   2. config/products.yaml in the current directory (MCP "cwd")
            #      カレントディレクトリ（MCP 設定の cwd）の config/products.yaml
            #   3. config/products.yaml in the project root (editable install / source checkout)
            #      プロジェクトルートの config/products.yaml（editable install / ソース実行）
            env_path = os.environ.get('IBM_DOCS_CONFIG')
            candidates = [Path(env_path)] if env_path else []
            candidates += [
                Path.cwd() / "config" / "products.yaml",
                Path(__file__).resolve().parent.parent.parent / "config" / "products.yaml",
            ]
            self.config_path = next((p for p in candidates if p.exists()), candidates[0])
        else:
            self.config_path = Path(config_path)
        self.config = self._load_config()

        # Initialize language settings
        # 言語設定を初期化
        self._initialize_language()

    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from YAML file

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If config file is invalid
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML configuration: {e}")

    def get_product(self, product_id: str) -> Optional[Dict]:
        """
        Get product configuration by ID

        Args:
            product_id: Product identifier (e.g., 'spss-modeler')

        Returns:
            Product configuration dictionary or None if not found
        """
        products = self.config.get('products', {})
        return products.get(product_id)

    def get_enabled_products(self) -> Dict[str, Dict]:
        """
        Get all enabled products

        Returns:
            Dictionary of enabled products {product_id: config}
        """
        products = self.config.get('products', {})
        return {
            pid: pconfig
            for pid, pconfig in products.items()
            if pconfig.get('enabled', False)
        }

    def list_products(self) -> List[Dict]:
        """
        List all products with basic information

        Returns:
            List of product information dictionaries
        """
        products = self.config.get('products', {})
        result = []

        for product_id, config in products.items():
            result.append({
                'id': product_id,
                'name': config.get('name', 'Unknown'),
                'version': config.get('version', 'Unknown'),
                'description': config.get('description', ''),
                'enabled': config.get('enabled', False)
            })

        return result

    def get_global_config(self) -> Dict:
        """
        Get global configuration

        Returns:
            Global configuration dictionary
        """
        return self.config.get('global', {})

    def get_search_api_url(self) -> str:
        """Get search API URL"""
        return self.get_global_config().get('search_api_url', 'https://www.ibm.com/docs/api/v1/search')

    def get_search_base_url(self) -> str:
        """Get search base URL"""
        return self.get_global_config().get('search_base_url', 'https://www.ibm.com/docs/ja/search')

    def get_default_max_results(self) -> int:
        """Get default maximum search results"""
        return self.get_global_config().get('default_max_results', 10)

    def get_timeout(self) -> int:
        """Get request timeout in seconds"""
        return self.get_global_config().get('timeout', 30)

    def use_browser(self) -> bool:
        """Check if browser (Playwright) should be used"""
        return self.get_global_config().get('use_browser', True)

    def is_browser_headless(self) -> bool:
        """Check if browser should run in headless mode"""
        return self.get_global_config().get('browser_headless', True)

    def get_wait_for_content(self) -> int:
        """Get wait time for content loading in seconds"""
        return self.get_global_config().get('wait_for_content', 2)

    def validate_product_id(self, product_id: str) -> bool:
        """
        Validate if product ID exists and is enabled

        Args:
            product_id: Product identifier

        Returns:
            True if product exists and is enabled, False otherwise
        """
        product = self.get_product(product_id)
        if not product:
            return False
        return product.get('enabled', False)

    def get_product_name(self, product_id: str) -> str:
        """
        Get product display name

        Args:
            product_id: Product identifier

        Returns:
            Product name or product_id if not found
        """
        product = self.get_product(product_id)
        if not product:
            return product_id
        return product.get('name', product_id)

    def _initialize_language(self) -> None:
        """Initialize language settings based on environment variable and config file
        環境変数と設定ファイルに基づいて言語設定を初期化
        """
        # 1. Check environment variable first
        # 1. 最初に環境変数を確認
        env_lang = os.environ.get('IBM_DOCS_LANG', '').lower()

        # 2. If not set, check config file
        # 2. 設定されていない場合は設定ファイルを確認
        if not env_lang:
            env_lang = self.get_global_config().get('default_language', 'ja')

        # 3. Validate language
        # 3. 言語を検証
        supported_languages = self.get_global_config().get('supported_languages', ['ja', 'en'])
        if env_lang not in supported_languages:
            env_lang = 'ja'  # Fallback to Japanese / 日本語にフォールバック

        # 4. Set global language
        # 4. グローバル言語を設定
        set_language(env_lang)

    def get_language(self) -> str:
        """Get current language setting
        現在の言語設定を取得

        Returns:
            Language code (e.g., 'ja', 'en')
            言語コード（例: 'ja', 'en'）
        """
        return get_messages().language

    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages
        サポートされている言語のリストを取得

        Returns:
            List of language codes / 言語コードのリスト
        """
        return self.get_global_config().get('supported_languages', ['ja', 'en'])


# Made with Bob
