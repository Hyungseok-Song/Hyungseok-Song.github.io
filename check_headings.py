"""Check rendered experience and publication headings in Chromium."""
from pathlib import Path
import os
import re
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('index.html').resolve().as_uri()
errors = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel=os.getenv('HEADING_BROWSER'))
    page = browser.new_page()
    # Keep automated layout checks out of visitor statistics.
    page.route('https://static.cloudflareinsights.com/**', lambda route: route.abort())
    page.goto(url)
    for width in (390, 660, 661, 1366):
        page.set_viewport_size({"width": width, "height": 900})
        periods = page.locator('main time').evaluate_all("""nodes => nodes.map(el => {
            const s = getComputedStyle(el);
            return [el.textContent, s.fontSize, s.fontWeight, s.color];
        })""")
        if not periods:
            errors.append(f'{width}px missing periods')
        for label, size, weight, color in periods:
            if not re.fullmatch(r'\d{4}(?:\.\d{2})?(?: - (?:\d{4}(?:\.\d{2})?|Present))?', label):
                errors.append(f'{width}px inconsistent period format: {label!r}')
            if (size, weight, color) != ('14px', '400', 'rgb(84, 104, 127)'):
                errors.append(f'{width}px {label}: {size}, {weight}, {color}')
        edges = page.locator('.awards time').evaluate_all("""nodes => nodes.map(el => {
            const box = el.getBoundingClientRect();
            return window.innerWidth <= 660 ? box.left : box.right;
        })""")
        if not edges or max(edges) - min(edges) > 1:
            errors.append(f'{width}px award date alignment: {edges}')
        print(f'{width}px checked {len(periods)} periods')
        projects = page.locator('.projects article').evaluate_all("""rows => rows.map(row => {
            const title = row.querySelector('h4');
            const box = title.getBoundingClientRect();
            const date = row.querySelector('time').getBoundingClientRect();
            return [title.textContent, date.left - box.right, date.top - box.bottom];
        })""")
        for title, horizontal_gap, vertical_gap in projects:
            if (vertical_gap if width <= 660 else horizontal_gap) < 0:
                errors.append(f'{width}px project title overlaps date: {title}')
        groups = page.evaluate("""() => {
            function read(el) {
                const s = getComputedStyle(el);
                return [el.textContent.trim(), s.fontFamily.replace(/["' ]/g, ''),
                    s.fontSize, s.fontWeight, s.letterSpacing, s.textTransform,
                    parseFloat(s.lineHeight), s.color];
            }
            const jobs = [...document.querySelectorAll('.projects h3')];
            const papers = [];
            for (let el = document.querySelector('#publications').nextElementSibling;
                 el && el.tagName !== 'H2'; el = el.nextElementSibling) {
                if (el.tagName === 'H3') papers.push(el);
            }
            return [jobs.map(h => read(h.querySelector('span') || h)), papers.map(read)];
        }""")
        size = 19 if width <= 660 else 20
        expected = ['system-ui,sans-serif', f'{size}px', '700', 'normal', 'none']
        for rows, required in zip(groups, (['Samsung Electronics', 'LG AI Research', 'KAIST'],
                                           ['Conference Papers', 'Journal Articles', 'Workshop Papers', 'Theses'])):
            missing = set(required) - {row[0] for row in rows}
            if missing:
                errors.append(f'{width}px missing {sorted(missing)}')
            for row in rows:
                if (row[1:6] != expected or abs(row[6] - size * 1.4) > .05
                        or row[7] != 'rgb(49, 87, 127)'):
                    errors.append(f'{width}px {row}')
        patents = page.locator('.paper[id^="PT"]').evaluate_all("""rows => rows.map(row => {
            const label = row.querySelector('span');
            const title = row.querySelector('.title a');
            return [row.id, label.textContent, label.getBoundingClientRect().right,
                    title.getBoundingClientRect().left, row.scrollWidth - row.clientWidth];
        })""")
        if not patents:
            errors.append(f'{width}px missing patent citations')
        for key, label, right, left, overflow in patents:
            if label != f'[{key}]' or right >= left or overflow > 1:
                errors.append(f'{width}px check patent layout for {key}')
        print(f'{width}px checked {len(patents)} patent citations')
        print(f'{width}px checked {sum(map(len, groups))} headings')
    browser.close()
if errors:
    raise SystemExit('\n'.join(errors))
