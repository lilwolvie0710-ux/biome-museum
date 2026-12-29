// План музея (метры). Ротонда в центре, четыре крыла крестом, четыре ниши по диагоналям.
export const RA = 15, RC = 12.4, HC = 8.6, HW = 5, HS = 5.4, VH = 2.8, P0 = 20, PZ = 8, PW = 2.9, PH = 4.1, REC = .42, ZS = 16;
export const OW = 3.7, OH = 7.7, NW = 2.7, NH = 6.3;                       // арка крыла: полуширина и высота; арка ниши
export const DOME = { R: 12, y: 13.6, oc: 5 }, SUNDIR = [-.16, .955, .25];
export const WG = { S: { a: 0, n: 4 }, E: { a: Math.PI / 2, n: 4 }, N: { a: Math.PI, n: 4 }, W: { a: -Math.PI / 2, n: 4 } };
export const zEnd = w => P0 + (WG[w].n - 1) * PZ + 4.6;
/** Из системы крыла (z — от центра наружу, x — поперёк) в мир. */
export const toW = (w, x, z) => { const a = typeof w === 'number' ? w : WG[w].a, c = Math.cos(a), s = Math.sin(a); return [x * c + z * s, -x * s + z * c]; };
export const toL = (w, X, Z) => { const a = typeof w === 'number' ? w : WG[w].a, c = Math.cos(a), s = Math.sin(a); return [X * c - Z * s, X * s + Z * c]; };
/** Места порталов: по порядку залов, слева-справа. */
export function portalSlots(halls) { const k = {}; return halls.map(h => { const i = k[h.wing] = (k[h.wing] ?? -1) + 1, s = i % 2 ? 1 : -1, z = P0 + Math.floor(i / 2) * PZ, a = WG[h.wing].a; const [x, Z] = toW(a, s * (HW + REC - .06), z); return { id: h.id, wing: h.wing, color: h.color, s, z, i, x, wz: Z, yaw: a - s * Math.PI / 2 }; }); }
export const NICHE = { SW: -Math.PI / 4, SE: Math.PI / 4, NE: Math.PI * .75, NW: -Math.PI * .75 };
/** Экспонаты: [крыло, сторона, z, тип подставки]. */
export const SLOTS = [];
for (const w of ['W', 'E', 'N', 'S']) for (let k = 0; k < WG[w].n - 1; k++) for (const s of [-1, 1]) SLOTS.push({ w, s, z: P0 + 4 + k * PZ, id: w + (k * 2 + (s > 0 ? 1 : 0)) });
