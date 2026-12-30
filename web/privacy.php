<?php
// Privacy notice for the gallery. Contact details and retention come from config.php.
require __DIR__ . '/lib.php';

$name   = trim((string)cfg('privacy_name'));
$email  = trim((string)cfg('privacy_email'));
$days   = (int)cfg('retention_days');
$months = max(1, (int)round($days / 30.4));
$keep   = $months >= 2 ? "about $months months" : "$days days";
$keepNb = $months >= 2 ? "omtrent $months måneder" : "$days dager";
// Both languages are on the page; lang.js picks one. Change them together.
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-nb="Personvern · Lasersword editor">Privacy · Lasersword editor</title>
<script src="lang.js"></script>
<style>
@font-face {
  font-family: "Jost"; font-style: normal; font-weight: 400 700; font-display: swap;
  src: url(fonts/jost.woff2) format("woff2");
}
:root {
  color-scheme: dark;
  --bg: #0b0707; --panel: #160d0d; --text: #f5e6e6; --muted: #a07f7f; --line: #3a1a1a; --accent: #e0242c;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.55 Futura, "Futura PT", "Jost", system-ui, sans-serif; }
main { max-width: 720px; margin: 0 auto; padding: 32px 16px 56px; }
h1 { font-size: 2rem; margin: 0 0 4px; }
h2 { font-size: 1.15rem; margin: 28px 0 6px; }
p, li { color: var(--text); }
ul { padding-left: 1.2em; }
li { margin: 4px 0; }
a { color: var(--accent); }
.muted { color: var(--muted); }
.todo { border: 1px solid var(--accent); background: var(--panel); border-radius: 8px; padding: 10px 14px; }
code { font-size: 0.9em; }
.top { display: flex; justify-content: space-between; gap: 16px; }
:root[lang="nb"] [lang="en"], :root[lang="en"] [lang="nb"] { display: none; }
</style>
</head>
<body>
<main>
  <p class="top"><a href="index.html" data-nb="← Tilbake til editoren">← Back to the editor</a> <a data-lang-switch href="?lang=nb">Norsk</a></p>
  <div lang="en">
  <h1>Privacy</h1>
  <p class="muted">What this gallery stores, why, and for how long.</p>

  <?php if ($name === '' || $email === ''): ?>
    <p class="todo">This notice isn't finished: the person responsible and a contact email still need to be filled in.</p>
  <?php endif; ?>

  <h2>Who is responsible</h2>
  <p>
    This gallery is run by <?= $name !== '' ? h($name) : '<em>(not filled in yet)</em>' ?>.
    Contact: <?= $email !== '' ? '<a href="mailto:' . h($email) . '">' . h($email) . '</a>' : '<em>(not filled in yet)</em>' ?>.
  </p>

  <h2>If you only look around</h2>
  <p>
    Drawing, using the swing preview, browsing the gallery and copying code store nothing
    about you on this site, and set no cookies. There are no ads, analytics or trackers,
    and the fonts are served from this site rather than from Google or anyone else.
  </p>
  <p>
    Like any website, the web host (one.com) keeps ordinary server logs, including
    IP addresses, for a short time for security and operations. They do this on our behalf
    under a data processing agreement.
  </p>

  <h2>If you submit a drawing</h2>
  <ul>
    <li><strong>Your drawing, its title and your nickname</strong> (if you give one) are shown
      publicly in the gallery. Please use a nickname, not your full name.</li>
    <li><strong>A cookie</strong> called <code>povsword_id</code> holding a random number is set in
      your browser. It lets the site recognise your drawings so you can replace or delete them,
      and limits how many uploads one browser can make. It is only set when you submit, it is
      strictly necessary for that, and it expires after <?= h($keep) ?>.</li>
    <li><strong>Scrambled (hashed) copies</strong> of that random number and of your IP address
      are stored with your drawing, to enforce the limits and stop abuse. Your IP address itself
      is never stored by the gallery.</li>
  </ul>

  <h2>Why</h2>
  <p>
    Your drawing and nickname are published because you chose to submit them (consent; you
    can take it back at any time by deleting the drawing). The cookie and hashed identifiers
    are kept to run the upload limits and prevent misuse of the gallery (legitimate interest).
  </p>

  <h2>How long</h2>
  <p>
    After <?= h($keep) ?> the hashed browser number and IP address are deleted from each drawing,
    so it can no longer be linked to anyone. The drawing, title and nickname stay in the gallery
    until you delete them or the organiser takes the gallery down.
  </p>

  <h2>Your rights</h2>
  <ul>
    <li><strong>Delete your drawings yourself:</strong> under “Your drawings” in the editor, in the
      same browser you submitted from.</li>
    <li>Otherwise, email us with the drawing’s title or number and we’ll delete it. You can also ask
      what we have stored, have it corrected, or object to its use.</li>
    <li>You can complain to the Norwegian Data Protection Authority,
      <a href="https://www.datatilsynet.no/" rel="noopener">Datatilsynet</a>.</li>
  </ul>
  </div>

  <div lang="nb">
  <h1>Personvern</h1>
  <p class="muted">Hva dette galleriet lagrer, hvorfor, og hvor lenge.</p>

  <?php if ($name === '' || $email === ''): ?>
    <p class="todo">Denne erklæringen er ikke ferdig: den ansvarlige og en e-postadresse for kontakt må fortsatt fylles inn.</p>
  <?php endif; ?>

  <h2>Hvem er ansvarlig</h2>
  <p>
    Dette galleriet drives av <?= $name !== '' ? h($name) : '<em>(ikke fylt inn ennå)</em>' ?>.
    Kontakt: <?= $email !== '' ? '<a href="mailto:' . h($email) . '">' . h($email) . '</a>' : '<em>(ikke fylt inn ennå)</em>' ?>.
  </p>

  <h2>Hvis du bare ser deg rundt</h2>
  <p>
    Å tegne, bruke prøvesvingen, bla i galleriet og kopiere kode lagrer ingenting om deg
    på dette nettstedet, og setter ingen informasjonskapsler. Her er det ingen reklame, analyse eller
    sporing, og skriftene hentes fra dette nettstedet, ikke fra Google eller noen andre.
  </p>
  <p>
    Som for alle nettsteder fører webhotellet (one.com) vanlige serverlogger, som inkluderer
    IP-adresser, i en kort periode av hensyn til sikkerhet og drift. Det gjør de på våre vegne,
    under en databehandleravtale.
  </p>

  <h2>Hvis du sender inn en tegning</h2>
  <ul>
    <li><strong>Tegningen, tittelen og kallenavnet ditt</strong> (hvis du oppgir et) vises
      offentlig i galleriet. Bruk et kallenavn, ikke fullt navn.</li>
    <li><strong>En informasjonskapsel</strong> kalt <code>povsword_id</code> med et tilfeldig tall lagres i
      nettleseren din. Den lar nettstedet kjenne igjen tegningene dine, så du kan bytte dem ut eller slette dem,
      og begrenser hvor mange opplastinger én nettleser kan gjøre. Den settes bare når du sender inn, er
      strengt nødvendig for det, og utløper etter <?= h($keepNb) ?>.</li>
    <li><strong>Omkodede (hashede) kopier</strong> av det tilfeldige tallet og av IP-adressen din
      lagres sammen med tegningen, for å håndheve grensene og stoppe misbruk. Selve IP-adressen
      lagres aldri av galleriet.</li>
  </ul>

  <h2>Hvorfor</h2>
  <p>
    Tegningen og kallenavnet publiseres fordi du valgte å sende dem inn (samtykke; du kan når som
    helst trekke det tilbake ved å slette tegningen). Informasjonskapselen og de hashede verdiene
    brukes til å håndheve opplastingsgrensene og hindre misbruk av galleriet (berettiget interesse).
  </p>

  <h2>Hvor lenge</h2>
  <p>
    Etter <?= h($keepNb) ?> slettes det hashede nettlesertallet og den hashede IP-adressen fra hver tegning,
    så den ikke lenger kan knyttes til noen. Tegningen, tittelen og kallenavnet blir i galleriet
    til du sletter dem eller arrangøren tar ned galleriet.
  </p>

  <h2>Rettighetene dine</h2>
  <ul>
    <li><strong>Slett tegningene dine selv:</strong> under «Dine tegninger» i editoren, i den samme
      nettleseren som du sendte inn fra.</li>
    <li>Ellers kan du sende oss en e-post med tegningens tittel eller nummer, så sletter vi den. Du kan også
      spørre hva vi har lagret, få det rettet eller protestere mot bruken.</li>
    <li>Du kan klage til
      <a href="https://www.datatilsynet.no/" rel="noopener">Datatilsynet</a>.</li>
  </ul>
  </div>
</main>
<script>applyLang();</script>
</body>
</html>
