"""
excel_reader.py
---------------
Reads Sheet1 (master) and Sheet2 (steps) from the test-data workbook
and writes STATUS / TIME results back after execution.
"""
import os
from datetime import datetime
from typing import List, Dict, Optional

import openpyxl
from openpyxl import load_workbook

from config.config_reader import (
    get_test_data_path,
    get_master_sheet,
    get_steps_sheet,
)
from utilities.logger import get_logger

log = get_logger('ExcelReader')


class ExcelReader:
    """Loads and exposes test-data from the Excel workbook."""

    # ------------------------------------------------------------------ #
    #  Sheet1 column indices  (1-based)                                   #
    # ------------------------------------------------------------------ #
    S1_EXECUTE  = 1   # 'EXECUTE'  – 'Y' / 'N'
    S1_TESTID   = 2   # 'TESTID'
    S1_TESTNAME = 3   # 'TESTNAME'
    S1_STATUS   = 4   # 'STATUS'   – written back
    S1_TIME     = 5   # 'TIME'     – written back

    # ------------------------------------------------------------------ #
    #  Sheet2 column indices  (1-based)                                   #
    # ------------------------------------------------------------------ #
    S2_TESTID   = 1   # 'TESTID'
    S2_STEP_DESC= 2   # 'STEP DESCRIPTION'
    S2_KEYWORD  = 3   # 'KEYWORD'
    S2_PARAM1   = 4   # 'PARAMETER1'
    S2_PARAM2   = 5   # 'PARAMETER2'
    S2_PARAM3   = 6   # 'PARAMETER3'
    S2_PARAM4   = 7   # 'PARAMETER4'
    S2_STATUS   = 8   # 'STATUS'   – written back
    S2_TIME     = 9   # 'TIME'     – written back

    # Header row is row 3 in both sheets; data starts at row 4
    HEADER_ROW  = 3
    DATA_START  = 4

    def __init__(self):
        self.path = get_test_data_path()
        self.wb   = load_workbook(self.path)
        self.ws1  = self.wb[get_master_sheet()]
        self.ws2  = self.wb[get_steps_sheet()]
        log.info(f"Loaded workbook: {self.path}")

    # ------------------------------------------------------------------ #
    #  Sheet1 helpers                                                      #
    # ------------------------------------------------------------------ #

    def get_test_cases(self) -> List[Dict]:
        """Return list of test-case dicts where EXECUTE == 'Y'."""
        cases = []
        for row in self.ws1.iter_rows(
            min_row=self.DATA_START, values_only=True
        ):
            execute  = str(row[self.S1_EXECUTE  - 1] or '').strip().upper()
            test_id  = str(row[self.S1_TESTID   - 1] or '').strip()
            test_name= str(row[self.S1_TESTNAME - 1] or '').strip()

            if not test_id:
                continue

            cases.append({
                'execute'  : execute,
                'test_id'  : test_id,
                'test_name': test_name,
                'run'      : execute == 'Y',
            })
            log.debug(f"  Sheet1 row: {test_id} | {test_name} | execute={execute}")
        return cases

    def update_master_status(self, test_id: str, status: str, elapsed: float):
        """Write STATUS and TIME back to Sheet1 for the given TESTID."""
        for row_idx, row in enumerate(
            self.ws1.iter_rows(min_row=self.DATA_START), start=self.DATA_START
        ):
            cell_id = self.ws1.cell(row=row_idx, column=self.S1_TESTID)
            if str(cell_id.value or '').strip() == test_id:
                self.ws1.cell(row=row_idx, column=self.S1_STATUS).value = status
                self.ws1.cell(row=row_idx, column=self.S1_TIME).value   = round(elapsed, 2)
                log.debug(f"Updated Sheet1: {test_id} → {status} ({elapsed:.2f}s)")
                break

    # ------------------------------------------------------------------ #
    #  Sheet2 helpers                                                      #
    # ------------------------------------------------------------------ #

    def get_steps(self, test_id: str) -> List[Dict]:
        """Return ordered list of step dicts for the given TESTID."""
        steps = []
        for row in self.ws2.iter_rows(
            min_row=self.DATA_START, values_only=True
        ):
            row_test_id = str(row[self.S2_TESTID - 1] or '').strip()
            if row_test_id != test_id:
                continue

            steps.append({
                'test_id'     : row_test_id,
                'step_desc'   : str(row[self.S2_STEP_DESC - 1] or '').strip(),
                'keyword'     : str(row[self.S2_KEYWORD   - 1] or '').strip(),
                'param1'      : str(row[self.S2_PARAM1    - 1] or '').strip(),
                'param2'      : str(row[self.S2_PARAM2    - 1] or '').strip(),
                'param3'      : str(row[self.S2_PARAM3    - 1] or '').strip(),
                'param4'      : str(row[self.S2_PARAM4    - 1] or '').strip(),
            })
        log.debug(f"  Found {len(steps)} steps for {test_id}")
        return steps

    def update_step_status(
        self, test_id: str, step_index: int, status: str, elapsed: float
    ):
        """Write STATUS and TIME back to Sheet2 for step at step_index (0-based)."""
        occurrence = 0
        for row_idx, row in enumerate(
            self.ws2.iter_rows(min_row=self.DATA_START), start=self.DATA_START
        ):
            cell_id = self.ws2.cell(row=row_idx, column=self.S2_TESTID)
            if str(cell_id.value or '').strip() == test_id:
                if occurrence == step_index:
                    self.ws2.cell(row=row_idx, column=self.S2_STATUS).value = status
                    self.ws2.cell(row=row_idx, column=self.S2_TIME).value   = round(elapsed, 2)
                    log.debug(
                        f"Updated Sheet2: {test_id} step[{step_index}] → {status} ({elapsed:.2f}s)"
                    )
                    return
                occurrence += 1

    # ------------------------------------------------------------------ #
    #  Persist changes                                                     #
    # ------------------------------------------------------------------ #

    def save(self):
        self.wb.save(self.path)
        log.info(f"Results written back to: {self.path}")
