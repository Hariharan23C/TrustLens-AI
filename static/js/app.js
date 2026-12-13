const CHECKS = {
  url: {
    icon: "🌐", label: "Website URL", title: "Check a website link",
    hint: "Paste a link you got from a message, ad or email. We only read the address, never open it.",
    fields: [{ name: "url", label: "Website address", type: "text", placeholder: "https://example.com/login" }],
    example: { url: "http://paypa1-secure-login.xyz/verify-account?otp=1" },
  },
  email: {
    icon: "📧", label: "Email", title: "Check an email",
    hint: "Paste the email text. Adding the sender address makes the check stronger.",
    fields: [
      { name: "sender", label: "Sender address (optional)", type: "text", placeholder: "hr.team@gmail.com" },
      { name: "subject", label: "Subject (optional)", type: "text", placeholder: "Your account will be suspended" },
      { name: "body", label: "Email text", type: "textarea", placeholder: "Paste the email body here" },
    ],
    example: {
      sender: "support@sbi-kyc-update.top", subject: "URGENT: Account blocked",
      body: "Dear Customer, your account will be blocked within 24 hours. Click here to verify your account and share your OTP: http://sbi-kyc-update.top/login",
    },
  },
  job: {
    icon: "💼", label: "Job offer", title: "Check a job offer",
    hint: "Paste the job post or recruiter message. Add the company website to compare the recruiter's email.",
    fields: [
      { name: "text", label: "Job offer text", type: "textarea", placeholder: "Paste the job description or message" },
      { name: "company_site", label: "Company website (optional)", type: "text", placeholder: "https://company.com" },
    ],
    example: {
      text: "Congratulations! You are selected without interview for a work from home data entry job. Earn Rs. 5000 per day. Pay a registration fee of Rs. 1500 (refundable) to get your offer letter. Contact HR on Telegram or hr.jobs2026@gmail.com. Only 5 vacancies, hurry up!",
      company_site: "",
    },
  },
  message: {
    icon: "💬", label: "SMS / WhatsApp", title: "Check an SMS or WhatsApp message",
    hint: "Paste the message exactly as you received it.",
    fields: [{ name: "text", label: "Message", type: "textarea", placeholder: "Paste the message here" }],
    example: { text: "Congratulations! You have won a lucky draw prize of Rs. 25,00,000. Share your OTP and bank details to claim: bit.ly/claim-prize-now" },
  },
  pdf: {
    icon: "📄", label: "PDF offer letter", title: "Check a PDF offer letter",
    hint: "Upload an offer or appointment letter (up to 5 MB). The file is read and then discarded.",
    fields: [{ name: "file", label: "PDF file", type: "file", accept: "application/pdf,.pdf" }],
    example: null,
  },
  image: {
    icon: "🖼️", label: "Image / poster", title: "Check an image or poster",
    hint: "Upload a job poster or screenshot (up to 5 MB). If we can't read it, paste the text it shows.",
    fields: [
      { name: "file", label: "Image file", type: "file", accept: "image/*" },
      { name: "text", label: "Text on the poster (optional)", type: "textarea", placeholder: "Type or paste the words from the image" },
    ],
    example: null,
  },
};

const $ = (id) => document.getElementById(id);
let current = "url";

function el(tag, props = {}, ...kids) {
  const n = document.createElement(tag);
  Object.entries(props).forEach(([k, v]) => (k in n ? (n[k] = v) : n.setAttribute(k, v)));
  kids.forEach((k) => n.append(k));
  return n;
}

function buildPicker() {
  const picker = $("picker");
  Object.entries(CHECKS).forEach(([key, c]) => {
    const b = el("button", { type: "button" }, el("span", { className: "ico", textContent: c.icon }), c.label);
    b.dataset.key = key;
    b.addEventListener("click", () => select(key));
    picker.append(b);
  });
}

function select(key) {
  current = key;
  const c = CHECKS[key];
  document.querySelectorAll("#picker button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.key === key));
  $("title").textContent = c.title;
  $("hint").textContent = c.hint;
  $("error").hidden = true;
  $("example").hidden = !c.example;
  const box = $("fields");
  box.replaceChildren();
  c.fields.forEach((f) => {
    const id = "f_" + f.name;
    let input;
    if (f.type === "textarea") input = el("textarea", { id, name: f.name, placeholder: f.placeholder || "" });
    else if (f.type === "file") input = el("input", { id, name: f.name, type: "file", accept: f.accept || "" });
    else input = el("input", { id, name: f.name, type: "text", placeholder: f.placeholder || "", autocomplete: "off" });
    box.append(el("div", { className: "field" }, el("label", { htmlFor: id, textContent: f.label }), input));
  });
  resetLens();
}

function setRing(risk, level, label) {
  const lens = $("lens");
  lens.dataset.level = level;
  $("score").textContent = risk === null ? "--" : risk;
  $("verdict").textContent = label;
  const circ = 326.7;
  $("bar").style.strokeDashoffset = risk === null ? circ : circ * (1 - risk / 100);
}

function resetLens() {
  setRing(null, "unknown", "Waiting");
  $("note").textContent = "Paste something on the left. The lens shows how risky it looks, from 0 to 100.";
  $("report").replaceChildren();
}

function section(title, items, dotClass) {
  if (!items.length) return null;
  const ul = el("ul");
  items.forEach((it) => {
    const text = typeof it === "string" ? it : it.text;
    const cls = typeof it === "string" ? dotClass : it.severity;
    ul.append(el("li", {}, el("span", { className: "dot " + cls }), el("span", { textContent: text })));
  });
  return el("div", {}, el("h3", { textContent: title }), ul);
}

function render(r) {
  setRing(r.risk, r.level, r.verdict);
  $("note").textContent = r.note;
  const rep = $("report");
  rep.replaceChildren();
  [
    section("Warning signs", r.signals, ""),
    section("Good signs", r.good, "good"),
    section("What to do", r.tips, "tip"),
    section("Details", r.info, ""),
  ].forEach((s) => s && rep.append(s));
  if (window.matchMedia("(max-width: 1020px)").matches) $("lens").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function submit(e) {
  e.preventDefault();
  const err = $("error");
  err.hidden = true;
  const btn = $("go");
  btn.disabled = true;
  btn.textContent = "Checking...";
  try {
    const res = await fetch("/api/check/" + current, { method: "POST", body: new FormData($("form")) });
    const data = await res.json().catch(() => ({ error: "Unexpected response from the server." }));
    if (!res.ok) throw new Error(data.error || "Something went wrong.");
    render(data);
    loadStats();
  } catch (ex) {
    err.textContent = ex.message;
    err.hidden = false;
  } finally {
    btn.disabled = false;
    btn.textContent = "Check now";
  }
}

function fillExample() {
  const ex = CHECKS[current].example;
  if (!ex) return;
  Object.entries(ex).forEach(([k, v]) => { const f = $("f_" + k); if (f) f.value = v; });
}

async function loadStats() {
  try {
    const s = await (await fetch("/api/stats")).json();
    if (s.total > 0) {
      $("count").hidden = false;
      $("count").textContent = `${s.total} checks run, ${s.flagged} flagged`;
    }
  } catch (_) { /* stats are optional */ }
}

buildPicker();
select("url");
$("form").addEventListener("submit", submit);
$("example").addEventListener("click", fillExample);
loadStats();
