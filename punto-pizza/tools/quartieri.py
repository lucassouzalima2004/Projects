# Gera as páginas "pizza a domicilio a <bairro>" (pedido do Carlos, 22/12/2026).
# Usa a página /consegna/ como molde (cabeçalho, ícones, rodapé) e copia as pizzas do /menu/,
# então preço e foto ficam sempre iguais ao menu. Rodar de novo depois de mudar o menu:
#   python3 tools/quartieri.py
# A pasta tools/ não vai para o ar.
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://puntopizzaverona.it'
ORDER = 'https://url.velocissimo.app/o/157'
MAPS = 'https://www.google.com/maps/search/?api=1&amp;query=Punto%20Pizza%2C%20Via%20Albere%20117%2C%20Verona&amp;query_place_id=ChIJe0cR-M_hgUcRgxW8mnqbGdE'

Q = [
    dict(
        slug='santa-lucia', zona='Santa Lucia', costo='2,00 €', minimo='12 €', floats=('svolta', 'margherita'), gfimg='vittoria',
        desc='Pizza a domicilio a Santa Lucia, Verona: la pizzeria è nel quartiere, in Via Albere 117. Consegna 2,00 €, ordine minimo 12 €. Prenota dalle 17:00, pizze dalle 18:30.',
        titolo='Siamo di casa',
        lead='Punto Pizza è a Santa Lucia, in Via Albere 117. Se abiti nel quartiere la consegna costa 2,00 € con un ordine minimo di 12 €, oppure passi a ritirarla a pochi passi da casa.',
        ritiro='Per chi abita a Santa Lucia il ritiro è la scelta più semplice: ordini dall’app o al telefono, scegli l’orario e la trovi pronta e calda in Via Albere 117.',
        pizze_titolo='Cinque pizze per cominciare',
        pizze_intro='Se non ci hai mai provato, parti da qui: la nostra Margherita con San Marzano DOP e le pizze che ci chiedete di più al bancone.',
        pizze=['margherita-come-si-deve', 'svolta', 'vittoria', 'friarielli-e-salsiccia', 'tonno-e-cipolla'],
        extra=None,
        faq=[
            ('Quanto costa la consegna a Santa Lucia?', 'La consegna costa 2,00 €, con un ordine minimo di 12 €. Alcune vie al confine con le zone vicine possono non essere servite: inserisci l’indirizzo nell’app per la conferma.'),
            ('Dove si trova la pizzeria?', 'In Via Albere 117, 37137 Verona, nel quartiere Santa Lucia. Puoi ritirare la pizza all’orario che scegli nell’app o che concordi al telefono.'),
            ('Posso prenotare al telefono?', 'Sì, chiamaci allo 045 862 2340 dalle 17:00. Le pizze sono pronte per il ritiro e la consegna dalle 18:30.'),
        ],
    ),
    dict(
        slug='golosine', zona='Golosine', costo='2,00 €', minimo='12 €', floats=('capricciosa', '4-formaggi'), gfimg='luna',
        desc='Pizza a domicilio a Golosine, Verona: consegna 2,00 € e ordine minimo 12 €, pizze per tutta la famiglia e baby. Prenota dalle 17:00, pizze dalle 18:30.',
        titolo='A un passo da noi',
        lead='Golosine è a circa un chilometro in linea d’aria da Via Albere. La consegna costa 2,00 € e basta un ordine di 12 €: una cena in famiglia senza accendere il forno.',
        ritiro='Da Golosine il ritiro è vicino: ordini, scegli l’orario e passi in Via Albere 117. Il ritiro non ha costi di consegna.',
        pizze_titolo='Per tutta la famiglia',
        pizze_intro='Le classiche che mettono d’accordo tutti, e le pizze baby per i più piccoli.',
        pizze=['capricciosa', '4-formaggi', 'parmigiana', 'prosciutto-e-funghi', 'margherita-baby', 'wurstel-baby'],
        extra=('Siete in due?', 'Con <strong>La Serata Perfetta</strong> hai 2 pizze a scelta, patatine e 2 lattine (Coca-Cola, Coca-Cola Zero o Fanta) al prezzo delle pizze + 5,49 €.'),
        faq=[
            ('Quanto costa la consegna a Golosine?', 'La consegna costa 2,00 €, con un ordine minimo di 12 €. Alcune vie al confine con le zone vicine possono non essere servite: inserisci l’indirizzo nell’app per la conferma.'),
            ('Avete pizze per bambini?', 'Sì: Margherita, Prosciutto cotto, Würstel e Marinara in versione Baby, da 6,00 a 7,50 €. L’impasto senza glutine non è disponibile per le baby.'),
            ('Posso scegliere l’orario di consegna?', 'Sì. Con l’app Punto Pizza scegli l’orario di consegna che preferisci, in base alle disponibilità. Consegniamo dalle 18:30.'),
        ],
    ),
    dict(
        slug='san-massimo', zona='San Massimo', costo='2,00 €', minimo='12 €', floats=('estiva', 'vittoria'), gfimg='margherita',
        desc='Pizza a domicilio a San Massimo, Verona: consegna 2,00 €, ordine minimo 12 €. Impasto classico, integrale, al carbone vegetale o senza glutine. Dalle 18:30.',
        titolo='Sapori veneti, a casa tua',
        lead='San Massimo è a meno di due chilometri in linea d’aria dalla pizzeria. La consegna costa 2,00 € con un ordine minimo di 12 €: ordini dall’app e scegli tu l’orario.',
        ritiro='Preferisci passare tu? Ordina dall’app o al telefono e ritira in Via Albere 117, all’orario che hai scelto.',
        pizze_titolo='Radicchio, porcini e cremosità',
        pizze_intro='Pizze con ingredienti del territorio e abbinamenti morbidi, da provare anche con l’impasto integrale o al carbone vegetale.',
        pizze=['verona', 'casa', 'delizia', 'angelo', 'dolcissima'],
        extra=None,
        faq=[
            ('Quanto costa la consegna a San Massimo?', 'La consegna costa 2,00 €, con un ordine minimo di 12 €. Alcune vie al confine con le zone vicine possono non essere servite: inserisci l’indirizzo nell’app per la conferma.'),
            ('Posso scegliere l’impasto?', 'Sì: classico, integrale (+1,80 €), ai cereali con carbone vegetale (+1,80 €) o senza glutine (+3,00 €, solo pizza normale). La doppia pasta costa 1,50 € in più.'),
            ('Posso ordinare al telefono?', 'Sì, allo 045 862 2340 dalle 17:00. Ti indichiamo noi l’orario previsto per la consegna.'),
        ],
    ),
    dict(
        slug='stadio', zona='Stadio', a='in zona Stadio', costo='2,00 €', minimo='12 €', floats=('capricciosa', 'svolta'), gfimg='estiva',
        desc='Pizza a domicilio in zona Stadio a Verona: consegna 2,00 €, ordine minimo 12 €. Pizze da condividere e birre. Prenota dalle 17:00, pizze dalle 18:30.',
        titolo='Fame da stadio',
        lead='In zona Stadio, attorno al Bentegodi, la consegna costa 2,00 € con un ordine minimo di 12 €. Se guardi la partita con gli amici, ordina per tempo: le prenotazioni aprono alle 17:00.',
        ritiro='Il Bentegodi è a circa un chilometro e mezzo in linea d’aria da Via Albere 117: se preferisci, ordina e passa a ritirarla all’orario scelto.',
        pizze_titolo='Robuste, da condividere',
        pizze_intro='Per le serate in compagnia: pizze ricche, piccanti o super carnivore.',
        pizze=['texas', 'porkis', 'etna', 'golosa', 'napoleone'],
        extra=('In tanti davanti alla TV?', 'Con <strong>La Serata Perfetta</strong> ogni 2 pizze a scelta aggiungi patatine e 2 lattine (Coca-Cola, Coca-Cola Zero o Fanta) a 5,49 €.'),
        faq=[
            ('Quanto costa la consegna in zona Stadio?', 'La consegna costa 2,00 €, con un ordine minimo di 12 €. Alcune vie al confine con le zone vicine possono non essere servite: inserisci l’indirizzo nell’app per la conferma.'),
            ('Conviene ordinare in anticipo?', 'Nelle serate più piene i tempi possono allungarsi un po’. Le prenotazioni sono aperte dalle 17:00: con l’app scegli l’orario di consegna in base alle disponibilità.'),
            ('Avete anche birre?', 'Sì: Heineken e Moretti da 66 cl e Ichnusa Non Filtrata da 50 cl a 4,00 €, oltre a birre senza glutine. Trovi tutto nel menu.'),
        ],
    ),
    dict(
        slug='borgo-milano', zona='Borgo Milano', costo='2,50 €', minimo='12 €', floats=('fiocco', 'luna'), gfimg='ponny',
        desc='Pizza a domicilio a Borgo Milano, Verona: consegna 2,50 €, ordine minimo 12 €. Specialità, pizze vegetariane e combo. Prenota dalle 17:00, pizze dalle 18:30.',
        titolo='Da Corso Milano a casa tua',
        lead='Borgo Milano è a poco più di due chilometri in linea d’aria da Via Albere. La consegna costa 2,50 €, con un ordine minimo di 12 €.',
        ritiro='Se passi da Santa Lucia, puoi anche ritirarla tu in Via Albere 117: ordini dall’app e scegli l’orario.',
        pizze_titolo='Specialità e vegetariane',
        pizze_intro='Burrata, crudo, gorgonzola, verdure di stagione: le pizze che vale la pena provare almeno una volta.',
        pizze=['fiocco', 'luna', 'giulietta', 'vegetariana', 'romana'],
        extra=('Cena da solo?', 'Con <strong>Tutto per Me</strong> hai 1 pizza a scelta, patatine e 1 lattina (Coca-Cola, Coca-Cola Zero o Fanta) al prezzo della pizza + 3,99 €.'),
        faq=[
            ('Quanto costa la consegna a Borgo Milano?', 'La consegna costa 2,50 €, con un ordine minimo di 12 €. Alcune vie al confine con le zone vicine possono non essere servite: inserisci l’indirizzo nell’app per la conferma.'),
            ('Avete pizze vegetariane?', 'Sì, nel menu le trovi con il filtro “Vegetariane”: tra le altre Vegetariana, Luna, Estiva, Parmigiana e Verona.'),
            ('Avete un’offerta per chi ordina da solo?', 'Sì, il menu combo Tutto per Me: 1 pizza a scelta, patatine e 1 lattina al prezzo della pizza + 3,99 €.'),
        ],
    ),
    dict(
        slug='borgo-roma', zona='Borgo Roma', costo='da 2,50 a 3,00 €', minimo='15 €', floats=('ponny', '4-formaggi'), gfimg='fiocco',
        desc='Pizza a domicilio a Borgo Roma, Verona: consegna da 2,50 a 3,00 € a seconda della via, ordine minimo 15 €. Prenota dalle 17:00, pizze dalle 18:30.',
        titolo='Anche a Borgo Roma',
        lead='Borgo Roma è una zona ampia, a meno di tre chilometri in linea d’aria dalla pizzeria: la consegna costa da 2,50 a 3,00 € a seconda della via, con un ordine minimo di 15 €.',
        ritiro='Il ritiro in Via Albere 117 non ha costi di consegna: ordini, scegli l’orario e passi a prenderla.',
        pizze_titolo='Gusti decisi',
        pizze_intro='Speck, salame piccante, gorgonzola e gli sfilacci di cavallo della tradizione veneta.',
        pizze=['ponny', 'appetitosa', 'boscaiola', 'contadina', 'bonta', 'saporita'],
        extra=None,
        faq=[
            ('Perché la consegna a Borgo Roma costa da 2,50 a 3,00 €?', 'Borgo Roma è grande e il costo cambia in base alla via. Inserisci l’indirizzo nell’app per la conferma, oppure chiamaci allo 045 862 2340 dalle 17:00.'),
            ('Qual è l’ordine minimo?', '15 €. Per esempio, due Margherite (7,00 € l’una) e una Coca-Cola da 1,5 L (4,50 €) fanno 18,50 €.'),
            ('Posso ritirare in pizzeria?', 'Certo: ritiri in Via Albere 117, Verona, all’orario che scegli nell’app o che concordi al telefono. Il ritiro non ha costi di consegna.'),
        ],
    ),
]


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def plain(t):
    return re.sub(r'<[^>]+>', '', t)


def cut(name, cls, lazy):
    extra = ' loading="lazy" decoding="async"' if lazy else ''
    return (f'<img class="{cls}" src="../assets/img/cut/{name}.webp" srcset="../assets/img/cut/{name}-300.webp 300w, ../assets/img/cut/{name}.webp 600w" '
            f'sizes="(max-width: 900px) 170px, 28vw" alt="" width="600" height="600"{extra}>')


def main():
    tpl = (ROOT / 'consegna/index.html').read_text(encoding='utf-8')
    menu = (ROOT / 'menu/index.html').read_text(encoding='utf-8')
    head = tpl[:tpl.index('  <script type="application/ld+json">')]
    top = tpl[tpl.index('</head>'):tpl.index('  <main id="main" tabindex="-1">')]
    top = top.replace(' aria-current="page"', '')
    foot = tpl[tpl.index('  </main>'):]
    sec = lambda start, end: tpl[tpl.index(start):tpl.index(end, tpl.index(start)) + len(end)]
    orari = sec('            <p class="orari-note">', '</p>\n            <p style')[:-len('\n            <p style')]
    cta = sec('    <section class="cta-final">', '    </section>\n')

    def dish(i):
        m = re.search(r'          <li class="dish[^"]*" id="' + re.escape(i) + r'".*?</li>\n', menu, re.S)
        assert m, i
        return m.group(0).replace(f' id="{i}"', '').replace('<h3>', '<h3><a href="../menu/#' + i + '">', 1).replace('</h3>', '</a></h3>', 1)

    for q in Q:
        z, path = q['zona'], f'pizza-a-domicilio-{q["slug"]}-verona'
        az = q.get('a', 'a ' + q['zona'])
        url = f'{SITE}/{path}/'
        title = f'Pizza a domicilio {az}, Verona | Punto Pizza'
        h = head
        h = re.sub(r'<title>[^<]*</title>', f'<title>{esc(title)}</title>', h)
        h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(q["desc"])}">', h)
        h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', h)
        h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(q["desc"])}">', h)
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Consegna e ritiro', 'item': SITE + '/consegna/'},
                {'@type': 'ListItem', 'position': 3, 'name': f'Pizza a domicilio {az}', 'item': url}]},
            {'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': fq, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(fa)}} for fq, fa in q['faq']]},
        ]}
        ld_html = '  <script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=2) + '\n  </script>\n'
        f = foot.replace(f'<a href="../{path}/">', f'<a href="../{path}/" aria-current="page">')
        extra = ''
        if q['extra']:
            extra = (f'        <div class="combo-note rv"><svg aria-hidden="true" focusable="false"><use href="#i-gift"/></svg>'
                     f'<p><strong>{q["extra"][0]}</strong> {q["extra"][1]} <a href="../menu/#combo">Menu Combo</a></p></div>\n')
        faq = ''.join(f'        <details>\n          <summary>{fq}</summary>\n          <div><p>{fa}</p></div>\n        </details>\n' for fq, fa in q['faq'])
        body = f'''  <main id="main" tabindex="-1">
    <section class="page-hero on-dark">
      <div class="float a" data-speed=".12" data-spin=".06" aria-hidden="true">{cut(q['floats'][0], 'pop-in', False)[:-1] + ' fetchpriority="high">'}</div>
      <div class="float b" data-speed="-.1" data-spin="-.05" aria-hidden="true">{cut(q['floats'][1], 'pop-in', False)}</div>
      <div class="wrap">
        <ol class="crumbs">
          <li><a href="../">Home</a></li>
          <li><a href="../consegna/">Consegna e ritiro</a></li>
          <li aria-current="page">{z}</li>
        </ol>
        <h1 class="eyebrow">Pizza a domicilio {az}, Verona</h1>
        <p class="display h-xl page-title">{q['titolo']}<span class="punto" aria-hidden="true"></span></p>
        <p class="lead rv">{q['lead']}</p>
        <div class="actions rv" style="--d:.08s">
          <a class="btn btn-rosso" href="{ORDER}" target="_blank" rel="noopener">Ordina ora <span class="promo-tag">−5&nbsp;€ sul primo ordine</span></a>
          <a class="btn btn-glass" href="#info">Costi e orari</a>
        </div>
      </div>
    </section>

    <section class="sec sec-carta" id="info" tabindex="-1">
      <div class="wrap">
        <div class="sec-head center">
          <p class="eyebrow">Consegna {az}</p>
          <h2 class="display h-lg" data-split>Costi e orari<span class="punto" aria-hidden="true"></span></h2>
        </div>
        <div class="info-grid">
          <div class="card-l rv">
            <h3><svg aria-hidden="true" focusable="false"><use href="#i-scooter"/></svg>Consegna</h3>
            <dl class="fee">
              <div><dt>Costo di consegna</dt><dd>{q['costo']}</dd></div>
              <div><dt>Ordine minimo</dt><dd>{q['minimo']}</dd></div>
            </dl>
            <p class="zone-note">Alcune vie al confine tra due zone possono non essere servite: inserisci l’indirizzo nell’app per la conferma.</p>
            <a class="link-arrow" href="../consegna/#zona">Tutte le zone<svg class="arrow" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg></a>
          </div>
          <div class="card-l rv" style="--d:.08s">
            <h3><svg aria-hidden="true" focusable="false"><use href="#i-clock"/></svg>Orari</h3>
{orari}
          </div>
          <div class="card-l rv" style="--d:.16s">
            <h3><svg aria-hidden="true" focusable="false"><use href="#i-bag"/></svg>Ritiro in pizzeria</h3>
            <p><strong>Via Albere 117</strong><br>37137 Verona (VR)</p>
            <p>{q['ritiro']}</p>
            <a class="link-arrow" href="{MAPS}" target="_blank" rel="noopener">Indicazioni stradali<svg class="arrow" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg></a>
          </div>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="wrap">
        <div class="sec-head center">
          <p class="eyebrow">Da provare</p>
          <h2 class="display h-lg" data-split>{q['pizze_titolo']}<span class="punto" aria-hidden="true"></span></h2>
          <p class="lead sec-sub rv">{q['pizze_intro']}</p>
        </div>
        <ul class="dishes">
{''.join(dish(i) for i in q['pizze'])}        </ul>
{extra}        <p class="center-link rv"><a class="btn btn-ink" href="../menu/">Tutto il menu <svg class="arrow" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg></a></p>
      </div>
    </section>

    <section class="sec sec-bianco">
      <div class="wrap gf-band">
        <div>
          <svg class="gf-mark rv-pop" aria-hidden="true" focusable="false"><use href="#i-gf"/></svg>
          <p class="eyebrow rv">Senza glutine</p>
          <h2 class="display h-lg" data-split>Senza glutine anche {az}<span class="punto" aria-hidden="true"></span></h2>
          <ul class="gf-facts">
            <li class="rv"><svg aria-hidden="true" focusable="false"><use href="#i-check"/></svg><span><strong>Un laboratorio dedicato</strong>Le pizze senza glutine nascono in uno spazio separato dal resto della cucina.</span></li>
            <li class="rv" style="--d:.06s"><svg aria-hidden="true" focusable="false"><use href="#i-check"/></svg><span><strong>Scegli l’impasto nell’app</strong>Impasto senza glutine +3,00 €, solo per la pizza normale (non doppia pasta, non per le baby). Te la portiamo a casa come tutte le altre.</span></li>
          </ul>
          <div class="aic-chip rv">
            <img src="../assets/img/aic.svg" width="1263" height="298" alt="AIC Associazione Italiana Celiachia · Alimentazione Fuori Casa" loading="lazy" decoding="async">
            <p>Aderiamo al programma <strong>AFC (Alimentazione Fuori Casa)</strong> dell’Associazione Italiana Celiachia</p>
          </div>
          <a class="btn btn-ink rv" href="../senza-glutine/">Come lo prepariamo <svg class="arrow" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg></a>
        </div>
        <div class="gf-visual">
          <div class="float" data-speed=".06" aria-hidden="true">{cut(q['gfimg'], 'rv-pop', True)}</div>
        </div>
      </div>
    </section>

    <section class="sec sec-carta">
      <div class="wrap">
        <div class="sec-head center">
          <p class="eyebrow">Domande frequenti</p>
          <h2 class="display h-lg" data-split>Consegna {az}<span class="punto" aria-hidden="true"></span></h2>
        </div>
        <div class="faq">
{faq}        </div>
      </div>
    </section>

{cta}'''
        out = h + ld_html + top + body + f
        d = ROOT / path
        d.mkdir(exist_ok=True)
        (d / 'index.html').write_text(out, encoding='utf-8')
        print('ok', path)


main()
