"""
report_generator.py
-------------------
Generates an HTML report from execution results.
"""
import os
from datetime import datetime
from typing import List, Dict

from config.config_reader import get_reports_dir
from utilities.logger import get_logger

log = get_logger('ReportGenerator')

_PASS_COLOR   = '#28a745'
_FAIL_COLOR   = '#dc3545'
_SKIP_COLOR   = '#6c757d'
_HEADER_COLOR = '#1F4E79'


def _status_badge(status: str) -> str:
    status = (status or 'SKIP').upper()
    color = _PASS_COLOR if status == 'PASS' else (_FAIL_COLOR if status == 'FAIL' else _SKIP_COLOR)
    return (
        f'<span style="background:{color};color:#fff;padding:2px 10px;'
        f'border-radius:12px;font-size:0.85em;">{status}</span>'
    )


def generate_html_report(results: List[Dict]) -> str:
    """
    Build an HTML report from the results list.

    Each result dict:
        test_id, test_name, status, elapsed, steps: List[Dict]

    Returns the path to the generated report.
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    filename  = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    filepath  = os.path.join(get_reports_dir(), filename)

    total  = len(results)
    passed = sum(1 for r in results if str(r.get('status', '')).upper() == 'PASS')
    failed = total - passed

    # ---- build rows ----
    rows_html = ''
    for res in results:
        tc_id   = res.get('test_id',   '')
        tc_name = res.get('test_name', '')
        status  = str(res.get('status', 'SKIP')).upper()
        elapsed = res.get('elapsed', 0.0)

        # step sub-table
        step_rows = ''
        for i, step in enumerate(res.get('steps', []), 1):
            s_status = str(step.get('status', '')).upper()
            step_rows += (
                f'<tr>'
                f'<td>{i}</td>'
                f'<td>{step.get("step_desc","")}</td>'
                f'<td><code>{step.get("keyword","")}</code></td>'
                f'<td>{step.get("param1","")}</td>'
                f'<td>{step.get("param2","")}</td>'
                f'<td>{step.get("param3","")}</td>'
                f'<td>{_status_badge(s_status)}</td>'
                f'<td>{step.get("elapsed", "")}</td>'
                f'</tr>'
            )

        step_table = f'''
        <table class="step-table">
          <thead>
            <tr>
              <th>#</th><th>Step Description</th><th>Keyword</th>
              <th>Param1</th><th>Param2</th><th>Param3</th>
              <th>Status</th><th>Time(s)</th>
            </tr>
          </thead>
          <tbody>{step_rows}</tbody>
        </table>''' if step_rows else '<p style="padding:8px;color:#888;">No steps recorded.</p>'

        rows_html += f'''
        <tr class="tc-row {'pass-row' if status=='PASS' else 'fail-row'}">
          <td><b>{tc_id}</b></td>
          <td>{tc_name}</td>
          <td>{_status_badge(status)}</td>
          <td>{elapsed:.2f}s</td>
          <td>
            <details>
              <summary>View Steps</summary>
              {step_table}
            </details>
          </td>
        </tr>'''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>Test Execution Report</title>
  <style>
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ font-family:'Segoe UI',Arial,sans-serif; background:#f0f4f8; color:#333; }}
    header {{
      background:{_HEADER_COLOR}; color:#fff; padding:24px 40px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    header h1 {{ font-size:1.6em; }}
    header span {{ font-size:0.9em; opacity:.8; }}
    .summary {{
      display:flex; gap:20px; padding:20px 40px;
    }}
    .card {{
      background:#fff; border-radius:10px; padding:18px 28px;
      box-shadow:0 2px 8px rgba(0,0,0,.08); min-width:130px; text-align:center;
    }}
    .card .num {{ font-size:2em; font-weight:700; }}
    .card .lbl {{ color:#666; font-size:.85em; margin-top:4px; }}
    .total  .num {{ color:{_HEADER_COLOR}; }}
    .passed .num {{ color:{_PASS_COLOR}; }}
    .failed .num {{ color:{_FAIL_COLOR}; }}
    .main {{ padding:0 40px 40px; }}
    table {{ width:100%; border-collapse:collapse; background:#fff;
             border-radius:10px; overflow:hidden;
             box-shadow:0 2px 8px rgba(0,0,0,.08); }}
    th {{ background:{_HEADER_COLOR}; color:#fff; padding:12px 14px; text-align:left; }}
    td {{ padding:10px 14px; border-bottom:1px solid #e8ecef; vertical-align:top; }}
    .pass-row td:first-child {{ border-left:4px solid {_PASS_COLOR}; }}
    .fail-row td:first-child {{ border-left:4px solid {_FAIL_COLOR}; }}
    .step-table {{ margin-top:8px; font-size:.85em; border-radius:6px; }}
    .step-table th {{ background:#e8ecef; color:#333; padding:6px 10px; }}
    .step-table td {{ padding:5px 10px; }}
    details > summary {{ cursor:pointer; color:{_HEADER_COLOR}; font-weight:600; }}
  </style>
</head>
<body>
  <header>
    <h1>🧪 Test Execution Report</h1>
    <span>Generated: {timestamp}</span>
  </header>

  <div class="summary">
    <div class="card total" ><div class="num">{total}</div><div class="lbl">Total</div></div>
    <div class="card passed"><div class="num">{passed}</div><div class="lbl">Passed</div></div>
    <div class="card failed"><div class="num">{failed}</div><div class="lbl">Failed</div></div>
  </div>

  <div class="main">
    <table>
      <thead>
        <tr>
          <th>Test ID</th><th>Test Name</th><th>Status</th>
          <th>Time (s)</th><th>Steps</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </div>
</body>
</html>'''

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

    log.info(f"HTML report saved: {filepath}")
    return filepath
