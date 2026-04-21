"""
master_script.py
================
Entry point for the Keyword-Driven Framework.

Execution flow
--------------
1. Read Sheet1 → get test cases where EXECUTE == 'Y'
2. For each test case:
   a. Read Sheet2 → get steps for that TESTID
   b. Execute each step's KEYWORD with its PARAMETERs
   c. Write STATUS + TIME back to Sheet2
3. Write overall STATUS + TIME back to Sheet1
4. Save the workbook
5. Generate HTML report
6. Print summary
"""
import sys
import os
import time
import traceback

# ---- ensure project root is on the path ----
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utilities.logger        import get_logger
from utilities.excel_reader  import ExcelReader
from utilities.driver_factory import DriverFactory
from keywords.keywords       import execute_keyword
from reports.report_generator import generate_html_report

log = get_logger('MasterScript')


def run_test_case(test_case: dict, excel: ExcelReader) -> dict:
    """Execute all steps for one test case and return a result dict."""
    test_id   = test_case['test_id']
    test_name = test_case['test_name']

    log.info(f"\n{'='*60}")
    log.info(f"  Starting: [{test_id}] {test_name}")
    log.info(f"{'='*60}")

    steps   = excel.get_steps(test_id)
    overall = 'PASS'
    tc_start = time.time()

    step_results = []

    for idx, step in enumerate(steps):
        keyword    = step.get('keyword', '')
        step_desc  = step.get('step_desc', '')
        step_start = time.time()

        log.info(f"  Step {idx+1}: {step_desc} → [{keyword}]")

        try:
            execute_keyword(step)
            status = 'PASS'
            log.info(f"  Step {idx+1}: ✅ PASS")
        except Exception as exc:
            status  = 'FAIL'
            overall = 'FAIL'
            log.error(f"  Step {idx+1}: ❌ FAIL – {exc}")
            log.debug(traceback.format_exc())

        elapsed = round(time.time() - step_start, 2)
        step['status']  = status
        step['elapsed'] = elapsed

        excel.update_step_status(test_id, idx, status, elapsed)
        step_results.append(step)

        # Stop remaining steps on failure
        if status == 'FAIL':
            log.warning(f"  Halting remaining steps for {test_id} due to failure.")
            break

    tc_elapsed = round(time.time() - tc_start, 2)
    excel.update_master_status(test_id, overall, tc_elapsed)

    log.info(f"  Finished [{test_id}]: {overall} in {tc_elapsed}s\n")
    return {
        'test_id'  : test_id,
        'test_name': test_name,
        'status'   : overall,
        'elapsed'  : tc_elapsed,
        'steps'    : step_results,
    }


def main():
    log.info("🚀 Framework execution started")
    excel   = ExcelReader()
    cases   = excel.get_test_cases()

    to_run  = [c for c in cases if c['run']]
    skipped = [c for c in cases if not c['run']]

    log.info(f"Total test cases : {len(cases)}")
    log.info(f"Marked to run    : {len(to_run)}")
    log.info(f"Skipped          : {len(skipped)}")

    all_results = []

    try:
        for tc in to_run:
            result = run_test_case(tc, excel)
            all_results.append(result)

        # add skipped entries to report
        for tc in skipped:
            all_results.append({
                'test_id'  : tc['test_id'],
                'test_name': tc['test_name'],
                'status'   : 'SKIP',
                'elapsed'  : 0.0,
                'steps'    : [],
            })

    finally:
        # Always quit browser and save results
        DriverFactory.quit_driver()
        excel.save()

    # ---- generate report ----
    report_path = generate_html_report(all_results)

    # ---- summary ----
    total  = len(all_results)
    passed = sum(1 for r in all_results if str(r.get('status','')).upper() == 'PASS')
    failed = sum(1 for r in all_results if str(r.get('status','')).upper() == 'FAIL')
    skips  = total - passed - failed

    log.info("\n" + "="*60)
    log.info("  EXECUTION SUMMARY")
    log.info("="*60)
    log.info(f"  Total  : {total}")
    log.info(f"  Passed : {passed}")
    log.info(f"  Failed : {failed}")
    log.info(f"  Skipped: {skips}")
    log.info(f"  Report : {report_path}")
    log.info("="*60)

    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
