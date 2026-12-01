#!/usr/bin/env python3
"""Public HTTP-only practice checks with offline HTML and JSON reports (Python 3.10+)."""
import argparse
import html
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


class Smoke:
    def __init__(self, args):
        self.args = args
        self.prefix = '/api/v1/' + args.student_id
        self.base = args.base_url.rstrip('/')
        self.cases = []
        self.cleanup = []

    def call(self, method, path, body=None):
        endpoint = self.prefix + path
        headers = {'Accept': 'application/json'}
        data = None
        if body is not None:
            headers['Content-Type'] = 'application/json'
            data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        record = dict(method=method, endpoint=endpoint, requestBody=body,
                      requestHeaders=headers, status=None, responseHeaders={},
                      responseBody=None, rawBody='', transportError=None, jsonError=None)
        try:
            try:
                response = urlopen(Request(self.base + endpoint, data=data,
                                           headers=headers, method=method), timeout=self.args.timeout)
            except HTTPError as exc:
                response = exc
            with response:
                raw = response.read()
                record.update(status=response.status, responseHeaders=dict(response.headers),
                              rawBody=raw.decode('utf-8', errors='replace'))
            if raw:
                try:
                    record['responseBody'] = json.loads(raw)
                except (ValueError, UnicodeError) as exc:
                    record['jsonError'] = str(exc)
        except Exception as exc:
            record['transportError'] = f'{type(exc).__name__}: {exc}'
        return record

    def run(self, title, method, path, status, body=None, verify=None, hint=''):
        r = self.call(method, path, body)
        checks = []
        def expect(label, expected, actual):
            checks.append(dict(check=label, expected=expected, actual=actual,
                               passed=type(expected) is type(actual) and expected == actual))
        expect('HTTP status', status, r['status'])
        if r['transportError']:
            expect('ติดต่อ API ได้', None, r['transportError'])
        if status == 204:
            expect('204 ต้องไม่มี response body', '', r['rawBody'])
        elif r['status'] is not None:
            expect('Response เป็น JSON ที่อ่านได้', None, r['jsonError'])
            expect('Content-Type เป็น application/json', True,
                   'application/json' in next((v.lower() for k, v in r['responseHeaders'].items()
                                               if k.lower() == 'content-type'), ''))
        if verify and not r['transportError'] and not r['jsonError']:
            try:
                verify(r, expect)
            except Exception as exc:
                expect('โครงสร้าง response รองรับการตรวจตามสัญญา API', 'อ่านข้อมูลได้',
                       f'{type(exc).__name__}: {exc}')
        state = 'ERROR' if r['transportError'] else ('PASS' if all(c['passed'] for c in checks) else 'FAIL')
        maximum = 0 if method == 'GET' and path == '/products' else 1
        earned = maximum if state == 'PASS' else 0
        case = dict(title=title, result=state, hint=hint, checks=checks, score=earned, maxScore=maximum, **r)
        self.cases.append(case)
        print(f'{state:5} {method} {r["endpoint"]} — {title} [{earned}/{maximum} คะแนนฝึกซ้อม]')
        for c in checks:
            if not c['passed']:
                print(f'      {c["check"]}: expected={c["expected"]!r}, actual={c["actual"]!r}')
        return r

    def skip(self, title, method, path, reason):
        self.cases.append(dict(title=title, result='SKIP', method=method,
                               endpoint=self.prefix + path, hint=reason, checks=[], score=0, maxScore=1))
        print(f'SKIP  {method} {self.prefix + path} — {reason} [0/1 คะแนนฝึกซ้อม]')

    def clean(self, path):
        r = self.call('DELETE', path)
        if r['status'] not in (204, 404):
            self.cleanup.append(r)

    def save(self):
        counts = {s: sum(c['result'] == s for c in self.cases) for s in ('PASS', 'FAIL', 'ERROR', 'SKIP')}
        score = sum(c['score'] for c in self.cases)
        maximum = sum(c['maxScore'] for c in self.cases)
        percent = round(100 * score / maximum, 2) if maximum else 0
        report = dict(smokeScore=score, smokeMax=maximum, smokePercent=percent,
                      scoringRule='กรณีละ 1 คะแนนเมื่อผ่านทุกเงื่อนไข; FAIL/ERROR/SKIP ได้ 0; GET /products ไม่คิดคะแนน; ไม่ใช่คะแนนสอบจริง',
                      studentId=self.args.student_id, baseUrl=self.base, apiPrefix=self.prefix,
                      generatedAt=datetime.now(timezone.utc).isoformat(), summary=counts,
                      note='แบบฝึกระหว่างสอบ ไม่ใช่คะแนนสอบหรือชุดตรวจทั้งหมด',
                      cases=self.cases, cleanupWarnings=self.cleanup)
        for path in (self.args.summary, self.args.report):
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.args.summary).write_text(pretty(report), encoding='utf-8')
        esc = lambda x: html.escape(str(x), quote=True)
        blocks = []
        for c in self.cases:
            rows = ''.join('<tr><td>' + esc(x['check']) + '</td><td><pre>' + esc(pretty(x['expected']))
                           + '</pre></td><td><pre>' + esc(pretty(x['actual'])) + '</pre></td><td>'
                           + ('ผ่าน' if x['passed'] else 'ไม่ผ่าน') + '</td></tr>' for x in c['checks'])
            blocks.append(f'<details open class="{c["result"]}"><summary>{esc(c["result"])} — '
                          f'{esc(c["title"])} [{c["score"]}/{c["maxScore"]} คะแนน]</summary><p><code>{esc(c["method"])} {esc(c["endpoint"])}</code></p>'
                          f'<p>แนวทางตรวจ: {esc(c["hint"])}</p><table><thead><tr><th>สิ่งที่ตรวจ / สาเหตุ</th>'
                          f'<th>Expected</th><th>Actual</th><th>ผล</th></tr></thead><tbody>{rows}</tbody></table>'
                          f'<details><summary>Request / Response แบบละเอียด</summary><pre>{esc(pretty(c))}</pre></details></details>')
        page = '''<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Student API smoke report</title><style>body{font:16px system-ui,sans-serif;max-width:1200px;margin:24px auto;padding:0 16px;color:#172033}details{border:1px solid #ccd3df;border-left:6px solid #64748b;border-radius:6px;padding:12px;margin:14px 0}.PASS{border-left-color:#15803d}.FAIL,.ERROR{border-left-color:#dc2626}.SKIP{border-left-color:#d97706}summary{font-weight:bold;cursor:pointer}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccd3df;padding:8px;text-align:left;vertical-align:top}pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:0}code{overflow-wrap:anywhere}nav button{margin:4px;padding:8px}small{color:#475569}</style>
<h1>ผลทดสอบ API สำหรับนักศึกษา</h1>'''
        page += f'<p>รหัส {esc(self.args.student_id)} | {esc(self.base + self.prefix)}</p><p>{esc(report["generatedAt"])}</p>'
        page += '<p>' + esc(' | '.join(f'{k}: {v}' for k, v in counts.items())) + '</p>'
        page += f'<h2>คะแนนฝึกซ้อม {score}/{maximum} คะแนน ({percent:.2f}%)</h2>'
        page += '<p>' + esc(report['scoringRule']) + '</p>'
        page += '<p>PASS = ผ่านสิ่งที่ตรวจในกรณีนี้, FAIL = ตอบไม่ตรง, ERROR = ติดต่อ API ไม่ได้, SKIP = ขาดข้อมูลตั้งต้น จึงยังไม่ถือว่าผ่าน</p>'
        page += '<p>เป็นแบบฝึกระหว่างสอบ ไม่ใช่คะแนนสอบหรือชุดตรวจทั้งหมด ตรวจ REST, DTO, validation และข้อมูลตัวอย่างผ่าน HTTP เท่านั้น</p>'
        page += '<nav><button onclick="document.querySelectorAll(\'body > details\').forEach(x=>x.open=true)">เปิดทุกกรณี</button><button onclick="document.querySelectorAll(\'body > details\').forEach(x=>x.open=false)">ยุบทุกกรณี</button></nav>'
        page += '<table><thead><tr><th>ผล</th><th>กรณี</th><th>Method / Endpoint</th><th>Expected HTTP</th><th>Actual HTTP</th><th>คะแนน</th></tr></thead><tbody>'
        for c in self.cases:
            expected = next((x['expected'] for x in c['checks'] if x['check'] == 'HTTP status'), 'ไม่ได้ตรวจ')
            page += '<tr><td>' + esc(c['result']) + '</td><td>' + esc(c['title']) + '</td><td>' + esc(c['method'] + ' ' + c['endpoint']) + '</td><td>' + esc(expected) + '</td><td>' + esc(c.get('status') if c.get('status') is not None else 'ไม่มี response') + '</td><td>' + esc(str(c['score']) + '/' + str(c['maxScore'])) + '</td></tr>'
        page += '</tbody></table>'
        page += ''.join(blocks)
        if self.cleanup:
            page += '<h2>คำเตือนการล้างข้อมูลทดสอบ</h2><p>DELETE ข้อมูลที่สร้างไม่สำเร็จ กรุณารีสตาร์ต JVM ก่อนทดสอบใหม่</p><pre>' + esc(pretty(self.cleanup)) + '</pre>'
        page += '<p>รีสตาร์ต JVM เพื่อคืน seed ก่อนรันทดสอบรอบใหม่ รายงานนี้เปิดแบบ offline ได้</p></html>'
        Path(self.args.report).write_text(page, encoding='utf-8')
        print(f'คะแนนฝึกซ้อม: {score}/{maximum} ({percent:.2f}%) — ไม่ใช่คะแนนสอบจริง')
        print('Summary:', counts)
        print('HTML:', Path(self.args.report).resolve())
        print('JSON:', Path(self.args.summary).resolve())
        return 1 if counts['FAIL'] or counts['ERROR'] or counts['SKIP'] or self.cleanup else 0


def customer_check(expected):
    def verify(r, expect):
        b = r['responseBody']
        expect('Customer DTO fields', sorted(['id', 'name', 'email', 'phone', 'address']), sorted(b))
        expect('id เป็น positive integer', True, type(b.get('id')) is int and b['id'] > 0)
        for key, value in expected.items():
            expect('Customer.' + key, value, b.get(key))
    return verify


def error_check(code, path):
    def verify(r, expect):
        b = r['responseBody']
        expect('Error DTO fields', sorted(['status', 'code', 'message', 'path', 'fieldErrors']), sorted(b))
        expect('Error.status', r['status'], b.get('status'))
        expect('Error.code', code, b.get('code'))
        expect('Error.path', path, b.get('path'))
        expect('Error.message ไม่ว่าง', True, isinstance(b.get('message'), str) and bool(b['message'].strip()))
        expect('Error.fieldErrors เป็น list', True, isinstance(b.get('fieldErrors'), list))
        if code != 'VALIDATION_ERROR':
            expect('ไม่มี field error ใช้ []', [], b.get('fieldErrors'))
        else:
            expect('มีรายละเอียด field ที่ไม่ถูกต้อง', True, bool(b.get('fieldErrors')))
    return verify


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base-url', default='http://localhost:8080')
    p.add_argument('--student-id', required=True)
    p.add_argument('--report', default='smoke_report.html')
    p.add_argument('--summary', default='smoke_summary.json')
    p.add_argument('--timeout', type=float, default=5)
    args = p.parse_args(argv)
    if not re.fullmatch('[0-9]{11}', args.student_id):
        p.error('student-id must be 11 ASCII digits')
    if args.timeout <= 0:
        p.error('timeout must be positive')
    if Path(args.report).resolve() == Path(args.summary).resolve():
        p.error('--report and --summary must be different files')
    s = Smoke(args)
    def array(r, e):
        e('Response เป็น array', True, isinstance(r['responseBody'], list))
        e('มีข้อมูล seed', True, bool(r['responseBody']))
    def order(r, e):
        b = r['responseBody']
        e('Order DTO fields', sorted(['id', 'customer', 'items', 'total']), sorted(b))
        e('Order.id เป็น positive integer', True, type(b.get('id')) is int and b['id'] > 0)
        e('Order.items ไม่ว่าง', True, isinstance(b.get('items'), list) and bool(b['items']))
        e('Order.total เป็นตัวเลข', True, type(b.get('total')) in (int, float))
    def location(check):
        def verify(r, e):
            check(r, e)
            value = next((v for k, v in r['responseHeaders'].items() if k.lower() == 'location'), '')
            kind = 'customers' if '/customers' in r['endpoint'] else 'orders'
            e('Location path ตรงกับ id ที่สร้าง', s.prefix + '/' + kind + '/' + str(r['responseBody'].get('id')), urlsplit(value).path)
        return verify
    s.run('อ่าน catalog', 'GET', '/products', 200, verify=array, hint='คืน JSON array ของสินค้า')
    def customer_list(r, expect):
        rows = r['responseBody']
        expect('Response เป็น array ของ CustomerResponse', True, isinstance(rows, list))
        if not isinstance(rows, list):
            return
        expect('จำนวนลูกค้าตรง seed ก่อนเริ่มแก้ไขข้อมูล', 30, len(rows))
        ids = [row.get('id') if isinstance(row, dict) else None for row in rows]
        expect('ทุก id เป็น positive integer', True,
               all(type(value) is int and value > 0 for value in ids))
        if all(type(value) is int for value in ids):
            expect('id เรียงจากน้อยไปมาก (ASC)', sorted(ids), ids)
            expect('id ไม่ซ้ำกัน', len(ids), len(set(ids)))
            expect('มีลูกค้า seed ครบ id 1 ถึง 30 ไม่ขาดหรือมี id เกิน', list(range(1, 31)), sorted(ids))
        for index, row in enumerate(rows):
            label = f'customers[{index}]'
            expect(label + ' เป็น object', True, isinstance(row, dict))
            if not isinstance(row, dict):
                continue
            expect(label + ' DTO fields', sorted(['id', 'name', 'email', 'phone', 'address']), sorted(row))
            for field in ('name', 'email', 'phone'):
                value = row.get(field)
                expect(label + '.' + field + ' เป็น string ไม่ว่าง', True,
                       isinstance(value, str) and bool(value.strip()))
            expect(label + '.address เป็น string หรือ null', True,
                   row.get('address') is None or isinstance(row.get('address'), str))
    s.run('อ่านลูกค้าทั้งหมด เรียง id ASC', 'GET', '/customers', 200, verify=customer_list,
          hint='คืน CustomerResponse ครบ 30 คน id 1–30 จาก seed เรียง id ASC ไม่ซ้ำ; '
               'ตรวจนี้ทำก่อน POST/PUT/DELETE และไม่พึ่ง endpoint อื่น ต้องรีสตาร์ต JVM ก่อนรันทุกรอบ')
    s.run('อ่านลูกค้า seed', 'GET', '/customers/1', 200, verify=customer_check({'id': 1}), hint='คืน Customer DTO')
    s.run('อ่าน order seed', 'GET', '/orders/1', 200, verify=order, hint='คืน Order DTO พร้อม customer และ items')
    s.run('ไม่พบลูกค้า', 'GET', '/customers/999999', 404,
          verify=error_check('CUSTOMER_NOT_FOUND', s.prefix + '/customers/999999'), hint='ตรวจ Exception handler และ Error DTO')
    # These cases use seed data, so a broken POST cannot block PUT, DELETE or filters.
    updated = dict(name='Smoke Updated', email='smoke-put-' + uuid.uuid4().hex + '@example.test', phone='0812345678', address=None)
    s.run('แก้ไขลูกค้าโดยไม่พึ่ง POST', 'PUT', '/customers/25', 200, updated,
          customer_check(dict(id=25, **updated)), 'PUT แบบแทนที่ข้อมูล คืน DTO ที่แก้แล้ว; ใช้ seed 25')
    s.run('ลบลูกค้าโดยไม่พึ่ง POST', 'DELETE', '/customers/26', 204, hint='ใช้ seed 26; HTTP 204 และ body ว่าง')
    s.run('ลบ order โดยไม่พึ่ง POST', 'DELETE', '/orders/6', 204, hint='ใช้ seed order 6; HTTP 204 และ body ว่าง')
    def filtered(r, e):
        array(r, e)
        b = r['responseBody']
        if isinstance(b, list):
            e('ทุก order เป็นของ customer 1', True, all(x.get('customer', {}).get('id') == 1 for x in b))
            e('ทุก total >= 0', True, all(type(x.get('total')) in (int, float) and x['total'] >= 0 for x in b))
    s.run('Filter customerId และ minTotal', 'GET', '/orders?customerId=1&minTotal=0', 200,
          verify=filtered, hint='รวมเงื่อนไขแบบ AND; seed customer 1 ต้องมีผลลัพธ์')
    s.run('Filter ไม่ถูกต้อง', 'GET', '/orders?minTotal=-1', 400,
          verify=error_check('INVALID_REQUEST', s.prefix + '/orders'), hint='minTotal ต้องไม่ติดลบ; path ไม่รวม query')
    s.run('Validation ลูกค้า', 'POST', '/customers', 400, dict(name='', email='bad', phone='x'),
          error_check('VALIDATION_ERROR', s.prefix + '/customers'), 'คืน 400 พร้อมรายละเอียด fieldErrors')
    customer = dict(name='Smoke Buyer', email='smoke-' + uuid.uuid4().hex + '@example.test', phone='0812345678', address=None)
    for kind, payload, check, seed_max in [
        ('customers', customer, customer_check(customer), 30),
        ('orders', dict(customerId=1, items=[dict(productId=1, quantity=2), dict(productId=8, quantity=3)]), order, 6),
    ]:
        created = s.run('สร้าง ' + kind, 'POST', '/' + kind, 201, payload, location(check),
                        'คืน 201 + Location + DTO; order ใช้ seed customer จึงไม่ขึ้นกับ customer POST')
        b = created['responseBody']
        ident = b.get('id') if isinstance(b, dict) else None
        if type(ident) is int and ident > seed_max:
            path = '/' + kind + '/' + str(ident)
            try:
                s.run('อ่านข้อมูลที่เพิ่งสร้าง ' + kind, 'GET', path, 200, verify=check,
                      hint='ตรวจข้อมูลที่บันทึกผ่าน GET จริง')
            finally:
                s.clean(path)
        else:
            s.skip('อ่านข้อมูลที่เพิ่งสร้าง ' + kind, 'GET', '/' + kind + '/{created-id}',
                   'POST ไม่มี id ใหม่ที่ปลอดภัย จึงตรวจการอ่านหลังสร้างไม่ได้; PUT/DELETE ใช้ seed และตรวจแยกแล้ว')
    return s.save()


if __name__ == '__main__':
    raise SystemExit(main())
