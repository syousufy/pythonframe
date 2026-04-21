import sys
sys.path.insert(0, '.')

from config.config_reader import get_master_sheet, get_steps_sheet, get_test_data_path
print('Config OK')
print('  Master sheet:', get_master_sheet())
print('  Steps sheet:', get_steps_sheet())
print('  Data path:', get_test_data_path())

from utilities.excel_reader import ExcelReader
er = ExcelReader()
cases = er.get_test_cases()
print(f'\nSheet1 - {len(cases)} test case(s):')
for c in cases:
    run = c['run']
    tid = c['test_id']
    name = c['test_name']
    print(f'  {tid} | run={run} | {name}')

tc01_steps = er.get_steps('TC01')
print(f'\nSheet2 - {len(tc01_steps)} step(s) for TC01:')
for s in tc01_steps:
    kw   = s['keyword']
    desc = s['step_desc']
    print(f'  [{kw}]  {desc}')

from keywords.keywords import KEYWORD_REGISTRY
print(f'\nKeyword registry ({len(KEYWORD_REGISTRY)} keywords):', list(KEYWORD_REGISTRY.keys()))
print('\nAll imports successful!')
