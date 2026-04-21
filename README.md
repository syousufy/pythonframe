# Keyword-Driven Test Automation Framework

A pure **keyword-driven** Python framework that reads test cases from an Excel
workbook (Sheet1 + Sheet2) and drives Selenium accordingly.

---

## 📁 Project Structure

```
Framework01/
├── master_script.py          ← Entry point – run this
├── requirements.txt
├── config/
│   ├── config.ini            ← Browser, URLs, sheet names, paths
│   └── config_reader.py      ← Typed config accessors
├── testdata/
│   └── test_cases.xlsx       ← Sheet1 (master) + Sheet2 (steps)
├── utilities/
│   ├── excel_reader.py       ← Reads & writes results to Excel
│   ├── driver_factory.py     ← Singleton WebDriver creator
│   └── logger.py             ← Centralised file + console logging
├── keywords/
│   └── keywords.py           ← All keyword implementations + dispatcher
├── reports/
│   └── report_generator.py   ← HTML report builder
├── logs/                     ← Auto-created at runtime
└── reports/                  ← Auto-created at runtime
```

---

## 📊 Excel Structure

### Sheet1 — Master Execute Sheet

| EXECUTE | TESTID | TESTNAME | STATUS | TIME |
|---------|--------|----------|--------|------|
| Y | TC01 | The orangeHRM Homepage … | *(written back)* | *(written back)* |
| N | TC02 | … | | |

> Set **EXECUTE = Y** to include a test; **N** to skip it.

### Sheet2 — Steps Sheet

| TESTID | STEP DESCRIPTION | KEYWORD | PARAMETER1 | PARAMETER2 | PARAMETER3 | PARAMETER4 | STATUS | TIME |
|--------|-----------------|---------|-----------|-----------|-----------|-----------|--------|------|
| TC01 | Close all Previous Browser | closeBrowsers | | | | | | |
| TC01 | Open the Chrome Browser | BrowserOpen | | | | | | |
| TC01 | Open the Application | openWebsite | https://… | | | | | |
| TC01 | Enter the username | inputWebElement | name | username | Admin | Username Input Field | | |
| TC01 | Enter the password | inputWebElement | name | password | Admin123 | password input field | | |
| TC01 | Click on the Sign In | SubmitButton | name | Sign In | | | | |

---

## 🔑 Supported Keywords

| Keyword | Description | Param1 | Param2 | Param3 | Param4 |
|---------|-------------|--------|--------|--------|--------|
| `closeBrowsers` | Quit browser | — | — | — | — |
| `BrowserOpen` | Launch Chrome | — | — | — | — |
| `openWebsite` | Navigate to URL | URL | — | — | — |
| `inputWebElement` | Type text in field | strategy | locator | text | label |
| `SubmitButton` | Click an element | strategy | locator | — | — |

**Locator strategies:** `name`, `id`, `xpath`, `css`, `linktext`, `tag`, `class`

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the framework
python master_script.py
```

Results are **written back** to `test_cases.xlsx` and an **HTML report** is
generated in the `reports/` directory.

---

## ➕ Adding New Keywords

1. Add a function to `keywords/keywords.py`
2. Register it in `KEYWORD_REGISTRY`
3. Add a row in Sheet2 using the exact keyword name

---

## ⚙️ Configuration

Edit `config/config.ini` to change:
- `browser_name` → `chrome` or `firefox`
- `base_url` → application under test
- `master_sheet` / `steps_sheet` → Excel sheet names
