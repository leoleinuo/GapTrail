"""Build a personal, portable GapTrail report from public GitHub metadata."""
import argparse
import datetime as dt
import gzip
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")


def api(endpoint, **params):
    url = 'https://api.github.com/' + endpoint
    if params:
        url += '?' + urlencode(params)
    headers = {'User-Agent': 'GapTrail/0.1', 'Accept': 'application/vnd.github+json',
               'Accept-Encoding': 'gzip'}
    if token := os.environ.get('GAPTRAIL_TOKEN'):
        headers['Authorization'] = 'Bearer ' + token
    try:
        with urlopen(Request(url, headers=headers), timeout=30) as r:
            data = r.read()
            return json.loads(gzip.decompress(data) if r.headers.get('Content-Encoding') == 'gzip' else data)
    except HTTPError as exc:
        if exc.code in (403, 429):
            raise RuntimeError('GitHub denied access or rate-limited this request. Wait, or set GAPTRAIL_TOKEN.') from exc
        raise RuntimeError(f'GitHub returned HTTP {exc.code} for {endpoint}. Check the search terms.') from exc


def search(kind, query, size, sort):
    payload = api('search/' + kind, q=query, per_page=size, sort=sort, order='desc')
    if payload.get('incomplete_results'):
        print('GitHub returned an incomplete sample.', file=sys.stderr)
    return payload


def repo(row):
    if row.get('private') or row.get('visibility', 'public') != 'public':
        raise ValueError('GapTrail only accepts public repositories.')
    return dict(name=row['full_name'], stars=row['stargazers_count'],
                description=(row.get('description') or '')[:240], pushed=row['pushed_at'][:10])


def issue(row):
    return dict(repo=row['repository_url'].split('/repos/')[-1], number=row['number'],
                title=row['title'][:240], state=row['state'], updated=row['updated_at'][:10],
                votes=row.get('reactions', {}).get('+1', 0), comments=row['comments'],
                reason=row.get('state_reason'))


def collect(query, names=(), limit=60):
    if names:
        if len(names) > 5 or not all(SLUG.fullmatch(s) and s.split('/')[1] not in ('.', '..') for s in names):
            raise ValueError('Choose up to five owner/repository names.')
        repos = [repo(api('repos/' + s)) for s in dict.fromkeys(names)]
    else:
        result = search('repositories', query + ' archived:false fork:false is:public', 8, 'stars')
        repos = [repo(r) for r in result['items'][:5]]
    if not repos:
        raise ValueError('No repositories. Try fewer keywords.')
    print(', '.join(r['name'] for r in repos), flush=True)
    prefix = ' '.join('repo:' + r['name'] for r in repos)
    issues, totals, warnings = {}, {}, []
    for state, order, size in [('open', 'reactions-+1', limit), ('closed', 'reactions-+1', limit),
                               ('closed', 'updated', min(limit, 20))]:
        try:
            page = search('issues', f'{prefix} is:issue is:{state}', size, order)
        except (OSError, RuntimeError) as error:
            if state == 'open':
                raise
            print(f'Closed evidence unavailable. {error}', file=sys.stderr)
            warnings.append('recent' if order == 'updated' else 'closed')
            break
        totals[state] = page['total_count']
        if page.get('incomplete_results'):
            warnings.append('incomplete')
        for row in page['items']:
            if 'pull_request' not in row:
                issues[row['id']] = issue(row)
    return dict(query=query, date=dt.datetime.now(dt.timezone.utc).date().isoformat(),
                repos=repos, names=list(names), issues=list(issues.values()), totals=totals, warnings=warnings)


def render(data, mode):
    """Inline all assets so the report works offline, even under file://."""
    html = (ROOT / 'web/index.html').read_text(encoding='utf-8')
    for key in ('style.css', 'core.js', 'app.js'):
        html = html.replace('@@' + key + '@@', (ROOT / 'web' / key).read_text(encoding='utf-8'))
    payload = json.dumps(dict(mode=mode, data=data), ensure_ascii=False, separators=(',', ':'))
    return html.replace('@@payload@@', payload.replace('<', r'\u003c'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?', help='GitHub keywords, e.g. "screen recorder"')
    parser.add_argument('--repos', nargs='+', help='one to five public owner/repo names')
    parser.add_argument('--sample', action='store_true', help='rebuild docs/index.html from the checked-in sample')
    parser.add_argument('--json', type=Path, help='also save a compact JSON snapshot')
    parser.add_argument('--limit', type=int, choices=range(1, 101), metavar='1..100', default=60)
    parser.add_argument('-o', '--output', type=Path)
    args = parser.parse_args()
    if args.sample:
        data = json.loads((ROOT / 'web/sample.json').read_text(encoding='utf-8'))
        output = args.output or ROOT / 'docs/index.html'
    elif args.query or args.repos:
        data = collect(args.query or ', '.join(args.repos), args.repos, args.limit)
        output = args.output or ROOT / 'reports' / dt.datetime.now().strftime('gaptrail-%Y%m%d-%H%M%S.html')
    else:
        parser.error('provide keywords, --repos or --sample')
    if args.json:
        args.json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(render(data, 'sample' if args.sample else 'report').encode('utf-8'))
    print(output)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError, OSError) as exc:
        sys.exit(str(exc))
