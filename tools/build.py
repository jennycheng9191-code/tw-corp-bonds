#!/usr/bin/env python3
"""由 data/ 產生 index.html。不連網。"""
import csv, html, json, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
START = '2022'            # 更早發行的券多半已到期下架，不列
SELF = '自行銷售或未登記'
# 登記的寫法很亂，用關鍵字歸成同一家；銀行和同集團證券分開。先比銀行，再比證券。
BANK = {'中國信託商業銀行': '中國信託銀行', '台新國際商業銀行': '台新銀行', '台新銀行': '台新銀行', '玉山商業銀行': '玉山銀行', '玉山銀行': '玉山銀行', '華南商業銀行': '華南銀行',
        '國泰世華': '國泰世華銀行', '彰化商業銀行': '彰化銀行', '凱基商業銀行': '凱基銀行', '台北富邦': '台北富邦銀行', '合作金庫商業銀行': '合作金庫銀行', '土地銀行': '土地銀行',
        '第一商業銀行': '第一銀行', '上海商業儲蓄銀行': '上海銀行', '永豐商業銀行': '永豐銀行', '匯豐': '匯豐銀行', '滙豐': '匯豐銀行'}
SEC = {'元大': '元大證券', '凱基證': '凱基證券', '富邦': '富邦證券', '群益': '群益金鼎證券', '元富': '元富證券', '永豐': '永豐金證券', '華南永昌': '華南永昌證券', '合作金庫證': '合作金庫證券',
       '合庫證': '合作金庫證券', '兆豐': '兆豐證券', '國泰': '國泰證券', '統一': '統一證券', '第一金': '第一金證券', '臺銀': '臺銀證券', '台新綜合': '台新證券', '台新證': '台新證券',
       '中國信託綜合': '中國信託證券', '台中銀證': '台中銀證券', '國票': '國票證券', '法國興業': '法國興業證券', '法興': '法國興業證券', '日盛': '日盛證券'}
CODE = {'980T': '元大證券', '9A0T': '永豐金證券', '224T': '中國信託銀行'}   # 只寫代號、沒寫名字的
# 發行人簡稱 -> 自己銀行的名字，承銷商就是自己時算自行銷售
OWN = {'玉山銀行': '玉山銀行', '中信銀行': '中國信託銀行', '中國信託': '中國信託銀行', '中信銀': '中國信託銀行', '匯豐台灣': '匯豐銀行', '匯豐銀行': '匯豐銀行', '台新銀行': '台新銀行', '華南銀行': '華南銀行', '國泰世華': '國泰世華銀行',
       '國泰銀行': '國泰世華銀行', '彰化銀行': '彰化銀行', '彰銀': '彰化銀行', '凱基銀行': '凱基銀行', '台北富邦': '台北富邦銀行', '合庫': '合作金庫銀行', '土地銀行': '土地銀行', '第一銀行': '第一銀行', '上海商銀': '上海銀行', '永豐銀行': '永豐銀行'}

def underwriters(raw, issuer=''):
    """登記的承銷商文字 -> 名稱清單（可能多家）；沒有對外承銷就回傳 []。認不得的保留原文，才看得出要補表。"""
    s = re.sub(r'\s+', '', html.unescape(re.sub(r'&?#(\d+);', r'&#\1;', raw)))
    if s in ('', '無', 'NA', '.') or '自行銷售' in s: return []
    if s in CODE: return [CODE[s]]
    out = []
    for p in re.split(r'[、,，/與及]', s):
        p = re.sub(r'^\d\w\wT', '', p).strip('。')
        n = next((v for k, v in BANK.items() if k in p), None) or next((v for k, v in SEC.items() if k in p), None) or p
        if n and n not in out: out.append(n)
    return [] if out == [OWN.get(issuer)] else out

def grade(r):
    """(等級組, 用來分組的評等)。債券本身評等優先；有擔保看保證人；其餘看發行人。"""
    t = r['bond_rating'] or (r['guarantor_rating'] if r['guaranteed_code'] in ('1', '6') else '') or r['issuer_rating']
    c = re.sub(r'^tw|\(twn\)$', '', t)
    if not t or not (t.startswith('tw') or t.endswith('(twn)')): return '', t       # 國際評等不能和臺灣評等混在一起
    return ('AAA' if c == 'AAA' else 'AA' if c.startswith('AA') else 'A'), t

def rank(r):
    if r['guaranteed_code'] == '5' or re.search('次順位|次於|僅優於', r['guarantee_note']): return '次順位'
    # 有幾檔官方登記成無擔保，但銀行永續債和壽險公司的債都是資本債，利率也明顯是次順位的水準
    if (r['bond_type'] == '金融債' and float(r['tenor_y']) >= 99) or r['issuer'].endswith('壽'): return '次順位'
    return '有擔保' if r['guaranteed_code'] in ('1', '6') else '無擔保'

def load(n):
    with open(os.path.join(ROOT, 'data', n + '.csv'), encoding='utf-8', newline='') as f: return list(csv.DictReader(f))

def bonds(master):
    out = []; name = {r['issuer_code']: r['issuer'] for r in sorted(master, key=lambda r: r['issue_date'])}   # 改過簡稱的用最新的
    for r in master:
        if r['issue_date'] < START or not r['issue_twd100m']: continue
        if r['removed_on'] and r['removed_on'] < r['issue_date']: continue           # 還沒發行就撤掉的
        g, t = grade(r); y = float(r['tenor_y'])
        out.append(dict(d=r['issue_date'], k=0 if r['bond_type'] == '公司債' else 1, n=name[r['issuer_code']], c=r['issuer_code'], s=r['series'], b=r['bond_name'], i=r['bond_id'],
                        y=0 if y >= 99 else round(y, 2), p=float(r['coupon_pct']), a=float(r['issue_twd100m']), f=int(r['currency'] != '1'), g=g, r=t, o=rank(r), u=underwriters(r['underwriter'], r['issuer']),
                        v=int(float(r['coupon_pct']) == 0)))
    return sorted(out, key=lambda x: (x['d'], x['k'], x['c'], x['s'], x['b']))

def main():
    runs = load('runs'); d = {s: max(r['data_date'] for r in runs if r['source'] == s) for s in {r['source'] for r in runs}}
    B = bonds(load('issuance_master')); js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    data = '{"asof":' + js(min(d.values())) + ',"bonds":[\n' + ',\n'.join(map(js, B)) + '\n]}'
    with open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8') as g: t = g.read()
    assert t.count('/*DATA*/null') == 1
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8', newline='\n') as g: g.write(t.replace('/*DATA*/null', data.replace('</', '<\\/')))
    known = set(BANK.values()) | set(SEC.values()); odd = sorted({u for b in B for u in b['u']} - known)
    print('債券', len(B), '檔，資料日', min(d.values()), '；沒認得的承銷商：', odd or '無')
if __name__ == '__main__': main()
