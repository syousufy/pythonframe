import openpyxl
wb = openpyxl.load_workbook('testdata/test_cases.xlsx')
ws2 = wb['Sheet2']
xpath_val = '//button[@type="submit"]'
for row in ws2.iter_rows(min_row=4):
    tc = str(row[0].value or '').strip()
    kw = str(row[3].value or '').strip()
    if tc == 'TC01' and kw == 'SubmitButton':
        row[4].value = 'xpath'
        row[5].value = xpath_val
        row[6].value = ''
        row[7].value = 'Login Button'
        print('Updated row:', [c.value for c in row])
wb.save('testdata/test_cases.xlsx')
print('Saved.')
