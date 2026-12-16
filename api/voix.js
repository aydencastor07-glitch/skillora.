// ITALKING – voix naturelle pour les phrases inventées en direct par le coach IA.
// POST { text } -> audio (mp3 ou wav). Utilise la clé Google déjà présente dans Vercel :
//   1) Google Cloud Text-to-Speech (voix Chirp 3 HD), sinon 2) synthèse vocale Gemini.
// Variables lues (la première trouvée) : GOOGLE_TTS_API_KEY, GOOGLE_CLOUD_API_KEY, GOOGLE_API_KEY, GEMINI_API_KEY.
const { lireCorps } = require('./_paypal');

const ORIGINES = /^https:\/\/(www\.)?skillora\.me$|^http:\/\/localhost(:\d+)?$/;
const CLE = () => process.env.GOOGLE_TTS_API_KEY || process.env.GOOGLE_CLOUD_API_KEY || process.env.GOOGLE_API_KEY || process.env.GEMINI_API_KEY || '';
const VOIX_CLOUD = process.env.ITALKING_VOIX_CLOUD || 'en-US-Chirp3-HD-Charon';
const VOIX_GEMINI = process.env.ITALKING_VOIX_GEMINI || 'Charon';
let cloudKO = false;
const MODELES_GEMINI = (process.env.GEMINI_TTS_MODEL || 'gemini-2.5-flash-preview-tts,gemini-2.5-flash-tts').split(',');

async function cloudTTS(cle, text, mot, fem) {
  const r = await fetch('https://texttospeech.googleapis.com/v1/text:synthesize', {
    method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': cle },
    body: JSON.stringify({ input: { text }, voice: { languageCode: 'en-US', name: fem ? 'en-US-Chirp3-HD-Kore' : VOIX_CLOUD }, audioConfig: { audioEncoding: 'MP3', speakingRate: mot ? 0.8 : 1 } }),
  });
  if (!r.ok) throw new Error('cloud ' + r.status);
  const j = await r.json(); if (!j.audioContent) throw new Error('cloud vide');
  return { type: 'audio/mpeg', data: Buffer.from(j.audioContent, 'base64') };
}
function wav(pcm, rate) {          // PCM 16 bits mono -> WAV
  const h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVE', 8); h.write('fmt ', 12);
  h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(rate, 24);
  h.writeUInt32LE(rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
  return Buffer.concat([h, pcm]);
}
async function geminiTTS(cle, text, mot, fem) {
  let derniere;
  for (const m of MODELES_GEMINI) {
    const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m.trim()}:generateContent`, {
      method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': cle },
      body: JSON.stringify({
        contents: [{ parts: [{ text: mot ? `You are an English teacher. Pronounce this English word once, slowly and very clearly, with standard American pronunciation, and say nothing else: ${text}` : fem ? `Say this as a warm, cheerful, futuristic AI assistant named Estanie, in clear American English: ${text}` : `Say this in a warm, clear, friendly American English voice, at a calm pace: ${text}` }] }],
        generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: fem ? 'Kore' : VOIX_GEMINI } } } },
      }),
    });
    if (!r.ok) { derniere = new Error('gemini ' + r.status); continue; }
    const j = await r.json();
    const part = (((j.candidates || [])[0] || {}).content || {}).parts || [];
    const d = part.find((p) => p.inlineData && p.inlineData.data);
    if (!d) { derniere = new Error('gemini vide'); continue; }
    const rate = +((d.inlineData.mimeType || '').match(/rate=(\d+)/) || [0, 24000])[1];
    return { type: 'audio/wav', data: wav(Buffer.from(d.inlineData.data, 'base64'), rate) };
  }
  throw derniere || new Error('gemini');
}

module.exports = async (req, res) => {
  const origine = req.headers.origin || '';
  if (origine && ORIGINES.test(origine)) { res.setHeader('Access-Control-Allow-Origin', origine); res.setHeader('Vary', 'Origin'); }
  if (req.method === 'OPTIONS') { res.setHeader('Access-Control-Allow-Methods', 'GET, POST'); res.setHeader('Access-Control-Allow-Headers', 'content-type'); return res.status(204).end(); }
  if (origine && !ORIGINES.test(origine)) return res.status(403).json({ erreur: 'origine refusée' });
  const cle = CLE(); if (!cle) return res.status(503).json({ erreur: 'cle_manquante' });
  // GET ?mot=xxx : un seul mot prononcé lentement et clairement (gardé en cache par Vercel -> généré une seule fois)
  let text, mot = false, fem = false;
  if (req.method === 'GET') {
    const u = new URL(req.url, 'http://x'); mot = true;
    text = String(u.searchParams.get('mot') || '').toLowerCase().replace(/[^a-z' -]/g, '').trim().slice(0, 40);
  } else if (req.method === 'POST') {
    const b = await lireCorps(req);
    text = String(b.text || '').replace(/\s+/g, ' ').trim().slice(0, 400); fem = b.voix === 'f';
  } else return res.status(405).json({ erreur: 'GET ou POST' });
  if (!text) return res.status(400).json({ erreur: 'texte vide' });
  const essais = [];
  for (const f of (cloudKO ? [geminiTTS] : [cloudTTS, geminiTTS])) {
    try {
      const a = await f(cle, text, mot, fem); res.setHeader('Content-Type', a.type);
      res.setHeader('Cache-Control', mot ? 'public, max-age=31536000, s-maxage=31536000, immutable' : 'public, max-age=86400');
      return res.status(200).send(a.data);
    }
    catch (e) { essais.push(e.message); if (f === cloudTTS && /cloud 40[0-9]/.test(e.message)) cloudKO = true; }   // clé sans Cloud TTS : on ne réessaie plus
  }
  return res.status(502).json({ erreur: 'tts', essais });
};
