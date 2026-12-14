# Mon activité auto — notes pour Claude Code

Appli de gestion de la micro-entreprise de Marco (achat-revente de voitures d'occasion, convoyage,
nettoyage, mandats de vente). Interface et textes **en français**, ton simple, **sans emojis**.

Ce dépôt est **public** et publié sur GitHub Pages :
https://demangemarcocb-eng.github.io/DashBoard_MarcoAutos/ (installé sur iPhone via « Sur l'écran d'accueil »).
Il ne contient que l'appli **vierge**. Les données de Marco vivent uniquement sur ses appareils, chiffrées.

## Règles non négociables
- **Aucune donnée réelle dans le dépôt** : pas de .xlsx, pas de sauvegarde, pas de nom de client, pas d'immatriculation.
  `.gitignore` bloque les fichiers Excel ; ne jamais le contourner.
- **Aucun mot de passe, code ou clé API dans le code.** `tools/build.py` refuse de construire s'il en trouve.
- **100 % hors ligne** : aucun appel réseau (fetch, XHR, WebSocket, CDN, polices externes, analytics).
  d3 et SheetJS sont intégrés dans le fichier. La CSP de `src/pwa_head.html` (`connect-src 'none'`) doit rester.
- Ne pas affaiblir le chiffrement (voir plus bas) ni stocker quoi que ce soit en clair dans localStorage.
- Enregistrement automatique à chaque modification (pas de bouton « Enregistrer »).
- Demander à Marco avant tout `git push` : un push met à jour l'appli sur son téléphone.

## Organisation
- `src/app_template.html` : **tout le code de l'appli** (HTML + CSS + JS dans un seul fichier). C'est ici qu'on modifie.
  Contient les marqueurs `__D3__`, `__XLSX__`, `__EMBED__` remplacés à la construction.
- `src/pwa_head.html` : en-tête (CSP, manifest, icônes iOS). `src/pwa_sw_register.js` : enregistrement du service worker.
- `src/sw.template.js` : service worker (cache hors ligne), `__HASH__` remplacé à chaque construction.
- `index.html`, `sw.js` : **fichiers générés**, servis par GitHub Pages. Ne pas les modifier à la main.
- `tools/build.py` : construit `index.html` et `sw.js`. `tools/test_smoke.py` : test automatique (Playwright).

## Commandes
```
npm install            # d3 7.9.2 et xlsx 0.18.5 (une fois)
python3 tools/build.py # reconstruit index.html + sw.js
python3 tools/test_smoke.py   # pip install playwright && python3 -m playwright install chromium
```
Après chaque modification : construire, lancer le test, vérifier ordinateur (1400 px) et téléphone (390 px).
Toujours committer `src/` **et** les fichiers générés ensemble.

## Données (objet global `DATA`)
`{cars, conv, nett, mand, contacts, settings, lastExport}`
- `cars` : voitures achetées-revendues. `statut` ∈ `Vendu` (= déjà gagné), `En vente` (= en attente), `Hors bilan`
  (exclu des totaux). Frais dans `c.frais[]`. Calcul du bénéfice : `carCalc(c)`.
- `conv` / `nett` / `mand` : convoyages, nettoyages, mandats (statuts mandat : `MSTAT`). Net : `svcNet[k](r)`.
- `contacts` : CRM (types `CT_TYPES`, statuts `CT_STAT`, `relance` = date de prochaine relance, `log[]` = échanges,
  `voiture` = id d'une voiture liée).
- Dates internes au format `AAAA-MM-JJ` ; saisie et affichage en `jj/mm/aaaa` (widget `makeDate`).
- Import / export Excel : `parseExport` / `exportXlsx`, colonnes `*_COLS`. Tout nouveau champ doit y être ajouté
  pour ne pas être perdu à la sauvegarde. L'import accepte aussi l'Excel d'origine de Marco (`parseOriginal`).

## Chiffrement (localStorage `ab_app_enc_v1`, format v2)
Clé aléatoire `RAWK` (AES-GCM 256) qui chiffre `DATA`. Elle est elle-même chiffrée deux fois : par le mot de passe
(`kp`) et par le **code de secours** (`kr`), clés dérivées en PBKDF2-SHA256 310 000 itérations.
« Mot de passe oublié ? » = saisie du code de secours puis nouveau mot de passe. L'ancien format v1
(mot de passe seul) est migré au premier déverrouillage et le code est alors affiché.
Fonctions : `initKeys`, `unlockWith`, `unlockWithCode`, `changePw`, `newRecovery`, `encryptNow`.

## Pages et rendu
Onglets : `dash` (tableau de bord), `cars`, `contacts`, `conv`, `nett`, `mand`, `bilan`, `set`. Navigation `show(p)`,
titres `PAGE_T`, rafraîchissement `renderAll()`. Mobile : barre du bas `.bnav` + feuille « Plus » (`#moreSheet`) ;
les tableaux deviennent des cartes via les `data-label` posés par `labelTables`.
Tableau de bord : `renderDash()` (période `PER`, KPI `dashKpi`, graphiques d3, « À traiter » `drawTodo`,
seuils micro-entreprise / TVA `SEUILS` par année, objectifs `DATA.settings.goals`, pistes d'amélioration `drawIdeas`).
Historique Retour / Avancer : `snap`, `stepHist`.

## Hors de ce dépôt (ne pas ajouter)
La version ordinateur pré-remplie (avec les données chiffrées de Marco) et le tableau de bord Excel sont livrés
à part, hors GitHub.
