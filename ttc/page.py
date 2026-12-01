import json
A = json.load(open('ttc/assets.json'))
D,Q,H = A["DIRECTORY"], A["QUICKNAV"], A["HUBS"]
NC,NCI,A_R,A_C = A["n_countries"], A["n_cities"], A["n_regions"], A["n_cont"]

HERO = """
<div class="ttc-hero">
  <div class="ttc-inner">
    <p class="ttc-eyebrow">Safe travel &middot; Destination intelligence &middot; Responsible journeys</p>
    <h1 class="ttc-h1">Explore the World. Understand Every Destination.</h1>
    <p class="ttc-hero-lede">A single, crawlable index to every country and destination archive published on TravelTourCare &mdash; organised by continent, region and country, and linked only to pages that exist. Find the place, then read it properly before you go.</p>
    <ul class="ttc-stats">
      <li><b>%(C)s</b> continents</li>
      <li><b>%(R)s</b> regions</li>
      <li><b>%(N)s</b> country guides</li>
      <li><b>%(CI)s</b> destination archives</li>
    </ul>
  </div>
</div>
""" % {"C":A_C,"R":A_R,"N":NC,"CI":f"{NCI:,}"}

QUICK = """
<section class="ttc-sec ttc-tint" id="ttc-quick" aria-labelledby="ttc-quick-h">
  <div class="ttc-inner">
    <h2 class="ttc-h2" id="ttc-quick-h">Start with a continent</h2>
    <p class="ttc-sec-note">Every continent below has verified coverage on this site. Six continents are represented in the destination archive; Antarctica is not, and is therefore not listed rather than shown as an empty shell.</p>
    <nav class="ttc-chips" aria-label="Continents">
%(Q)s
    </nav>
  </div>
</section>
""" % {"Q":Q}

SEARCH = """
<section class="ttc-sec" id="ttc-find" aria-labelledby="ttc-find-h">
  <div class="ttc-inner">
    <h2 class="ttc-h2" id="ttc-find-h">Find a destination</h2>
    <p class="ttc-sec-note">Search matches part of a country, region or continent name and updates as you type. Filters the directory below; nothing on this page is loaded from elsewhere.</p>
    <div class="ttc-tools">
      <div class="ttc-field">
        <div class="ttc-grow">
          <label class="ttc-lab" for="ttc-q">Search countries</label>
          <input class="ttc-input" id="ttc-q" type="search" placeholder="Try &ldquo;Japan&rdquo;, &ldquo;Africa&rdquo;, &ldquo;Andalusia&rdquo;&hellip;" autocomplete="off" inputmode="search">
        </div>
        <div class="ttc-grow">
          <label class="ttc-lab" for="ttc-sel">Filter by region</label>
          <select class="ttc-select" id="ttc-sel"><option value="">All regions</option></select>
        </div>
        <button class="ttc-btn" id="ttc-clear" type="button">Clear</button>
      </div>
      <p class="ttc-count" id="ttc-count" role="status" aria-live="polite">Showing <b>%(N)s</b> of <b>%(N)s</b> country guides &middot; <b>%(CI)s</b> destination archives</p>
    </div>
    <div class="ttc-empty" id="ttc-empty">
      <h3>No country matches that search</h3>
      <p>Try a shorter fragment of the name, choose a different region, or use <b>Clear</b> to restore the full directory.</p>
    </div>
    <noscript><p class="ttc-sec-note"><strong>Search needs JavaScript.</strong> The full directory below is plain links and works without it &mdash; expand any continent to browse.</p></noscript>
  </div>
</section>
""" % {"N":NC,"CI":f"{NCI:,}"}

SUBJECT = """
<section class="ttc-sec ttc-tint" id="ttc-subject" aria-labelledby="ttc-subject-h">
  <div class="ttc-inner">
    <h2 class="ttc-h2" id="ttc-subject-h">Understand before you arrive</h2>
    <p class="ttc-sec-note">Destination pages tell you what a place is. These hubs tell you how to read it &mdash; climate and season, transport, etiquette, health and conservation. Each links to an existing TravelTourCare hub page.</p>
    <ul class="ttc-hub-list">
%(H)s
    </ul>
  </div>
</section>
""" % {"H":H}

RESEARCH = """
<section class="ttc-sec" id="ttc-research" aria-labelledby="ttc-research-h">
  <div class="ttc-inner">
    <h2 class="ttc-h2" id="ttc-research-h">How to research a trip</h2>
    <p class="ttc-sec-note">A workable order of operations. Work down it and each step narrows the next, instead of collecting facts that never resolve into a decision.</p>
    <div class="ttc-research">
      <div class="ttc-step"><span class="ttc-step-n">1</span><h3>Decide the season first</h3><p>Monsoon, dry season and shoulder months change prices, crowds, road access and what is open. Season is usually the highest-leverage decision you make, and it rules out more options than any other.</p></div>
      <div class="ttc-step"><span class="ttc-step-n">2</span><h3>Then the region</h3><p>No continent travels as one. Pick the sub-region whose climate, costs and transport actually match your dates rather than the country as a whole.</p></div>
      <div class="ttc-step"><span class="ttc-step-n">3</span><h3>Then the transport spine</h3><p>Work out how you will move between the places you want, and what it costs. Rail-dense countries reward spontaneity; car-dependent ones punish it.</p></div>
      <div class="ttc-step"><span class="ttc-step-n">4</span><h3>Check entry and health</h3><p>Visa rules, passport validity and vaccination requirements come from official sources, never from a directory. Confirm them at the source before booking.</p></div>
      <div class="ttc-step"><span class="ttc-step-n">5</span><h3>Read the local rules</h3><p>Dress, photography, alcohol, religious observance and what is illegal all vary enormously. Reading in advance is the cheapest form of respect available.</p></div>
      <div class="ttc-step"><span class="ttc-step-n">6</span><h3>Then book, and stay flexible</h3><p>Leave room for the thing you only learn about on arrival. The best part of most trips was not in the plan.</p></div>
    </div>
  </div>
</section>
"""

DIRSEC = """
<section class="ttc-sec ttc-tint" id="ttc-directory" aria-labelledby="ttc-directory-h">
  <div class="ttc-inner">
    <h2 class="ttc-h2" id="ttc-directory-h">The full directory</h2>
    <p class="ttc-sec-note">Continent, then region, then country, then destination &mdash; each alphabetical within its group. Country and destination names link to their archive. Every destination shown here has at least one published article; empty taxonomy terms are omitted rather than linked.</p>
%(D)s
  </div>
</section>
""" % {"D":D}

NOTE = """
<section class="ttc-sec" id="ttc-responsible">
  <div class="ttc-inner">
    <div class="ttc-note-box">
      <h2>A note on travelling responsibly</h2>
      <p>Travel is not a neutral act. Where you stay, who you hire and what you buy decide whether your money stays in the place you came to see or leaves it. Locally owned guesthouses, community guides and regional producers keep tourism revenue inside the destination; the alternative extracts it.</p>
      <p>Some of the world's most beautiful places are also its most fragile. Respect closures, stay on the trail, do not buy wildlife products, and treat water and waste as the local constraint they are rather than an inconvenience to you.</p>
      <p>This directory links only to pages published on TravelTourCare. Visa, health and safety requirements change without notice &mdash; always confirm them with the relevant official authority before you travel. See our <a href="https://traveltourcare.com/travel-safety/">travel safety guidance</a> and <a href="https://traveltourcare.com/culture/">cultural intelligence hub</a>.</p>
    </div>
  </div>
</section>
"""

DOC = """<div class="ttc-tour-guide">
<style>%(CSS)s</style>
<a class="ttc-skip" href="#ttc-directory">Skip to the directory</a>
%(HERO)s
%(QUICK)s
%(SEARCH)s
%(SUBJECT)s
%(RESEARCH)s
%(DIRSEC)s
%(NOTE)s
<script>%(JS)s</script>
</div>
""" % {"CSS":A["CSS"],"HERO":HERO,"QUICK":QUICK,"SEARCH":SEARCH,"SUBJECT":SUBJECT,
       "RESEARCH":RESEARCH,"DIRSEC":DIRSEC,"NOTE":NOTE,"JS":A["JS"]}

open('tour-guide.html','w').write(DOC)
print("written", len(DOC), "bytes")
