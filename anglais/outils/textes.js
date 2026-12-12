// Liste de toutes les phrases fixes à préparer en voix naturelle -> outils/textes.json
global.window = {}; require('../lecons.js'); require('../conversations.js');
const L = window.LECONS, C = window.CONVOS;
const normales = new Set(), lentes = new Set();
const fixe = ['Wait.', 'Say:', 'You forgot:', 'Give me your own answer here.', 'You stopped too early.', 'The full sentence is:', 'Your turn.',
  'Good. Much better.', 'Yes. That is right.', 'Well done.', 'Perfect.', 'Excellent.', 'Great job.', 'Nice.',
  'Session complete. Every mistake makes you better.', 'Session complete. Flawless.', 'Hello. I am your English coach. Let us practice together.', 'Repeat after me:', 'Again:', 'Good.', 'Now the full sentence:', 'Now say the full sentence.', 'You say:', 'Do you want to repeat it?', 'Okay.', 'What do you want to say?', 'Not quite.', 'Let us continue.'];
fixe.forEach(t => normales.add(t));
const phrases = [...L.flatMap(l => l.phrases.map(p => p[0])), ...C.flatMap(c => c.turns.map(t => t.you))];
for (const c of C) for (const t of c.turns) normales.add(t.ai);
for (const p of phrases) {
  if (!/[{_]/.test(p)) normales.add(p);
  for (const w of p.split(/\s+/)) { const m = w.replace(/[^A-Za-z' -]/g, '').replace(/^'+|'+$/g, ''); if (m && !/[{_]/.test(w)) lentes.add(m); }
}
require('fs').writeFileSync(__dirname + '/textes.json', JSON.stringify({ normales: [...normales], lentes: [...lentes] }, null, 0));
console.log(normales.size, 'phrases,', lentes.size, 'mots');
