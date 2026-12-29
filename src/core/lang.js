// Язык музея: русский, узбекский, английский. Сам выбор делает короткий скрипт в <head> (tools/i18n/plugin.mjs) — до загрузки программы.
export const LANG = window.__L || 'ru';
export const NAMES = { ru: ['Ru', '\u0420\u0443\u0441\u0441\u043a\u0438\u0439'], uz: ['O‘z', 'O‘zbekcha'], en: ['En', 'English'] };
export function setLang(l) { if (l === LANG) return; try { localStorage.setItem('museum-lang', l); } catch { } const u = new URL(location.href); if (u.searchParams.has('lang')) { u.searchParams.set('lang', l); location.replace(u); } else location.reload(); }
export const langSeg = () => `<div class="seg lng">${Object.entries(NAMES).map(([k, [, n]]) => `<button data-l="${k}" lang="${k}" class="${k === LANG ? 'on' : ''}">${n}</button>`).join('')}</div>`;
if (LANG !== 'ru') {
  document.title = 'Музей Земли имени Ёкубова';
  document.querySelector('meta[name=description]')?.setAttribute('content', '3D-музей в браузере: прогуляйтесь по саванне, тайге, коралловому рифу, пещерам и мирам из любимых игр и фильмов.');
  // Вывески рассчитаны на русские слова. Если перевод длиннее и вышел бы за край холста, строку чуть сжимаем, а потом уменьшаем.
  const P = CanvasRenderingContext2D.prototype, F = P.fillText;
  P.fillText = function (s, x, y, max) {
    const W = this.canvas.width, m = this.getTransform(); if (!(m.b === 0 && m.c === 0 && m.a > 0)) return max === undefined ? F.call(this, s, x, y) : F.call(this, s, x, y, max);
    const L = -m.e / m.a, R = (W - m.e) / m.a, pad = (R - L) * .02, al = this.textAlign, l = x - L - pad, r = R - x - pad, room = al === 'center' ? 2 * Math.min(l, r) : al === 'right' || al === 'end' ? l : r, w = this.measureText(s).width, lim = Math.min(room, max ?? 1e9);
    if (w <= lim || lim <= 8) return F.call(this, s, x, y);
    const q = lim / w; if (q > .88) return F.call(this, s, x, y, lim);
    const k = Math.max(q / .88, .3), h = this.measureText('H').actualBoundingBoxAscent || 0; this.save(); this.translate(x, y - (this.textBaseline === 'alphabetic' ? h * (1 - k) / 2 : 0)); this.scale(k, k); F.call(this, s, 0, 0, lim / k); this.restore();
  };
}
