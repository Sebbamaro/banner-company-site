#!/usr/bin/env python3
"""Prepare a static, non-collecting GitHub Pages preview; never ship PHP/config."""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--base', default='/banner-company-site/')
args = parser.parse_args()
if not re.fullmatch(r'/[A-Za-z0-9_-]+/', args.base):
    parser.error('base must be /repository-name/')
subprocess.run(['python3', 'bin/build.py'], cwd=root, check=True)
output = root / 'dist-pages'
if output.exists():
    shutil.rmtree(output)
output.mkdir()
preview_scripts={'assets/reviews.js', 'assets/hero-works.js'}
preview_script_tags={f'<script src="/{path}" defer></script>' for path in preview_scripts}
for source in (root / 'public').rglob('*'):
    if not source.is_file():
        continue
    relative = source.relative_to(root / 'public')
    if relative.as_posix() not in preview_scripts and source.suffix.lower() not in {'.html', '.css', '.webp', '.avif', '.png', '.jpg', '.jpeg', '.svg'}:
        continue
    target = output / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.suffix == '.html':
        content = source.read_text()
        content = re.sub(r'<script\b[^>]*>.*?</script>',
                         lambda match: match[0] if match[0] in preview_script_tags else '',
                         content, flags=re.S)
        content = re.sub(r'<link rel="canonical"[^>]*>', '', content)
        content = re.sub(r'<meta property="og:url"[^>]*>', '', content)
        content = content.replace('</head>', '<meta name="robots" content="noindex, nofollow"></head>')
        content = re.sub(r'(href|src)="/(?!/)', lambda m: m[1] + '="' + args.base, content)
        content = re.sub(r'<a class="button contact-request" href="#callback">.*?</a>', '', content, flags=re.S)
        content = re.sub(r'<form\b[^>]*\bid="callback"[^>]*>.*?</form>', '', content, flags=re.S)
        phone = re.search(r'href="(tel:\+7\d{10})"', content)
        if phone:
            content = re.sub(r'href="(?:' + re.escape(args.base) + r')?#zayavka"[^>]*>[^<]+</a>',
                             f'href="{phone[1]}">Позвонить в ReStart</a>', content)
        content = content.replace('<main id="main">', '<main id="main"><div class="wrap"><p class="notice">Предпросмотр сайта · консультации и расчёт по телефону</p></div>')
        target.write_text(content)
    else:
        shutil.copyfile(source, target)
(output / '.nojekyll').touch()
(output / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
print('GitHub Pages preview built in dist-pages')
