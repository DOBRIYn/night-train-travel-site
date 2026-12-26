// Nachtabteil: Termine, Belegung, Vorschlag und Preis. Ohne Oberfläche, getestet in test.js
(function (g) {
  const node = typeof module !== 'undefined', K = node ? require('./gemeinsam/kit.js') : g.K, N = node ? require('./daten.js') : g.NACHT, R = {}; if (node) module.exports = R; else g.R = R;
  R.SAISON = { ruhig: .92, normal: 1, gefragt: 1.12 }; R.SNAME = { ruhig: 'ruhige Zeit', normal: 'normale Zeit', gefragt: 'gefragte Zeit' };
  R.saison = d => { const m = d.getMonth(), t = d.getDate(); return (m === 11 && t > 14) || (m === 0 && t < 7) || (m > 4 && m < 9) ? 'gefragt' : (m === 3 || m === 4 || m === 9) ? 'normal' : 'ruhig' };
  R.erw = (t, s) => K.nah(N.TOUREN[t].preis * R.SAISON[s], 5); R.kind = (t, s) => K.nah(R.erw(t, s) * .75, 5);
  // acht Abfahrten ab heute: erst alle zwei, dann alle vier Wochen
  const MUSTER = ['misch', 'einzwei', 'misch', 'voll', 'leer', 'oben', 'misch', 'leer'], SPRUNG = [0, 2, 4, 7, 11, 14, 21, 25];
  R.termine = t => { const T = N.TOUREN[t], h = K.heute(); let d = K.plus(h, 9); while (d.getDay() !== T.ab[0]) d = K.plus(d, 1); return SPRUNG.map(w => R.termin(t, K.plus(d, w * 7))) };
  // das Muster hängt nur an Strecke und Woche: gleiche Nacht, gleiche Belegung, auch nächste Woche noch
  R.muster = (t, d) => MUSTER[(Math.floor(K.tage(new Date(2024, 0, 1, 12), d) / 7) + Object.keys(N.TOUREN).indexOf(t) * 3) % 8];
  R.ABTEILE = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(n => ({ id: 'A' + n, art: n < 6 ? 4 : 2, frauen: n === 3 }));
  R.PLATZ = ['unten links', 'unten rechts', 'oben links', 'oben rechts'];
  R.belegung = (t, iso, m) => { const z = K.zufall(t + iso), b = {}; for (const a of R.ABTEILE) { let x = []; if (a.art === 4) for (let i = 1; i < 5; i++) { const p = { misch: .45, einzwei: .62, voll: 2, leer: .10, oben: i < 3 ? 2 : .35 }[m]; if (z() < p) x.push(i) } else { const p = { misch: .42, einzwei: a.id === 'A9' ? -1 : 2, voll: 2, leer: .08, oben: 2 }[m]; if (z() < p) x = [1, 2] } b[a.id] = x } if (m === 'misch') { b.A8 = []; b.A2 = [3] } if (m === 'leer') { b.A4 = []; b.A8 = [] } return b };
  R.termin = (t, d) => { const m = R.muster(t, d), iso = K.iso(d), b = R.belegung(t, iso, m), frei = R.ABTEILE.reduce((s, a) => s + a.art - b[a.id].length, 0); return { t, d, iso, m, saison: R.saison(d), b, frei, zweier: R.ABTEILE.filter(a => a.art === 2 && !b[a.id].length).length, status: !frei ? 'voll' : frei <= 4 ? 'wenig' : 'frei' } };
  R.beispiel = t => { const f = R.termine(t)[0].d; for (let w = 0; w < 60; w++) { const x = R.termin(t, K.plus(f, w * 7)); if (x.saison === 'normal' && !x.b.A8.length && x.m === 'misch') return x } return R.termine(t).find(x => x.zweier) };
  R.ab = t => { const l = R.termine(t).filter(x => x.frei); return Math.min(...l.map(x => R.erw(t, x.saison))) };
  // Auswahl: ['A8'] ganzes Abteil, ['A2.1','A2.3'] einzelne Plätze
  const art = id => R.ABTEILE.find(a => a.id === id.split('.')[0]).art;
  R.verteil = (k, er, ki) => { // wie viele Personen in welchem Abteil, oder Fehlertext
    const P = er + ki, ganz = k.filter(x => !x.includes('.')), pl = k.filter(x => x.includes('.')), z = ganz.filter(x => art(x) === 2), v = ganz.filter(x => art(x) === 4);
    if (er < 1) return { fehler: 'Mindestens eine erwachsene Person muss mitfahren.' };
    const abt = {}; for (const x of pl) abt[x.split('.')[0]] = (abt[x.split('.')[0]] || 0) + 1;
    let rest = P - pl.length; if (rest < 0) return { fehler: 'Mehr Plätze gewählt als Personen.' };
    if (v.length) { if (z.length || pl.length || v.length > 1) return { fehler: 'Ein ganzes Viererabteil reicht für alle.' }; abt[v[0]] = P; rest = 0 }
    for (const x of z) { const n = Math.min(2, rest); if (!n) return { fehler: 'Ein Zweierabteil ist übrig.' }; abt[x] = n; rest -= n }
    if (rest > 0) return { fehler: rest === 1 ? 'Es fehlt noch ein Platz.' : `Es fehlen noch ${rest} Plätze.`, fehlt: rest };
    if (ki && Object.keys(abt).length > er) return { fehler: 'Kinder liegen immer in einem Abteil mit einer erwachsenen Person.' };
    return { abt, z, v, pl };
  };
  R.frei = (T, x) => { const [a, p] = x.split('.'); return p ? !T.b[a].includes(+p) : !T.b[a].length };
  R.vorschlag = (T, wie, er, ki, fr) => {
    const P = er + ki, zw = R.ABTEILE.filter(a => a.art === 2 && !T.b[a.id].length).map(a => a.id), zfein = ['A8', 'A7', 'A9', 'A6', 'A10'].filter(x => zw.includes(x)), vier = R.ABTEILE.filter(a => a.art === 4 && (!a.frauen || fr));
    const plaetze = n => { let best = null; for (const a of vier) { const f = [1, 2, 3, 4].filter(i => !T.b[a.id].includes(i)); if (f.length < n) continue; const w = n === 1 ? [f.find(i => i > 2) || f[0]] : n === 2 ? (f.includes(1) && f.includes(3) ? [1, 3] : f.includes(2) && f.includes(4) ? [2, 4] : f.slice(0, 2)) : f.slice(0, n), g = (n === 2 && w[1] - w[0] === 2 ? 0 : 1) + (a.frauen ? -2 : 0) + (4 - f.length) * .1; if (!best || g < best.g) best = { g, k: w.map(i => a.id + '.' + i) } } return best && best.k };
    if (wie === 'zwei') { const n = P === 3 ? 1 : Math.ceil(P / 2); if (zfein.length < n || (ki && n > er)) return null; const k = zfein.slice(0, n).sort((a, b) => a.slice(1) - b.slice(1)); if (P === 3) { if (ki && er < 2) return null; const s = plaetze(1); return s ? [...k, ...s] : null } return k }
    if (wie === 'ganz') { const a = vier.find(a => !T.b[a.id].length); return a ? [a.id] : null }
    return plaetze(P);
  };
  R.preis = o => { // {t, saison, er, ki, k, f10, korb, zub}
    const T = N.TOUREN[o.t], a = R.erw(o.t, o.saison), c = R.kind(o.t, o.saison), P = o.er + o.ki, L = [], v = R.verteil(o.k, o.er, o.ki); const z = (id, was, n, p) => L.push({ id, was, n, p, s: n * p });
    z('er', o.er === 1 ? 'Reise, 1 Erwachsener' : `Reise, ${o.er} Erwachsene`, o.er, a); if (o.ki) z('ki', o.ki === 1 ? 'Reise, 1 Kind' : `Reise, ${o.ki} Kinder`, o.ki, c);
    if (!v.fehler) { const zu2 = v.z.filter(x => v.abt[x] === 2).length * 2, zu1 = v.z.filter(x => v.abt[x] === 1).length, unten = v.pl.filter(x => +x.split('.')[1] < 3).length; if (zu2) z('zw', 'Zweierabteil, pro Person', zu2, 110); if (zu1) z('al', 'Zweierabteil allein', zu1, 210); if (v.v.length) z('ga', 'Ganzes Viererabteil, leere Plätze', 4 - P, 90); if (unten) z('un', unten === 1 ? 'Bett unten' : 'Betten unten', unten, 15) }
    if (o.er % 2 && !o.ki) z('ez', `Einzelzimmer, ${T.naechte} Nächte`, 1, T.ez * T.naechte);
    if (o.f10) z('f10', 'Zimmer ab 10 Uhr', Math.max(1, Math.ceil(o.er / 2)), 35); if (o.korb) z('korb', o.korb === 1 ? 'Abendkorb' : 'Abendkörbe', o.korb, 18); if (o.zub) z('zub', `Weg nach ${T.von}`, P, 39);
    const summe = L.reduce((s, x) => s + x.s, 0), an = Math.floor(summe * .2); return { L, summe, an, rest: summe - an, pp: summe / P, fehler: v.fehler, abt: v.abt };
  };
  R.STORNO = [['bis 30 Tage vorher', 20], ['29 bis 22 Tage', 25], ['21 bis 15 Tage', 35], ['14 bis 7 Tage', 50], ['6 Tage bis 1 Tag', 65], ['am Reisetag', 80]];
  R.storno = s => R.STORNO.map(([w, p]) => [w, p, K.nah(s * p / 100, 1)]);
  // Warteliste: der Erste, dem Größe und Abteilart passen
  R.SCHLANGE = [{ n: 1, p: 4, will: ['ganz'], wer: 'vier Personen, ganzes Viererabteil' }, { n: 2, p: 1, will: ['vier'], wer: 'eine Person, irgendein Bett' }];
  R.naechster = (schlange, was) => schlange.find(x => x.will.includes(was) && (was === 'zwei' ? x.p <= 2 : was === 'ganz' ? x.p > 1 && x.p <= 4 : x.p === 1)) || null;
})(typeof window !== 'undefined' ? window : globalThis);
