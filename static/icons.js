"use strict";
// Иконки нарисованы для Saqshy: сетка 24, линия 2.
const ICONS = {
  plug: '<path d="M9 3v5M15 3v5M6 8h12v3.5a6 6 0 01-12 0zM12 17.5v4"/>',
  rules: '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h9M17 18h3"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="15" cy="18" r="2"/>',
  zoomin: '<circle cx="10.5" cy="10.5" r="7"/><path d="M15.7 15.7L21 21M7.5 10.5h6M10.5 7.5v6"/>',
  zoomout: '<circle cx="10.5" cy="10.5" r="7"/><path d="M15.7 15.7L21 21M7.5 10.5h6"/>',
  shield: '<path d="M12 3l7.5 2.8v5.4c0 4.7-3.1 8.2-7.5 9.8-4.4-1.6-7.5-5.1-7.5-9.8V5.8z"/><path d="M8.7 12l2.3 2.3 4.4-4.6"/>',
  shieldx: '<path d="M12 3l7.5 2.8v5.4c0 4.7-3.1 8.2-7.5 9.8-4.4-1.6-7.5-5.1-7.5-9.8V5.8z"/><path d="M9.3 9.3l5.4 5.4M14.7 9.3l-5.4 5.4"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.8-4 3.7-6 7.5-6s6.7 2 7.5 6"/>',
  bot: '<rect x="4.5" y="8" width="15" height="11" rx="3"/><path d="M12 8V4.5M2 12.5v3M22 12.5v3M9.5 16h5"/><circle cx="12" cy="3.5" r="1"/><path d="M9 12.2v.1M15 12.2v.1" stroke-width="2.8"/>',
  mask: '<path d="M3 7.5c3-1.5 6-1.5 9 0 3-1.5 6-1.5 9 0 0 5-1.5 9-5 9-2 0-3-1.5-4-2.5-1 1-2 2.5-4 2.5-3.5 0-5-4-5-9z"/><path d="M7 11h2.5M14.5 11H17"/>',
  file: '<path d="M6 3h8l4.5 4.5V21H6z"/><path d="M14 3v4.5h4.5M9 12.5h6M9 16.5h6"/>',
  folder: '<path d="M3 6.5c0-.8.7-1.5 1.5-1.5H9l2 2.5h8.5c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5h-15c-.8 0-1.5-.7-1.5-1.5z"/>',
  pen: '<path d="M4 20l1-4.5L16.5 4l3.5 3.5L8.5 19z"/><path d="M14 6.5l3.5 3.5"/>',
  trash: '<path d="M4 6.5h16M9 6.5V4h6v2.5M6 6.5l1 14h10l1-14M10 10.5v6M14 10.5v6"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7l8.5 6.5L20.5 7"/>',
  terminal: '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15H17"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3.8 6 3.8 9s-.8 6-3.8 9c-3-3-3.8-6-3.8-9S9 6 12 3z"/>',
  eye: '<path d="M2.5 12C5 7.5 8.2 5.5 12 5.5s7 2 9.5 6.5c-2.5 4.5-5.7 6.5-9.5 6.5S5 16.5 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  eyeoff: '<path d="M4 4l16 16M9.5 5.8c.8-.2 1.6-.3 2.5-.3 3.8 0 7 2 9.5 6.5-.8 1.5-1.7 2.7-2.7 3.7M6.3 7.7C4.9 8.7 3.6 10.1 2.5 12c2.5 4.5 5.7 6.5 9.5 6.5 1.6 0 3-.3 4.3-1"/>',
  clip: '<path d="M20 11.5l-8 8a5 5 0 01-7-7l8.5-8.5a3.4 3.4 0 014.8 4.8L10 17a1.7 1.7 0 01-2.4-2.4l7.4-7.4"/>',
  play: '<path d="M7 4.5l12 7.5-12 7.5z" fill="currentColor"/>', stop: '<rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor"/>',
  check: '<path d="M4.5 12.5l5 5 10-11"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>',
  hand: '<path d="M7.5 12.5V6a1.5 1.5 0 013 0v5M10.5 10.5v-6a1.5 1.5 0 013 0v6M13.5 10.5V6a1.5 1.5 0 013 0v5.5M16.5 11V9a1.5 1.5 0 013 0v5c0 4-2.5 7-6.5 7-3 0-4.7-1.4-6-3.7L4.2 13a1.5 1.5 0 012.5-1.6l1.3 1.8"/>',
  alert: '<path d="M12 3.5L22 20.5H2z"/><path d="M12 10v4.5M12 17.4v.1"/>',
  cut: '<circle cx="6" cy="6.5" r="2.8"/><circle cx="6" cy="17.5" r="2.8"/><path d="M8.3 8.2L20 17.5M8.3 15.8L20 6.5"/>',
  copy: '<rect x="8.5" y="8.5" width="12" height="12" rx="2"/><path d="M15.5 8.5v-3c0-1-.9-2-2-2h-8c-1 0-2 1-2 2v8c0 1.1 1 2 2 2h3"/>',
  down: '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M4.5 20h15"/>', reset: '<path d="M4.5 12a7.5 7.5 0 107.5-7.5c-2.6 0-4.8 1.2-6.2 3.2M5 3.5v4.5h4.5"/>',
  book: '<path d="M5 4.5c0-.8.7-1.5 1.5-1.5H19v18H6.5c-.8 0-1.5-.7-1.5-1.5z"/><path d="M5 17.5c0-.8.7-1 1.5-1H19M9 7.5h6M9 11h4"/>',
  key: '<circle cx="8" cy="15.5" r="4.5"/><path d="M11.3 12.2L20 3.5M16.5 7l3 3M14 9.5l2 2"/>', id: '<rect x="2.5" y="5" width="19" height="14" rx="2"/><circle cx="8.5" cy="11" r="2"/><path d="M5.5 16c.5-1.6 1.5-2.3 3-2.3s2.5.7 3 2.3M14.5 10h4M14.5 14h4"/>',
  code: '<path d="M8 6.5L2.5 12 8 17.5M16 6.5l5.5 5.5-5.5 5.5M13.8 4l-3.6 16"/>', target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/><path d="M12 1.5V5M12 19v3.5M1.5 12H5M19 12h3.5"/>',
  bubble: '<path d="M4 5h16v11.5h-8L7 21v-4.5H4z"/>', hush: '<path d="M4 5h16v11.5h-8L7 21v-4.5H4z"/><path d="M9.5 8.5l5 5M14.5 8.5l-5 5"/>', send: '<path d="M3 11.5L21 3.5l-6.5 17-3.5-7z"/><path d="M11 13.5L21 3.5"/>',
  chip: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9.5 2.5V6M14.5 2.5V6M9.5 18v3.5M14.5 18v3.5M2.5 9.5H6M2.5 14.5H6M18 9.5h3.5M18 14.5h3.5"/>', link: '<path d="M10 14l4-4M9 8.5l2.5-2.5a4.2 4.2 0 016 6L15 14.5M15 15.5L12.5 18a4.2 4.2 0 01-6-6L9 9.5"/>',
  chart: '<path d="M4 4v16h16"/><path d="M8.5 16v-4M12.5 16V8M16.5 16v-6"/>', bowl: '<path d="M3 11.5h18c0 4.7-3.5 8-9 8s-9-3.3-9-8zM8.5 8c-1-1.5 1-2.5 0-4M13 8c-1-1.5 1-2.5 0-4"/>', twin: '<rect x="3" y="6" width="10" height="13" rx="2"/><path d="M16 5h3c1.1 0 2 .9 2 2v10c0 1.1-.9 2-2 2h-3" stroke-dasharray="2.5 2.8"/>', gavel: '<path d="M13 4l6 6M10.5 6.5l6 6M12 5L7.5 9.5l6 6L18 11M9.5 13L3.5 19M13 20.5h8"/>'
};
function icon(name, cls = "") {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  for (const [k, v] of Object.entries({ viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": 2, "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true", class: "i " + cls })) s.setAttribute(k, v);
  s.innerHTML = ICONS[name] || ICONS.file; return s;
}
document.querySelectorAll("[data-i]").forEach(e => e.prepend(icon(e.dataset.i)));
