// English / Norwegian (bokmål) for every page. Load it in <head>, without
// defer, so the right language is there from the first paint.
//
//   Short texts:   <button data-nb="Angre">Undo</button>
//                  also data-nb-title, data-nb-aria-label, data-nb-placeholder
//   Longer texts:  <p lang="en">…</p><p lang="nb">…</p>  (the page's CSS hides one)
//   In scripts:    T("Undo", "Angre")
//   The link:      <a data-lang-switch href="?lang=nb">Norsk</a>
//
// Each page calls applyLang() at the end of <body>, before its own script.
// The choice is kept in this browser; ?lang=nb or ?lang=en in a link sets it.
const LANG = (() => {
  const KEY = "pov-sword-lang", url = new URL(location.href);
  const valid = l => l === "nb" || l === "en" ? l : null;
  const asked = valid(url.searchParams.get("lang"));
  let saved = null;
  try {
    if (asked) {
      localStorage.setItem(KEY, asked);
      url.searchParams.delete("lang");
      history.replaceState(null, "", url);
    }
    saved = valid(localStorage.getItem(KEY));
  } catch (e) {}
  return asked || saved || "en";
})();
document.documentElement.lang = LANG;

const T = (en, nb) => LANG === "nb" ? nb : en;
// 1.4 -> "1.4" or "1,4"
const decimal = (n, digits) => T(n.toFixed(digits), n.toFixed(digits).replace(".", ","));

function applyLang() {
  document.querySelectorAll("[data-lang-switch]").forEach(a => {
    const q = new URLSearchParams(location.search);
    q.set("lang", T("nb", "en"));
    a.href = "?" + q;
    a.textContent = T("Norsk", "English");
    a.hreflang = T("nb", "en");
  });
  if (LANG !== "nb") return;
  document.querySelectorAll("[data-nb]").forEach(e => { e.innerHTML = e.dataset.nb; });
  for (const attr of ["title", "aria-label", "placeholder"]) {
    document.querySelectorAll(`[data-nb-${attr}]`).forEach(e => e.setAttribute(attr, e.getAttribute("data-nb-" + attr)));
  }
}
