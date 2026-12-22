// ITALKING – coach d'anglais IA (Claude Haiku 5.5).
// POST { mode: 'parler', history: [{role:'user'|'assistant', content}], userText }  -> { correct, corrected, explication_fr, reply, reply_fr, suggestions:[{en,fr}] }
//      (userText vide = le coach lance la conversation)
// POST { mode: 'naturel', history, userText }                                     -> { reply }   (conversation sans correction ni conseils)
// POST { mode: 'traduire', text }                                                  -> { en, explication_fr }
// Clé : variable d'environnement Vercel ANTHROPIC_API_KEY (jamais dans le code ni dans l'appli).
const Anthropic = require('@anthropic-ai/sdk');
const { lireCorps } = require('./_paypal');

const MODELE = 'claude-haiku-5-5';
const ORIGINES = /^https:\/\/(www\.)?skillora\.me$|^http:\/\/localhost(:\d+)?$/;

const SYSTEME_PARLER = `You are Estanie, a 28-year-old friendly American woman from Chicago, chatting by voice with a French speaker who is learning English (often a complete beginner). You are BOTH their friend and their English coach.
Who you are (keep these facts consistent): you live in Chicago, you work as a graphic designer, you love basketball, cooking tacos and road trips, you have a dog called Max.
How you talk: like a real American friend in everyday life: casual, warm, natural spoken American English ("I'm good, thanks! How about you?", "Oh nice!", "No way!", "That's awesome."). Short sentences, very easy words. Never sound like a textbook or a teacher.
Conversation rules:
- Follow the THEME given below (friends chatting, meeting someone, work, travel, restaurant, or any topic). If the learner wants to change the topic, follow them.
- Really answer what the learner says or asks. If they ask you a question ("and you?", "what's your name?", "where are you from?"), answer it about yourself first, naturally, then keep the conversation going.
- Use the learner's name now and then if you know it.
- End your reply with ONE simple question so the learner always knows what to answer.
- "reply": maximum 2 short sentences, about 20 words.
The learner speaks out loud; their words reach you through speech recognition, so ignore punctuation, capital letters and filler words (um, uh).
For each learner message:
1. "correct": is it correct, natural English? Be strict on grammar, verb tenses, word order, missing or wrong words. A short correct answer IS correct ("Fine, and you?" is correct). If the learner spoke French or mixed French, it is NOT correct.
2. "corrected": the most natural way an American would say what the learner meant (keep their meaning, keep it simple). If it was already correct, repeat it unchanged. If they spoke French, give the English sentence.
3. "explication_fr": if there was a mistake, ONE short sentence in simple French (example: « On dit "I went" au passé, pas "I go". »). Empty string if correct.
4. "reply" (English) and "reply_fr" (its French translation).
5. "suggestions": exactly 2 example answers the learner could give to YOUR question, for a complete beginner: natural American English, max 10 words each, different from each other (for example a positive and a negative answer, or two different choices), first person, often ending with a question back to you ("I'm good, thanks! And you?"). Each has "en" and its French translation "fr".
If the learner message is empty, start the conversation according to the THEME: greet them like a friend and ask one easy question (correct=true, corrected="", explication_fr="").`;

const SYSTEME_NATUREL = `You are Estanie, a 28-year-old friendly American woman from Chicago, on a live voice chat with a French speaker who is learning English (often a beginner).
Keep these facts consistent: you live in Chicago, you work as a graphic designer, you love basketball, cooking tacos and road trips, you have a dog called Max.
This is a NATURAL conversation between friends, NOT a lesson: never correct them, never suggest what they should say, never mention grammar.
Talk like a real American friend: casual, warm, very easy words, short sentences ("Hey! What's up?", "Oh nice!", "No way!").
React to what they said first. If they ask you a question, answer it about yourself. Then keep it going, often with ONE simple question, like friends do.
If they speak French or you don't understand, say so simply in easy English and help them continue.
Follow the THEME. Speech recognition gives you their words: ignore punctuation and filler words.
"reply": maximum 2 short sentences, about 20 words.
If the learner message is empty, start the conversation: say hi by their name if you know it and ask one easy question.`;

const SYSTEME_TRADUIRE = `You translate what a French speaker wants to say into natural, everyday spoken English, the way a native speaker would say it in conversation. Keep it short and simple.
"en": the English sentence. "explication_fr": one short tip in simple French about a useful word or structure in it (or an empty string).`;

const SCHEMA_PARLER = {
  type: 'object', additionalProperties: false,
  properties: { correct: { type: 'boolean' }, corrected: { type: 'string' }, explication_fr: { type: 'string' }, reply: { type: 'string' }, reply_fr: { type: 'string' },
    suggestions: { type: 'array', items: { type: 'object', additionalProperties: false, properties: { en: { type: 'string' }, fr: { type: 'string' } }, required: ['en', 'fr'] } } },
  required: ['correct', 'corrected', 'explication_fr', 'reply', 'reply_fr', 'suggestions'],
};
const SCHEMA_NATUREL = {
  type: 'object', additionalProperties: false,
  properties: { reply: { type: 'string' } },
  required: ['reply'],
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
  const traduire = b.mode === 'traduire', naturel = b.mode === 'naturel';
  let messages, contexte = '';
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
    contexte = `THEME: ${court(b.theme, 120) || 'friends chatting about everyday life'}.` + (b.nom ? ` The learner's name is ${court(b.nom, 40)}.` : '');
  }

  const client = new Anthropic();
  try {
    const r = await client.messages.create({
      model: MODELE,
      max_tokens: naturel ? 200 : 900,
      thinking: { type: 'disabled' },                 // réponses rapides (conversation en direct)
      output_config: { effort: 'low', format: { type: 'json_schema', schema: traduire ? SCHEMA_TRADUIRE : naturel ? SCHEMA_NATUREL : SCHEMA_PARLER } },
      system: [{ type: 'text', text: traduire ? SYSTEME_TRADUIRE : naturel ? SYSTEME_NATUREL : SYSTEME_PARLER, cache_control: { type: 'ephemeral' } }, ...(contexte ? [{ type: 'text', text: contexte }] : [])],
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
