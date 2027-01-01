#!/usr/bin/env python3
"""離線測試：承銷商歸名、評等分組、順位判斷。"""
import build
U = build.underwriters
assert U('980T元大證券') == U('980T') == U('元大寶來證券等12家證券公司') == ['元大證券']
assert U('群益金鼎證券股份有限公司與國泰世華商業銀行股份有限公司') == ['群益金鼎證券', '國泰世華銀行']
assert U('台新國際商業銀行股份有限公司') == ['台新銀行'] and U('815T台新綜合證券') == ['台新證券']
assert U('中國信託商業銀行股份有限公司及臺銀綜合證券股份有限公司') == ['中國信託銀行', '臺銀證券']
assert U('080T#28377;豐(台灣)商業銀行', '匯豐台灣') == [] and U('080T#28377;豐(台灣)商業銀行', '台積電') == ['匯豐銀行']
assert U('0-自行銷售') == U('無') == U('') == U('068T玉山商業銀行', '玉山銀行') == [] and U('068T玉山商業銀行', '玉山金') == ['玉山銀行']
assert U('某某證券') == ['某某證券']
R = dict(bond_rating='', guarantor_rating='', issuer_rating='', guaranteed_code='2', guarantee_note='', bond_type='公司債', tenor_y='5', issuer='台積電')
assert build.grade(R | dict(issuer_rating='twAA-')) == ('AA', 'twAA-') and build.grade(R | dict(issuer_rating='A+'))[0] == ''
assert build.grade(R | dict(issuer_rating='twA', guarantor_rating='twAAA', guaranteed_code='1'))[0] == 'AAA'
assert build.grade(R | dict(issuer_rating='BBB+(twn)'))[0] == 'A'
assert build.rank(R) == '無擔保' and build.rank(R | dict(guaranteed_code='1')) == build.rank(R | dict(guaranteed_code='6')) == '有擔保'
assert build.rank(R | dict(guaranteed_code='5')) == build.rank(R | dict(bond_type='金融債', tenor_y='99')) == build.rank(R | dict(issuer='南山人壽')) == '次順位'
print('OK')
