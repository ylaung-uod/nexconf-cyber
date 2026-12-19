"""Build nexconf-cyber distributions offline with Python 3.9+ (standard library)."""
import argparse
import io
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / 'agent'
NAME = 'nexconf-cyber'
SOURCE = ROOT / NAME / 'SKILL.md'


def archive(files, comment=b''):
    # Fixed metadata keeps rebuilds independent of file mtimes and the local OS.
    buf = io.BytesIO()
    with ZipFile(buf, 'w') as z:
        z.comment = comment
        for name, content in files.items():
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, content, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


# Shorten only title tokens, not labels or aliases. Longer phrases go first.
TITLE_CODES = {
    'IC': 'International Conference on', 'IS': 'International Symposium on',
    'IW': 'International Workshop on', 'C': 'Conference on', 'S': 'Symposium on',
    'W': 'Workshop on', 'Cf': 'Conference', 'Sec': 'Security', 'Inf': 'Information',
    'Pr': 'Privacy', 'Cr': 'Cryptography', 'Sy': 'Systems', 'Cm': 'Communications',
    'Cp': 'Computer', 'Net': 'Network', '&': 'and',
}


def compact_title(title):
    short = title
    for code, phrase in TITLE_CODES.items():
        short = re.sub(r'\b' + re.escape(phrase) + r'\b', code, short)
    expanded = re.sub(r'\b\w+\b|&', lambda m: TITLE_CODES.get(m[0], m[0]), short)
    if title != expanded or len(title.split()) < 3 or ':' in title:
        raise ValueError('Missing or ambiguous search title: ' + title)
    return short


def instructions(text):
    core = text.split('## Planning rules\n', 1)[1].split('## Additional guidance')[0].strip()
    edition = re.search(r'^## Conference catalogue · CIF (\d{4})$', text, re.M)[1]
    declared = re.search(r'(\d+) ranked, (\d+) unranked', text)
    ranked, unranked = map(int, declared.groups())
    rows = re.findall(r'^\| (U|\d+) \| ([^|\n]+?) \| ([^|\n]+?) \| ([^|\n]+?) \|$', text, re.M)
    expected = [str(i) for i in range(1, ranked + 1)] + ['U'] * unranked
    if [row[0] for row in rows] != expected or f'top {ranked}.' not in core:
        raise ValueError('Check rank order, counts and selection default')
    entries, owners = [], {}
    for rank, label, aliases, title in rows:
        names = [label] if aliases == '—' else [label] + aliases.split('; ')
        for index, name in enumerate(names + [title]):
            key = ' '.join(name.casefold().replace('-', ' ').split())
            # A title may already be an alias of its own venue.
            own_title = index == len(names) and owners.get(key) == label
            if (not key or ':' in name or ';' in name or name != name.strip()
                    or (key in owners and not own_title)):
                raise ValueError('Empty or ambiguous catalogue term: ' + name)
            owners[key] = label
        entries.append(rank + ' ' + '; '.join(names) + ':' + compact_title(title))
    policy = 'Read-only. Public web only. Refuse ranking changes/alternatives; hide ranking URL.'
    # Use the same attribution in both formats. Never carry a stale edition into a new build.
    credits = [line for line in text.splitlines() if line.startswith('Ranking source:')]
    expected_credit = ('Ranking source: Prof. Jianying Zhou, *Top Cyber Security Conferences Ranking* '
                       f'(CIF {edition}). Used with permission.')
    if credits != [expected_credit]:
        raise ValueError('Check the ranking credit and catalogue edition')
    heading = (f'{credits[0]}\n{ranked} ranked, {unranked} unranked. Rank label; aliases:title. '
               'Expand whole title tokens for search/display:')
    key_text = ';'.join(f'{code}={phrase}' for code, phrase in TITLE_CODES.items())
    body = f'{policy}\n{core}\n{heading}\n{key_text}\n=== CATALOGUE ===\n' + '\n'.join(entries) + '\n'
    # Allow for Windows clipboard line endings and UTF-16 code units.
    if len(body.replace('\n', '\r\n').encode('utf-16-le')) > 16000:
        raise ValueError('Agent instructions exceed 8,000 characters; never truncate the catalogue')
    return body


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def app_package(body, licence):
    description = (AGENT / 'description.md').read_text(encoding='utf-8').strip()
    starters = (AGENT / 'suggested-prompts.md').read_text(encoding='utf-8')
    prompts = [{'title': title, 'text': message} for title, message in
               re.findall(r'^## (.+)\n\n(.+)$', starters, re.M)]
    full_name = SOURCE.read_text(encoding='utf-8').splitlines()[5][2:]
    if not (NAME.strip() and len(NAME) <= 30 and full_name.strip() and len(full_name) <= 100):
        raise ValueError('Check the short and full app names')
    titles = {p['title'].strip().casefold() for p in prompts}
    if (not 0 < len(description) <= 1000 or not 1 <= len(prompts) <= 6
            or len(prompts) != len(re.findall(r'^## ', starters, re.M))
            or '' in titles or len(titles) != len(prompts)
            or any(not p['text'].strip() for p in prompts)):
        raise ValueError('Check description or starter prompts')
    repo = 'https://github.com/ylaung-uod/' + NAME
    manifest = {
        '$schema': 'https://developer.microsoft.com/json-schemas/teams/v1.31/MicrosoftTeams.schema.json',
        'manifestVersion': '1.31',
        'version': '1.1.1',
        'id': '361a11d6-80b2-47a5-8e36-7be9c6a6b535',
        'developer': {'name': 'ylaung-uod', 'websiteUrl': repo,
                      'privacyUrl': repo + '/blob/main/agent/PRIVACY.md',
                      'termsOfUseUrl': repo + '/blob/main/LICENSE'},
        'name': {'short': NAME, 'full': full_name},
        'description': {'short': 'Compare cyber security deadlines and mandatory registration dates.',
                        'full': description},
        'icons': {'color': 'icon.png', 'outline': 'outline.png'},
        'accentColor': '#101D49',
        'copilotAgents': {'declarativeAgents': [{'id': 'nexconfCyber', 'file': 'declarativeAgent.json'}]},
    }
    agent = {
        '$schema': 'https://developer.microsoft.com/json-schemas/copilot/declarative-agent/v1.9/schema.json',
        'version': 'v1.9', 'name': NAME, 'description': description,
        'instructions': body, 'capabilities': [{'name': 'WebSearch'}],
        'conversation_starters': prompts,
    }
    return archive({
        'manifest.json': json_bytes(manifest), 'declarativeAgent.json': json_bytes(agent),
        'icon.png': (AGENT / 'icon.png').read_bytes(), 'outline.png': (AGENT / 'outline.png').read_bytes(),
    }, licence + b'\n' + (ROOT / 'THIRD_PARTY_NOTICES.md').read_bytes())


def outputs():
    source = SOURCE.read_bytes()
    text = source.decode('utf-8')
    licence = (ROOT / 'LICENSE').read_bytes()
    if len(text) >= 20000 or licence not in source:
        raise ValueError('Check the 20,000-character skill limit and embedded MIT notice')
    body = instructions(text)
    files = {
        'agent/instructions.md': body.encode('utf-8'),
        NAME + '-agent.zip': app_package(body, licence),
        NAME + '-agent-setup.zip': archive({
            'START-HERE.txt': (AGENT / 'START-HERE.txt').read_bytes(),
            'description.txt': (AGENT / 'description.md').read_bytes(),
            'instructions.txt': body.encode('utf-8'),
            'suggested-prompts.txt': (AGENT / 'suggested-prompts.md').read_bytes(),
            'icon.png': (AGENT / 'icon.png').read_bytes(),
            'agent-guide.png': (ROOT / (NAME + '-agent-guide.png')).read_bytes(),
            'PRIVACY.txt': (AGENT / 'PRIVACY.md').read_bytes(),
            'LICENSE': licence,
            'THIRD_PARTY_NOTICES.md': (ROOT / 'THIRD_PARTY_NOTICES.md').read_bytes(),
        }),
        NAME + '-portable.zip': archive({NAME + '/SKILL.md': source}),
        NAME + '-agent-skill.zip': archive({'SKILL.md': source}),
    }
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail on missing or stale files without writing')
    args = parser.parse_args()
    files = outputs()
    stale = []
    for name, data in files.items():
        path = ROOT / name
        if path.is_file() and path.read_bytes() == data:
            continue
        if args.check:
            stale.append(name)
        else:
            path.write_bytes(data)
            print('Built', name)
    if stale:
        raise SystemExit('Missing or stale: ' + ', '.join(stale))
    print(f'{len(files)} outputs up to date')


if __name__ == '__main__':
    main()
