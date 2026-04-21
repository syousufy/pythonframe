"""
Rebuild test_cases.xlsx cleanly from scratch.
Run: python _rebuild_excel.py
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()

header_fill = PatternFill('solid', fgColor='1F4E79')
header_font = Font(bold=True, color='FFFFFF', size=11)
border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)


# ========================================================
# SHEET1 — Master Execute Sheet
# Columns: A=EXECUTE  B=TESTID  C=TESTNAME  D=STATUS  E=TIME
# ========================================================
ws1 = wb.active
ws1.title = 'Sheet1'

ws1['A1'] = 'Use this excel sheet. Sheet1 = master run list; Sheet2 = step details.'
ws1['A1'].font = Font(bold=True)

# Row 2: blank spacer
ws1.append([])

# Row 3: headers
s1_headers = ['EXECUTE', 'TESTID', 'TESTNAME', 'STATUS', 'TIME']
ws1.append(s1_headers)
for col, h in enumerate(s1_headers, 1):
    cell = ws1.cell(row=3, column=col)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center')
    cell.border = border

# Row 4+: data
s1_data = [
    ['Y', 'TC01', 'The orangeHRM Homepage displayed successfully', '', ''],
    ['N', 'TC02', 'Login with valid credentials',                  '', ''],
    ['N', 'TC03', 'Logout from application',                       '', ''],
]
for row in s1_data:
    ws1.append(row)

for r in ws1.iter_rows(min_row=4, max_row=4 + len(s1_data) - 1, min_col=1, max_col=5):
    for cell in r:
        cell.border = border
        cell.alignment = Alignment(horizontal='center')

ws1.column_dimensions['A'].width = 10
ws1.column_dimensions['B'].width = 10
ws1.column_dimensions['C'].width = 50
ws1.column_dimensions['D'].width = 12
ws1.column_dimensions['E'].width = 12


# ========================================================
# SHEET2 — Steps Sheet
# Columns: A=TESTID  B=STEP DESCRIPTION  C=KEYWORD
#          D=PARAMETER1  E=PARAMETER2  F=PARAMETER3
#          G=PARAMETER4  H=STATUS  I=TIME
# ========================================================
ws2 = wb.create_sheet('Sheet2')

ws2['A1'] = 'Sheet2 — Step details driven by KEYWORD column.'
ws2['A1'].font = Font(bold=True)
ws2.append([])

s2_headers = ['TESTID', 'STEP DESCRIPTION', 'KEYWORD',
              'PARAMETER1', 'PARAMETER2', 'PARAMETER3',
              'PARAMETER4', 'STATUS', 'TIME']
ws2.append(s2_headers)
for col, h in enumerate(s2_headers, 1):
    cell = ws2.cell(row=3, column=col)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center')
    cell.border = border

s2_data = [
    ['TC01', 'Close all Previous Browser',  'closeBrowsers',   '',       '',           '',         '',              '', ''],
    ['TC01', 'Open the Chrome Browser',      'BrowserOpen',     '',       '',           '',         '',              '', ''],
    ['TC01', 'Open the Application',         'openWebsite',
             'https://opensource-demo.orangehrmlive.com/web/index.php/auth/login',
             '', '', '', '', ''],
    ['TC01', 'Enter the username',           'inputWebElement', 'name',   'username',   'Admin',    'Username Field', '', ''],
    ['TC01', 'Enter the password',           'inputWebElement', 'name',   'password',   'admin123', 'Password Field', '', ''],
    ['TC01', 'Click on the Sign In',         'SubmitButton',
             'xpath', '//button[@type="submit"]', '', 'Login Button', '', ''],
]
for row in s2_data:
    ws2.append(row)

for r in ws2.iter_rows(min_row=4, max_row=4 + len(s2_data) - 1, min_col=1, max_col=9):
    for cell in r:
        cell.border = border
        cell.alignment = Alignment(horizontal='center', wrap_text=True)

ws2.column_dimensions['A'].width = 10
ws2.column_dimensions['B'].width = 30
ws2.column_dimensions['C'].width = 18
ws2.column_dimensions['D'].width = 55
ws2.column_dimensions['E'].width = 15
ws2.column_dimensions['F'].width = 15
ws2.column_dimensions['G'].width = 18
ws2.column_dimensions['H'].width = 12
ws2.column_dimensions['I'].width = 12

wb.save('testdata/test_cases.xlsx')
print('Excel rebuilt successfully.')

# Quick sanity check
wb2 = openpyxl.load_workbook('testdata/test_cases.xlsx')
ws = wb2['Sheet1']
print('Sheet1 headers:', [c.value for c in ws[3]])
print('Sheet1 data row 4:', [c.value for c in ws[4]])
ws = wb2['Sheet2']
print('Sheet2 headers:', [c.value for c in ws[3]])
for row in ws.iter_rows(min_row=4, values_only=True):
    if row[0]:
        print(' ', list(row))
