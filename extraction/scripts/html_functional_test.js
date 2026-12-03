// Functional test of tour-guide-corrected.html under jsdom (no browser available in sandbox).
const { JSDOM } = require("jsdom");
const fs = require("fs");
const path = process.argv[2];
const html = fs.readFileSync(path, "utf8");
const dom = new JSDOM(html, { runScripts: "dangerously", pretendToBeVisual: true });
const { window } = dom;
const { document } = window;
let failures = 0;
function check(name, cond, detail = "") {
  const ok = !!cond;
  if (!ok) failures++;
  console.log((ok ? "PASS" : "FAIL") + " - " + name + (detail ? " :: " + detail : ""));
}
const $ = (id) => document.getElementById(id);
const visibleCountries = () => [...document.querySelectorAll("#dir .country")].filter((c) => !c.hidden).length;
function fire(el, type) { el.dispatchEvent(new window.Event(type, { bubbles: true })); }
function setSearch(v) { $("q").value = v; fire($("q"), "input"); }
function setSelect(id, v) { $(id).value = v; fire($(id), "change"); }
function clearAll() { $("clear").click(); }

// 1. rendering
check("stats bar shows 151 country guides", $("stats").textContent.includes("151 country guides"), $("stats").textContent);
check("stats bar shows 1,349 archives", $("stats").textContent.includes("1,349 destination archives"));
check("151 country blocks rendered", document.querySelectorAll("#dir .country").length === 151, String(document.querySelectorAll("#dir .country").length));
check("1198 destination list items rendered", document.querySelectorAll("#dir .country li").length === 1198, String(document.querySelectorAll("#dir .country li").length));
check("6 continent <details> rendered", document.querySelectorAll("details.continent").length === 6);
check("24 region headings rendered", document.querySelectorAll("#dir .region").length === 24, String(document.querySelectorAll("#dir .region").length));
check("41 unfiled articles listed", document.querySelectorAll("#unfiled-list li").length === 41, String(document.querySelectorAll("#unfiled-list li").length));
check("8 subject hubs listed", document.querySelectorAll("#hub-list a").length === 13, String(document.querySelectorAll("#hub-list a").length) + " (8 hubs + 5 policy/info pages)");
check("all directory links are https traveltourcare.com", [...document.querySelectorAll("#dir a[href]")].every((a) => a.href.startsWith("https://traveltourcare.com/")));
const dirLinks = new Set([...document.querySelectorAll("#dir a[href]")].map((a) => a.href));
check("directory contains 1349 distinct archive URLs (+ alias archives)", dirLinks.size >= 1349, String(dirLinks.size));
check("initial count line", $("count").textContent.includes("Showing 151 of 151 country guides"), $("count").textContent);
check("empty state hidden initially", $("empty").style.display === "none");

// 2. search
setSearch("lusaka");
check("search 'lusaka' -> Zambia only", visibleCountries() === 1 && !$("dir").querySelector('[data-country="Zambia"]').hidden, $("count").textContent);
setSearch("western europe");
check("search 'western europe' -> countries in that region only", [...document.querySelectorAll("#dir .country")].filter((c) => !c.hidden).every((c) => c.dataset.region === "Western Europe") && visibleCountries() === 8, $("count").textContent);
setSearch("zzzzqq");
check("search with no match shows empty state", visibleCountries() === 0 && $("empty").style.display === "block", $("count").textContent);
clearAll();
check("clear restores 151", visibleCountries() === 151 && $("q").value === "");

// 3. filters
setSelect("region", "Caribbean");
check("region filter Caribbean -> 6 countries", visibleCountries() === 6, $("count").textContent);
clearAll();
setSelect("continent", "Oceania");
check("continent filter Oceania -> 5 countries", visibleCountries() === 5, $("count").textContent);
setSearch("samoa");
check("continent + search -> Samoa only", visibleCountries() === 1, $("count").textContent);
clearAll();
check("clear after combined filters restores 151", visibleCountries() === 151);

// 4. collapse / expand
$("collapse").click();
check("collapse all closes every continent", [...document.querySelectorAll("details.continent")].every((d) => !d.open));
$("expand").click();
check("expand all opens every continent", [...document.querySelectorAll("details.continent")].every((d) => d.open));

// 5. content spot checks
const japan = $("dir").querySelector('[data-country="Japan"]');
check("Japan shows 25 articles (incl. city-only posts and the tokyo-2 merge)", japan && japan.querySelector(".meta").textContent.startsWith("25 articles"), japan && japan.querySelector(".meta").textContent);
const zambia = $("dir").querySelector('[data-country="Zambia"]');
check("Zambia lists Lusaka -> /zambia/lusaka-zambia/", zambia && zambia.querySelector('a[href="https://traveltourcare.com/zambia/lusaka-zambia/"]') !== null);
const spain = $("dir").querySelector('[data-country="Spain"]');
check("Spain shows Trinidad and Tobago with a flag", spain && [...spain.querySelectorAll("li")].some((li) => li.textContent.includes("Trinidad and Tobago") && li.querySelector(".flag")));
check("Bosnia and Herzegovina links /bosnia/ and shows alias /bosnia-and-herzegovina/", (() => { const b = $("dir").querySelector('[data-country="Bosnia and Herzegovina"]'); return b && b.querySelector('h4 a').href === "https://traveltourcare.com/bosnia/" && b.innerHTML.includes("/bosnia-and-herzegovina/"); })());
check("Papua New Guinea omitted (0 articles)", !$("dir").querySelector('[data-country="Papua New Guinea"]'));
check("Georgia present (absent on live page)", !!$("dir").querySelector('[data-country="Georgia"]'));
check("corrections table has 11 rows", document.querySelectorAll("#corrections tbody tr").length === 11);
check("no external script/style/link tags", document.querySelectorAll("script[src], link[rel=stylesheet], img[src^=http]").length === 0);

// 6. accessibility basics
check("search input has a label", $("q").closest("label") !== null);
check("result count is aria-live", $("count").getAttribute("aria-live") === "polite");
check("all headings have ids / landmarks present", !!document.querySelector("header") && !!document.querySelector("main") && document.querySelectorAll("section[aria-labelledby]").length >= 6);

console.log(failures ? `\n${failures} check(s) FAILED` : "\nALL CHECKS PASSED");
process.exit(failures ? 1 : 0);
