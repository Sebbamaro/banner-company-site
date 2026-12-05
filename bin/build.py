#!/usr/bin/env python3
"""Build static pages from shared configuration; no Node runtime required."""
import hashlib
import json, html, re
from pathlib import Path
from urllib.parse import urlparse
R=Path(__file__).resolve().parents[1]; P=R/'public'
stylesheet_version=hashlib.sha256((P/'assets/site.css').read_bytes()).hexdigest()[:16]
c=json.loads((R/'config/company.json').read_text()); works=[w for w in json.loads((R/'config/portfolio.json').read_text()) if w.get('published')]
reviews=json.loads((R/'config/reviews.json').read_text())
e=lambda s:html.escape(str(s),quote=True)
domain=c['domain'].rstrip('/')
if domain and (urlparse(domain).scheme!='https' or not urlparse(domain).netloc):raise ValueError('domain must be an HTTPS origin')
phone=re.sub(r'\D','',c['phone']); phone_link=('+'+phone if re.fullmatch(r'7\d{10}',phone) else '')
def contacts():
 phone_html=f'<a href="tel:{phone_link}" data-goal="phone_click">{e(c["phone"])}</a>' if phone_link else e(c['phone'])
 tg=c['telegram']; tg_html=f'<p><a href="{e(tg)}" data-goal="telegram_click">Telegram</a></p>' if re.fullmatch(r'https://t\.me/[A-Za-z0-9_]{5,}',tg) else ''
 location=c['address'] or c['city']
 email=e(c['email'])
 email_html=f'<a href="mailto:{email}">{email}</a>' if email else ''
 rows=[phone_html, email_html, e(location), e(c['area']), e(c['hours'])]
 return '<div class="contact-list">'+''.join(f'<p>{row}</p>' for row in rows if row)+tg_html+'</div>'
service_paths=['/'+service['slug']+'/' for service in c['services']]
nav=[('/', 'Главная'),('/uslugi/','Услуги')]+([('/raboty/','Примеры работ')] if works else [])+[('/kontakty/','Контакты')]
contact_request='<a class="button contact-request" href="#callback">Оставить заявку <span class="arrow-icon" aria-hidden="true"></span></a>'
contact_actions=[]
if phone_link:
 contact_actions.append(f'<a class="button contact-call" href="tel:{phone_link}" data-goal="phone_click">Позвонить</a>')
if c['email']:
 contact_actions.append(f'<a class="button contact-email" href="mailto:{e(c["email"])}">Написать на почту</a>')
contact_rows=[
 ('phone', 'Телефон', f'<a href="tel:{phone_link}" data-goal="phone_click">{e(c["phone"])}</a>' if phone_link else e(c['phone'])),
 ('location', 'Адрес', e(c['address'] or c['city'])),
 ('hours', 'График работы', e(c['hours'])),
]
callback_form='''<form class="wrap contact-form" id="callback" method="post" action="/api/callback.php" aria-labelledby="callback-title" tabindex="-1"><h3 id="callback-title">Оставить заявку</h3><p>Укажите телефон для связи. Если знаете примерные размеры и место установки, добавьте их в описание. Перезвоним в рабочее время.</p><label class="field">Имя <span class="muted">· необязательно</span><input name="name" maxlength="100" autocomplete="given-name" aria-describedby="name-error"><span class="error" id="name-error" data-error="name"></span></label><label class="field">Телефон<input name="phone" type="tel" required maxlength="40" autocomplete="tel" placeholder="+7 (___) ___-__-__" aria-describedby="phone-error"><span class="error" id="phone-error" data-error="phone"></span></label><label class="field">Что нужно изготовить? <span class="muted">· необязательно</span><textarea name="comment" maxlength="1000" rows="4" aria-describedby="comment-error"></textarea><span class="error" id="comment-error" data-error="comment"></span></label><label class="hp" aria-hidden="true">Сайт<input name="website" tabindex="-1" autocomplete="off"></label><label class="check"><input type="checkbox" name="consent" required aria-describedby="consent-error"><span>Я даю <a href="/soglasie/">согласие на обработку персональных данных</a>. <a href="/politika/">Политика обработки</a>.</span></label><p class="error" id="consent-error" data-error="consent"></p><button type="submit">Отправить заявку</button><p class="status" role="status" aria-live="polite"></p></form>'''
if phone_link:
 callback_form=callback_form.replace('</form>',f'<p>Если отправка недоступна, <a href="tel:{phone_link}" data-goal="phone_click">позвоните нам</a>.</p></form>')
def contact_section(heading, description, *, page_heading=False, extra=''):
 tag='h1' if page_heading else 'h2'
 section_class=' contact-page' if page_heading else ''
 request='' if page_heading else contact_request
 actions=f'<div class="contact-actions">{request}{"".join(contact_actions)}</div>'
 rows=contact_rows.copy()
 if page_heading and c['email']:
  email=e(c['email'])
  rows.insert(1, ('mail', 'Почта', f'<a href="mailto:{email}">{email}</a>'))
 contact_info=''.join(f'<div class="contact-{icon}"><dt>{label}</dt><dd>{value}</dd></div>' for icon,label,value in rows if value)
 return (f'<section class="section contact-section{section_class}" id="zayavka"><div class="wrap contact-panel">'
         f'<div class="contact-copy"><{tag}>{e(heading)}</{tag}><p>{e(description)}</p>'
         f'{actions}</div>'
         f'<div class="contact-info"><dl>{contact_info}</dl>{extra}</div></div>{callback_form}</section>')

form=contact_section('Обсудим ваш заказ',
                     'Расскажите, что нужно изготовить и где будет размещена реклама. Подскажем, что подойдёт для вашего объекта, и рассчитаем стоимость.')
def gallery():
 out=''
 for w in works:
  imgs=''
  for im in w['images']:
   path=im['src']
   if not path.startswith('/assets/images/work/') or '..' in path or not (P/path.lstrip('/')).is_file():raise ValueError('Invalid portfolio image')
   imgs+=f'<img src="{e(path)}" alt="{e(im["alt"])}" width="{int(im["width"])}" height="{int(im["height"])}" loading="lazy" decoding="async">'
  out+=f'<article class="card gallery">{imgs}<h3>{e(w["title"])}</h3><p>{e(w["description"])}</p></article>'
 return '<div class="grid">'+out+'</div>'
footer_services=''.join(f'<li><a href="/uslugi/#{e(service["slug"])}">{e(service.get("nav_title",service["title"]))}</a></li>' for service in c['services'])
footer_pages=([('/raboty/','Примеры работ')] if works else [])+([('/#otzyvy','Отзывы')] if reviews['reviews'] else [])+[('/kontakty/','Контакты')]
footer_pages_html=''.join(f'<li><a href="{href}">{label}</a></li>' for href,label in footer_pages)
footer_phone=(f'<a class="footer-phone" href="tel:{phone_link}" data-goal="phone_click">{e(c["phone"])} <span class="arrow-icon" aria-hidden="true"></span></a>'
              if phone_link else f'<span class="footer-phone">{e(c["phone"])}</span>' if c['phone'] else '')
footer_email=f'<a class="footer-email" href="mailto:{e(c["email"])}">{e(c["email"])}</a>' if c['email'] else ''
footer_location=''.join(f'<p>{e(value)}</p>' for value in (c['address'],c['hours']) if value)
footer=(f'<footer class="site-footer"><div class="wrap"><div class="footer-grid">'
        f'<div class="footer-brand"><a class="brand" href="/">{e(c["name"])}</a><p>Наружная реклама<br>в Нижнем Новгороде</p></div>'
        f'<div class="footer-contact"><h2>Связаться с нами</h2>{footer_phone}{footer_email}'
        f'<div class="footer-location">{footer_location}</div></div>'
        f'<nav class="footer-nav" aria-label="Навигация в подвале сайта"><div><h2>Услуги</h2><ul>{footer_services}</ul></div>'
        f'<div><h2>Компания</h2><ul>{footer_pages_html}</ul></div></nav></div>'
        '<div class="footer-bottom"><div class="footer-legal"><a href="/politika/">Политика обработки данных</a><a href="/soglasie/">Согласие</a></div>'
        '<a class="footer-top" href="#top">Наверх <span aria-hidden="true">↑</span></a></div></div></footer>')
def page(path,title,description,body,noindex=False):
 canonical=f'<link rel="canonical" href="{e(domain+path)}"><meta property="og:url" content="{e(domain+path)}">' if domain else ''
 metrics=''
 if re.fullmatch(r'[1-9]\d*',str(c['metrikaId'])):
  metrics=f'''<script src="https://mc.yandex.ru/metrika/tag.js" defer></script><script src="/assets/metrics.js" defer></script>'''
  (P/'assets/metrics.js').write_text(f"window.bannerMetrika={int(c['metrikaId'])};window.ym=window.ym||function(){{(ym.a=ym.a||[]).push(arguments)}};ym.l=Date.now();ym(window.bannerMetrika,'init',{{clickmap:false,trackLinks:false,accurateTrackBounce:true,webvisor:false,defer:true,params:{{}}}});ym(window.bannerMetrika,'hit',location.origin+location.pathname,{{referer:location.origin}});")
 structured=''
 if '[' not in c['name']:
  structured='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'Organization','name':c['name'],'address':{'@type':'PostalAddress','addressLocality':c['city'],'streetAddress':c['address']},'telephone':phone_link},ensure_ascii=False).replace('<','\\u003c')+'</script>'
 page_nav=nav[:-1]+[('/#otzyvy','Отзывы')]+nav[-1:] if reviews['reviews'] else nav
 nav_links=''.join(f'<a href="{u}"'+(' aria-current="page"' if path==u or (u=='/uslugi/' and path in service_paths) else '')+f'>{e(t)}</a>' for u,t in page_nav)
 document=f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} — {e(c['name'])}</title><meta name="description" content="{e(description)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="website"><meta property="og:locale" content="ru_RU">{structured}{canonical}{'<meta name="robots" content="noindex">' if noindex else ''}<link rel="stylesheet" href="/assets/site.css?v={stylesheet_version}"><script src="/assets/site.js" defer></script>{metrics}</head><body id="top"><a href="#main" class="skip">К содержимому</a><header><div class="wrap"><a class="brand" href="/">{e(c['name'])}</a><span>{f'<a href="tel:{phone_link}" data-goal="phone_click">{e(c["phone"])}</a>' if phone_link else e(c['phone'])}</span><a class="button header-cta" href="/#zayavka">Заказать звонок</a><nav aria-label="Основная навигация">{nav_links}</nav></div></header><main id="main">{body}</main>{footer}</body></html>'''
 target=P/('index.html' if path=='/' else '404.html' if path=='/404.html' else path.strip('/')+'/index.html');target.parent.mkdir(parents=True,exist_ok=True);target.write_text(document)
service_icons={'vyveski':'sign','svetovye-koroba':'lightbox','shtendery':'stand','izgotovlenie-bannerov':'banner','montazh-bannerov':'tools'}
cards='<div class="grid service-grid">'+''.join(
 f'<article class="card service-card"><span class="service-icon icon-{service_icons.get(s["slug"],"sign")}" aria-hidden="true"></span>'
 f'<h3><a href="/uslugi/#{e(s["slug"])}">{e(s["title"])} <span class="arrow-icon" aria-hidden="true"></span></a></h3>'
 f'<p>{e(s["description"])}</p></article>'
 for s in c['services']
)+'</div>'
hero_photo=''
if works:
 featured=next((work for work in works if work['images'][0]['src'].endswith('/lifemed.webp')),works[0])
 featured_works=[featured]+[work for work in works if work is not featured]
 slides=[]
 for index,work in enumerate(featured_works):
  photo=work['images'][0]
  priority='fetchpriority="high"' if index==0 else 'loading="lazy" decoding="async"'
  slides.append(
   f'<a class="hero-photo" href="/raboty/" aria-label="{e(work["title"])} — все примеры работ">'
   f'<img src="{e(photo["src"])}" alt="{e(photo["alt"])}" width="{int(photo["width"])}" height="{int(photo["height"])}" {priority}>'
   f'<span>{e(work["title"])} <span class="arrow-icon" aria-hidden="true"></span></span></a>'
  )
 controls=''
 if len(slides)>1:
  controls=('<div class="hero-work-controls" hidden><button type="button" class="hero-work-prev" aria-controls="hero-work-track" aria-label="Предыдущий пример работы"></button>'
            '<button type="button" class="hero-work-next" aria-controls="hero-work-track" aria-label="Следующий пример работы"></button>'
            f'<span class="hero-work-position" aria-live="polite">1 / {len(slides)}</span></div><script src="/assets/hero-works.js" defer></script>')
 hero_photo=(f'<div class="hero-work-carousel"><div class="hero-work-track" id="hero-work-track" role="region" aria-label="Примеры работ">'
             f'{"".join(slides)}</div>{controls}</div>')
home='''<section class="hero-section"><div class="wrap hero"><div class="hero-copy"><p class="eyebrow">CITY</p><h1>Наружная реклама <em>под ключ</em></h1><p class="lead">Делаем вывески, объёмные буквы, световые короба, штендеры и баннеры в Нижнем Новгороде. Подберём материалы, подготовим макет и установим конструкцию по договорённости.</p><a class="button" href="#zayavka">Запросить расчёт</a></div>HERO_PHOTO</div></section>
<section class="section"><div class="wrap"><h2>Что можно заказать</h2>CARDS<p class="service-note">Обсуждайте заказ напрямую с теми, кто его изготовит. Работаем с частными заказчиками, ИП и компаниями.</p></div></section>'''.replace('CITY',e(c['city'])).replace('HERO_PHOTO',hero_photo).replace('CARDS',cards)
if works:home+='<section class="section portfolio"><div class="wrap"><div class="section-head"><h2>Примеры работ</h2><a href="/raboty/">Все работы <span class="arrow-icon" aria-hidden="true"></span></a></div>'+gallery()+'</div></section>'
if reviews['reviews']:
 review_cards=''.join(
  f'<figure class="card review-card"><p class="review-rating"><span role="img" aria-label="Оценка {review["rating"]} из 5">{"★"*review["rating"]}</span></p>'
  f'<blockquote><p>{e(review["text"])}</p></blockquote>'
  f'<figcaption><span class="review-avatar avatar-{i % 4}" aria-hidden="true"></span>{e(review["author"])}</figcaption></figure>'
  for i,review in enumerate(reviews['reviews'])
 )
 home+=(f'<section class="section reviews" id="otzyvy"><div class="wrap"><div class="section-head"><h2 id="reviews-title">Отзывы клиентов</h2>'
        f'<a href="{e(reviews["profile"])}">Все отзывы на Авито <span class="arrow-icon" aria-hidden="true"></span></a></div>'
        '<div class="review-carousel">'
        '<div class="review-controls" hidden><button type="button" class="review-prev" aria-controls="review-track" aria-label="Предыдущий отзыв"></button>'
        '<button type="button" class="review-next" aria-controls="review-track" aria-label="Следующий отзыв"></button></div>'
        f'<div class="review-track" id="review-track" role="region" aria-labelledby="reviews-title" tabindex="0">{review_cards}</div></div></div>'
        '<script src="/assets/reviews.js" defer></script></section>')
home+='''<section class="section process"><div class="wrap"><h2>Как проходит заказ</h2><ol class="steps"><li>Обсуждаем задачу и место размещения</li><li>Подбираем формат и рассчитываем стоимость</li><li>Готовим и согласовываем макет</li><li>Изготавливаем конструкцию</li><li>Монтируем на объекте по договорённости</li></ol></div></section>
<section class="section"><div class="wrap"><h2>От чего зависит стоимость</h2><p>Стоимость рассчитываем для каждого заказа. На неё влияют размеры, материал, подсветка и условия установки. Перед началом работ согласуем стоимость, предоплату и условия гарантии на выполненные работы.</p></div></section>
<section class="section faq" id="voprosy"><div class="wrap"><h2>Вопросы перед заказом</h2>
<details>
<summary>Что нужно для расчёта?</summary>
<p>Расскажите, что хотите заказать и где разместить рекламу. Для предварительного расчёта пригодятся:</p>
<ul>
<li>Адрес и фото места установки. Для фасада полезно сделать общий снимок с улицы и отдельный кадр участка, где будет вывеска.</li>
<li>Примерная ширина и высота, текст или логотип, пожелания по подсветке.</li>
<li>Нужен ли монтаж и есть ли дата, к которой реклама должна быть на месте.</li>
</ul>
<p>Если точных размеров пока нет, начнём с фото и описания задачи. Подскажем, что нужно уточнить для расчёта.</p>
</details>
<details>
<summary>Можно заказать рекламу без готового макета?</summary>
<p>Да, ReStart может разработать макет. Пришлите название или текст, который должен быть на рекламе. Если есть логотип, фирменные цвета или примеры оформления, которые вам нравятся, приложите их.</p>
<p>По фото места установки обсудим, какой размер подойдёт и как расположить надпись, чтобы её было удобно читать с улицы. Перед изготовлением согласуем с вами текст, цвета и внешний вид.</p>
</details>
<details>
<summary>Когда будет готов заказ?</summary>
<p>Средний срок изготовления вывески — 5–7 дней. Точный срок подтвердим при расчёте с учётом макета, материалов и сложности конструкции. Монтаж планируем отдельно.</p>
<p>Берём срочные заказы по возможности. Если вывеска нужна к открытию или началу акции, назовите дату при первом обращении. Подскажем, какой вариант можно успеть изготовить и установить.</p>
</details></div></section>'''+form
page('/','Наружная реклама под ключ в Нижнем Новгороде','ReStart в Нижнем Новгороде. Вывески, световые короба, штендеры и баннеры от разработки макета до монтажа. Консультация и расчёт по телефону '+c['phone']+'.',home)
sign_options='''<h2>Какие вывески делаем</h2>
<ul><li>Объёмные буквы с подсветкой и без неё.</li><li>Неоновые вывески.</li><li><a href="/svetovye-koroba/">Световые короба</a>.</li></ul>
<h2>Из чего делаем вывески</h2><p>Используем акрил (оргстекло), ПВХ, композит и поликарбонат. Материал подбираем с учётом размера вывески, подсветки и места установки.</p>'''
service_details=[]
for s in c['services']:
 options=sign_options if s['slug']=='vyveski' else ''
 page('/'+s['slug']+'/',s['title'],s['description']+' Стоимость рассчитываем по вашему заказу.',f'<div class="wrap legal"><h1>{e(s["title"])}</h1><p class="lead">{e(s["description"])}</p>{options}<h2>Что нужно для расчёта</h2><p>{e(s.get("estimate","Расскажите о задаче, примерных размерах и месте размещения."))}</p><a class="button" href="#zayavka">Запросить расчёт</a></div>'+form)
 service_details.append(
  f'<article class="card service-detail" id="{e(s["slug"])}"><h2>{e(s["title"])}</h2><p>{e(s["description"])}</p>'
  f'{options.replace("<h2>", "<h3>").replace("</h2>", "</h3>")}<h3>Что нужно для расчёта</h3>'
  f'<p>{e(s.get("estimate","Расскажите о задаче, примерных размерах и месте размещения."))}</p></article>'
 )
service_index=''.join(f'<a href="#{e(s["slug"])}">{e(s.get("nav_title",s["title"]))}</a>' for s in c['services'])
page('/uslugi/','Услуги','Вывески, световые короба, штендеры, баннеры и монтаж наружной рекламы в Нижнем Новгороде.',
     f'<div class="wrap section"><h1>Услуги</h1><nav class="service-index" aria-label="Услуги на странице">{service_index}</nav>'
     f'<div class="grid service-details">{"".join(service_details)}</div></div>'+form)
channel_links=[]
for icon,label,url,hostname in (
 ('max','MAX',c.get('max',''),'max.ru'),
 ('telegram','Telegram',c['telegram'],'t.me'),
 ('avito','Авито',c.get('avito',''),'www.avito.ru'),
):
 parsed=urlparse(url)
 glyph=f'<img class="channel-icon" src="/assets/contact-{icon}.png" width="30" height="30" alt="">'
 if parsed.scheme=='https' and parsed.netloc==hostname and parsed.path.strip('/'):
  channel_links.append(f'<a class="contact-channel" href="{e(url)}" aria-label="{label}">{glyph}</a>')
 else:
  channel_links.append(f'<button class="contact-channel" type="button" aria-label="{label}" disabled>{glyph}</button>')
channels='<div class="contact-channels" role="group" aria-label="Мессенджеры и Авито">' + ''.join(channel_links) + '</div>'
details=f'<div class="wrap legal"><h2>Реквизиты</h2><p>{e(c["details"])}</p></div>' if c['details'] else ''
contact_page=contact_section('Контакты ReStart',
    'Обсудим вывеску, баннер или монтаж. Для расчёта пригодятся фото места установки, примерные размеры и текст или логотип.',
    page_heading=True, extra=channels)
page('/kontakty/','Контакты','Телефон, адрес и график работы ReStart в Нижнем Новгороде.',contact_page+details)
policy_title='Политика обработки персональных данных'
policy_operator=e(c['details']) if c['details'] else 'Реквизиты оператора будут добавлены перед запуском онлайн-заявок.'
policy_site=f'<p>Политика относится к сайту <a href="{e(domain)}">{e(domain)}</a>.</p>' if domain else ''
policy_email=f'<a href="mailto:{e(c["email"])}">{e(c["email"])}</a>' if c['email'] else 'Контакт для обращений будет указан перед запуском формы.'
analytics_configured=bool(re.fullmatch(r'[1-9]\d*',str(c['metrikaId'])))
policy_analytics=(
 'Для статистики посещений подключена Яндекс Метрика. Параметры обработки данных этим сервисом подлежат уточнению в утверждённой редакции политики.'
 if analytics_configured else 'В текущей сборке аналитика отключена. Форма заявки и переключение фотографий работают без установки собственных файлов cookie.'
)
policy=f'''<div class="wrap legal">
<h1>{policy_title}</h1>
<p class="notice">Проект политики ReStart. Окончательная редакция будет размещена перед запуском приёма заявок.</p>
<h2>1. Общие положения</h2>
<p>Политика описывает обработку персональных данных на сайте ReStart в соответствии с Федеральным законом от 27.07.2006 № 152-ФЗ «О персональных данных». Оператором является лицо, которое определяет цели и порядок обработки данных.</p>
<p>{policy_operator}</p>{policy_site}
<h2>2. Какие данные обрабатываются</h2>
<ul>
<li>Телефон для обратной связи, имя и описание заказа, если посетитель указал их в форме.</li>
<li>Путь страницы отправки и рекламные метки UTM, если они есть в адресе страницы.</li>
<li>Дата и время подачи заявки, дата и время согласия, версия текста согласия.</li>
</ul>
<p>Для ограничения частоты отправки сервер использует временный хеш сетевого адреса. Указывайте в описании только сведения, нужные для расчёта и обсуждения заказа.</p>
<h2>3. Цели и основания обработки</h2>
<p>Данные нужны, чтобы связаться с посетителем, уточнить задачу, подготовить расчёт и обсудить условия заказа. Основание обработки заявки — согласие, которое посетитель даёт отдельно при отправке формы. Если стороны заключат договор, обработка данных для его исполнения регулируется отдельно.</p>
<h2>4. Как обрабатываются и хранятся заявки</h2>
<p>В рабочей версии сайта сервер принимает заявку и записывает её в базу. Данные используются для обратной связи и удаляются после достижения цели обработки или истечения установленного срока при отсутствии иных законных оснований для хранения. Для защиты данных предусмотрены ограничение доступа к базе и защищённое соединение.</p>
<p>Точный срок хранения, место размещения базы и порядок удаления резервных копий будут указаны в утверждённой редакции.</p>
<h2>5. Получатели данных</h2>
<p>При подключении почтовых уведомлений сотрудник, отвечающий за заявки, получает письмо с контактами и описанием заказа. Если включены уведомления в Telegram, бот получает номер заявки и статус письма. Имена, телефоны и комментарии в эти сообщения не включаются.</p>
<p>Хостинг, почтовый сервис и другие получатели, которым поручается обработка данных, будут указаны после выбора услуг для рабочей версии сайта.</p>
<h2>6. Файлы cookie и аналитика</h2>
<p>{policy_analytics}</p>
<h2>7. Права и отзыв согласия</h2>
<p>Посетитель может запросить сведения об обработке своих данных, потребовать их уточнения, блокирования или удаления в предусмотренных законом случаях, а также отозвать согласие. Действия оператора можно обжаловать в Роскомнадзоре или в суде.</p>
<p>Для связи по вопросам работы сайта у ReStart есть почта {policy_email}. В теме письма можно указать «Вопрос об обработке персональных данных» или «Отзыв согласия».</p>
<h2>8. Актуальная редакция</h2>
<p>Утверждённая редакция будет доступна на этой странице.</p>
</div>'''
page('/politika/',policy_title,'Проект политики обработки персональных данных сайта ReStart.',policy,True)
title='Согласие на обработку персональных данных'
content='''<p>Я добровольно даю оператору DETAILS, адрес ADDRESS, согласие на обработку указанных мною имени, телефона и комментария, а также страницы отправки, рекламных меток и сведений о согласии для обратной связи и обсуждения заказа.</p><p>Разрешённые действия: сбор, запись, хранение, использование для связи, уточнение и удаление с применением средств автоматизации. Сведения о получателях данных и условиях обработки оператор укажет перед запуском формы.</p><p>Срок действия согласия оператор определит перед запуском формы. Отозвать согласие можно обращением на EMAIL. Порядок прекращения обработки и удаления определяется применимыми требованиями и иными законными основаниями.</p>'''
notice=f'<p class="notice">Проект документа. Версия: {e(c["consentVersion"])}</p>'
if not c['details'] or not c['email']:
 notice=''
 content='<p>На этой версии сайта форма заявки недоступна. Документ будет опубликован перед запуском онлайн-заявок.</p>'+contacts()
else:
 content=content.replace('DETAILS',e(c['details'])).replace('ADDRESS',e(c['address'])).replace('EMAIL',e(c['email']))
page('/soglasie/',title,title+' — проект документа для заполнения оператором.',f'<div class="wrap legal"><h1>{title}</h1>{notice}{content}</div>')
if works:page('/raboty/','Примеры работ','Фотографии вывесок и других рекламных конструкций ReStart.','<div class="wrap section"><h1>Примеры работ</h1><p class="lead">Посмотрите, как выглядят световые вывески, объёмные буквы и рекламные таблички ReStart.</p>'+gallery()+'</div>')
elif (P/'raboty/index.html').exists():(P/'raboty/index.html').unlink()
page('/404.html','Страница не найдена','Запрошенная страница не найдена.','<div class="wrap legal"><h1>Страница не найдена</h1><a class="button" href="/">На главную</a></div>',True)
paths=[u for u,t in nav]+service_paths+['/politika/','/soglasie/']
(P/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+(''.join('<url><loc>'+e(domain+p)+'</loc></url>' for p in paths) if domain else '')+'</urlset>')
(P/'robots.txt').write_text('User-agent: *\n'+('Allow: /\nDisallow: /api/\nSitemap: '+domain+'/sitemap.xml\n' if domain else 'Disallow: /\n'))
print('Static pages generated; '+('domain configured' if domain else 'indexing disabled until domain is configured'))
