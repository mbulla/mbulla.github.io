"""Build a portable static site from Markdown and YAML. No runtime server needed."""
from __future__ import annotations

import argparse
from datetime import date, datetime
from html import escape
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

import mistune
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

BASE = Path(__file__).resolve().parent
NAV = [('home', 'Home', 'index.html'), ('research', 'Research & Models', 'research.html'),
       ('people', 'People', 'people.html'), ('publications', 'Publications', 'publications.html'),
       ('talks', 'Talks', 'talks.html'),
       ('news', 'News & Blog', 'news.html'), ('about', 'About & CV', 'about.html')]


class Renderer(mistune.HTMLRenderer):
    def heading(self, text, level, **attrs):
        slug = re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', text).lower()).strip('-')
        return f'<h{level} id="{escape(slug)}">{text}</h{level}>\n'


markdown = mistune.create_markdown(renderer=Renderer(escape=True), plugins=['table'])


def read_content(path):
    source = path.read_text(encoding='utf-8')
    if not source.startswith('---\n'):
        raise ValueError(f'{path}: missing YAML front matter')
    _, meta, body = source.split('---', 2)
    return yaml.safe_load(meta), markdown(body.strip())


def build(output):
    site = yaml.safe_load((BASE / 'site.yml').read_text())
    site['site_url'] = (site.get('site_url') or '').rstrip('/')
    if site['site_url'] and urlparse(site['site_url']).scheme not in ('https', 'http'):
        raise ValueError('site_url must be an absolute http(s) URL')
    people = yaml.safe_load((BASE / 'content/people.yml').read_text()) or []
    publications = yaml.safe_load((BASE / 'content/publications.yml').read_text()) or []
    talks = yaml.safe_load((BASE / 'content/talks.yml').read_text()) or []
    workshops = yaml.safe_load((BASE / 'content/workshops.yml').read_text()) or []
    publications.sort(key=lambda item: (item['year'], item['id']), reverse=True)
    talks.sort(key=lambda item: item['date'], reverse=True)
    for person in people:
        if person.get('status') not in ('current', 'alumni'):
            raise ValueError(f"Invalid status for {person.get('name')}")
        if person.get('photo') and not (BASE / person['photo']).is_file():
            raise ValueError(f"Missing photo: {person['photo']}")
    today = datetime.now(ZoneInfo('Europe/Rome')).date()
    posts = []
    for source in sorted((BASE / 'content/posts').glob('*.md')):
        meta, body = read_content(source)
        if meta.get('draft', False):
            continue
        published = date.fromisoformat(str(meta['date']))
        if published > today:
            continue
        if not re.fullmatch(r'[a-z0-9-]+', source.stem):
            raise ValueError(f'Use lowercase letters, digits and hyphens for {source.name}')
        posts.append(dict(meta, date=published.isoformat(),
                          date_label=published.strftime('%d %b %Y'), body=body,
                          url=f'news/{source.stem}.html'))
    posts.sort(key=lambda post: (post['date'], post['url']), reverse=True)
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    shutil.copytree(BASE / 'assets', output / 'assets')
    env = Environment(loader=FileSystemLoader(BASE / 'templates'),
                      autoescape=select_autoescape(['html']), undefined=StrictUndefined)
    template = env.get_template('page.html')
    shared = dict(site=site, people=people, posts=posts, navigation=NAV,
                  publications=publications, talks=talks, workshops=workshops,
                  publication_years=sorted({item['year'] for item in publications}, reverse=True),
                  talk_years=sorted({item['year'] for item in talks}, reverse=True),
                  year=today.year, family_photo=(BASE / 'assets/family.jpg').exists(),
                  categories=sorted({post['category'] for post in posts}))
    pages = []
    for key, _, filename in NAV:
        page, body = read_content(BASE / f'content/{key}.md')
        canonical = f"{site['site_url']}/{filename}" if site['site_url'] else ''
        html = template.render(**shared, page=page, body=body, active=key, root='', post=None, canonical=canonical)
        (output / filename).write_text(html, encoding='utf-8')
        pages.append(filename)
    for post in posts:
        page = dict(title=post['title'], description=post['summary'], eyebrow='News & blog')
        canonical = f"{site['site_url']}/{post['url']}" if site['site_url'] else ''
        html = template.render(**shared, page=page, body=post['body'], active='post', root='../', post=post, canonical=canonical)
        dest = output / post['url']
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(html, encoding='utf-8')
        pages.append(post['url'])
    (output / '.nojekyll').touch()
    if site['site_url']:
        sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for path in pages:
            ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = f"{site['site_url']}/{path}"
        ET.ElementTree(sitemap).write(output / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print(f'Built {len(pages)} pages and {len(posts)} published posts in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='public', help='Generated directory inside the project')
    args = parser.parse_args()
    out = (BASE / args.output).resolve()
    # Never allow a build to remove source directories or paths outside this project.
    if out.parent != BASE or out.name not in ('public', 'test-public'):
        raise SystemExit('Choose public or test-public as the output directory.')
    build(out)
