# Keyword-Driven Framework — Walkthrough

## What Was Built

A complete **Keyword-Driven Test Automation Framework** in Python, driven entirely by an Excel workbook with two sheets, exactly matching the image provided.

---

## Project Structure

```
Framework01/
├── master_script.py          ← ▶ Entry point — run this
├── requirements.txt
├── _validate.py              ← Quick sanity check (no browser needed)
├── README.md
│
├── config/
│   ├── config.ini            ← Browser, URLs, sheet names
│   └── config_reader.py      ← Typed config accessors
│
├── testdata/
│   └── test_cases.xlsx       ← Sheet1 (master) + Sheet2 (steps)
│
├── utilities/
│   ├── excel_reader.py       ← Reads & writes back to Excel
│   ├── driver_factory.py     ← Singleton Chrome/Firefox driver
│   └── logger.py             ← File + console logger
│
├── keywords/
│   └── keywords.py           ← All keywords + dispatcher
│
├── reports/
│   └── report_generator.py   ← HTML report builder
│
├── logs/                     ← Auto-created at runtime
└── reports/output/           ← Auto-created at runtime
```

---

## Excel Mapping

### Sheet1 — Master Execute Sheet

| Column | Role |
|--------|------|
| `EXECUTE` | **Y** = run, **N** = skip |
| `TESTID` | Unique test case ID (e.g. TC01) |
| `TESTNAME` | Human-readable name |
| `STATUS` | Written back after run (PASS / FAIL / SKIP) |
| `TIME` | Elapsed seconds — written back after run |

### Sheet2 — Steps Sheet

| Column | Role |
|--------|------|
| `TESTID` | Links steps to a test case |
| `STEP DESCRIPTION` | Human label |
| `KEYWORD` | Function to call |
| `PARAMETER1–4` | Arguments to the keyword |
| `STATUS` / `TIME` | Written back per step |

---

## How Execution Works

```mermaid
flowchart TD
    A[master_script.py] --> B[Read Sheet1]
    B --> C{EXECUTE = Y?}
    C -- Yes --> D[Read Sheet2 steps]
    C -- No  --> E[Mark SKIP]
    D --> F[execute_keyword per step]
    F --> G[Write STATUS+TIME → Sheet2]
    G --> H[Write overall STATUS+TIME → Sheet1]
    H --> I[Save workbook]
    I --> J[Generate HTML Report]
```

---

## Supported Keywords

| Keyword | What it does |
|---------|-------------|
| `closeBrowsers` | Quits the browser session |
| `BrowserOpen` | Launches Chrome (auto-managed driver) |
| `openWebsite` | Navigates to the URL in PARAMETER1 |
| `inputWebElement` | Finds element (P1=strategy, P2=locator) and types P3 |
| `SubmitButton` | Clicks element (P1=strategy, P2=locator) |

---

## Running the Framework

```bash
# Install once
pip install -r requirements.txt

# Execute
python master_script.py
```

> [!TIP]
> To skip a test without deleting it, set its `EXECUTE` cell to `N` in Sheet1.

> [!NOTE]
> Results (STATUS, TIME) are written back into `test_cases.xlsx` automatically after each run.

---

## Visual Execution Evidence

### Test Recording
The following video shows the automated execution of TC01 (Login), from entering credentials to landing on the Dashboard.

![OrangeHRM Test Execution Video](C:\Users\syous\.gemini\antigravity\brain\b554ed1d-3225-4d3a-92f3-9e49d283ae33\orangehrm_test_execution_1776732214194.webp)

---

### Dashboard Screenshot
Proof of successful login to the OrangeHRM Dashboard.

![OrangeHRM Dashboard Successful Login](C:\Users\syous\.gemini\antigravity\brain\b554ed1d-3225-4d3a-92f3-9e49d283ae33\orangehrm_dashboard_1776732259719.png)

---

## Validation Result ✅

```
Sheet1 - 3 test case(s):
  TC01 | run=True  | The orangeHRM Homepage displayed successfully
  TC02 | run=False | Login with valid credentials
  TC03 | run=False | Logout from application

Sheet2 - 6 step(s) for TC01:
  [closeBrowsers]     Close all Previous Browser
  [BrowserOpen]       Open the Chrome Browser
  [openWebsite]       Open the Application
  [inputWebElement]   Enter the username
  [inputWebElement]   Enter the password
  [SubmitButton]      Click on the Sign In

Keyword registry (6 keywords): closeBrowsers, BrowserOpen, openBrowser, openWebsite, inputWebElement, SubmitButton
All imports successful!
```
