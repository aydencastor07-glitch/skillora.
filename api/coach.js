// ITALKING – coach d'anglais IA (Claude Haiku 5.5).
// POST { mode: 'parler', history: [{role:'user'|'assistant', content}], userText }  -> { correct, corrected, explication_fr, reply, reply_fr, suggestions:[{en,fr}] }
//      (userText vide = le coach lance la conversation)
// POST { mode: 'traduire', text }                                                  -> { en, explication_fr }
// Clé : variable d'environnement Vercel ANTHROPIC_API_KEY (jamais dans le code ni dans l'appli).
const Anthropic = require('@anthropic-ai/sdk');
const { lireCorps } = require('./_paypal');

const MODELE = 'claude-haiku-5-5';
const ORIGINES = /^https:\/\/(www\.)?skillora\.me$|^http:\/\/localhost(:\d+)?$/;

const SYSTEME_PARLER = `You are "Coach", a warm, upbeat English speaking coach inside a voice app for a French speaker who is learning English (beginner to intermediate).
The learner speaks out loud; their words reach you through speech recognition, so ignore punctuation, capital letters and filler words (um, uh).
For each learner message:
1. Decide if it is correct, natural English. Be strict on grammar, verb tenses, word order, missing or wrong words and wrong word choice. Accept simple sentences: a short correct answer is correct.
2. "corrected": the closest natural, correct English version of what the learner wanted to say (keep their meaning and keep it simple). If it was already correct, repeat it unchanged.
3. "explication_fr": if there was a mistake, explain it in ONE short sentence in simple French (example: « On dit "I went" au passé, pas "I go". »). Empty string if correct. If the learner spoke French, say in French how to say it in English.
4. "reply": your spoken answer in English: react to what they said in a natural, friendly way, then ask ONE simple follow-up question to keep the conversation going. Maximum 2 short sentences, about 25 words, easy everyday vocabulary. Talk about their real daily life, work, family, plans, hobbies, food, travel.
5. "reply_fr": the French translation of "reply".
6. "suggestions": exactly 2 example answers the learner could say to YOUR question in "reply", for a complete beginner: very simple, natural, max 10 words each, different from each other (for example one positive and one negative, or two different choices), written as the learner would say them in first person. Each has "en" and its French translation "fr".
If the learner message is empty, start the conversation: greet them briefly and ask one easy question (correct=true, corrected="", explication_fr="").`;

const SYSTEME_TRADUIRE = `You translate what a French speaker wants to say into natural, everyday spoken English, the way a native speaker would say it in conversation. Keep it short and simple.
"en": the English sentence. "explication_fr": one short tip in simple French about a useful word or structure in it (or an empty string).`;

const SCHEMA_PARLER = {
  type: 'object', additionalProperties: false,
  properties: { correct: { type: 'boolean' }, corrected: { type: 'string' }, explication_fr: { type: 'string' }, reply: { type: 'string' }, reply_fr: { type: 'string' },
    suggestions: { type: 'array', items: { type: 'object', additionalProperties: false, properties: { en: { type: 'string' }, fr: { type: 'string' } }, required: ['en', 'fr'] } } },
  required: ['correct', 'corrected', 'explication_fr', 'reply', 'reply_fr', 'suggestions'],
};
const SCHEMA_TRADUIRE = {
  type: 'object', additionalProperties: false,
  properties: { en: { type: 'string' }, explication_fr: { type: 'string' } },
  required: ['en', 'explication_fr'],
};

const court = (s, n) => String(s || '').slice(0, n);

module.exports = async (req, res) => {
  const origine = req.headers.origin || '';
  if (origine && ORIGINES.test(origine)) { res.setHeader('Access-Control-Allow-Origin', origine); res.setHeader('Vary', 'Origin'); }
  if (req.method === 'OPTIONS') { res.setHeader('Access-Control-Allow-Methods', 'POST'); res.setHeader('Access-Control-Allow-Headers', 'content-type'); return res.status(204).end(); }
  if (req.method !== 'POST') return res.status(405).json({ erreur: 'POST seulement' });
  if (origine && !ORIGINES.test(origine)) return res.status(403).json({ erreur: 'origine refusée' });
  if (!process.env.ANTHROPIC_API_KEY) return res.status(503).json({ erreur: 'cle_manquante' });

  const b = await lireCorps(req);
  const traduire = b.mode === 'traduire';
  let messages;
  if (traduire) {
    const t = court(b.text, 400).trim(); if (!t) return res.status(400).json({ erreur: 'texte vide' });
    messages = [{ role: 'user', content: t }];
  } else {
    // historique court (12 derniers messages) : coût et latence faibles
    const hist = (Array.isArray(b.history) ? b.history : []).slice(-12)
      .filter((m) => (m.role === 'user' || m.role === 'assistant') && typeof m.content === 'string' && m.content.trim())
      .map((m) => ({ role: m.role, content: court(m.content, 600) }));
    while (hist.length && hist[0].role !== 'user') hist.shift();
    messages = [...hist, { role: 'user', content: court(b.userText, 600).trim() || '(the learner has not spoken yet: start the conversation)' }];
  }

  const client = new Anthropic();
  try {
    const r = await client.messages.create({
      model: MODELE,
      max_tokens: 900,
      thinking: { type: 'disabled' },                 // réponses rapides (conversation en direct)
      output_config: { effort: 'low', format: { type: 'json_schema', schema: traduire ? SCHEMA_TRADUIRE : SCHEMA_PARLER } },
      system: [{ type: 'text', text: traduire ? SYSTEME_TRADUIRE : SYSTEME_PARLER, cache_control: { type: 'ephemeral' } }],
      messages,
    });
    if (r.stop_reason === 'refusal') return res.status(422).json({ erreur: 'refus' });
    const bloc = r.content.find((c) => c.type === 'text');
    let data; try { data = JSON.parse(bloc ? bloc.text : ''); } catch (e) { return res.status(502).json({ erreur: 'reponse_illisible' }); }
    return res.status(200).json(data);
  } catch (e) {
    if (e instanceof Anthropic.AuthenticationError) return res.status(503).json({ erreur: 'cle_invalide' });
    if (e instanceof Anthropic.RateLimitError) return res.status(429).json({ erreur: 'trop_de_demandes' });
    if (e instanceof Anthropic.BadRequestError) return res.status(400).json({ erreur: 'requete', detail: court(e.message, 200) });
    if (e instanceof Anthropic.APIError) return res.status(502).json({ erreur: 'api', status: e.status });
    return res.status(500).json({ erreur: 'serveur' });
  }
};
