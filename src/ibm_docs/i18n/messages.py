"""Internationalization (i18n) module for IBM Docs MCP Server
IBM Docs MCPサーバー用国際化（i18n）モジュール
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Messages:
    """Manage internationalized messages
    国際化されたメッセージを管理
    """

    def __init__(self, language: Optional[str] = None):
        """Initialize Messages instance
        Messagesインスタンスを初期化

        Args:
            language: Language code (e.g., 'ja', 'en'). If None, uses default.
                     言語コード（例: 'ja', 'en'）。Noneの場合はデフォルトを使用。
        """
        self.language = language or self._get_default_language()
        self.messages: Dict[str, Any] = {}
        self.fallback_messages: Dict[str, Any] = {}
        self._load_messages()

    def _get_default_language(self) -> str:
        """Get default language from environment variable or fallback to 'ja'
        環境変数からデフォルト言語を取得、または'ja'にフォールバック

        Returns:
            Language code / 言語コード
        """
        # Get from environment variable
        # 環境変数から取得
        env_lang = os.environ.get('IBM_DOCS_LANG', '').lower()
        if env_lang in ['ja', 'en']:
            return env_lang

        # Default is Japanese
        # デフォルトは日本語
        return 'ja'

    def _load_messages(self) -> None:
        """Load message files for the specified language and fallback
        指定された言語とフォールバック用のメッセージファイルを読み込み
        """
        locales_dir = Path(__file__).parent / "locales"

        # Load primary language
        # プライマリ言語を読み込み
        primary_file = locales_dir / f"{self.language}.json"
        if primary_file.exists():
            with open(primary_file, 'r', encoding='utf-8') as f:
                self.messages = json.load(f)

        # Load fallback language (English)
        # フォールバック言語（英語）を読み込み
        if self.language != 'en':
            fallback_file = locales_dir / "en.json"
            if fallback_file.exists():
                with open(fallback_file, 'r', encoding='utf-8') as f:
                    self.fallback_messages = json.load(f)

    def get(self, key: str, **kwargs) -> str:
        """Get a message by key with optional parameter substitution
        キーでメッセージを取得し、オプションでパラメータを置換

        Args:
            key: Message key in dot notation (e.g., 'errors.product_not_found')
                 ドット記法のメッセージキー（例: 'errors.product_not_found'）
            **kwargs: Parameters to substitute in the message
                     メッセージ内で置換するパラメータ

        Returns:
            Formatted message string / フォーマット済みメッセージ文字列

        Example:
            >>> msg = Messages('ja')
            >>> msg.get('errors.product_not_found', product_id='spss-modeler')
            "製品 'spss-modeler' が設定ファイルに見つかりません"
        """
        # Navigate through nested dictionary using dot notation
        # ドット記法を使用してネストされた辞書をナビゲート
        keys = key.split('.')
        value = self.messages

        # Try primary language
        # プライマリ言語を試行
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                # Try fallback language
                # フォールバック言語を試行
                value = self.fallback_messages
                for k in keys:
                    if isinstance(value, dict) and k in value:
                        value = value[k]
                    else:
                        # Return key if not found
                        # 見つからない場合はキーを返す
                        return f"[Missing: {key}]"
                break

        # If value is not a string, return the key
        # 値が文字列でない場合はキーを返す
        if not isinstance(value, str):
            return f"[Invalid: {key}]"

        # Substitute parameters
        # パラメータを置換
        try:
            return value.format(**kwargs)
        except KeyError as e:
            return f"[Missing parameter {e} in: {key}]"

    def get_tool_description(self, tool_name: str) -> str:
        """Get tool description
        ツールの説明を取得

        Args:
            tool_name: Tool name (e.g., 'search_ibm_docs')
                      ツール名（例: 'search_ibm_docs'）

        Returns:
            Tool description / ツールの説明
        """
        return self.get(f'tools.{tool_name}.description')

    def get_tool_param_description(self, tool_name: str, param_name: str) -> str:
        """Get tool parameter description
        ツールパラメータの説明を取得

        Args:
            tool_name: Tool name / ツール名
            param_name: Parameter name / パラメータ名

        Returns:
            Parameter description / パラメータの説明
        """
        return self.get(f'tools.{tool_name}.params.{param_name}')

    def error(self, error_key: str, **kwargs) -> str:
        """Get error message
        エラーメッセージを取得

        Args:
            error_key: Error key (e.g., 'product_not_found')
                      エラーキー（例: 'product_not_found'）
            **kwargs: Parameters to substitute / 置換するパラメータ

        Returns:
            Formatted error message / フォーマット済みエラーメッセージ
        """
        return self.get(f'errors.{error_key}', **kwargs)

    def message(self, message_key: str, **kwargs) -> str:
        """Get general message
        一般メッセージを取得

        Args:
            message_key: Message key (e.g., 'no_title')
                        メッセージキー（例: 'no_title'）
            **kwargs: Parameters to substitute / 置換するパラメータ

        Returns:
            Formatted message / フォーマット済みメッセージ
        """
        return self.get(f'messages.{message_key}', **kwargs)

    def output(self, output_key: str, **kwargs) -> str:
        """Get output format string
        出力フォーマット文字列を取得

        Args:
            output_key: Output key (e.g., 'product_list_title')
                       出力キー（例: 'product_list_title'）
            **kwargs: Parameters to substitute / 置換するパラメータ

        Returns:
            Formatted output string / フォーマット済み出力文字列
        """
        return self.get(f'output.{output_key}', **kwargs)


# Global instance (will be initialized by config_loader)
# グローバルインスタンス（config_loaderで初期化される）
_messages_instance: Optional[Messages] = None


def get_messages(language: Optional[str] = None) -> Messages:
    """Get or create Messages instance
    Messagesインスタンスを取得または作成

    Args:
        language: Language code. If None, uses existing instance or creates with default.
                 言語コード。Noneの場合は既存のインスタンスを使用するか、デフォルトで作成。

    Returns:
        Messages instance / Messagesインスタンス
    """
    global _messages_instance

    if _messages_instance is None or (language and language != _messages_instance.language):
        _messages_instance = Messages(language)

    return _messages_instance


def set_language(language: str) -> None:
    """Set global language
    グローバル言語を設定

    Args:
        language: Language code (e.g., 'ja', 'en')
                 言語コード（例: 'ja', 'en'）
    """
    global _messages_instance
    _messages_instance = Messages(language)


# Made with Bob
