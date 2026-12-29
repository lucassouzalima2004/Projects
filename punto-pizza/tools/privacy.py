#!/usr/bin/env python3
"""Gera privacy/index.html com o mesmo cabeçalho e rodapé do site (molde: consegna/index.html).
Mudou o texto? Edite aqui, troque DATA e rode: python3 tools/privacy.py
Texto aprovado pelo Carlos em 23/12/2026."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = '29 dicembre 2026'
MAIL = '<a href="mailto:carlospuntopizza@gmail.com">carlospuntopizza@gmail.com</a>'
TEL = '<a href="tel:+390458622340">045 862 2340</a>'
TITLE = 'Informativa sulla privacy | Punto Pizza Verona'
DESC = 'Come Punto Pizza Verona tratta i dati: sito senza cookie, statistiche anonime, ordini al telefono e tramite app, mappa di Google e i tuoi diritti.'


def ext(url, testo):
    return f'<a href="{url}" target="_blank" rel="noopener">{testo}</a>'


TESTO = f'''        <h2>1. Titolare del trattamento</h2>
        <p>Punto Pizza di De Araujo Carlos Cesar, Via Albere 117, 37137 Verona (VR), P.IVA 04292570233. Per qualsiasi richiesta sulla privacy: {MAIL} · telefono {TEL}.</p>

        <h2>2. Cosa fa questo sito</h2>
        <p>Il sito presenta la pizzeria, il menu, le zone di consegna e i contatti. <strong>Non ci sono moduli</strong>, non si crea un account e <strong>non si ordina sul sito</strong>: gli ordini si fanno al telefono o tramite l’app Punto Pizza, che è un servizio separato con la propria informativa.</p>

        <h2>3. Cookie e statistiche</h2>
        <p>Il sito <strong>non usa cookie</strong>, né tecnici né di profilazione, e non usa strumenti di pubblicità o di tracciamento (per esempio Google Analytics o il pixel di Meta). Non salva nulla sul tuo dispositivo. Per questo non viene mostrato alcun banner dei cookie.</p>
        <p>Per sapere quante persone visitano il sito usiamo <strong>Cloudflare Web Analytics</strong>, che conta le visite in forma aggregata (pagine viste, paese, tipo di dispositivo e browser, tempi di caricamento) <strong>senza cookie</strong> e senza creare un profilo di chi naviga. Base giuridica: legittimo interesse del titolare a capire come viene usato il sito (art. 6, par. 1, lett. f GDPR). Il fornitore è Cloudflare, Inc. (vedi punto 4).</p>
        <p>L’unica eccezione è la mappa di Google descritta al punto 5, che si carica solo se la chiedi tu.</p>

        <h2>4. Dati di navigazione (hosting)</h2>
        <p>Il sito è ospitato da <strong>Cloudflare, Inc.</strong>, che lo distribuisce attraverso la propria rete. Come ogni server web, per far funzionare e proteggere il sito (per esempio da attacchi informatici) Cloudflare tratta in modo automatico alcuni dati tecnici della richiesta: indirizzo IP, data e ora, pagina richiesta, tipo di browser e di dispositivo.</p>
        <ul>
          <li><strong>Finalità:</strong> mostrare il sito e garantirne la sicurezza.</li>
          <li><strong>Base giuridica:</strong> legittimo interesse del titolare al funzionamento sicuro del sito (art. 6, par. 1, lett. f GDPR).</li>
          <li><strong>Conservazione:</strong> per il tempo strettamente necessario a queste finalità, secondo le politiche di Cloudflare.</li>
          <li><strong>Responsabile del trattamento:</strong> Cloudflare, Inc. Alcuni dati possono essere trattati fuori dall’Unione europea (anche negli Stati Uniti), con le garanzie previste dal GDPR (EU-U.S. Data Privacy Framework e/o clausole contrattuali standard). Informativa: {ext('https://www.cloudflare.com/privacypolicy/', 'cloudflare.com/privacypolicy')}</li>
        </ul>
        <p>Noi non usiamo questi dati per identificarti né per fini commerciali.</p>

        <h2>5. Mappa di Google (pagina Contatti)</h2>
        <p>Nella pagina <a href="../contatti/">Contatti</a> la mappa di Google Maps <strong>non si carica da sola</strong>: compare solo se tocchi “Mostra la mappa”. Da quel momento la mappa è fornita da Google Ireland Ltd, che può raccogliere il tuo indirizzo IP e usare propri cookie secondo la sua informativa ({ext('https://policies.google.com/privacy?hl=it', 'policies.google.com/privacy')}). Se non apri la mappa, a Google non arriva nulla.</p>

        <h2>6. Link ad altri servizi</h2>
        <p>Il sito contiene link a servizi esterni, che hanno le proprie informative e che trattano i tuoi dati solo se li apri:</p>
        <dl class="servizi">
          <div><dt>App Punto Pizza (url.velocissimo.app, App Store, Google Play)</dt><dd>Ordini e prenotazioni. L’app è realizzata su piattaforma Velocissimo (Webapp S.r.l.). Per i dati dell’ordine vale l’informativa dell’app: {ext('https://url.velocissimo.app/privacy-policy/157/', 'url.velocissimo.app/privacy-policy/157')}</dd></div>
          <div><dt>Google Maps (“Indicazioni stradali”, recensioni)</dt><dd>Percorso fino alla pizzeria e recensioni</dd></div>
          <div><dt>Instagram e Facebook</dt><dd>Le nostre pagine social</dd></div>
        </dl>

        <h2>7. Ordini al telefono</h2>
        <p>Se ordini per telefono usiamo nome, numero, indirizzo e contenuto dell’ordine per prepararlo e consegnarlo (art. 6, par. 1, lett. b GDPR) e per gli obblighi fiscali e contabili (art. 6, par. 1, lett. c GDPR). Senza questi dati non possiamo gestire l’ordine. I dati possono essere trattati dal nostro personale, da chi effettua le consegne per nostro conto e dai fornitori del gestionale degli ordini. Li conserviamo per il tempo necessario a gestire l’ordine e per i termini previsti dalla legge. Se ci comunichi un’allergia o la celiachia, usiamo l’informazione solo per preparare il tuo ordine in sicurezza.</p>

        <h2>8. I tuoi diritti</h2>
        <p>Puoi chiedere in qualsiasi momento di accedere ai tuoi dati, correggerli, cancellarli, limitarne il trattamento, opporti al trattamento e ottenere la portabilità (artt. 15–22 GDPR), scrivendo a {MAIL}. Hai anche il diritto di presentare reclamo al Garante per la protezione dei dati personali ({ext('https://www.garanteprivacy.it', 'garanteprivacy.it')}). Non prendiamo decisioni basate solo su trattamenti automatizzati.</p>

        <h2>9. Modifiche</h2>
        <p>Se il sito cambia (per esempio se in futuro aggiungiamo un modulo di contatto o altri strumenti), aggiorneremo questa informativa e la data in alto.</p>
'''


def main():
    tpl = (ROOT / 'consegna/index.html').read_text(encoding='utf-8')
    head = tpl[:tpl.index('  <script type="application/ld+json">')]
    head = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE}</title>', head)
    for a in ('name="description"', 'property="og:description"'):
        head = re.sub(rf'<meta {a} content="[^"]*">', f'<meta {a} content="{DESC}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{TITLE}">', head)
    top = tpl[tpl.index('</head>'):tpl.index('  <main id="main" tabindex="-1">')].replace(' aria-current="page"', '')
    foot = tpl[tpl.index('  </main>'):].replace('<a href="../privacy/">', '<a href="../privacy/" aria-current="page">')
    body = f'''  <main id="main" tabindex="-1">
    <section class="page-hero on-dark legal-hero">
      <div class="wrap">
        <ol class="crumbs">
          <li><a href="../">Home</a></li>
          <li aria-current="page">Privacy</li>
        </ol>
        <h1 class="display h-lg page-title">Informativa sulla privacy<span class="punto" aria-hidden="true"></span></h1>
        <p class="lead">Sito web puntopizzaverona.it · ultimo aggiornamento: {DATA}</p>
      </div>
    </section>

    <section class="sec">
      <div class="wrap legal">
{TESTO}      </div>
    </section>
'''
    (ROOT / 'privacy').mkdir(exist_ok=True)
    (ROOT / 'privacy/index.html').write_text(head + top + body + foot, encoding='utf-8')
    print('ok privacy/')


if __name__ == '__main__':
    main()
