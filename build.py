"""Render the public homepage and CV from the versioned LaTeX sources in cv/."""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date, datetime, timedelta, timezone
from html import escape, unescape
from pathlib import Path

SITE_URL = 'https://hyungseok-song.github.io/'
SCHOLAR_URL = 'https://scholar.google.com/citations?user=j1G4Zw8AAAAJ'
GITHUB_URL = 'https://github.com/Hyungseok-Song'

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--html-only', action='store_true', help='Preserve the CV, PDF and update date')
parser.add_argument('--print-cv-dir', action='store_true', help='Print the resolved CV directory and exit')
args = parser.parse_args()
os.chdir(Path(__file__).resolve().parent)
cv = Path('cv').resolve()
if not all((cv / name).is_file() for name in ('main.tex', 'resume.cls')):
    parser.error('Missing cv/main.tex or cv/resume.cls')
if args.print_cv_dir:
    print(cv)
    raise SystemExit(0)

source = cv / "main.tex"
original = source.read_text()
updated = re.search(r'(?<=\\newcommand\{\\lastupdated\}\{)[\d-]+', original)
if not updated:
    raise ValueError("Missing lastupdated command")
seoul = timezone(timedelta(hours=9))
stamp = updated[0] if args.html_only else datetime.now(seoul).date().isoformat()
tex = original[:updated.start()] + stamp + original[updated.end():]
email = re.search(r'[\w.+-]+@gmail\.com', tex)[0]
# Both files and their comments are public, so check before staging either.
for path, data in ((source, tex), (cv / 'resume.cls', (cv / 'resume.cls').read_text())):
    if re.search(r'\+82|(?<!\d)010[ .-]?\d{3,4}[ .-]?\d{4}(?!\d)', data):
        raise ValueError(f'Remove the phone number from {path.name} before publishing')
public = tex
sections = dict(re.findall(r'\\begin\{rSection\}\{([^}]+)\}(.*?)\\end\{rSection\}', public, re.S))

def render(value):
    value = escape(value.strip(), quote=False).replace(r'$\times$', '×').replace('---', '—').replace(r'\&amp;', '&amp;').replace(r'\%', '%')
    value = value.replace('``', '“').replace('"', '”').replace('--', '–').replace(r'\,', '')
    value = value.replace('$&lt;$', '&lt;').replace('$&gt;$', '&gt;')
    value = re.sub(r'\\href\{(https?://[^{}]+)\}\{([^{}]+)\}', r'<a href="\1">\2</a>', value)
    value = re.sub(r'\\textbf\{([^{}]+)\}', r'<strong>\1</strong>', value)
    value = re.sub(r'\\textup\{([^{}]+)\}', r'\1', value)
    if '\\' in value:
        raise ValueError('Unsupported LaTeX: ' + value)
    return value

def history(name):
    raw = re.sub(r'(?m)^\s*%.*$', '', sections[name])
    rows = []
    for entry in raw.split(r'\par'):
        if not entry.strip():
            continue
        title, period, detail = re.fullmatch(r'\{\\bf (.*?)\}\s*\\hfill \{\\em (.*?)\}\s*\\\\(.*)', entry.strip(), re.S).groups()
        detail = ' · '.join(" ".join(line.split()) for line in detail.split(r'\\'))
        rows.append((render(title), render(period), render(detail)))
    return rows

def row(title, period, detail=''):
    return f'<div class="row"><strong>{title}</strong><time>{period}</time></div>' + (f'<p>{detail}</p>' if detail else '')

PAPER_GROUPS = {'Conference': 'Conference Papers', 'Journal': 'Journal Articles',
                'Workshop': 'Workshop Papers', 'Thesis': 'Theses'}
RELATED = {'C5': ('Earlier version at Agentic AI @ KDD 2026', 'W3'),
           'J3': ('SPIGM Workshop @ ICML 2024', 'W1'),
           'J2': ('MOBIHOC 2018', 'C2'), 'J1': ('ICC 2018', 'C1')}
LATER = {'W3': ('Conference version at AAAI 2027', 'C5'),
         'W1': ('Journal version in TMLR', 'J3')}


def citation(label, content):
    authors, sep, rest = content.partition('“')
    authors = authors.rstrip().removesuffix(',')
    title, end, details = rest.partition(',” ')
    prefix = f'<p class="paper" id="{label}"><span>[{label}]</span>'
    if not sep or not end:
        return prefix + content + '</p>'
    details = details.removeprefix('in ')
    if label in RELATED:
        text, target = RELATED[label]
        details = details.replace(text, f'<a href="#{target}">{text}</a>')
    if label in LATER:
        text, target = LATER[label]
        details += f' <a href="#{target}">{text}</a>.'
    return (prefix + f'<b class="title">{title}</b>{authors}<br>'
            f'<span class="details">{details}</span></p>')


def papers():
    groups = {}
    pattern = r'\\begin\{rSubsection\}\{\((.*?)\)\}\{\}\{\}\{\}(.*?)\\end\{rSubsection\}'
    for group, body in re.findall(pattern, sections['Publications'], re.S):
        entries = groups.setdefault(group, [])
        for entry in body.split(r'\item')[1:]:
            label, content = re.fullmatch(r'\[\((\w+)\)\]\s*(.*)', entry.strip(), re.S).groups()
            entries.append(citation(label, render(content)))
    if not groups:
        raise ValueError('No publication groups found')
    out = []
    for group, heading in (PAPER_GROUPS | {k: k for k in groups if k not in PAPER_GROUPS}).items():
        if group in groups:
            out.extend([f'<h3>{heading}</h3>', *groups[group]])
    return '\n'.join(out)


def education(degrees):
    links = {'Ph.D.': ('Prof. Yung Yi', 'https://yung-web.github.io/home/', 'T2'),
             'M.S.': ('Prof. Wanmo Kang', 'https://sites.google.com/site/wanmokang/', 'T1')}
    rows = []
    for title, period, detail in degrees:
        degree = title.split(',')[0]
        if degree in links and '(KAIST)' in detail:
            name, url, thesis = links[degree]
            detail = detail.replace(name, f'<a href="{url}">{name}</a>')
            detail += f' · <a href="#{thesis}">{degree} thesis</a>'
        rows.append(row(title, period, detail))
    return '<div class="entries">' + ''.join(rows) + '</div>'


# Keep project text in the CV and link the corresponding work on the web.
PROJECT_LINKS = {
    'CADAgent: Agentic AI for PCB Design': [('AAAI 2027', 'C5'), ('ICLR 2027', 'C6')],
    'Neural Combinatorial Optimization': [
        ('TMLR 2026', 'J3'), ('DiffCoALG @ NeurIPS 2025, Oral', 'W2')],
    'Learning-based Service Improvement in Online Systems': [('IJCAI 2019', 'C3')],
}


def patent_list():
    entries = sections['Published Patent Applications'].split(r'\item')[1:]
    result = []
    for entry in entries:
        body = entry.split(r'\end{itemize}')[0].strip()
        label, content = re.fullmatch(r'\[\{\[(PT[1-9]\d*)\]\}\]\s+(.+)', body, re.S).groups()
        result.append(citation(label, render(content)))
    if not result:
        raise ValueError('No patent applications found')
    return '\n'.join(result)


def experience(jobs, degrees):
    groups = {}
    for title, period, detail in jobs:
        unit, company, country = detail.rsplit(', ', 2)
        groups.setdefault(company, []).append((title, period, f'{unit} · {country}'))
    doctoral_period = next(period for title, period, detail in degrees
                           if title.startswith('Ph.D.,') and '(KAIST)' in detail)
    groups.setdefault('KAIST', []).append(('Ph.D. Student', doctoral_period, ''))
    projects = {}
    for line in sections['Project Experiences'].splitlines():
        if not line.strip().startswith(r'\rproject{'):
            continue
        title, orgname, period, desc = line.strip()[10:-1].split('}{')
        affiliation, _, partner = orgname.partition(', with ')
        institution = render(affiliation.rpartition(', ')[2])
        groups.setdefault(institution, [])
        credit = f' <span class="partner">(with {render(partner)})</span>' if partner else ''
        description = render(desc)
        for text, target in PROJECT_LINKS.get(title, []):
            description = description.replace(text, f'<a href="#{target}">{text}</a>', 1)
        body = f'<h4>{render(title)}{credit}</h4>'
        if description:
            body += f'<p>{description}</p>'
        projects.setdefault(institution, []).append(
            f'<article><time>{render(period)}</time><div>{body}</div></article>')
    out = []
    for name, roles in groups.items():
        if not roles:
            out.append(f'<h3>{name}</h3>')
        for title, period, detail in roles:
            out.append(f'<h3 class="row"><span>{name}</span><time>{period}</time></h3>')
            unit = f'<p>{detail}</p>' if detail else ''
            out.append(f'<div class="job"><div class="row"><strong>{title}</strong></div>{unit}</div>')
        out.extend(projects.get(name, []))
    return '\n'.join(out)


def profile_json(role, company):
    # history() returns HTML. JSON-LD needs plain text, including literal ampersands.
    def plain(value):
        return unescape(re.sub(r'<[^>]+>', '', value))

    profile = {
        '@context': 'https://schema.org',
        '@type': 'ProfilePage',
        'url': SITE_URL,
        'mainEntity': {
            '@type': 'Person',
            '@id': SITE_URL + '#person',
            'name': 'Hyungseok Song',
            'url': SITE_URL,
            'image': SITE_URL + 'portrait.jpg',
            'jobTitle': plain(role),
            'worksFor': {'@type': 'Organization', 'name': plain(company)},
            'sameAs': [SCHOLAR_URL, GITHUB_URL],
        },
    }
    # A literal </script> would end the HTML element even inside a JSON string.
    return json.dumps(profile, indent=2, ensure_ascii=False).replace('<', r'\u003c')


jobs = history('Work Experience')
degrees = history('Education')
role, _, org = jobs[0]
company = org.rsplit(', ', 2)[-2]
award_pattern = (r'\{ ([^}]+)\}\s*\\hfill \{\\em (.*?)\}'
                 r'(?:\\\\\s*\{\\small ([^}]+)\})?')
def award_detail(detail):
    return '<br>'.join(render(line.strip().removeprefix(r'\null\quad '))
                       for line in detail.split(r'\\'))

awards = ''.join(row(render(title), render(period), award_detail(detail))
                 for title, period, detail in re.findall(award_pattern, sections['Honors and Awards']))
day = date.fromisoformat(stamp)
page = Path('template.html').read_text().format(
    site_url=SITE_URL, scholar_url=escape(SCHOLAR_URL), github_url=escape(GITHUB_URL),
    profile_json=profile_json(role, company),
    stamp=stamp, display_date=f'{day:%B} {day.day}, {day.year}', email=email,
    role=role, company=company, org=org.removesuffix(', Korea'),
    experience=experience(jobs, degrees), publications=papers(),
    education=education(degrees), awards=awards,
    patents=patent_list())

ids = re.findall(r'\bid="([^"]+)"', page)
missing = set(re.findall(r'href="#([^"]+)"', page)) - set(ids)
if missing or len(ids) != len(set(ids)):
    raise ValueError(f'Check duplicate IDs and missing link targets: {sorted(missing)}')

if not args.html_only:
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        shutil.copy(cv / 'resume.cls', tmp)
        (tmp / 'main.tex').write_text(public)
        # Stabilize PDF creation timestamps across builds on the same day.
        epoch = int(datetime.fromisoformat(stamp).replace(tzinfo=seoul).timestamp())
        env = dict(os.environ, SOURCE_DATE_EPOCH=str(epoch), FORCE_SOURCE_DATE='1', TZ='Asia/Seoul')
        for _ in range(2):
            subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error', '-interaction=batchmode', 'main.tex'], cwd=tmp, env=env, check=True)
        shutil.copy(tmp / 'main.pdf', 'CV_Hyungseok.pdf')
Path('index.html').write_text(page)
if original != tex:
    source.write_text(tex)
