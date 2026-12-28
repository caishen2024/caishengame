# -*- coding: utf-8 -*-
"""五行棋线上可用性巡检（仅标准库，不含任何口令或密钥）

用法：
  python scripts/wxq_check.py --mode ci
  python scripts/wxq_check.py --mode health
"""
import argparse
import os
import re
import sys
import urllib.error
import urllib.request

HOME = 'https://wuxing-chess.app.workbuddy.host/?sharecode=F2WW2CS2VU'
SHORT = 'https://wuxingqi.cn/wxq'
PEOPLE = ['tea', 'edu', 'biz', 'kid', 'club', 'time', 'bz']
MARKERS = ['五行棋', '约研发人时间（体验局 / 陪练 / 合作）']
SECRET_PAT = re.compile(
    'WXQ-' + 'ADMIN-|WXQ-' + 'STAFF-|WXQ-' + 'DAILY-|SINK_' + 'SITE_TOKEN|cf' + 'ut_',
    re.I,
)
UA = 'Mozilla/5.0 (compatible; WXQ-HealthCheck/1.0)'
TIMEOUT = 20

results = []


def record(name, ok, detail):
    results.append((name, ok, detail))
    print(('PASS' if ok else 'FAIL') + f' | {name} | {detail}')


def request(url, follow=True):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        r = opener.open(req, timeout=TIMEOUT)
        return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), b''
    except Exception as e:
        return 0, {}, str(e).encode('utf-8')


def check_redirect(name, url):
    code, headers, _ = request(url, follow=False)
    loc = headers.get('Location', '')
    ok = code in (301, 302, 307, 308) and 'sharecode=' in loc
    record(name, ok, f'HTTP {code} -> {loc}')


def check_home():
    code, headers, body = request(HOME, follow=False)
    text = body.decode('utf-8', errors='ignore')
    size = len(body)
    missing = [m for m in MARKERS if m not in text]
    ok = code == 200 and size > 1000000 and not missing
    record('线上 H5 主入口', ok, f'HTTP {code}，{size} 字节' + (f'，缺少标记：{missing}' if missing else '，关键标记齐全'))


def check_secret_scan():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    hits = []
    for folder in ['.github', 'scripts']:
        for dirpath, _, files in os.walk(os.path.join(root, folder)):
            for f in files:
                p = os.path.join(dirpath, f)
                try:
                    txt = open(p, encoding='utf-8').read()
                except Exception:
                    continue
                if SECRET_PAT.search(txt):
                    hits.append(os.path.relpath(p, root))
    record('公开仓库敏感串扫描', not hits, '无口令/令牌硬编码' if not hits else f'命中：{hits}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['ci', 'health'], default='ci')
    args = ap.parse_args()

    check_redirect('官方短链 /wxq', SHORT)
    check_home()
    check_secret_scan()
    if args.mode == 'health':
        for slug in PEOPLE:
            check_redirect(f'人群短链 /{slug}', f'https://wuxingqi.cn/{slug}')

    summary_path = os.environ.get('GITHUB_STEP_SUMMARY')
    lines = ['## 五行棋线上巡检结果', '', '| 项目 | 结果 | 说明 |', '|---|---|---|']
    for name, ok, detail in results:
        lines.append(f'| {name} | {"PASS" if ok else "FAIL"} | {detail} |')
    if summary_path:
        with open(summary_path, 'a', encoding='utf-8') as fp:
            fp.write('\n'.join(lines) + '\n')

    failed = [n for n, ok, _ in results if not ok]
    print(f'\n总计 {len(results)} 项，失败 {len(failed)} 项')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
