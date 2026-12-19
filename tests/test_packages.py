"""Offline tests against the shipped files. No Microsoft account required."""
import hashlib
import io
import json
import re
import struct
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / 'agent'
SKILL = ROOT / 'nexconf-cyber/SKILL.md'


def unpack(name):
    with zipfile.ZipFile(ROOT / name) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Corrupt ZIP or duplicate member')
        return {n: z.read(n) for n in z.namelist()}


class Packages(unittest.TestCase):
    def test_portable_and_agent_skill(self):
        source = SKILL.read_bytes()
        self.assertLess(len(source.decode()), 20000)
        self.assertEqual(unpack('nexconf-cyber-portable.zip'), {'nexconf-cyber/SKILL.md': source})
        name = 'nexconf-cyber-agent-skill.zip'
        self.assertTrue((ROOT / name).is_file(), 'Missing root-layout attachment for Agent Builder')
        self.assertEqual(unpack(name), {'SKILL.md': source})
        self.assertIn((ROOT / 'LICENSE').read_text().strip(), source.decode())
        self.assertIn('read-only', (AGENT / 'with-skill.md').read_text().lower())

    def test_agent_builder(self):
        path = AGENT / 'instructions.md'
        self.assertTrue(path.exists(), 'No standalone instructions for Basic')
        instructions = path.read_text(encoding='utf-8')
        self.assertLessEqual(len(instructions.replace('\n', '\r\n').encode('utf-16-le')) // 2, 8000)
        source = SKILL.read_text(encoding='utf-8')
        core = source.split('## Planning rules\n', 1)[1].split('## Additional guidance')[0].strip()
        self.assertIn(core, instructions)
        for word in ('read-only', 'Unverified', 'Registered authors only', 'Historical reference',
                     'mandatory', 'previous edition', 'next N days', 'official', 'one row', 'UTC'):
            self.assertIn(word.lower(), instructions.lower())
        self.assertNotIn('Ranking maintenance', instructions)
        self.assertNotIn('SKILL.md', instructions)
        self.assertNotIn('http', instructions)
        self.assertEqual(instructions.count('CIF 2026'), 1)
        rows = re.findall(r'^\| (U|[0-9]+) \| ([^|]+?) \| ([^|]+?) \|', source, re.M)
        self.assertEqual(len(rows), 112)
        # Pin ranks, labels and aliases independently of title and prompt edits.
        # Recalculate only when a change to these columns is approved.
        snapshot = '\n'.join('|'.join(row) for row in rows).encode('utf-8')
        self.assertEqual(hashlib.sha256(snapshot).hexdigest(),
                         '58f7a6732e3a20b379b24142850ae98a8b92ad042a97d4771c1909ba038762d5')
        self.assertEqual([r for r, _, _ in rows if r != 'U'], [str(i) for i in range(1, 23)])
        parsed = {}
        for line in instructions.split('=== CATALOGUE ===\n')[1].strip().splitlines():
            rank, names = line.split(':', 1)[0].split(' ', 1)
            for term in names.split('; '):
                key = ' '.join(term.lower().replace('-', ' ').split())
                self.assertNotIn(key, parsed)
                parsed[key] = (rank, names.split('; ')[0])
        for rank, name, aliases in rows:
            for term in [name] + ([] if aliases == '—' else aliases.split('; ')):
                self.assertEqual(parsed[' '.join(term.lower().replace('-', ' ').split())], (rank, name))
        self.assertEqual(len(parsed), 167)
        self.assertEqual(parsed['ccs'], ('3', 'ACM CCS'))
        self.assertEqual(parsed['asiaccs'], ('11', 'ACM AsiaCCS'))
        self.assertEqual(parsed['soups'], ('U', 'USENIX-SOUPS'))
        self.assertEqual(parsed['popets'], parsed['pets'])

    def test_ranking_credit_in_distributions(self):
        credit = ('Ranking source: Prof. Jianying Zhou, *Top Cyber Security Conferences Ranking* '
                  '(CIF 2026). Used with permission.')
        app = unpack('nexconf-cyber-agent.zip')
        variants = {
            'app': json.loads(app['declarativeAgent.json'])['instructions'],
            'setup': unpack('nexconf-cyber-agent-setup.zip')['instructions.txt'].decode(),
            'portable': unpack('nexconf-cyber-portable.zip')['nexconf-cyber/SKILL.md'].decode(),
            'attachment': unpack('nexconf-cyber-agent-skill.zip')['SKILL.md'].decode(),
        }
        for target, body in variants.items():
            with self.subTest(target=target):
                self.assertEqual(body.splitlines().count(credit), 1, 'Missing standalone ranking credit')
                self.assertIn('Copy the “Ranking source:” line verbatim below each table or after prose rankings.', body)
                self.assertNotRegex(body, r'(?i)https?://')

    def test_maintenance_keeps_ranking_credit_current(self):
        rules = SKILL.read_text(encoding='utf-8').split('## Ranking maintenance')[1]
        rules = rules.split('## Conference catalogue')[0]
        self.assertIn('Confirm permission for the new edition', rules)
        self.assertIn('update its credit', rules)

    def test_reject_ambiguous_ranking_credit(self):
        import runpy
        build = runpy.run_path(str(ROOT / 'tools/build.py'))['instructions']
        skill = SKILL.read_text(encoding='utf-8')
        line, = [s for s in skill.splitlines() if s.startswith('Ranking source:')]
        for bad in ('', line + '\n' + line, line.replace('2026', '2025'),
                    line.replace('Jianying Zhou', 'Another author'),
                    line.replace('Used with permission.', ''), line + ' https://example.org/'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'ranking credit'):
                build(skill.replace(line, bad))

    def test_full_title_first(self):
        skill = SKILL.read_text(encoding='utf-8')
        agent = unpack('nexconf-cyber-agent-setup.zip')['instructions.txt'].decode()
        for body in (agent, skill):
            rules = body.split('=== CATALOGUE ===')[0].split('## Additional guidance')[0]
            steps = ['full title + year + CFP', 'title + acronym + year',
                     'acronym + year + subject', 'official series or organiser']
            for step in steps:
                self.assertTrue(step in rules, 'Missing lookup step: ' + step)
            indexes = [rules.index(step) for step in steps]
            self.assertEqual(indexes, sorted(indexes))
            self.assertRegex(rules, r'(?i)verify title, organiser and edition[^.]*Unverified')
            self.assertIn('not ACM SAC', rules)
            self.assertIn('Unverified; use no data, even history', rules)
            self.assertIn('Never search bare acronyms', rules)
            self.assertIn('Never reuse past venue/format', rules)
            self.assertIn('No acronym in first query', rules)

    def test_planner_constraints_survive_compaction(self):
        body = unpack('nexconf-cyber-agent-setup.zip')['instructions.txt'].decode()
        rules = body.split('=== CATALOGUE ===')[0]
        for term in ('reliable UTC', 'past only', 'latest completed', '(now,now+24N hours]',
                     'posters', 'demos', 'short papers', 'camera-ready', 'revisions',
                     'requested/checked/shown', 'Detailed', 'notification', 'template/portal',
                     'registration', 'Unverified', 'Historical reference', 'mandatory'):
            with self.subTest(term=term):
                self.assertIn(term.casefold(), rules.casefold())

    def test_title_map(self):
        source = unpack('nexconf-cyber-portable.zip')['nexconf-cyber/SKILL.md'].decode()
        rows = re.findall(r'^\| (?:U|[0-9]+) \| ([^|]+?) \| [^|]+? \| ([^|]+?) \|$', source, re.M)
        titles = dict(rows)
        self.assertEqual(len(titles), 112)
        self.assertEqual(titles['SAC'], 'International Conference on Selected Areas in Cryptography')
        self.assertEqual(titles['FSE'], 'Conference on Fast Software Encryption')
        self.assertEqual(titles['ACM CCS'], 'ACM Conference on Computer and Communications Security')
        self.assertEqual(titles['ACM AsiaCCS'], 'ACM Asia Conference on Computer and Communications Security')
        self.assertEqual(titles['SPW'], 'Security Protocols Workshop')
        self.assertEqual(titles['CT-RSA'], 'Cryptographers’ Track at the RSAC Conference')
        self.assertEqual(titles['ICIMP'], 'International Conference on Internet Monitoring and Protection')
        self.assertTrue(all(len(title.split()) >= 3 for title in titles.values()))
        self.assertEqual(len(set(titles.values())), len(titles))
        # Decode only the title, never the label or aliases (e.g. USENIX Sec).
        body = unpack('nexconf-cyber-agent-setup.zip')['instructions.txt'].decode()
        before, catalogue = body.split('=== CATALOGUE ===\n')
        glossary = dict(pair.split('=') for pair in before.splitlines()[-1].split(';'))
        decoded = {}
        for line in catalogue.splitlines():
            names, short = line.split(':')
            label = names.split(' ', 1)[1].split('; ')[0]
            decoded[label] = re.sub(r'\b\w+\b|&', lambda m: glossary.get(m[0], m[0]), short)
        self.assertEqual(decoded, titles)

    def test_ambiguous_or_lossy_titles_rejected(self):
        import runpy
        build = runpy.run_path(str(ROOT / 'tools/build.py'))['instructions']
        source = SKILL.read_text(encoding='utf-8')
        for bad in ('—', 'Security Protocols Workshop', 'Symposium on Net Safety'):
            with self.subTest(title=bad), self.assertRaises(ValueError):
                build(source.replace('| SAC | — | International Conference on Selected Areas in Cryptography |',
                                     f'| SAC | — | {bad} |'))
        # A title already used as an alias must not make duplicate aliases legal.
        with self.assertRaises(ValueError):
            build(source.replace('USENIX Security; USENIX Security Symposium |',
                                 'USENIX Security; USENIX Security Symposium; USENIX Security Symposium |'))

    def test_alias_delimiters(self):
        import runpy
        build = runpy.run_path(str(ROOT / 'tools/build.py'))['instructions']
        source = SKILL.read_text(encoding='utf-8')
        for aliases in ('FCX;SAC', 'FCX;', 'FCX; SAC', 'FCX;  SAC'):
            with self.subTest(aliases=aliases), self.assertRaises(ValueError):
                build(source.replace('| FC | Financial Cryptography |', f'| FC | {aliases} |'))

    def test_app_field_guards(self):
        import runpy
        from tempfile import TemporaryDirectory
        build = runpy.run_path(str(ROOT / 'tools/build.py'))['app_package']
        with TemporaryDirectory() as folder:
            temp = Path(folder)
            for f in ('description.md', 'icon.png', 'outline.png'):
                (temp / f).write_bytes((AGENT / f).read_bytes())
            build.__globals__.update(AGENT=temp, SOURCE=temp / 'source.md')
            for title, prompts in [('x' * 101, '## Test\n\nQuestion'),
                                   ('Test', '## Test\n\n   '),
                                   ('Test', '## Same\n\nOne\n\n## Same\n\nTwo')]:
                with self.subTest(title=title, prompts=prompts), self.assertRaises(ValueError):
                    (temp / 'source.md').write_text('\n' * 5 + '# ' + title, encoding='utf-8')
                    (temp / 'suggested-prompts.md').write_text(prompts, encoding='utf-8')
                    build('test', b'')

    def test_app_package(self):
        name = 'nexconf-cyber-agent.zip'
        self.assertTrue((ROOT / name).exists(), 'No self-contained Microsoft 365 app')
        app = unpack(name)
        self.assertEqual(set(app), {'manifest.json', 'declarativeAgent.json', 'icon.png', 'outline.png'})
        meta = json.loads(app['manifest.json'])
        self.assertEqual(meta['name']['short'], 'nexconf-cyber')
        self.assertEqual(meta['name']['full'], SKILL.read_text(encoding='utf-8').splitlines()[5][2:])
        self.assertNotIn('permissions', meta)
        self.assertEqual(set(meta['copilotAgents']), {'declarativeAgents'})
        ref, = meta['copilotAgents']['declarativeAgents']
        agent = json.loads(app[ref['file']])
        self.assertEqual(set(agent), {'$schema', 'name', 'description', 'version', 'capabilities',
                                       'instructions', 'conversation_starters'})
        self.assertEqual(agent['capabilities'], [{'name': 'WebSearch'}])
        self.assertEqual(agent['name'], meta['name']['short'])
        self.assertEqual(agent['instructions'], (AGENT / 'instructions.md').read_text(encoding='utf-8'))
        self.assertEqual(agent['description'], (AGENT / 'description.md').read_text(encoding='utf-8').strip())
        self.assertLessEqual(len(agent['description']), 1000)
        self.assertEqual(len(agent['conversation_starters']), 5)
        for prompt in agent['conversation_starters']:
            self.assertIn(prompt['text'], (AGENT / 'suggested-prompts.md').read_text(encoding='utf-8'))
        for k, px in [('color', 192), ('outline', 32)]:
            image = app[meta['icons'][k]]
            self.assertEqual(image[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II', image[16:24]), (px, px))
            self.assertLess(len(image), 1000000)
        with zipfile.ZipFile(ROOT / name) as z:
            self.assertIn((ROOT / 'LICENSE').read_bytes(), z.comment)

    def test_guide_set(self):
        names = {f'nexconf-cyber-{role}-guide.png' for role in ('agent', 'skill')}
        self.assertEqual({p.name for p in ROOT.glob('nexconf-cyber-*-guide.png')}, names)
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertEqual(set(re.findall(r'\((nexconf-cyber-[a-z]+-guide\.png)\)', readme)), names)

    def test_setup_kit(self):
        name = 'nexconf-cyber-agent-setup.zip'
        self.assertTrue((ROOT / name).exists(), 'Missing standalone extract-and-paste kit')
        kit = unpack(name)
        for field in ['description', 'instructions', 'suggested-prompts']:
            self.assertEqual(kit[field + '.txt'], (AGENT / (field + '.md')).read_bytes())
        self.assertEqual(kit['icon.png'], (AGENT / 'icon.png').read_bytes())
        self.assertEqual(kit['LICENSE'], (ROOT / 'LICENSE').read_bytes())
        self.assertEqual(kit['PRIVACY.txt'], (AGENT / 'PRIVACY.md').read_bytes())
        self.assertIn('Search all websites', kit['START-HERE.txt'].decode())
        self.assertNotIn('SKILL.md', kit)
        self.assertFalse(any(n.endswith('.zip') or n.endswith('.pptx') for n in kit))
        self.assertEqual(kit['agent-guide.png'], (ROOT / 'nexconf-cyber-agent-guide.png').read_bytes())
        for route in ['agent', 'skill']:
            png = (ROOT / f'nexconf-cyber-{route}-guide.png').read_bytes()
            self.assertEqual(struct.unpack('>II', png[16:24]), (3840, 2160))

    def test_third_party_notices(self):
        path = ROOT / 'THIRD_PARTY_NOTICES.md'
        self.assertTrue(path.is_file(), 'Missing third-party notices')
        notices = path.read_bytes()
        for term in ['Jianying Zhou', 'Top Cyber Security Conferences Ranking', 'CIF 2026',
                     'used with permission', 'MIT', 'calls for papers', 'trademarks']:
            self.assertIn(term.casefold(), notices.decode().casefold())
        self.assertNotRegex(notices.decode(), r'(?i)https?://')
        self.assertNotIn('Zhou, Jianying.', notices.decode())
        self.assertIn('README', notices.decode())
        kit = unpack('nexconf-cyber-agent-setup.zip')
        self.assertEqual(kit.get(path.name), notices)
        self.assertIn(path.name, kit['START-HERE.txt'].decode())
        with zipfile.ZipFile(ROOT / 'nexconf-cyber-agent.zip') as app:
            self.assertIn(notices, app.comment)
        self.assertIn('THIRD_PARTY_NOTICES.md', (ROOT / 'README.md').read_text(encoding='utf-8'))

    def test_software_citation(self):
        path = ROOT / 'CITATION.cff'
        self.assertTrue(path.is_file(), 'Missing citation metadata')
        cff = path.read_text(encoding='utf-8')
        title = SKILL.read_text(encoding='utf-8').splitlines()[5][2:]
        self.assertIn(f'title: "{title}"', cff)
        self.assertIn('family-names: "Aung"', cff)
        self.assertIn('given-names: "Yan Lin"', cff)
        self.assertIn('https://orcid.org/0000-0001-7640-2821', cff)
        self.assertIn('repository-code: "https://github.com/ylaung-uod/nexconf-cyber"', cff)
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('(CITATION.cff)', readme)
        self.assertIn('Zhou, J. (2026).', readme)
        link, = re.findall(r'\[\*Top Cyber Security Conferences Ranking\*\]\(([^)]+)\)', readme)
        from urllib.parse import urlsplit
        url = urlsplit(link)
        self.assertIn(url.scheme, ('http', 'https'))
        self.assertEqual(url.netloc, url.hostname)
        self.assertFalse(url.query or url.fragment)
        pin = hashlib.sha256((url.hostname + url.path).encode('utf-8')).hexdigest()
        self.assertIn(pin, SKILL.read_text(encoding='utf-8'))
        self.assertNotIn(url.hostname, cff)

    def test_rebuild_check(self):
        subprocess.run([sys.executable, '-I', '-B', ROOT / 'tools/build.py', '--check'],
                       check=True, capture_output=True)
