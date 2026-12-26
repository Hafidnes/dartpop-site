"""Build the offline-capable pages and sitemap. Python 3.9+, no dependencies."""
from pathlib import Path
from html import escape
import json
from types import SimpleNamespace

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
BASE = 'https://hafidnes.github.io/dartpop-site/'
STORE = 'https://apps.apple.com/app/id6825865334'
MAIL = 'abdelhafid.younes@gmail.com'
CONTACT = f'<a class="mail" href="mailto:{MAIL}">{MAIL}</a>'
FR, EN = 'fr-FR', 'en-US'
LOCALES = dict(zip('fr-FR fr-CA en-US en-GB de-DE es-ES it pt-PT pt-BR nl-NL no sv da pl ja zh-Hans'.split(),
                   ['', *'fr-ca en en-gb de es it pt pt-br nl no sv da pl ja zh-hans'.split()]))
NAMES = '01-board 02-checkout 03-stats 04-cup 05-cricket 06-home'.split()
PAGES = ['', 'privacy/', 'support/']


def read(name):
    return json.loads((TOOLS / (name + '.json')).read_text(encoding='utf-8'))


def namespace(data):
    return {k: SimpleNamespace(**v) for k,v in data.items()}


ui, product, policy = namespace(read('ui')), namespace(read('product')), read('privacy')


legacy = read('legacy')
previous = read('policy-1.7.2')


def path(lang, kind):
    return (LOCALES[lang] + '/' if LOCALES[lang] else '') + kind


def alternatives(kind, tag='link'):
    return '\n'.join(f'<{tag} rel="alternate" hreflang="{lang}" href="{BASE}{path(locale,kind)}"/>'
                     for lang, locale in [*((l,l) for l in LOCALES), ('x-default', FR)])


def controls(l):
    a,b,c,d,_ = product[l].settings
    return f'<div class="choices"><div><strong>PostHog · {a}</strong><p>{b}</p></div><div><strong>Sentry · {c}</strong><p>{d}</p></div></div>'


def article(l, bilingual):
    u = ui[l]
    code = l.split('-')[0]
    anchors = 'games sharing voice purchase analytics crashes retention rights'.split()
    if code == 'fr':
        anchors = 'vos-parties partage voix achat-unique mesure-et-diagnostic diagnostics prestataires-et-conservation vos-choix-et-vos-droits'.split()
    if code == 'en':
        anchors = 'your-games sharing voice one-time-purchase analytics-and-diagnostics diagnostics providers-and-retention your-choices-and-rights'.split()
    old = legacy.get(path(l,'privacy/'))
    if old:
        for index, slug in zip((0,3,4,6,7),old):
            anchors[index] = slug.split('-',1)[1]
    sections = []
    toc = []
    for i, (slug, (title, text)) in enumerate(zip(anchors, policy[l]), 1):
        aid = code + '-' + slug
        toc.append(f'<li><a href="#{aid}">{title}</a></li>')
        extra = ''
        if i == 8:
            cid = {'en':'en-publisher-and-contact','fr':'fr-responsable-et-contact'}.get(code,'publisher')
            if old:
                cid = old[-1]
            extra = f'<address id="{cid}">Abdelhafid Younes<br>{CONTACT}</address>'
        sections.append(f'<section class="card" id="{aid}"><span class="num">0{i}</span><h2>{title}</h2><p>{escape(text)}</p>{extra}</section>')
    earlier = code if code in previous else 'en'
    previous_html = ''.join(f'<div class="card">{text}</div>' for text in previous[earlier])
    version = f'<details class="previous"><summary>{u.privacy} · Dartpop 1.7.2 ({earlier.upper()}) ▾</summary><div class="cards" lang="{earlier}">{previous_html}</div></details>'
    switch = '<a href="#fr" lang="fr">Français</a> · <a href="#en" lang="en">English</a>' if bilingual else ''
    return f'''<article lang="{l}" id="{code}">
<div class="eyebrow">Dartpop 2.0 · <time datetime="2026-12-26">2026-12-26</time></div>
<h1>{u.privacy}</h1>{switch}{version}
{controls(l)}
<div class="columns"><nav aria-label="{u.contents}" class="toc"><strong>{u.contents}</strong><ol>{''.join(toc)}</ol></nav>
<div class="cards">{''.join(sections)}</div></div></article>'''


def questions(l, privacy, support=False):
    u,p = ui[l],product[l]
    items = [
        ('scores', u.score, f'<p>{p.quick}</p><p>{p.intro}</p>'),
        ('jeux' if support else 'modes',u.games,'<ul>'+''.join(f'<li>{b}</li>' for b in p.games)+'</ul>'),
        ('essai',u.trial,f'<p>{p.free}</p><p>{p.pro}</p>'),
        ('restaurer',u.restore,f'<p>{u.instructions} <strong>{p.settings[-1]}</strong></p>'),
        ('donnees',u.data,controls(l)+f'<a href="{privacy}">{u.privacy} →</a>')]
    if support:
        items.insert(2, ('practice', u.practice, f'<p>{p.training}</p>'))
        items.insert(-1, ('appareil',policy[l][0][0],f'<p>{policy[l][0][1]}</p>'))
        items.insert(-1, ('voice',policy[l][2][0],f'<p>{policy[l][2][1]}</p>'))
        settings,sound = map(escape,p.sound)
        items.insert(-1, ('sons',sound,f'<p>{settings} → {sound}</p>'))
        old = legacy.get(path(l,'support/'),legacy['support/'])
        anchor = dict(zip(legacy['support/'], old))
        return '<article><div class="eyebrow">Dartpop 2.0 · '+u.preview+'</div><h1>'+u.help+'</h1><div class="cards help">'+''.join(
            f'<section class="card" id="{anchor.get(key,key)}"><h2>{q}</h2>{a}</section>' for key,q,a in items) +f'<div id="{old[-2]}"><span id="{old[-1] if old[-1] != "contact" else "assistance"}">{CONTACT}</span></div></div></article>'
    return f'<section id="faq" class="block split"><h2>{u.faq}</h2><div>'+''.join(
        f'<details id="{key}"><summary>{q}</summary>{a}</details>' for key,q,a in items)+'</div></section>'


def gallery(l, root):
    p,u = product[l],ui[l]
    groups = []
    for dev,w in [('iPhone',718),('iPad',1170)]:
        photos = []
        for name,caption in zip(NAMES,p.shots):
            img = f'assets/v2/{l}/{dev.lower()}/{name}.jpg'
            assert (ROOT/img).stat().st_size > 10000, img
            alt = escape(caption.replace('\n',' '))
            photos.append(f'<a href="{root}{img}"><img width="{w}" height="1560" loading="lazy" src="{root}{img}" alt="{dev} · {alt}"></a>')
        groups.append(f'<div class="gallery" id="{dev}">'+''.join(photos)+'</div>')
    return f'''<section id="app" class="block">
<div class="row"><h2>{u.shots}</h2><div class="switch" id="devices" hidden>
<button aria-controls="iPhone" aria-pressed="true">iPhone</button><button aria-controls="iPad" aria-pressed="false">iPad</button></div></div>
{''.join(groups)}
<dialog aria-label="{u.shots}"><button aria-label="{u.close}" autofocus>×</button><img alt=""></dialog></section>'''


def home(l,root,privacy):
    u,p = ui[l],product[l]
    first, second = p.shots[0].splitlines()
    label = p.title.split(' - ')[0].split(':')[0]
    play = f'''<div id="game" hidden>
<div class="row"><strong>{u.demo}</strong><div class="switch" id="modes-demo"><button aria-pressed="true">501</button><button aria-pressed="false">301</button></div></div>
<div class="play"><div id="board" aria-hidden="true"></div>
<div class="score"><div aria-live="polite" aria-atomic="true"><b id="total">501</b><div id="throws">– · – · –</div></div>
<div class="quick"><button>S20</button><button>T20</button><button>50</button></div>
<div class="actions"><button id="undo">{u.undo}</button><button id="ok" data-confirm="{u.confirm}" data-again="{u.again}" data-win="{u.win}" data-bust="{u.bust}">{u.confirm}</button></div>
</div></div></div>'''
    return f'''<section class="hero"><div>
<div class="eyebrow">{label} · 2.0</div>
<h1>{first}<br><em>{second}</em></h1>
<p>{p.promo}</p><div class="buttons"><a class="cta" href="{STORE}">{u.cta} ↗</a><a href="#app">{u.shots} ↓</a></div>
</div>{play}<noscript><img width="260" src="{root}assets/v2/{l}/iphone/01-board.jpg" alt="{first} {second}"></noscript></section>
{gallery(l,root)}
<section class="block" id="jeux"><h2>{u.games}</h2><div class="trio">
<div class="card"><span class="num">01</span><h3>301 · 501</h3><p>{p.intro}</p></div>
<div class="card"><span class="num">02</span><h3>Cricket · Killer · Shanghai</h3><p>{p.games[1]}</p><p id="suivi">{p.games[2]}</p></div>
<div class="card"><span class="num">03</span><h3>{u.practice}</h3><p>{p.training}</p></div></div></section>
<section class="block" id="tarif"><h2>{u.plans}</h2><div class="pair">
<div class="card"><h3>{u.free}</h3><p>{p.quick}</p><p>{p.free}</p></div>
<div class="card pro"><h3>Dartpop <em>Pro</em></h3><p>{p.pro}</p><a class="cta" href="{STORE}">{u.cta} ↗</a></div></div></section>
{questions(l,privacy)}'''


def render(l,kind):
    u,p = ui[l],product[l]
    dest = path(l,kind)
    root = '../'*dest.count('/')
    def href(locale, page=''):
        return root+path(locale,page)+'index.html'
    home_url,privacy,help_url = (href(l,k) for k in PAGES)
    title = p.title + ' 2.0'
    desc = p.promo
    if kind=='privacy/':
        title = u.privacy + ' · Dartpop 2.0'
        desc = 'PostHog · '+p.settings[1]+' Sentry · '+p.settings[3]
        body = article(l,l==FR) + (article(EN,True) if l==FR else '')
    elif kind=='support/':
        title = u.help + ' · Dartpop 2.0'
        desc = p.quick
        body = questions(l,privacy,True)
    else:
        body = home(l,root,privacy)
    schema = ''
    if not kind:
        app = dict(name='Dartpop',operatingSystem='iOS, iPadOS',applicationCategory='SportsApplication',
                   url=BASE+dest,description=desc,downloadUrl=STORE,image=BASE+'assets/icon.png',inLanguage=l)
        app.update({'@context':'https://schema.org','@type':'MobileApplication'})
        schema = '<script type="application/ld+json">'+json.dumps(app,ensure_ascii=False)+'</script>'
    links = ''.join(f'<a href="{href(loc,kind)}" lang="{loc}" hreflang="{loc}"'+(' aria-current="page"' if loc==l else '')+f'>{ui[loc].language}</a>' for loc in LOCALES)
    calc = f'<a href="{root}checkout-501.html?lang={l}">Checkout 501</a>' if l[:2] in ('fr','en','nl') else ''
    html = f'''<!doctype html>
<html lang="{l}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{BASE}{dest}">
{alternatives(kind)}
<meta property="og:title" content="{escape(title)}"><meta property="og:type" content="website">
<meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{BASE}{dest}">
<meta property="og:image" content="{BASE}assets/v2/{l}/iphone/01-board.jpg">
<link rel="icon" href="{root}assets/icon.png"><link rel="apple-touch-icon" href="{root}assets/touch-icon.png">
<link rel="stylesheet" href="{root}assets/site.css"><script defer src="{root}assets/site.js"></script>
{schema}</head><body>
<header id="top"><div class="wrap bar">
<a class="brand" href="{home_url}"><img width="42" height="42" src="{root}assets/icon.png" alt="">Dartpop</a>
<nav><a href="{home_url}#app">{u.shots}</a><a href="{home_url}#tarif">{u.plans}</a><a href="{help_url}">{u.help}</a></nav>
<details class="lang"><summary aria-label="{l.upper()} ▾ · {u.lang} · {u.language}">{l.upper()} ▾</summary><div>{links}</div></details>
<button id="theme" hidden aria-label="{u.theme}">◐</button><a class="cta" href="{STORE}">App Store ↗</a>
</div></header>
<main class="wrap"><div class="status">{u.preview} · Dartpop 2.0 &nbsp; / &nbsp; <a href="{STORE}">App Store · 1.7.2 ↗</a></div>{body}</main>
<footer id="contact"><div class="wrap row"><strong>Dartpop 2.0</strong><a href="{help_url}">{u.help}</a><a href="{privacy}">{u.privacy}</a>{calc}{CONTACT}<a href="#top" aria-label="Dartpop">↑</a></div></footer>
</body></html>
'''
    out = ROOT/dest/'index.html'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(html,encoding='utf-8')


def build():
    assert set(LOCALES)==set(product)==set(ui)==set(policy)
    with (TOOLS/'urls.csv').open('w',encoding='utf-8') as f:
        print('locale,marketingUrl,supportUrl,privacyPolicyUrl',file=f)
        for l in LOCALES:
            print(','.join([l,BASE+path(l,''),BASE+path(l,'support/'),BASE+path(l,'privacy/')]),file=f)
    urls = []
    for l in LOCALES:
        assert len(policy[l])==8 and len(product[l].shots)==6 and len(product[l].games)==3
        assert all(product[l].settings)
        for kind in PAGES:
            render(l,kind)
            urls.append(f'<url><loc>{BASE}{path(l,kind)}</loc>\n{alternatives(kind,"xhtml:link")}</url>')
    urls.append(f'<url><loc>{BASE}checkout-501.html</loc></url>')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        +'\n'.join(urls)+'\n</urlset>\n',encoding='utf-8')


if __name__ == '__main__':
    build()
