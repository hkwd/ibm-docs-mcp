# IBM Documentation MCP Server

A configuration-based generic IBM product documentation search and reference MCP server.

## Overview

This MCP server provides tools to easily access multiple IBM product documentation managed through YAML configuration files. Adding new products is as simple as editing the configuration file.

## Prerequisites

- **Python 3.12 or higher**
- pip

## Key Features

- 📝 **Configuration-Based**: Manage products via YAML configuration files
- 🔍 **Unified Search**: Fast search using IBM Docs Search API
- 🌐 **Dynamic Content Support**: Browser automation with Playwright
- 🔧 **Extensible**: Easy to add new products
- 🎯 **Product-Specific Filtering**: Search within specific products
- 🌍 **Multi-language Support**: Supports Japanese and English (switchable via environment variable)

## Features

### 1. list_ibm_products - List Products
Display a list of available IBM products.

**Parameters**: None

**Usage Example**:
```
list_ibm_products()
```

**Output Example**:
```
# IBM Product Documentation List

## Available Products

### IBM SPSS Modeler (v19.0.0)
- ID: spss-modeler
- Description: Visual data science tool for statistical analysis and data mining
- Status: ✅ Enabled
```

### 2. search_ibm_docs - Search Documentation
Search documentation for a specified product using keywords.

**Parameters**:
- `product_id` (required): Product ID (e.g., 'spss-modeler')
- `keyword` (required): Search keyword
- `max_results` (optional): Maximum number of results (default: 5)

**Usage Example**:
```json
{
  "product_id": "spss-modeler",
  "keyword": "stream save script",
  "max_results": 5
}
```

### 3. get_ibm_topic - Get Topic
Retrieve the content of a specific topic page.

**Parameters**:
- `product_id` (required): Product ID
- `topic_path` (required): Topic path (e.g., 'automation-scripting-scripting-language')

**Usage Example**:
```json
{
  "product_id": "spss-modeler",
  "topic_path": "automation-scripting-scripting-language"
}
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip

### 1. Copy Project Files

```bash
# Create directory for MCP server
mkdir "C:\Users\<username>\.mcp-servers"

# Copy project files
# Method 1: Copy entire ibm-docs-mcp folder using Explorer
# Method 2: Copy using command line (from current directory)
xcopy /E /I <downloaded_folder> "C:\Users\<username>\.mcp-servers\ibm-docs-mcp"
```

### 2. Install Dependencies

```bash
# Navigate to project directory
cd "C:\Users\<username>\.mcp-servers\ibm-docs-mcp"

# Install dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

Or install in development mode (recommended):

```bash
pip install -e .
playwright install chromium
```

### 3. Add to MCP Configuration

#### For Bob
Add the following to `C:\Users\<username>\.bob\settings\mcp_settings.json`:

```json
{
  "mcpServers": {
    "ibm-docs": {
      "command": "python",
      "args": ["-m", "ibm_docs.server"],
      "cwd": "C:\\Users\\<username>\\.mcp-servers\\ibm-docs-mcp"
    }
  }
}
```

**Note**: Adjust the `cwd` path to match your actual project directory.

### 4. Verify Installation

Check if the server starts correctly:

```bash
python -m ibm_docs.server
```

## Managing Products

### Adding a New Product

Edit `config/products.yaml` to add a new product:

```yaml
products:
  # Add new product
  your-product:
    name: "Your Product Name"
    base_url: "https://www.ibm.com/docs/en/your-product/1.0.0"
    scope: "YOUR_SCOPE_ID"
    language: "en"
    version: "1.0.0"
    description: "Product description"
    selectors:
      title: "h1"
      content: "article"
      fallback_title: "title"
      fallback_content: "main"
    enabled: true  # Enable
```

### Disabling a Product

Set `enabled: false` to disable a product:

```yaml
products:
  watson-studio:
    # ... other settings ...
    enabled: false  # Disable
```

### Finding Scope ID

1. Open the product page on IBM Docs
2. Check the URL (e.g., `https://www.ibm.com/docs/en/spss-modeler/19.0.0`)
3. Open browser developer tools and go to Network tab
4. Perform a search
5. Check the request to `api/v1/search`
6. The value of the `products` parameter is the scope ID

## Project Structure

```
260306ibm-docs-mcp/
├── config/
│   └── products.yaml          # Product configuration file
├── src/
│   └── ibm_docs/
│       ├── __init__.py
│       ├── server.py          # MCP server implementation
│       ├── scraper.py         # Generic scraper
│       ├── config_loader.py   # Configuration loader
│       └── i18n/              # Multi-language support
│           ├── __init__.py
│           ├── messages.py    # Message management
│           └── locales/       # Language files
│               ├── ja.json    # Japanese
│               └── en.json    # English
├── pyproject.toml             # Project configuration
├── requirements.txt           # Dependencies
├── README.md                  # Japanese README
├── README_EN.md               # This file
├── test_server.py             # Test script
└── test_i18n.py               # Multi-language test
```

## Configuration File Reference

### Product Configuration

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | ✅ | Product display name |
| base_url | string | ✅ | Documentation base URL |
| scope | string | ✅ | IBM Docs Search API scope ID |
| language | string | ✅ | Language code (ja, en, etc.) |
| version | string | ✅ | Product version |
| description | string | ❌ | Product description |
| enabled | boolean | ✅ | Enable/disable flag |
| selectors | object | ✅ | HTML selector configuration |

### Global Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| search_api_url | string | IBM Docs API | Search API URL |
| search_base_url | string | IBM Docs Search | Search page URL |
| default_max_results | integer | 10 | Default maximum results |
| timeout | integer | 30 | Request timeout (seconds) |
| use_browser | boolean | true | Use Playwright or not |
| browser_headless | boolean | true | Run in headless mode |
| wait_for_content | integer | 2 | Content load wait time (seconds) |
| default_language | string | ja | Default language (can be overridden by env var) |
| supported_languages | array | ["ja", "en"] | List of supported languages |

## Multi-language Support

This MCP server supports Japanese and English.

### Switching Languages

#### Method 1: Using Environment Variable (Recommended)

Set the `IBM_DOCS_LANG` environment variable to switch languages.

**For Bob**:
Edit `C:\Users\<username>\.bob\settings\mcp_settings.json`:

```json
{
  "mcpServers": {
    "ibm-docs": {
      "command": "python",
      "args": ["-m", "ibm_docs.server"],
      "cwd": "C:\\Users\\<username>\\.mcp-servers\\ibm-docs-mcp",
      "env": {
        "IBM_DOCS_LANG": "en"
      }
    }
  }
}
```

**Running from Command Line**:

Windows (PowerShell):
```powershell
$env:IBM_DOCS_LANG="en"
python -m ibm_docs.server
```

Windows (Command Prompt):
```cmd
set IBM_DOCS_LANG=en
python -m ibm_docs.server
```

Linux/Mac:
```bash
export IBM_DOCS_LANG=en
python -m ibm_docs.server
```

#### Method 2: Edit Configuration File

Change `default_language` in `config/products.yaml`:

```yaml
global:
  default_language: "en"  # 'ja' or 'en'
  supported_languages: ["ja", "en"]
```

### Supported Languages

| Language Code | Language | Status |
|--------------|----------|--------|
| ja | Japanese | ✅ Full support |
| en | English | ✅ Full support |

### Adding a New Language

1. Create a new language file in `src/ibm_docs/i18n/locales/` (e.g., `fr.json`)
2. Use existing `ja.json` or `en.json` as a template
3. Translate all messages
4. Add the language code to `supported_languages` in `config/products.yaml`

```yaml
global:
  supported_languages: ["ja", "en", "fr"]
```

### How Multi-language Support Works

- **Priority**: Environment variable `IBM_DOCS_LANG` > Configuration file `default_language` > Default (Japanese)
- **Fallback**: Falls back to English if translation is not found
- **Message Management**: All messages are managed in JSON files in `src/ibm_docs/i18n/locales/`

## Usage

### Using with Bob

Once the MCP server is registered, the tools will be automatically available after restarting Bob.

**Usage Examples**:
```
User: "Show me available IBM products"
Bob: Uses list_ibm_products()...

User: "How do I save a stream in SPSS Modeler?"
Bob: Uses search_ibm_docs(product_id="spss-modeler", keyword="stream save script")...
```

## Troubleshooting

### MCP Server Won't Start

1. Check Python version:
```bash
python --version  # Should be 3.10 or higher
```

2. Reinstall dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

3. Verify MCP configuration file paths

### Product Not Found

1. Check product list with `list_ibm_products`
2. Verify product is `enabled: true` in `config/products.yaml`
3. Confirm product ID is correct (hyphen-separated, lowercase)

### Few Search Results

- Try different search keywords
- Increase `max_results` parameter
- Verify product scope ID is correct

### Cannot Retrieve Content

1. Open the generated URL directly in a browser
2. Check selector configuration in `config/products.yaml`
3. Set `use_browser: false` to use search API only

## Technology Stack

- **Python**: 3.10 or higher
- **MCP SDK**: 1.0.0 or higher
- **requests**: HTTP communication
- **BeautifulSoup4**: HTML parsing
- **lxml**: XML parser
- **Playwright**: Browser automation
- **PyYAML**: YAML configuration file loading

## Development

### Running Tests

```bash
# Basic test
python test_server.py

# Test specific product
python test_server.py --product spss-modeler
```

### Adding New Features

1. Add method to `src/ibm_docs/scraper.py`
2. Add tool to `src/ibm_docs/server.py`
3. Create and run tests
4. Update README.md

### Disclaimer
---
This code is provided AS-IS without any warranty. Please test thoroughly in a test environment and use at your own risk.

---

Made with Bob 🤖