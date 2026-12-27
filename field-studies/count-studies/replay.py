"""Run one documented aggregate count. Requires only Python 3.10+."""
from pathlib import Path
import argparse
import json
import re
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'calgary': ('data.calgary.ca', 'vdjc-pybd'),
    'chicago': ('data.cityofchicago.org', 'uupf-x98q'),
    'cincinnati': ('data.cincinnati-oh.gov', '7dk3-gngs'),
    'ct-master': ('data.ct.gov', 'n7gp-d28j'),
    'ct-name-changes': ('data.ct.gov', 'enwv-52we'),
    'delaware': ('data.delaware.gov', '5zy2-grhr'),
    'nyc': ('data.cityofnewyork.us', 'w7w3-xahh'),
    'oregon-contractors': ('data.oregon.gov', 'g77e-6bhs'),
    'oregon-registrations': ('data.oregon.gov', 'esjy-u4fc'),
    'providence': ('data.providenceri.gov', 'ui7z-kv69'),
    'seattle': ('data.seattle.gov', 'wnbq-64tb'),
}


def query(study):
    """Build a count-only query using the columns documented in one study."""
    host, dataset = SOURCES[study]
    text = (ROOT / (study + '.md')).read_text(encoding='utf-8')
    fields = re.findall(r'^\| `([a-z][a-z0-9_]*)` \|', text, re.MULTILINE)
    if len(fields) not in (2, 3) or len(set(fields)) != len(fields):
        raise ValueError('Study field definitions have changed')
    select = 'count(*) as rows'
    for i, field in enumerate(fields):
        select += f',count({field}) as n{i},count(distinct {field}) as d{i}'
    url = 'https://' + host + '/resource/' + dataset + '.json?' + urllib.parse.urlencode({'$select': select})
    if '(' + url + ')' not in text:
        raise ValueError('Query differs from the published source link')
    return url, fields


def run(study):
    url, fields = query(study)
    req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'FieldStudies/1.0 (aggregate data)'})
    with urllib.request.urlopen(req, timeout=40) as response:
        values = json.loads(response.read(4096))
    if not isinstance(values, list) or len(values) != 1 or len(values[0]) != 1 + 2*len(fields):
        raise ValueError('Expected a single aggregate response')
    counts = values[0]
    total = int(counts['rows'])
    report = {'study': study, 'total': total, 'fields': {}}
    for i, field in enumerate(fields):
        present, distinct = int(counts[f'n{i}']), int(counts[f'd{i}'])
        if not 0 <= distinct <= present <= total:
            raise ValueError('Inconsistent counts')
        report['fields'][field] = {'non_null': present, 'distinct': distinct,
                                   'missing': total - present, 'extra': present - distinct}
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', choices=sorted(SOURCES))
    print(json.dumps(run(parser.parse_args().study), indent=2))
