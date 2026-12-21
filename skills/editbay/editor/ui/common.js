// Shared helpers for all editors.
export const api = {
  async get(name) { const r = await fetch(`/api/${name}`, { cache: "no-store" }); return r.ok ? r.json() : {}; },
  async put(name, obj) {
    const r = await fetch(`/api/${name}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(obj) });
    if (!r.ok) throw new Error(`save ${name} failed`); return r.json();
  },
  async approve(gate) { const r = await fetch(`/api/approve/${gate}`, { method: "POST" }); return r.json(); },
  // Attach a file (pasted / dropped image, reference clip) to a note. Saved under .work/attachments/.
  async upload(file) {
    const r = await fetch(`/api/upload?name=${encodeURIComponent(file.name || "pasted.png")}`, { method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: file });
    if (!r.ok) throw new Error("upload failed"); return (await r.json()).path;
  },
};
// Light / Dark skin, remembered per browser. Pass a <select> to wire it up.
export function theme(sel, fallback = "dark") {
  const cur = localStorage.getItem("vew-theme") || fallback;
  document.documentElement.dataset.theme = cur;
  if (sel) {
    sel.className = "theme"; sel.replaceChildren(...["Dark", "Light"].map(l => { const o = document.createElement("option"); o.value = l.toLowerCase(); o.textContent = l; return o; }));
    sel.value = cur; sel.onchange = () => { localStorage.setItem("vew-theme", sel.value); document.documentElement.dataset.theme = sel.value; dispatchEvent(new Event("themechange")); };
  }
}
export const media = (p) => p ? `/media/${p.split("/").map(encodeURIComponent).join("/")}` : "";
export function fmt(t, dec = 1) {
  if (!isFinite(t)) t = 0; const m = Math.floor(t / 60), s = t - m * 60;
  return `${m}:${s.toFixed(dec).padStart(dec ? 3 + dec : 2, "0")}`;
}
export function toast(msg) {
  let el = document.querySelector(".toast");
  if (!el) { el = document.createElement("div"); el.className = "toast"; document.body.appendChild(el); }
  el.textContent = msg; el.classList.add("show"); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("show"), 2200);
}
export const $ = (s, el = document) => el.querySelector(s);
export const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v; else if (k === "html") el.innerHTML = v;
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null) el.append(k.nodeType ? k : document.createTextNode(k));
  return el;
};
// Ignore shortcuts while typing.
export const typing = (e) => /INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
export function hash(str) { let x = 2166136261; for (const c of str) { x ^= c.charCodeAt(0); x = Math.imul(x, 16777619); } return (x >>> 0).toString(16).padStart(8, "0"); }
