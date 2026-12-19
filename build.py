"""Render the public homepage and CV from the local Overleaf checkout."""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date
from html import escape
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--html-only', action='store_true', help='Preserve the CV, PDF and update date')
parser.add_argument('--print-cv-dir', action='store_true', help='Print the resolved CV directory and exit')
args = parser.parse_args()
os.chdir(Path(__file__).resolve().parent)
cv_dir = os.environ.get('CV_DIR')
if not cv_dir and Path('.git').exists():
    cv_dir = subprocess.run(
        ['git', 'config', '--local', '--get', 'homepage.cvDir'],
        capture_output=True, text=True
    ).stdout.strip()
cv = Path(cv_dir or '../cv').expanduser().resolve()
if not all((cv / name).is_file() for name in ('main.tex', 'resume.cls')):
    parser.error('Set CV_DIR to the CV checkout containing main.tex and resume.cls')
if args.print_cv_dir:
    print(cv)
    raise SystemExit(0)

source = cv / "main.tex"
original = source.read_text()
updated = re.search(r'(?<=\\newcommand\{\\lastupdated\}\{)[\d-]+', original)
if not updated:
    raise ValueError("Missing lastupdated command")
stamp = updated[0] if args.html_only else date.today().isoformat()
tex = original[:updated.start()] + stamp + original[updated.end():]
email = re.search(r'[\w.+-]+@gmail\.com', tex)[0]
# Omit the personal phone number from the public PDF.
public, count = re.subn(r'^\\address\{.*@gmail.com.*$', lambda _: r'\address{' + email + '}', tex, flags=re.M)
assert count == 1 and '+82' not in public
sections = dict(re.findall(r'\\begin\{rSection\}\{([^}]+)\}(.*?)\\end\{rSection\}', public, re.S))

def render(value):
    value = escape(value.strip(), quote=False).replace(r'\&amp;', '&amp;').replace(r'\%', '%')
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
        detail = detail.replace(r'\\', ' · ')
        rows.append(row(title, period, " ".join(detail.split())))
    return ''.join(rows)

def row(title, period, detail=''):
    return f'<div class="row"><strong>{render(title)}</strong><time>{render(period)}</time></div>' + (f'<p>{render(detail)}</p>' if detail else '')

def papers():
    out = []
    for group, body in re.findall(r'\\begin\{rSubsection\}\{\((.*?)\)\}\{\}\{\}\{\}(.*?)\\end\{rSubsection\}', sections['Publications'], re.S):
        out.append(f'<h3>{group}</h3>')
        for entry in body.split(r'\item')[1:]:
            label, content = re.fullmatch(r'\[\((\w+)\)\]\s*(.*)', entry.strip(), re.S).groups()
            out.append(f'<p class="paper" id="{label}"><span>[{label}]</span>{render(content)}</p>')
    assert len(out) > 4
    return '\n'.join(out)

work = history('Work Experience')
role, org = re.search(r'<strong>(.*?)</strong>.*?<p>(.*?)</p>', work).groups()
projects = []
previous_org = None
for line in sections['Project Experiences'].splitlines():
    if line.strip().startswith(r'\rproject{'):
        title, orgname, period, desc = line.strip()[10:-1].split('}{')
        affiliation, _, partner = orgname.partition(', with ')
        # Project headings show the institution only. Career retains the unit.
        institution = affiliation.rpartition(', ')[2]
        if institution != previous_org:
            projects.append(f'<h3>{render(institution)}</h3>')
            previous_org = institution
        credit = f' <span class="partner">(with {render(partner)})</span>' if partner else ''
        details = [f'<h4>{render(title)}{credit}</h4>']
        if desc:
            details.append(f'<p>{render(desc)}</p>')
        projects.append(f'<article><time>{render(period)}</time><div>{"".join(details)}</div></article>')
awards = ''.join(row(a,b) for a,b in re.findall(r'\{ ([^}]+)\}\s*\\hfill \{\\em (.*?)\}', sections['Honors and Awards']))
teaching = ''.join('<li>'+render(t)+'</li>' for t in re.findall(r'\\item +(.*)', sections['Teaching Experiences']))
references = ''.join('<li>'+render(t)+'</li>' for t in re.findall(r'\\item +(.*)', sections['References']))
interests = ''.join('<li>'+render(t)+'</li>' for t in sections['Research Interests'].splitlines() if t.strip())
page = Path('template.html').read_text().format(
    stamp=stamp, email=email, role=role, org=org.removesuffix(', Korea'), work=work,
    interests=interests, publications=papers(), education=history('Education'),
    projects='\n'.join(projects), awards=awards, teaching=teaching, references=references)
assert all((projects, awards, teaching, references, interests, work))
if not args.html_only:
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        shutil.copy(cv / 'resume.cls', tmp)
        (tmp / 'main.tex').write_text(public)
        for _ in range(2):
            subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error', '-interaction=batchmode', 'main.tex'], cwd=tmp, check=True)
        shutil.copy(tmp / 'main.pdf', 'CV_Hyungseok.pdf')
Path('index.html').write_text(page)
if original != tex:
    source.write_text(tex)
