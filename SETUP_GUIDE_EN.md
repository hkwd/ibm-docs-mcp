# IBM Docs MCP Server - Setup Guide

This guide explains how to install and configure the IBM Docs MCP Server.

## 📋 Prerequisites

- Python 3.12 or higher
- pip
- Git (optional)

## 🚀 Installation Steps

### Step 1: Navigate to Project Directory

```powershell
cd "C:\Users\<username>\.mcp-servers\ibm-docs-mcp"
```

### Step 2: Install Dependencies

Install in development mode (recommended):

```powershell
py -m pip install -e .
```

Or install directly from requirements.txt:

```powershell
py -m pip install -r requirements.txt
```

### Step 3: Install Playwright Browser

```powershell
py -m playwright install chromium
```

### Step 4: Verify Configuration File

Open `config/products.yaml` and verify that the products you want to use are enabled:

```yaml
products:
  spss-modeler:
    # ... configuration ...
    enabled: true  # ← Check this is set to true
```

## 🧪 Verification

### Run Test Script

```powershell
py test_server.py
```

Expected output:
```
================================================================================
 IBM Docs MCP Server - Test Suite
================================================================================

================================================================================
 Configuration File Test
================================================================================

✓ Success: Configuration file loaded
ℹ Number of registered products: 3
  - IBM SPSS Modeler (v19.0.0) [spss-modeler] ✅ Enabled
  - IBM Watson Studio (v4.8.0) [watson-studio] ❌ Disabled
  - IBM Cloud Pak for Data (v4.8.0) [cloud-pak-data] ❌ Disabled
...
```

### Verify MCP Server Startup

```powershell
py -m ibm_docs.server
```

When the server starts, it will wait for MCP protocol communication via standard input/output.
Press `Ctrl+C` to exit.

## 🔧 Registering with Bob

### Step 1: Open MCP Configuration File

```powershell
notepad C:\Users\<username>\.bob\settings\mcp_settings.json
```

### Step 2: Add Configuration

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

**Important**: Adjust the `cwd` path to match your actual project directory.

### Step 3: Restart Bob

Completely exit and restart Bob.

### Step 4: Verify Operation

Try asking Bob:

```
Show me available IBM products
```

If Bob uses the `list_ibm_products` tool and displays the product list, the setup is successful.

## 📝 Adding Products

### Steps to Add a New Product

1. Open `config/products.yaml`
2. Add a new product section:

```yaml
products:
  # Existing products...
  
  # New product
  your-product-id:
    name: "Product Name"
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
    enabled: true
```

3. How to find the Scope ID:
   - Open the product page on IBM Docs
   - Open browser developer tools (F12)
   - Select the Network tab
   - Perform a search
   - Check the request to `api/v1/search`
   - The value of the `products` parameter is the scope ID

4. Save the configuration and restart Bob

## 🔍 Troubleshooting

### Installation Errors

**Error**: `ModuleNotFoundError: No module named 'mcp'`

**Solution**:
```powershell
py -m pip install --upgrade pip
py -m pip install -e .
```

### Playwright Errors

**Error**: `playwright._impl._api_types.Error: Executable doesn't exist`

**Solution**:
```powershell
py -m playwright install chromium
```

### Configuration File Errors

**Error**: `Configuration file not found`

**Solution**:
- Verify that `config/products.yaml` exists
- Check that the file path is correct
- Check for YAML syntax errors

### MCP Server Won't Start

**Checklist**:
1. Check Python version: `py --version` (3.10 or higher)
2. Reinstall dependencies: `py -m pip install -e .`
3. Verify MCP configuration file path
4. Check Bob's logs

### No Search Results Displayed

**Causes and Solutions**:
- Product is disabled: Set `enabled: true` in `config/products.yaml`
- Incorrect scope ID: Verify the correct scope ID
- Network error: Check internet connection

## 📚 Usage Examples

### Get Product List

```
User: Show me available IBM products
Bob: Uses list_ibm_products()...
```

### Search Documentation

```
User: How do I save a stream in SPSS Modeler?
Bob: Uses search_ibm_docs(product_id="spss-modeler", keyword="stream save")...
```

### Get Topic

```
User: Tell me more about SPSS Modeler's scripting language
Bob: Uses get_ibm_topic(product_id="spss-modeler", topic_path="automation-scripting-scripting-language")...
```

## 🔄 Updates

### Updating to Latest Version

```powershell
cd "C:\Users\<username>\.mcp-servers\ibm-docs-mcp"
git pull  # If using Git
py -m pip install -e . --upgrade
```

## 📞 Support

If issues persist, please check the following:

1. Results of running `test_server.py`
2. Bob's log files
3. Contents of `config/products.yaml`
4. Python and pip versions

---

Made with Bob 🤖