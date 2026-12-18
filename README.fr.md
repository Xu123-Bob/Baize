<div align="center">

<img src="image/logopage03.png" alt="Logo Baize" width="320" />

# 白泽 Baize Agent

**Dire tout ce que l’on sait, garder chaque secret**

<p align="center">
  <a href="https://atomgit.com/Com_Xu/Baize">
    <img src="https://atomgit.com/Com_Xu/Baize/star/new_badge.svg" alt="AtomGit">
  </a>
  &nbsp;&nbsp;
  <a href="https://trendshift.io/repositories/233391?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-233391" target="_blank" rel="noopener noreferrer">
    <img src="https://trendshift.io/api/badge/trendshift/repositories/233391/daily?language=JavaScript" alt="Xu123-Bob%2FBaize | Trendshift" width="250" height="55"/>
  </a>
  &nbsp;&nbsp;
  <a href="https://get.microsoft.com/installer/download/9PMVVH25R7XN?referrer=appbadge" target="_self" >
	  <img src="https://get.microsoft.com/images/en-us%20dark.svg" width="200"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Xu123-Bob/Baize/stargazers">
    <img src="https://img.shields.io/github/stars/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub stars">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/forks">
    <img src="https://img.shields.io/github/forks/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub forks">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/Xu123-Bob/Baize?style=flat-square" alt="License">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/releases">
    <img src="https://img.shields.io/github/v/release/Xu123-Bob/Baize?style=flat-square&logo=github&label=Release&include_prereleases" alt="GitHub release">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="image/抖音.png">
    <img src="https://img.shields.io/badge/Douyin-Scanner%20pour%20suivre-FE2C55?style=flat-square&logo=douyin&logoColor=white" alt="Douyin">
  </a>
</p>

<p align="center">
  <a href="README.cn.md">简体中文</a> |
  <a href="README.en.md">English</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.ru.md">Русский</a>
</p>

</div>

----------

Un assistant de sécurité pour VibeCoding inspiré d’une créature mythique chinoise.

**Un Coding Agent open source doté de solides capacités de protection de la confidentialité et d'audit de projet, prenant en charge plusieurs backends (DeepSeek / compatible OpenAI / Zhipu / Tongyi / Kimi / Ollama local), avec des capacités complètes telles que l'appel d'outils, le chargement de compétences, la délégation à des sous-agents, la compression du contexte, le sandbox sécurisé et l'interaction multilingue.**

**Le produit de bureau est désormais disponible sur le Microsoft Store.**

----------

# Protection de la vie privée sur l’appareil
- **Protection réversible bidirectionnelle** : les informations sensibles sont remplacées par des placeholders avant l’envoi au LLM, puis restaurées automatiquement après la réponse. C’est transparent pour l’utilisateur : l’historique, les paramètres d’outils et la réponse finale restent en clair, tandis que le LLM ne voit que des placeholders aléatoires non devinables comme `«PZ_PHONE_a3f8b2c1d4e5f6a7»`.
- **Masquage complet sur disque** : les fichiers de session, les transcriptions compressées et les journaux d’audit sont automatiquement masqués avant écriture (activé par défaut). Aucune PII en clair ne reste sur le disque.
- **Résistance à l’injection** : les placeholders utilisent des jetons aléatoires cryptographiques de 64 bits, non énumérables, non falsifiables et non rejouables ; les anciens placeholders deviennent immédiatement invalides après changement de session.
- **Plusieurs façons d’activer la protection** : via le langage naturel en ligne de commande, ou via la commande plus précise `/privacy`.
- **Agent local** : aucune base de données distante, exécution entièrement locale, aucune collecte d’informations utilisateur.

# Capacités d'audit de projet
- **Suivi des traces de Function Calling** : La version bureau de Baize Agent affiche la trace d'exécution de Function Calling pendant l'exécution des outils, afin que les développeurs puissent comprendre, apprendre et suivre le processus.
- **Audit automatique du code et des tâches de développement** : Localise et explique précisément tous les `class`, `def`, la logique des fonctions, la configuration de l'environnement et d'autres contenus lors de la génération et de la modification de code. *Aide les développeurs dans la revue de projet, la répartition des responsabilités et la maintenance ultérieure*.
- **Deux formats de présentation des rapports d'audit** : Les résultats finaux de l'audit sont stockés dans le répertoire de travail de la tâche aux formats `.docx` et `.md`.
- **Deux modes d'activation** : Une fois les tâches de code et de développement terminées, `review.py` est appelé automatiquement pour auditer le code. Il est également possible de l'exécuter manuellement via la commande `/review`.
- **Suivi des traces de comportement de l'Agent** : Les sessions de terminal génèrent `.baize_session`, qui contient les traces de session de l'Agent et les fichiers journaux. Les traces de session de l'Agent au format JSON de la version bureau sont stockées dans le dossier `.baize_desktop_sessions`.

# Fonctionnalités
- **Prise en charge multi-backends** : DeepSeek, toute API compatible OpenAI (GLM / Qwen / Kimi / OpenAI), Ollama local, commutation en un clic.
- **Démarrage sans configuration** : génération automatique des fichiers de configuration au premier lancement ; l’utilisateur ne saisit la clé qu’une fois.
- **Masquage de confidentialité** : identification et masquage automatiques de **30+ types** d’informations sensibles avant envoi au LLM (téléphones, e-mails, cartes d’identité, passeports, cartes bancaires, numéros internationaux, API Key, JWT, chaînes de connexion DB, adresses MAC…), puis restauration après réponse ; **le masquage s’applique aussi à l’écriture disque**, aucun texte clair ne reste. Modes standard / strict, activables en langage naturel ou via `/privacy`.
- **Interactions multilingues** : chinois / anglais / japonais / coréen / espagnol / français / allemand / russe / arabe. Dites `English` ou `/lang ja`, et l’IA pense et répond dans cette langue.
- **Chaîne d’outils complète** : exécution bash, lecture/écriture/édition de fichiers, recherche glob/grep, recherche et récupération web, tâches en arrière-plan, gestion des tâches et todo.
- **Système de compétences (Skills)** : chargement à la demande de connaissances métier (SKILL.md) pour rendre l’IA plus professionnelle dans certains scénarios.
- **Sous-agents (Subagents)** : délégation de tâches complexes à des sous-agents à contexte indépendant pour éviter de polluer la session principale.
- **Hooks** : hooks Python ou Shell, interception avant/après appel d’outil, journaux d’audit, formatage automatique, contrôle par tests.
- **Protocole MCP** : connexion à des serveurs d’outils externes (GitHub, Filesystem, etc.) via Model Context Protocol.
- **Compression du contexte** : compression à deux niveaux (troncature des résultats d’outils + résumé LLM), prise en charge des très longues conversations.
- **Bac à sable sécurisé** : liste blanche de commandes, détection d’évasion de chemin, blocage des commandes dangereuses, protection des fichiers sensibles, interception d’injection de scripts.
- **Terminal thème noir-or** : largeur CJK adaptative, coloration syntaxique, coloration des diffs, repli des réflexions.
- **Version bureau téléchargeable** : Baize Agent Desktop est disponible sur le Microsoft Store.
- **Audit des projets de développement de code** : À la fin d'un projet de développement de code, un rapport d'audit du projet est généré automatiquement pour aider les développeurs dans la maintenance ultérieure, la répartition des responsabilités et la revue du projet.

# Présentation du produit
Site statique : https://baize-agent-website.pages.dev/

# Guide d’installation, de configuration et d’extension
<a href="Baize-Installation-Configuration-and-Extension-Guide.fr.md">Guide d’installation, de configuration et d’extension</a>

# Présentation d’interfaces interactives
<div align="center">
Écran de démarrage de la version bureau de Baize--01
</div>

<p align="center">
  <img src="image/clipage11.png" alt="Écran de démarrage de la version bureau de Baize" width="800" />
</p>

<div align="center">
Écran de démarrage de la version bureau de Baize--02
</div>

<p align="center">
  <img src="image/clipage12.png" alt="Écran de démarrage de la version bureau de Baize" width="800" />
</p>

<div align="center">
Interface d'exécution de la version bureau de Baize--01
</div>

<p align="center">
  <img src="image/clipage08.jpg" alt="Interface d'exécution de la version bureau de Baize" width="800" />
</p>

<div align="center">
Interface de démarrage du terminal Baize
</div>

<p align="center">
  <img src="image/clipage01.jpg" alt="Interface de démarrage du terminal Baize" width="800" />
</p>

# Suivi des traces d'appel de fonction
<div align="center">
Suivi des traces d'appel de fonction--01
</div>

<p align="center">
  <img src="image/clipage07.jpg" alt="Suivi des traces d'appel de fonction" width="800" />
</p>

# Interactions multilingues (terminal)
Baize prend en charge **neuf langues** : 中文, English, 日本語, 한국어, Español, Français, deutsch, русский, العربية.

Deux méthodes de commutation :

## Méthode 1 : parler directement (détection automatique)
Baize détecte automatiquement la langue saisie et bascule :
```
>>> 降旨：Hello, help me write a Python script
[系统] 已检测到输入语言为 English，白泽已切换为 English 交互。
（白泽用英文回复）

>>> 降旨：日本語で答えてください
[系统] 已检测到输入语言为 日本語，白泽已切换为 日本語 交互。
（白泽用日文回复）
```

## Méthode 2 : commande manuelle
```
>>> 降旨：/lang                # 查看当前语言和可用列表
[系统] 当前语言：中文 (zh)
[系统] 可用语言：
    zh    中文 ←
    en    English
    ja    日本語
    ko    한국어
    es    Español
    fr    Français

>>> 降旨：/lang English        # 用语言名切换
>>> 降旨：/lang ja             # 用语言代码切换
>>> 降旨：/lang 西班牙语        # 中文名也可以
```
Prend en charge **nom de langue / code de langue / nom chinois / nom natif**. Par exemple, pour passer à l’anglais, `English`, `en`, `英语` ou `英文` fonctionnent.

# Conception de sécurité (cœur)
Baize active par défaut les mécanismes suivants :
- **Liste blanche de commandes** : seules les commandes courantes comme ls, cat, grep, git, python3 sont autorisées.
- **Détection d’évasion de chemin** : toutes les opérations de fichiers sont limitées au répertoire de travail courant et à /tmp.
- **Blocage des commandes dangereuses** : blocage de rm -rf /, fork bomb, curl | sh, git push --force, etc.
- **Protection des fichiers sensibles** : modification interdite de .env, .ssh/, id_rsa, *.pem, etc.
- **Interception d’injection de scripts** : détection des contournements comme python -c "os.system(...)".
- **Limites de ressources de processus** : limitation CPU, mémoire et nombre de processus sous Linux/macOS.
- **Masquage de confidentialité (réversible bidirectionnel)** : PII remplacées par des placeholders aléatoires en sortie et restaurées en entrée ; masquage indépendant à l’écriture disque.
- **Résistance à l’injection de placeholders** : jeton aléatoire cryptographique 64 bits + neutralisation côté entrée + isolation de session.
- **Masquage des journaux d’audit** : `hook_audit_log` masqué avant écriture + troncature + refus d’écriture en cas d’échec.
Pour assouplir les restrictions dans des projets de confiance, modifiez ALLOWED_COMMANDS et FORBIDDEN_PATH_PATTERNS dans Baize.py.

# Masquage de confidentialité (cœur)
Baize intègre une protection **réversible bidirectionnelle + masquage sur disque** couvrant tout le trajet de l’entrée au disque :
- **Sortie** : avant envoi au LLM, les PII sont remplacées par des placeholders non devinables.
- **Entrée** : les placeholders dans les réponses du LLM sont restaurés en texte original.
- **Disque** : les fichiers de session, transcriptions compressées et journaux d’audit sont **masqués indépendamment** avant écriture ; aucun texte clair ne reste.
**Désactivé par défaut** ; à activer si nécessaire.

## Deux façons d’activer
### Méthode 1 : langage naturel
```
>>>降旨：开启隐私脱敏
[系统] 隐私脱敏已开启（标准模式）。

>>>降旨：开启严格脱敏
[系统] 隐私脱敏已开启（严格模式）。

>>>降旨：关闭隐私保护
[系统] 隐私脱敏已关闭。
```

### Méthode 2 : commandes slash
- `/privacy on` activer le mode standard
- `/privacy strict` activer le mode strict
- `/privacy off` désactiver
- `/privacy status` afficher l’état, l’ID de session, le nombre de règles, les stats LRU/TTL
- `/privacy rules` lister toutes les règles (avec état d’activation)
- `/privacy rule-off <name>` désactiver une règle
- `/privacy rule-on  <name>` réactiver une règle
- `/privacy test <text>` tester le masquage
- `/privacy clear` vider les mappings de placeholders et **faire tourner l’ID de session**

## Deux modes
**Standard** : numéros mobiles de Chine continentale, cartes d’identité, cartes bancaires (contrôle Luhn), e-mails, IPv4/IPv6, clés API OpenAI/Anthropic/GitHub/AWS, Bearer Token, blocs de clés privées, champs mot de passe, identifiants URL.

**Strict** : toutes les règles standard + noms chinois, numéros QQ, ID WeChat, plaques d’immatriculation de Chine continentale.

## Fonctionnement
```
Entrée utilisateur (avec PII réelles) → messages stockés en clair

    ↓  sanitize_messages()

Le LLM reçoit [[PHONE_1]], [[EMAIL_1]]

    ↓  réponse LLM

Placeholders retournés → restore_message()
```
Restauration en texte original → écriture disque / affichage / exécution d’outils.
- **Masquage de confidentialité (réversible bidirectionnel)** : PII remplacées par des placeholders aléatoires en sortie et restaurées en entrée ; masquage indépendant à l’écriture disque.
- **Résistance à l’injection de placeholders** : jeton aléatoire cryptographique 64 bits + neutralisation côté entrée + isolation de session.
- **Masquage des journaux d’audit** : `hook_audit_log` masqué avant écriture + troncature + refus d’écriture en cas d’échec.

## Classification intelligente des paramètres d’outils
**Masqués** (paramètres texte pur, non utilisés pour l’exécution réelle) :
- `todo`, `ask_user_question`, `task_create`, `task_update`

**Non masqués** (chemins/commandes/URL réellement utilisés) :
- `run_read` / `run_write` / `run_edit` / `run_glob` / `run_grep` (chemins utilisés pour l’IO)
- `run_bash` / `background_run` (commandes exécutées)
- `run_webfetch` / `web_search` (URL réellement envoyées au réseau)
- `set_workspace` (chemin utilisé pour `chdir`)
- `load_skills` (noms de compétences énumérés)
- `agent` (contexte du sous-agent masqué indépendamment)
- `mcp_*` (sémantique inconnue, traitement conservateur)

**Tout est masqué à l’écriture disque** (le contenu disque n’est pas réexécuté ; priorité à la sécurité).

## Masquage à l’écriture disque
**Activé par défaut**, indépendant du masquage mémoire. Même avec `/privacy off` (pas de masquage mémoire), l’écriture disque applique au moins les règles standard.

**Caractéristiques clés** :
- Le masquage disque utilise une **table de mapping indépendante et à usage unique** — les placeholders sur disque **ne peuvent pas être restaurés**, car la table est jetée.
- En cas d’échec du masquage disque, **l’écriture en clair est refusée** (pas de dégradation, pas de saut silencieux).
- Si d’anciens fichiers de session contiennent du texte clair, ils sont automatiquement masqués et réécrits lors de la première sauvegarde.

**Désactivation** (non recommandé) : mettre `PERSIST_REDACT_ENABLED = False` dans `Baize.py`.

## Exemples
```
>>>降旨：/privacy test 我的手机号 13812345678，邮箱 a@b.com
原文：我的手机号 13812345678，邮箱 a@b.com
脱敏：我的手机号 [[PHONE_1]]，邮箱 [[EMAIL_1]]
还原：我的手机号 13812345678，邮箱 a@b.com

>>>降旨：/privacy status
[隐私脱敏]
当前模式 : 标准模式 (standard)
会话 ID : 7d2f5e91
启用规则数 : 34 / 41
活跃占位符 : 2
映射容量 : 2 / 2000
TTL : 86400 秒
LRU 淘汰 : 0
TTL 淘汰 : 0
脱敏调用次数: 3
还原调用次数: 3

>>>降旨：/privacy rules
[隐私脱敏规则清单] 共 41 条
【标准+严格】
[✓] phone_cn 中国大陆手机号 (standard,strict)
[✓] id_card_cn 中国大陆身份证号 (standard,strict)
[✓] jwt JWT Token (standard,strict)
...
【仅严格】
[✓] name_cn 中文姓名 (strict)
[✓] address_cn 中文详细地址 (strict)
...
用法：
/privacy rule-off <name> 禁用某条规则
/privacy rule-on <name> 重新启用
```

### Exemples de test
<div align="center">
Activer et configurer les fonctionnalités de confidentialité sur la version bureau -- 01
</div>

<p align="center">
  <img src="image/privary04.png" alt="Activer et configurer les fonctionnalités de confidentialité sur la version bureau" width="800" />
</p>

<div align="center">
Activer et configurer les fonctionnalités de confidentialité sur la version bureau -- 02
</div>

<p align="center">
  <img src="image/privary05.png" alt="Activer et configurer les fonctionnalités de confidentialité sur la version bureau" width="800" />
</p>

<div align="center">
Test de protection de la confidentialité des terminaux
</div>

<p align="center">
  <img src="image/privary06.jpg" alt="Test de protection de la confidentialité des terminaux" width="800" />
</p>

# ❓ FAQ
- **Q : Je ne sais pas utiliser le terminal.**
**R : Téléchargez la version bureau depuis le Microsoft Store. Recherchez Baize Agent et installez-le.**

- Q : Où saisir la clé ?
R : `~/.baize/.env`, pas le `.env` à la racine du projet.

- Q : Faut-il réinstaller après changement de backend ?
R : Non. Modifiez `active_provider` dans `~/.baize/config.toml`.

- Q : Ollama local nécessite-t-il une clé ?
R : Non. Choisissez `active_provider = "ollama"` et laissez `env_key` vide.

- Q : Comment changer le répertoire de travail ?
R : Dans la conversation, dites « switch to /path/to/project » ; Baize appellera l’outil `set_workspace`.

- Q : Que se passe-t-il si le contexte est trop long ?
R : Baize effectue automatiquement une compression à deux niveaux : troncature des anciens résultats d’outils, puis demande un résumé au LLM. Vous pouvez aussi lancer `/compact` manuellement.

- Q : Va-t-il supprimer mes fichiers par erreur ?
R : La liste blanche de commandes bloque par défaut les opérations dangereuses comme `rm -rf /` ; avant d’écrire un fichier, un diff est affiché et une confirmation est demandée.

- Q : Comment connecter Baize à SPSS ?
R : 1. Installez `pip install -r requirements-data.txt` ; 2. Définissez `SPSS_INSTALL_PATH` vers le répertoire d’installation SPSS ; 3. Activez le serveur spss dans `MCP/mcp_config.json`. Voir la section « Accès aux données (SPSS / SQL) ».

- Q : Que faire si `SPSS batch: NOT FOUND` apparaît ?
R : Cela signifie que le moteur SPSS n’a pas été trouvé. Vérifiez que `SPSS_INSTALL_PATH` pointe vers le répertoire contenant `stats.exe` ; si vous ne traitez que des fichiers `.sav`, vous pouvez ignorer cet avertissement (repli en mode fichier).

- Q : Quels logiciels supplémentaires pour connecter des bases SQL ?
R : Installez `atengk-mcp-server-rdbms` côté Python (`pip install` le fait automatiquement). **Les utilisateurs SQL Server doivent aussi installer Microsoft ODBC Driver 18 au niveau système**, impossible via pip.

- Q : Baize peut-il supprimer par erreur les données de ma base ?
R : Non. SQL MCP n’autorise par défaut que SELECT et bloque toutes les écritures au niveau AST. Il est fortement recommandé de créer un **compte de base de données en lecture seule** dédié à Baize comme double protection.

- Q : Les données des résultats SPSS peuvent-elles fuiter vers le LLM ?
R : Si le masquage de confidentialité est activé (`/privacy on`), les résultats d’outils sont automatiquement masqués (téléphones, e-mails, cartes d’identité, etc.) avant envoi au LLM. **Il est toutefois recommandé d’utiliser aussi un compte DB en lecture seule + un échantillonnage des données** (ne requêter que les champs nécessaires) pour réduire le risque.

- Q : Pourquoi Baize ralentit-il et consomme-t-il plus de tokens après ajout de SPSS/SQL ?
R : Parce que les définitions d’outils exposées par les serveurs MCP sont envoyées au LLM à chaque tour. SPSS a 60+ outils, soit environ 6000–12000 tokens de surcoût fixe. Si vos workflows habituels n’utilisent pas SPSS, mettez `enabled` à `false` et activez-le au besoin.

<pre>
██████╗  █████╗ ██╗███████╗███████╗
██████║ ██╔══██╗██║╚══███╔╝██╔════╝
██╔══██╗███████║██║  ███╔╝ █████╗  
██╔══██║██╔══██║██║ ███╔╝  ██╔══╝  
██████╔╝██║  ██║██║███████╗███████╗
██████╔╝██║  ██║██║███████╗███████║
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
</pre>

# 🤝 Contribution
Les Issues et PR sont bienvenues. Lisez CONTRIBUTOR.md avant de soumettre une PR.

**Thank you for every Contributor to Submit PR**
- Github Contributor :
[@wangyipeng0724](https://github.com/wangyipeng0724)

[![Contributors](https://contrib.rocks/image?repo=Xu123-Bob/Baize&v=2)](https://github.com/Xu123-Bob/Baize/graphs/contributors)

# Licence
MIT License

# Remerciements
- Ce projet est hébergé sur AtomGit en Chine : https://atomgit.com/Com_Xu/Baize
- Merci à AtomGit d’avoir inclus ce projet dans le programme d’incubation G-star.
- Merci aux contributeurs PR, aux abonnés Douyin et aux étudiants qui me suivent.
- Inspiré par d’excellents outils AI Coding comme Claude Code et Codex.
- Construit sur DeepSeek, OpenAI SDK et MCP.
- Merci à tous les développeurs qui parcourent la route du Vibe Coding.

# ☕ Sponsoring
Si Baize vous est utile, un sponsoring est bienvenu. Le développement indépendant prend beaucoup de temps. Le sponsoring ne modifiera pas le calendrier de mise à jour du produit. Merci de votre soutien !
<p align="center">
  <img src="image/support.jpg" alt="QR code WeChat" width="200" />
</p>

# Me contacter
- **Si Baize vous intéresse ou si vous souhaitez participer à une coopération open source, vous pouvez me contacter via les moyens suivants.**
- **Actuellement, je suis ouvert aux opportunités professionnelles. Si mes compétences correspondent à vos besoins, j’espère travailler avec vous.**

<p align="center">
  <img src="image/weixin.jpg" alt="QR code WeChat" width="200" />
</p>

<p align="center">Scannez le QR code WeChat et indiquez coopération open source Baize ou recrutement d’entreprise</p>

<p align="center">
  <img src="image/抖音.png" alt="QR code Douyin" width="200" />
</p>

<p align="center">Scannez le QR code Douyin pour suivre</p>
