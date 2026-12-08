"""Builds the inner pages (jishu.html, varuna.html, contact.html) from one shared header and
footer, so the menu and footer stay identical everywhere. Run: python scripts/build-pages.py
The home page (site/index.html) is edited by hand; keep its menu and footer in step with these."""
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
V = "20261209d"
OG = "https://vintract.com/assets/og-2026.jpg"
SPARK = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l1.9 5.6a3 3 0 0 0 1.9 1.9L21.4 11.4a.6.6 0 0 1 0 1.2l-5.6 1.9a3 3 0 0 0-1.9 1.9L12 22l-1.9-5.6a3 3 0 0 0-1.9-1.9L2.6 12.6a.6.6 0 0 1 0-1.2l5.6-1.9a3 3 0 0 0 1.9-1.9z"/></svg>'


def head(title, desc, path, extra=""):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="theme-color" content="#070912" />
  <link rel="canonical" href="https://vintract.com/{path}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Vintract" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="https://vintract.com/{path}" />
  <meta property="og:image" content="{OG}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{OG}" />
  <link rel="icon" type="image/x-icon" href="/assets/favicon-v3.ico" />
  <link rel="icon" type="image/png" sizes="192x192" href="/assets/vintract-mark-v3.png" />
  <link rel="apple-touch-icon" sizes="180x180" href="/assets/vintract-mark-v3.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/css/home.css?v={V}" />
  <script defer src="/js/site.js?v={V}"></script>
  <script defer data-domain="vintract.com" src="https://plausible.io/js/script.js"></script>{extra}
</head>
<body>
  <a href="#main" class="skip">Skip to content</a>
  <div class="progress" id="progress" aria-hidden="true"></div>
  <header class="header" id="header">
    <div class="wrap">
      <a href="/" class="logo" aria-label="Vintract home">
        <img src="/assets/vintract-mark-v3.png" alt="" width="34" height="34" />
        <span>VINTRACT</span>
      </a>
      <nav class="nav" id="nav" aria-label="Primary">
        <a href="/jishu.html">Jishu</a>
        <a href="/varuna.html">Varuna</a>
        <a href="/#platform">Factory ERP</a>
        <a href="/#how">How we work</a>
        <a href="/contact.html">Contact</a>
      </nav>
      <div class="header__right">
        <a href="/contact.html" class="btn btn--brand btn--sm">Book a demo</a>
        <button class="menu-btn" id="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span></button>
      </div>
    </div>
  </header>
"""


FOOT = """
  <footer class="footer">
    <div class="wrap">
      <div class="footer__grid">
        <div>
          <a href="/" class="logo"><img src="/assets/vintract-mark-v3.png" alt="" width="34" height="34" /><span>VINTRACT</span></a>
          <p>Vintract Tech Systems Private Limited<br />Villa No 7A, Artha Reviera, Anekal Road, Marsur, Bengaluru, Karnataka 562106, India</p>
        </div>
        <div>
          <h4>Products</h4>
          <ul>
            <li><a href="/jishu.html">Jishu · TPM check sheets</a></li>
            <li><a href="/varuna.html">Varuna · EHS inspections</a></li>
            <li><a href="/#platform">Factory ERP and IoT</a></li>
            <li><a href="/#apps">Android apps</a></li>
          </ul>
        </div>
        <div>
          <h4>Get in touch</h4>
          <ul>
            <li><a href="mailto:admin@vintract.com">admin@vintract.com</a></li>
            <li><a href="tel:+918792508034">+91 87925 08034</a></li>
            <li><a href="/contact.html">Book a demo</a></li>
            <li><a href="/privacy.html">Privacy policy</a></li>
          </ul>
        </div>
      </div>
      <div class="footer__base">
        <span>&copy; 2026 Vintract Tech Systems Private Limited</span>
        <span>Made in India</span>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def screens(name, tabs):
    btns = "".join(
        f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" class="{"is-on" if i == 0 else ""}" data-src="/assets/screens/{f}.webp" data-alt="{alt}">{label}</button>'
        for i, (label, f, alt) in enumerate(tabs)
    )
    _, f, alt = tabs[0]
    return f"""
        <div class="screens screens--lift reveal" data-screens>
          <div class="screens__win">
            <div class="screens__bar">
              <span class="screens__dots" aria-hidden="true"><i></i><i></i><i></i></span>
              <div class="screens__tabs" role="tablist" aria-label="{name} screens">{btns}</div>
              <span class="screens__note">Real product · sample data</span>
            </div>
            <div class="screens__view"><img src="/assets/screens/{f}.webp" alt="{alt}" width="1800" height="1125" /></div>
          </div>
        </div>"""


def product(p):
    flow = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in p["flow"])
    feats = "".join(f'<div class="feature"><h3>{t}</h3><p>{d}</p></div>' for t, d in p["features"])
    chips = "".join(f"<li>{c}</li>" for c in p["chips"])
    ld = f"""
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"SoftwareApplication","name":"{p['name']}","applicationCategory":"BusinessApplication","operatingSystem":"Web, Android, iOS","url":"https://vintract.com/{p['path']}","description":"{p['desc']}","offers":{{"@type":"Offer","priceCurrency":"INR","price":"0","description":"Contact sales for pricing"}},"provider":{{"@type":"Organization","name":"Vintract Tech Systems Private Limited","url":"https://vintract.com"}}}}
  </script>"""
    return head(p["title"], p["desc"], p["path"], ld) + f"""
  <main id="main">
    <section class="phero">
      <img class="band__bg" src="/assets/photos/{p['photo']}" alt="" width="1500" height="1000" fetchpriority="high" />
      <div class="phero__shade" aria-hidden="true"></div>
      <div class="wrap">
        <span class="tag">{p['tag']}</span>
        <h1>{p['name']}</h1>
        <p class="phero__lead">{p['lead']}</p>
        <p class="phero__sub">{p['sub']}</p>
        <div class="hero__cta">
          <a href="/contact.html" class="btn btn--amber">Book a {p['name']} demo</a>
          <a href="#features" class="btn btn--ghost">See what it does</a>
        </div>
        <ul class="chips">{chips}</ul>
      </div>
    </section>

    <section class="section section--tight">
      <div class="wrap">{screens(p['name'], p['tabs'])}
      </div>
    </section>

    <section class="section section--soft">
      <div class="wrap">
        <div class="head reveal">
          <span class="tag tag--soft">How it works</span>
          <h2>{p['flow_title']}</h2>
        </div>
        <ol class="flow reveal" style="list-style:none;padding:0;margin:0">{flow}</ol>
      </div>
    </section>

    <section class="section" id="features">
      <div class="wrap">
        <div class="head reveal">
          <span class="tag tag--soft">What you get</span>
          <h2>{p['feat_title']}</h2>
        </div>
        <div class="features reveal">{feats}</div>
      </div>
    </section>

    <section class="section section--soft">
      <div class="wrap">
        <div class="split reveal">
          <div class="proof"><b>{p['proof']}</b><p>{p['proof_sub']}</p></div>
          <div class="ai">
            <div class="ai__head">{SPARK}<span>{p['ai_title']}</span><small>{p['ai_state']}</small></div>
            {p['ai_body']}
          </div>
        </div>
      </div>
    </section>

    <section class="band band--cta">
      <img class="band__bg" src="/assets/photos/cta.webp" alt="" width="2000" height="1333" loading="lazy" />
      <div class="band__shade" aria-hidden="true"></div>
      <div class="wrap">
        <div class="cta reveal">
          <span class="tag">Get in touch</span>
          <h2>{p['cta']}</h2>
          <p>Show us the register you use today. We will show you {p['name']} running in 30 minutes.</p>
          <div class="cta__actions">
            <a href="/contact.html" class="btn btn--amber">Book a demo</a>
            <a href="tel:+918792508034" class="btn btn--ghost">+91 87925 08034</a>
            <a href="mailto:admin@vintract.com" class="btn btn--ghost">admin@vintract.com</a>
          </div>
        </div>
      </div>
    </section>
  </main>
""" + FOOT


JISHU = dict(
    name="Jishu", path="jishu.html", photo="jishu-tablet.webp",
    title="Jishu | Digital Jishu Hozen and TPM Check Sheet Software | Vintract",
    desc="Jishu replaces paper autonomous maintenance (Jishu Hozen, TPM) check sheets with a QR code, a phone and a live board. Readings checked against limits, abnormalities escalated automatically. In daily use at Hyundai Transys India.",
    tag="TPM · Autonomous maintenance",
    lead="Digital Jishu Hozen check sheets, machine by machine.",
    sub="The operator scans the QR code on the machine and the check sheet opens on the phone. Every reading is checked against its limits and every miss is escalated.",
    chips=["In daily use at Hyundai Transys India", "Live in about three weeks", "English and Telugu"],
    tabs=[("Dashboard", "jishu-dashboard", "Jishu dashboard with today's sheets, open NOT OK points and a daily chart"),
          ("Abnormalities", "jishu-abnormalities", "Jishu abnormality panels by status, machine and check point")],
    flow_title="From the machine to the manager, in one scan.",
    flow=[("Scan the machine", "A QR code on every machine opens its own check sheet on any phone."),
          ("Fill the check sheet", "OK or NOT OK, readings and photos, one check point at a time."),
          ("NOT OK raises an abnormality", "The right supervisor is told at once, and it escalates if nobody acts."),
          ("Everyone sees the board", "Plan versus actual for every shift, live, with nothing to compile.")],
    feat_title="Everything the paper sheet did, and what it never could.",
    features=[("QR check sheets with photos", "Each check point can ask for a photo as evidence."),
              ("Readings checked against limits", "Out of range values are flagged the moment they are typed."),
              ("Automatic escalation", "An abnormality that sits unattended climbs to the next level."),
              ("Shift-wise work allotment", "Who checks which machine, planned per shift."),
              ("Live plan versus actual", "A completion board for every shift and every line."),
              ("Monthly sheets, ready to print", "The familiar monthly format, generated for audits."),
              ("Check sheet builder", "Build and revise sheets yourself, with revision history."),
              ("Any phone, two languages", "Works in the browser in English and Telugu.")],
    proof="In daily use at Hyundai Transys India.",
    proof_sub="An automotive components plant in Andhra Pradesh moved its autonomous maintenance check sheets from paper to Jishu, and went live in about three weeks.",
    ai_title="Jishu AI, built in", ai_state="Live",
    ai_body="<ul><li>Ask it: which checks are still pending this shift?</li><li>Suggests countermeasures from past abnormalities</li><li>Turns your paper check sheet into a digital one</li></ul>",
    cta="Still filling check sheets on paper?",
)

VARUNA = dict(
    name="Varuna", path="varuna.html", photo="varuna.webp",
    title="Varuna | Fire and Safety Equipment Inspection Software (EHS) | Vintract",
    desc="Varuna is EHS inspection software for fire and safety equipment: a QR label on every extinguisher, hydrant and alarm, a photo for every checkpoint, a signed monthly schedule, and observations tracked to close-out.",
    tag="EHS · Fire and safety inspection",
    lead="Every extinguisher, hydrant and alarm inspected, with proof.",
    sub="Each piece of safety equipment carries a QR label. The inspector scans it, answers the checklist with a photo for every checkpoint, and anything that fails is tracked until it is closed.",
    chips=["Audit-ready records", "No paper registers", "Reports in Excel, PDF, Word and PowerPoint"],
    tabs=[("Dashboard", "varuna-dashboard", "Varuna dashboard with inspection coverage and open observations"),
          ("Schedule", "varuna-schedule", "Varuna monthly inspection schedule calendar"),
          ("Observations", "varuna-observations", "Varuna list of open observations with owner and target date")],
    flow_title="From the label on the wall to a closed observation.",
    flow=[("Label every item", "Each extinguisher, hydrant, hose reel and alarm gets its own QR label."),
          ("Scan and inspect", "The checklist opens on the phone, with a photo for every checkpoint."),
          ("A failure becomes an observation", "It gets an owner and a target date, and it stays open until fixed."),
          ("Close out and report", "Close with a note and a photo, then export the record for the audit.")],
    feat_title="An inspection record nobody can argue with.",
    features=[("Monthly schedule with sign-offs", "A master schedule, signed digitally by each in-charge."),
              ("QR label on every item", "The inspection starts by scanning the equipment itself."),
              ("Photo beside a reference photo", "Today's photo sits next to how the item should look."),
              ("Location stamp", "Each inspection records where it was done."),
              ("Observations with owner and date", "Every failed checkpoint has a name and a deadline."),
              ("Close-out with proof", "Closing needs a note and a photo of the fix."),
              ("Coverage dashboard", "See what is inspected, what is late and what is still open."),
              ("Reports in four formats", "Excel, PDF, Word and PowerPoint, ready to send.")],
    proof="Planned for Hyundai Transys India.",
    proof_sub="Built with an automotive plant's EHS team around their fire equipment registers: extinguishers, hydrants, hose reels, detectors and alarms.",
    ai_title="AI photo check", ai_state="Coming soon",
    ai_body="<p>AI compares today's photo with the reference photo and flags anything that does not match.</p>",
    cta="Still inspecting from a paper register?",
)

CONTACT = head(
    "Book a Demo | Vintract",
    "Book a 30-minute demo with Vintract. See Jishu check sheets, Varuna safety inspections or a factory ERP running, then scope what your plant needs.",
    "contact.html",
) + """
  <main id="main" class="contact">
    <section class="contact__side">
      <img class="band__bg" src="/assets/photos/cta.webp" alt="" width="2000" height="1333" fetchpriority="high" />
      <div class="band__shade" aria-hidden="true"></div>
      <span class="tag" style="align-self:flex-start">Book a demo</span>
      <h1>Let's digitise your factory.</h1>
      <p>A 30-minute walkthrough of live systems, then a scoping call for your floor.</p>
      <ul class="points">
        <li>Reply within one business day<span>Usually the same day.</span></li>
        <li>Fixed fee, scoped rollout<span>You know the cost before we start.</span></li>
        <li>Live in weeks, not years<span>About three weeks for one workflow, six for a full ERP.</span></li>
      </ul>
      <div class="direct">
        <a href="tel:+918792508034" class="btn btn--ghost">+91 87925 08034</a>
        <a href="mailto:admin@vintract.com" class="btn btn--ghost">admin@vintract.com</a>
      </div>
    </section>

    <section class="contact__form">
      <form id="demo-form" class="form">
        <h2>Tell us about your factory</h2>
        <p>We use this to prepare the demo.</p>
        <div class="form__grid">
          <label class="field"><span>Full name *</span><input id="f-name" name="name" type="text" autocomplete="name" required /></label>
          <label class="field"><span>Work email *</span><input id="f-email" name="email" type="email" autocomplete="email" required /></label>
          <label class="field"><span>Company *</span><input id="f-company" name="company" type="text" autocomplete="organization" required /></label>
          <label class="field"><span>Phone *</span><input id="f-phone" name="phone" type="tel" autocomplete="tel" required /></label>
          <label class="field"><span>Industry *</span>
            <select id="f-industry" name="industry" required>
              <option value="">Select</option>
              <option>Automotive components</option>
              <option>Home appliances</option>
              <option>Electronics &amp; PCB</option>
              <option>Textiles &amp; apparel</option>
              <option>Food &amp; beverage processing</option>
              <option>Pharma &amp; medical devices</option>
              <option>Chemicals &amp; plastics</option>
              <option>Metals &amp; fabrication</option>
              <option>Other</option>
            </select>
          </label>
          <label class="field"><span>Factory size</span>
            <select id="f-size" name="size">
              <option value="">Select</option>
              <option>1 site, under 25 operators</option>
              <option>1 site, 25 to 100 operators</option>
              <option>1 site, 100 to 500 operators</option>
              <option>1 site, over 500 operators</option>
              <option>Multi-site</option>
            </select>
          </label>
          <div class="trap" aria-hidden="true">
            <label for="f-website">Website</label>
            <input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off" />
          </div>
          <label class="field field--wide"><span>Anything we should know before the call?</span><textarea id="f-message" name="message" rows="4"></textarea></label>
        </div>
        <div class="form__foot">
          <label class="consent"><input type="checkbox" id="f-consent" required /><span>I agree to be contacted about my enquiry. See our <a href="/privacy.html">privacy policy</a>.</span></label>
          <button type="submit" id="f-submit" class="btn btn--brand">Send enquiry</button>
        </div>
        <div id="f-success" class="note note--ok" hidden>Thanks, your enquiry has reached us. We will reply within one business day.</div>
        <div id="f-error" class="note note--err" hidden>Could not submit just now. Email us at <a href="mailto:admin@vintract.com">admin@vintract.com</a> and we will pick it up.</div>
      </form>
    </section>
  </main>

  <footer class="footer footer--slim">
    <div class="wrap">
      <div class="footer__base">
        <span>&copy; 2026 Vintract Tech Systems Private Limited</span>
        <span><a href="/">Home</a><a href="/privacy.html">Privacy policy</a></span>
      </div>
    </div>
  </footer>

  <script>
    /* Posts the enquiry to the Lambda behind infra/contact_form.tf, which emails it to the
       sales inbox. The success message shows only when the email was accepted. */
    (function () {
      var ENDPOINT = "https://tpfw3g011h.execute-api.ap-south-1.amazonaws.com/enquiry";
      var form = document.getElementById("demo-form");
      var okBox = document.getElementById("f-success");
      var errBox = document.getElementById("f-error");
      var submit = document.getElementById("f-submit");
      function val(id) { return document.getElementById(id).value.trim(); }
      form.addEventListener("submit", async function (e) {
        e.preventDefault();
        okBox.hidden = true; errBox.hidden = true; submit.disabled = true;
        try {
          var res = await fetch(ENDPOINT, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              name: val("f-name"), email: val("f-email"), company: val("f-company"), phone: val("f-phone"),
              industry: val("f-industry"), size: val("f-size"), message: val("f-message"), website: val("f-website"),
              consent: document.getElementById("f-consent").checked,
            }),
          });
          if (!res.ok) throw new Error(String(res.status));
          okBox.hidden = false; form.reset();
        } catch (err) { errBox.hidden = false; } finally { submit.disabled = false; }
      });
    })();
  </script>
</body>
</html>
"""

for name, html in [("jishu.html", product(JISHU)), ("varuna.html", product(VARUNA)), ("contact.html", CONTACT)]:
    assert "—" not in html and "–" not in html, name
    (SITE / name).write_text(html, encoding="utf-8", newline="\n")
    print("wrote", name, len(html))
