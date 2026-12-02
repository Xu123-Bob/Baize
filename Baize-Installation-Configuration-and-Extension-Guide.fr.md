# Baize : Guide d'installation, de configuration et d'extension

> Ce document résume l'installation de Baize, le démarrage rapide, la configuration API, les commandes intégrées, l'accès aux données, les mécanismes d'extension, la structure des répertoires et la référence des variables d'environnement.

## Table des matières

- [1. Installation](#1-installation)
- [2. Démarrage rapide](#2-démarrage-rapide)
- [3. Configuration API](#3-configuration-api)
- [4. Commandes intégrées](#4-commandes-intégrées)
- [5. Accès aux données](#5-accès-aux-données)
- [6. Mécanismes d'extension](#6-mécanismes-dextension)
- [7. Structure des répertoires](#7-structure-des-répertoires)
- [8. Référence des variables d'environnement](#8-référence-des-variables-denvironnement)

---

## 1. Installation

### 1.1 Prérequis

- Python 3.10+ (`tomllib` intégré à partir de 3.11 ; sous 3.10, installer `tomli`)
- pip

### 1.2 Installation depuis les sources

#### Option 1 : installer depuis le dépôt Git avec pip

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

Après l'installation, appuyez sur `Win + R`, saisissez `cmd` et exécutez :

```bash
baize
```

#### Option 2 : télécharger le ZIP

Sur la page du dépôt, cliquez sur `<> Code` → `Download ZIP`.

Après extraction, entrez dans le répertoire :

```bash
cd repertoire-extrait
pip install -r requirements.txt
python -m Baize
```

Ensuite, appuyez sur `Win + R`, saisissez `cmd`, ouvrez la CLI et tapez `baize` pour lancer.

Alternativement, après avoir téléchargé et extrait le ZIP, entrez dans le répertoire et exécutez :

```bash
pip install .
```

Ensuite, appuyez sur `Win + R`, saisissez `cmd`, ouvrez la CLI et tapez `baize` pour lancer.

### 1.3 Facultatif : installer les dépendances d'accès aux données

Si vous souhaitez que Baize pilote SPSS ou des bases de données SQL, installez :

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` contient :

- `spss-studio-mcp` : serveur MCP d'analyse statistique SPSS (nécessite IBM SPSS Statistics installé localement)
- `atengk-mcp-server-rdbms` : serveur MCP de bases de données relationnelles génériques (PostgreSQL / MySQL / SQL Server / Oracle / DM, etc.)
- `pyodbc` : binding Python ODBC requis par SQL Server

Ou, si le projet est installé via `pyproject.toml`, utilisez les extras :

```bash
pip install -e ".[data]"          # Installer toutes les dépendances d'accès aux données
pip install -e ".[spss]"          # SPSS uniquement
pip install -e ".[sql]"           # SQL générique uniquement
pip install -e ".[sql-mssql]"     # SQL Server uniquement (inclut pyodbc)
```

> ⚠️ **Utilisateurs SQL Server** : `pyodbc` n'est que le binding Python. Microsoft ODBC Driver 18 for SQL Server doit également être installé au niveau système.
>
> ⚠️ **Utilisateurs SPSS** : `spss-studio-mcp` n'est qu'une couche pont MCP. IBM SPSS Statistics (version 20–31) doit être installé et licencié localement, et la variable d'environnement `SPSS_INSTALL_PATH` doit pointer vers le répertoire d'installation de SPSS. L'analyse SPSS complète est principalement prise en charge sous Windows. Sous Linux/macOS, Baize peut basculer en « mode fichier » (lire les fichiers `.sav`, inspecter les métadonnées, prévisualiser les données, mais sans analyse statistique).

### 1.4 Facultatif : déploiement en ligne

#### 1.4.1 Image Docker

- Téléchargez Docker Desktop (Windows / macOS) ou Docker Engine (Docker CE) pour serveur Linux
- Téléchargement : <https://docs.docker.com/get-started/get-docker/>
- Installation rapide sous Linux :

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

Suivez les indications de l'IA pour l'utilisation détaillée.

#### 1.4.2 Principes de déploiement

- Modifications à intrusion minimale isolant physiquement le CLI local et l'environnement Web
- Les clés API et historiques de chat du CLI et du Web sont totalement isolés via la variable d'environnement `BAIZE_HOME` dans `config.py`
- Conteneurisation Docker et développement full-stack : le backend utilise FastAPI ; l'état de session exécute l'`agent_loop` synchrone dans un thread d'arrière-plan via `asyncio.to_thread` ; l'authentification de sécurité utilise REST API et WebSocket
- Si les images Docker de base se téléchargent lentement, remplacez par `docker.m.daocloud.io`
- `docker-compose.yml` monte quatre volumes de données : `baize-config`, `baize-workspace`, `baize-sessions`, `baize-logs`
- Configuration serveur recommandée : 2 cœurs et 4 Go de RAM ou plus (2 cœurs et 2 Go est juste ; les tâches Agent complexes peuvent provoquer un OOM)

#### 1.4.3 Capture de déploiement

Interface de démarrage de Baize Web :

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="Interface de démarrage de Baize Web" width="800" />
</p>

---

## 2. Démarrage rapide

### 2.1 Premier lancement

```bash
baize
```

Au premier lancement, Baize génère automatiquement deux fichiers de configuration :

```text
~/.baize/config.toml   # Configuration du backend (DeepSeek / OpenAI / Ollama)
~/.baize/.env          # Fichier de clés secrètes
```

Chemin Windows :

```text
C:\Users\votre-nom-utilisateur\.baize\
```

### 2.2 Démarrage réussi

Après configuration, redémarrez :

```bash
baize
```

Si vous voyez le logo noir et or et le message de bienvenue, le démarrage a réussi.

### 2.3 Exemples d'utilisation

À l'invite `>>>降旨：`, décrivez votre demande en langage naturel :

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. Configuration API

### 3.1 Sélectionner un backend

Ouvrez `~/.baize/config.toml` et modifiez `active_provider` (obligatoire) :

```toml
# Fichier de configuration Baize
# Modifiez active_provider pour changer de backend
# Valeurs : "deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

active_provider = "deepseek"

[model_providers.deepseek]
name = "DeepSeek"
base_url = "https://api.deepseek.com"
env_key = "DEEPSEEK_API_KEY"
model = "deepseek-flash"

[model_providers.qwen]
name = "Qwen"
base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
env_key = "DASHSCOPE_API_KEY"
model = "qwen-plus"

[model_providers.kimi]
name = "Kimi"
base_url = "https://api.moonshot.cn/v1"
env_key = "MOONSHOT_API_KEY"
model = "kimi-k2.7-code"

[model_providers.glm]
name = "GLM"
base_url = "https://open.bigmodel.cn/api/paas/v4"
env_key = "ZHIPUAI_API_KEY"
model = "glm-4-plus"

[model_providers.openai]
name = "OpenAI"
base_url = "https://api.openai.com/v1"
env_key = "OPENAI_API_KEY"
model = "gpt-4o"

[model_providers.ollama]
name = "Ollama (local)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 Saisir les clés

Modifiez `~/.baize/.env`.

Pour utiliser un LLM donné, supprimez le `#` initial de ce LLM et ajoutez `#` devant les autres pour verrouiller la sortie de leurs API. Saisissez la clé API et enregistrez. Elle ne prend effet qu'après enregistrement :

```env
# ============================================================
# Fichier de clés secrètes Baize
# ============================================================
# Renseignez uniquement la clé du backend souhaité ; laissez le reste commenté.
# Les noms de variables doivent correspondre à env_key dans config.toml.
#
# Emplacement :
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\votre-nom-utilisateur\.baize\.env
# ============================================================

# ---------- DeepSeek (backend par défaut) ----------
# Obtenir une clé : https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI ou toute API compatible OpenAI (facultatif) ----------
# Compatible avec Groq, Qwen, Moonshot, Zhipu, OpenAI, etc.
# Remarque : base_url se configure dans [model_providers.xxx] de config.toml, pas ici
# OPENAI_API_KEY=

# ---------- Qwen (facultatif) ----------
# Obtenir une clé : https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot (facultatif) ----------
# Obtenir une clé : https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM (facultatif) ----------
# Obtenir une clé : https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- Passerelle personnalisée (facultatif) ----------
# CUSTOM_API_KEY=

# ---------- Ollama (modèle local, aucune clé requise) ----------
# Assurez-vous simplement qu'Ollama tourne sur localhost:11434
```

### 3.3 Redémarrer

```bash
baize
```

Si vous voyez le logo noir et or et le message de bienvenue, le démarrage a réussi.

### 3.4 Modèle local Ollama (coût zéro)

Utilisez Ollama local au lieu des API cloud :

```bash
# 1. Installer Ollama : https://ollama.com/download

# 2. Télécharger un modèle
ollama pull qwen2.5:7b

# 3. Démarrer le service Ollama
ollama serve

# 4. Modifier ~/.baize/config.toml
active_provider = "ollama"

# 5. Démarrer Baize
baize
```

Modèles recommandés : `qwen2.5:7b` (chinois performant), `llama3.1:8b`, `deepseek-r1:7b`.

---

## 4. Commandes intégrées

- `/exit`, `/quit` : quitter Baize
- `/clear` : effacer l'historique de chat, les tâches, les pensées et les enregistrements d'outils
- `/compact` : compresser manuellement le contexte (à utiliser lorsque la conversation est trop longue)
- `/commit` : enregistrer la session actuelle et la commit dans Git (si dans un dépôt Git)
- `/lang` : afficher la langue actuelle ; `/lang en` passe à l'anglais (accepte le code ou le nom de langue)
- `/skills` : lister toutes les compétences disponibles
- `/skills reload` : recharger le répertoire des compétences utilisateur
- `/unload` : décharger la compétence active actuelle
- `/show thought` : afficher l'intégralité des pensées
- `/show tool` : afficher les enregistrements d'appels d'outils
- `/show all` : afficher tout l'historique de session
- `/nom-competence` : charger une compétence spécifique (correspondance floue prise en charge)
- `/privacy` : contrôle du masquage de confidentialité (`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`)
- `/privacy rule-off <name>` : désactiver une règle de masquage (ex. `/privacy rule-off phone_intl`)
- `/privacy rule-on <name>` : réactiver une règle

---

## 5. Accès aux données

Baize se connecte aux logiciels d'analyse de données d'entreprise via **MCP (Model Context Protocol)**. Le programme principal ne nécessite aucune modification : il suffit d'enregistrer un serveur dans `MCP/mcp_config.json`.

### 5.1 Exemples d'utilisation de l'accès aux données

Après avoir configuré SPSS / SQL, vous pouvez les piloter en langage naturel :

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 Accès à SPSS

#### Prérequis

- IBM SPSS Statistics installé localement (version 20–31 ; Windows recommandé)
- SPSS licencié et capable de démarrer normalement

#### Étapes de configuration

1. **Trouver le répertoire d'installation de SPSS** : le chemin par défaut est généralement `C:\Program Files\IBM\SPSS Statistics\` suivi du numéro de version (ex. 31).

2. **Définir la variable d'environnement** (dans `.env` ou les variables d'environnement système) :

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **Vérifier l'état** :

```bash
spss-studio-mcp status
```

Sortie attendue :

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **Enregistrer dans `MCP/mcp_config.json`** :

```json
{
  "mcpServers": [
    {
      "name": "spss",
      "command": "spss-studio-mcp",
      "args": ["serve", "--transport", "stdio"],
      "env": {
        "SPSS_INSTALL_PATH": "C:\\Program Files\\IBM\\SPSS Statistics\\31"
      },
      "enabled": true
    }
  ]
}
```

#### Si `SPSS batch: NOT FOUND` apparaît

Cela signifie que `spss-studio-mcp` n'a pas trouvé le moteur SPSS, mais `pyreadstat` + `pandas` fonctionnent. Baize passe alors en **mode fichier** :

- Peut lire `.sav`, inspecter les métadonnées, prévisualiser les données, convertir CSV ↔ SAV
- Ne peut pas exécuter de statistiques (t-test, régression, ANOVA, etc.)

Solution : configurer correctement `SPSS_INSTALL_PATH` dans `MCP/mcp_config.json`, ou accepter la dégradation en mode fichier.

### 5.3 Accès à SQL

#### Bases de données prises en charge

PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, DM, Kingbase, TiDB, OceanBase, etc. (basé sur les drivers SQLAlchemy 2.0).

#### Étapes de configuration

1. **Préparer un compte de base de données en lecture seule** (fortement recommandé) :

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **Préparer la chaîne de connexion** :

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **Enregistrer dans `MCP/mcp_config.json`** :

```json
{
  "mcpServers": [
    {
      "name": "sql",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": {
        "DATABASE_URL": "postgresql+psycopg://baize_ro:pwd@localhost:5432/prod"
      },
      "enabled": true
    }
  ]
}
```

#### Garde-fous de sécurité intégrés

`atengk-mcp-server-rdbms` fournit plusieurs couches de protection :

- **Garde SELECT au niveau AST** : utilise `sqlglot` pour analyser l'arbre syntaxique et bloquer physiquement les opérations d'écriture telles que `DELETE/UPDATE/DROP/TRUNCATE`.
- **Injection automatique de LIMIT** : les requêtes sans limite de lignes ajoutent obligatoirement `LIMIT 100`, évitant les débordements mémoire dus aux lectures de table complète.
- **Lecture seule par défaut** : les opérations d'écriture doivent être explicitement autorisées via `--allow-dml` / `--allow-ddl`.
- **Blocage des injections SQL** : la couche AST rejette les instructions malveillantes construites par concaténation de chaînes.

#### Configurer plusieurs bases de données à la fois

Pour connecter plusieurs bases de données, enregistrez plusieurs serveurs :

```json
{
  "mcpServers": [
    {
      "name": "sql_prod",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": { "DATABASE_URL": "${SQL_PROD_DATABASE_URL}" },
      "enabled": true
    },
    {
      "name": "sql_warehouse",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": { "DATABASE_URL": "${SQL_DW_DATABASE_URL}" },
      "enabled": true
    }
  ]
}
```

Baize fusionne automatiquement tous leurs outils dans `MATERTOOLS`, et le LLM les sélectionne selon la tâche.

---

## 6. Mécanismes d'extension

Baize prend en charge quatre méthodes d'extension. Placez-les dans le répertoire de travail actuel pour qu'elles prennent effet.

### 6.1 Compétences (Skills)

Écrivez les connaissances métier dans `./skills/nom-competence/SKILL.md` ; l'IA les charge proactivement pour les tâches complexes.

```markdown
---
name: pandas-eda
description: Bonnes pratiques pour l'analyse exploratoire de données avec pandas
tags: data,python
---

# Guide Pandas EDA

## Étapes principales

1. `df.info()` pour inspecter les types de champs et les valeurs manquantes
2. `df.describe()` pour les statistiques descriptives
...
```

Vous pouvez aussi la charger manuellement avec `/pandas-eda`.

### 6.2 Sous-agents (Subagents)

Définissez des sous-agents spécialisés dans `./subagent/nom-role/AGENT.md` ; l'agent principal peut déléguer des tâches via l'outil `agent`.

```markdown
---
name: code-reviewer
description: Réviseur de code strict
---

Vous êtes un réviseur de code senior. Priorisez :

1. Conditions limites et gestion des exceptions
2. Fuites de ressources
3. Sécurité de concurrence
...
```

### 6.3 Hooks

Placez dans `./hooks/` :

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

Ils reçoivent une entrée JSON et renvoient une décision :

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Les hooks Python peuvent appeler directement les API intégrées (voir les fonctions `hook_*` dans `Baize.py`).

### 6.4 Serveurs MCP

Configurez des serveurs d'outils externes dans `./MCP/mcp_config.json` :

```json
{
  "mcpServers": [
    {
      "name": "filesystem",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
      "env": {},
      "enabled": true
    }
  ]
}
```

---

## 7. Structure des répertoires

```text
baize-agent/
├── pyproject.toml              # Configuration de packaging
├── requirements-data.txt       # Dépendances d'accès aux données (facultatif)
├── requirements-data           # Dépendances d'accès aux données
├── README.md
├── tests/                      # Tests (non inclus dans le paquet)
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # Exemple de variables d'environnement
├── .gitignore
└── agent/                      # Paquet principal
    ├── logo_*                  # Logos de l'interface de connexion
    ├── LOGO和启动交互界面       # Images de logo de l'interface de démarrage
    ├── __init__.py             # Version
    ├── Baize.py                # Programme principal et Agent Loop
    ├── config.py               # Chargement de configuration multi-backend
    ├── ui_theme.py             # Thème de rendu CLI
    ├── utils.py                # Utilitaires généraux
    ├── logo.txt
    ├── skills/                 # Compétences intégrées
    ├── subagent/               # Sous-agents intégrés
    ├── core/                   # Logique centrale (sans effets de bord, testable unitairement)
    │   ├── __init__.py
    │   ├── history.py          # Nettoyage d'historique / estimation de tokens / compression
    │   └── privacy.py          # Masquage de confidentialité : détection PII / remplacement par jetons / restauration réversible
    ├── hooks/                  # Hooks intégrés
    └── MCP/                    # Client et configuration MCP
        ├── __init__.py
        ├── mcp_client.py       # Client MCP
        └── mcp_config.json     # Configuration MCP
```

---

## 8. Référence des variables d'environnement

### 8.1 Variables d'environnement générales

| Variable | Description | Valeur par défaut |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | Clé API DeepSeek | — |
| `DEEPSEEK_BASE_URL` | Endpoint DeepSeek | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | Clé API compatible OpenAI | — |
| `OPENAI_BASE_URL` | Endpoint compatible OpenAI | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | URL du service Ollama | `http://localhost:11434` |

Écrivez ces variables dans `~/.baize/.env` ; aucune modification du profil shell n'est nécessaire.

### 8.2 Variables d'environnement pour l'analyse de données

| Variable | Description | Valeur par défaut |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | Répertoire d'installation d'IBM SPSS Statistics | — (mode fichier si non défini) |
| `DATABASE_URL` | Chaîne de connexion à la base de données pour SQL MCP | — (lue par le serveur MCP) |

Écrivez ces variables dans `MCP/mcp_config.json`.