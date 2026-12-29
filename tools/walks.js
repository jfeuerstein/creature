// Can the keeper walk to everything, from everywhere they can be put down? Run it in an open game: node tools/play.mjs 7001 js "$(cat tools/walks.js)"
// Walks for real, with the clock run fast and nothing drawn. Lists what was not reached: "from > thing (where it stopped)".
(() => {
  const g = SW, s = g.shore, FROM = { door: [-7, -4.6, 0], bell: [10.9, -2.9, 0], jetty: [9.2, 18, 1], steps: [-2.5, -1.4, 0], lane: [0, -14, 0] }, bad = [], use = s.use, was = [s.pos.x, s.pos.z, s.jetty], low = g.save.clock; let hit = '', walks = 0;
  s.use = (q) => { hit = q.id; }; g.save.clock = .2;
  for (const [n, [x, z, j]] of Object.entries(FROM)) for (const t of s.things.filter((t) => !t.id.startsWith('npc') && (n === 'door' || n === 'jetty' || Math.hypot(t.x - x, t.z - z) < 14))) {
    s.teleport(x, z, !!j); s.locked = false; s.party = false; s.stick = null; hit = ''; s.goTo(t); walks++; for (let i = 0; i < 2400 && s.path; i++) { g.save.clock = .2; s.update(1 / 60); }
    if (hit !== t.id) bad.push(`${n} > ${t.id} "${t.label}" at ${t.x.toFixed(1)},${t.z.toFixed(1)} (stopped ${s.pos.x.toFixed(1)},${s.pos.z.toFixed(1)})`);
  }
  delete s.use; if (s.use !== use) s.use = use; g.save.clock = low; s.teleport(...was); return { day: g.save.day, walks, bad };
})()
