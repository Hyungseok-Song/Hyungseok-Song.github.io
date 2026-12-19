"""Render the public homepage and CV from the local Overleaf checkout."""
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date
from html import escape
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
cv = Path(os.environ.get("CV_DIR", Path.home() / "Documents/latex/cv")).resolve()
source = cv / "main.tex"
original = source.read_text()
stamp = date.today().isoformat()
tex, count = re.subn(r'(?<=\\newcommand\{\\lastupdated\}\{)[\d-]+', stamp, original)
assert count == 1, "Expected one lastupdated command"
email = re.search(r'[\w.+-]+@gmail\.com', tex)[0]
# Replace the entire contact line and references before the public build.
public, count = re.subn(r'^\\address\{.*@gmail.com.*$', lambda _: r'\address{' + email + '}', tex, flags=re.M)
assert count == 1
public, count = re.subn(r'(?<=\\begin\{rSection\}\{References\}).*?(?=\\end\{rSection\})',
                        '\nAvailable upon request.\n', public, flags=re.S)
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
for line in sections['Project Experiences'].splitlines():
    if line.strip().startswith(r'\rproject{'):
        title, orgname, period, desc = line.strip()[10:-1].split('}{')
        projects.append(row(title, period, orgname + '. ' + desc))
awards = ''.join(row(a,b) for a,b in re.findall(r'\{ ([^}]+)\}\s*\\hfill \{\\em (.*?)\}', sections['Honors and Awards']))
teaching = ''.join('<li>'+render(t)+'</li>' for t in re.findall(r'\\item +(.*)', sections['Teaching Experiences']))
interests = ''.join('<li>'+render(t).replace('</strong> ', '</strong> · ')+'</li>' for t in sections['Research Interests'].splitlines() if t.strip())
page = Path('template.html').read_text().format(
    stamp=stamp, email=email, role=role, org=org.removesuffix(', Korea'), work=work,
    interests=interests, publications=papers(), education=history('Education'),
    projects=''.join(projects), awards=awards, teaching=teaching)
assert all((projects, awards, teaching, interests, work))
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
