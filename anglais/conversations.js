// Conversations guidées : le coach (ai) parle, tu réponds (you). « ___ » = ta propre réponse (1 à 4 mots libres).
window.CONVOS = [
  { id: 'moi', titre: 'Me présenter', icon: '◉', turns: [
    { ai: "Hi! What's your name?", fr: 'Salut ! Comment tu t’appelles ?', you: 'My name is {name}.', yfr: 'Je m’appelle …' },
    { ai: 'Nice to meet you. Where are you from?', fr: 'Enchanté. Tu viens d’où ?', you: 'I am from {country}.', yfr: 'Je viens de …' },
    { ai: 'Where do you live now?', fr: 'Tu habites où maintenant ?', you: 'I live in {city}.', yfr: 'J’habite à …' },
    { ai: 'What do you do for a living?', fr: 'Tu fais quoi dans la vie ?', you: 'I work as a {job}.', yfr: 'Je travaille comme …' },
    { ai: 'Why do you want to learn English?', fr: 'Pourquoi tu veux apprendre l’anglais ?', you: 'I want to speak English with confidence.', yfr: 'Je veux parler anglais avec assurance.' },
    { ai: 'What do you like to do in your free time?', fr: 'Tu aimes faire quoi pendant ton temps libre ?', you: 'In my free time I like to {hobby}.', yfr: 'Pendant mon temps libre, j’aime …' },
  ]},
  { id: 'journee', titre: 'Ma journée', icon: '◐', turns: [
    { ai: 'What time do you wake up?', fr: 'Tu te réveilles à quelle heure ?', you: 'I usually wake up at ___.', yfr: 'Je me réveille d’habitude à …' },
    { ai: 'What do you do first in the morning?', fr: 'Tu fais quoi en premier le matin ?', you: 'First I drink a coffee and check my phone.', yfr: 'D’abord je bois un café et je regarde mon téléphone.' },
    { ai: 'How do you go to work?', fr: 'Tu vas au travail comment ?', you: 'I go to work by ___.', yfr: 'Je vais au travail en …' },
    { ai: 'What did you eat for lunch today?', fr: 'Tu as mangé quoi ce midi ?', you: 'Today I ate ___.', yfr: 'Aujourd’hui j’ai mangé …' },
    { ai: 'How was your day?', fr: 'Ta journée s’est passée comment ?', you: 'My day was busy but good.', yfr: 'Ma journée était chargée mais bien.' },
    { ai: 'What are you going to do tonight?', fr: 'Tu vas faire quoi ce soir ?', you: 'Tonight I am going to relax at home.', yfr: 'Ce soir je vais me détendre à la maison.' },
  ]},
  { id: 'demander', titre: 'Poser des questions', icon: '◇', turns: [
    { ai: 'Ask me my name.', fr: 'Demande-moi mon prénom.', you: 'What is your name?', yfr: 'Comment tu t’appelles ?' },
    { ai: 'Now ask me where I live.', fr: 'Demande-moi où j’habite.', you: 'Where do you live?', yfr: 'Où est-ce que tu habites ?' },
    { ai: 'Ask me what I do for work.', fr: 'Demande-moi mon travail.', you: 'What do you do for work?', yfr: 'Tu fais quoi comme travail ?' },
    { ai: 'Ask me if I am free tomorrow.', fr: 'Demande-moi si je suis libre demain.', you: 'Are you free tomorrow?', yfr: 'Tu es libre demain ?' },
    { ai: 'Ask me to help you, politely.', fr: 'Demande-moi de l’aide, poliment.', you: 'Could you help me, please?', yfr: 'Tu pourrais m’aider, s’il te plaît ?' },
    { ai: 'Ask me how long it takes to get there.', fr: 'Demande combien de temps pour y aller.', you: 'How long does it take to get there?', yfr: 'Combien de temps faut-il pour y aller ?' },
  ]},
  { id: 'travail', titre: 'Au travail', icon: '▣', turns: [
    { ai: 'Good morning. Are you ready for the meeting?', fr: 'Bonjour. Prêt pour la réunion ?', you: 'Yes, I am ready. Let us start.', yfr: 'Oui, je suis prêt. Commençons.' },
    { ai: 'Can you give me an update on your project?', fr: 'Tu peux me faire un point sur ton projet ?', you: 'The project is going well and we are on time.', yfr: 'Le projet avance bien et on est dans les temps.' },
    { ai: 'Do you need anything from me?', fr: 'Tu as besoin de quelque chose ?', you: 'Yes, I need more time to finish the report.', yfr: 'Oui, j’ai besoin de plus de temps pour finir le rapport.' },
    { ai: 'When can you send it?', fr: 'Tu peux l’envoyer quand ?', you: 'I can send it by Friday.', yfr: 'Je peux l’envoyer d’ici vendredi.' },
    { ai: 'Perfect. Any questions?', fr: 'Parfait. Des questions ?', you: 'No, everything is clear. Thank you.', yfr: 'Non, tout est clair. Merci.' },
  ]},
  { id: 'cafe', titre: 'Au café', icon: '◎', turns: [
    { ai: 'Hi there! What can I get you?', fr: 'Bonjour ! Je vous sers quoi ?', you: 'Can I have a large coffee, please?', yfr: 'Je peux avoir un grand café, s’il vous plaît ?' },
    { ai: 'Sure. For here or to go?', fr: 'Sur place ou à emporter ?', you: 'To go, please.', yfr: 'À emporter, s’il vous plaît.' },
    { ai: 'Anything else?', fr: 'Autre chose ?', you: 'Yes, I would like a chocolate cookie too.', yfr: 'Oui, je voudrais aussi un cookie au chocolat.' },
    { ai: 'That will be six dollars.', fr: 'Ça fera six dollars.', you: 'Can I pay by card?', yfr: 'Je peux payer par carte ?' },
    { ai: 'Of course. Have a great day!', fr: 'Bien sûr. Bonne journée !', you: 'Thank you, you too.', yfr: 'Merci, vous aussi.' },
  ]},
  { id: 'projets', titre: 'Mes projets', icon: '△', turns: [
    { ai: 'What is your main goal this year?', fr: 'Ton objectif principal cette année ?', you: 'My main goal this year is to speak English fluently.', yfr: 'Mon objectif principal cette année est de parler anglais couramment.' },
    { ai: 'How are you going to do it?', fr: 'Tu vas faire comment ?', you: 'I am going to practice every single day.', yfr: 'Je vais pratiquer tous les jours.' },
    { ai: 'Where would you like to travel?', fr: 'Tu aimerais voyager où ?', you: 'I would like to travel to {travel}.', yfr: 'J’aimerais voyager à …' },
    { ai: 'What is your dream job?', fr: 'C’est quoi le travail de tes rêves ?', you: 'My dream is to have my own business.', yfr: 'Mon rêve est d’avoir ma propre entreprise.' },
    { ai: 'Great. I believe in you.', fr: 'Super. Je crois en toi.', you: 'Thank you, I will not give up.', yfr: 'Merci, je n’abandonnerai pas.' },
  ]},
];
