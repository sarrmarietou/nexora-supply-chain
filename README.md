# 📦 NEXORA SUPPLY
## Supply Chain Intelligence Dashboard

**Une application de pilotage et d'analyse de la chaîne logistique développée avec Python, Streamlit, DuckDB et dbt.**

NEXORA SUPPLY est un projet de Data Analytics conçu pour explorer les données d'une chaîne d'approvisionnement, suivre les indicateurs clés de performance et faciliter la prise de décision opérationnelle.

L'application centralise plusieurs axes d'analyse dans un tableau de bord interactif : ventes, stocks, livraisons, fournisseurs et achats.

---

## 📊 Aperçu de l'application

### Vue générale
Vue synthétique des principaux indicateurs de performance de la chaîne logistique.

![Vue générale](screenshots/01-vue-generale.png)

### Analyse des ventes
Exploration des ventes et suivi des indicateurs commerciaux.

![Analyse des ventes](screenshots/02-analyse-ventes.png)

### Gestion des stocks
Suivi des niveaux de stock et analyse des indicateurs liés à la disponibilité des produits.

![Gestion des stocks](screenshots/03-gestion-stocks.png)

### Analyse des livraisons
Suivi des livraisons et analyse de leur statut.

![Analyse des livraisons](screenshots/04-livraisons.png)

### Fournisseurs et achats
Analyse des achats et exploration des données fournisseurs.

![Fournisseurs et achats](screenshots/05-fournisseurs-achats.png)

---

## 🎯 Objectifs du projet

- Centraliser les données de plusieurs domaines de la supply chain.
- Construire des indicateurs de suivi et de performance.
- Faciliter l'analyse des ventes, des stocks et des livraisons.
- Explorer les relations entre fournisseurs, achats et produits.
- Mettre à disposition une interface interactive pour faciliter l'exploitation des données.

## ⚙️ Fonctionnalités

| Module | Analyses proposées |
|---|---|
| Vue générale | Synthèse des indicateurs clés |
| Ventes | Analyse de l'activité commerciale |
| Gestion des stocks | Suivi des stocks et des produits |
| Livraisons | Suivi des statuts de livraison |
| Fournisseurs & achats | Analyse des achats et des fournisseurs |

## 🛠️ Stack technique

| Technologie | Utilisation |
|---|---|
| Python | Traitement et analyse des données |
| Streamlit | Développement de l'application interactive |
| DuckDB | Stockage et interrogation des données |
| SQL | Requêtes et transformations de données |
| dbt | Organisation des transformations analytiques |
| Pandas | Manipulation des données |
| Plotly | Visualisation interactive |
| Git / GitHub | Versionnement et gestion du projet |

## 🏗️ Architecture du projet

```text
nexora-supply-chain/
│
├── app/
│   └── streamlit_app.py
│
├── data/
│   └── raw/
│
├── dbt_project/
│   └── supply_chain_dbt/
│
├── scripts/
│
├── screenshots/
│   ├── 01-vue-generale.png
│   ├── 02-analyse-ventes.png
│   ├── 03-gestion-stocks.png
│   ├── 04-livraisons.png
│   └── 05-fournisseurs-achats.png
│
├── warehouse/
│
├── .gitignore
└── README.md
```

## 🚀 Installation et lancement

### 1. Cloner le dépôt

```bash
git clone https://github.com/sarrmarietou/nexora-supply-chain.git
cd nexora-supply-chain
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

Activer l'environnement :

**macOS / Linux**
```bash
source venv/bin/activate
```

**Windows**
```bash
venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install streamlit pandas duckdb plotly
```

### 4. Lancer l'application

```bash
streamlit run app/streamlit_app.py
```

L'application sera accessible à l'adresse :

`http://localhost:8501`

*Remarque : les dépendances complémentaires éventuelles du projet peuvent être installées selon la configuration de l'environnement.*

## 📁 Données

Le projet utilise des jeux de données fictifs et simulés à des fins de démonstration et de portfolio.

Ils couvrent notamment :
- Les commandes clients.
- Le suivi des livraisons.
- Les achats et approvisionnements.
- Le catalogue produits.
- Le référentiel fournisseurs.
- Les stocks entrepôt.

Aucune donnée confidentielle d'entreprise ou de client réel n'est utilisée.

## 💡 Compétences mises en œuvre

- Analyse exploratoire et compréhension des données.
- Manipulation et préparation des données avec Python.
- Interrogation des données avec SQL et DuckDB.
- Organisation des transformations analytiques avec dbt.
- Création de tableaux de bord interactifs.
- Data visualisation et suivi des KPI.
- Structuration et versionnement d'un projet data avec Git.

---

## 👩‍💻 À propos

Projet personnel de portfolio réalisé par **Mariétou SARR**, ingénieure en mathématiques et data.

Ce projet illustre ma capacité à concevoir une solution d'analyse de données de bout en bout, depuis l'organisation des données jusqu'à leur restitution dans une application interactive.

**Technologies : Python · SQL · DuckDB · dbt · Streamlit · Plotly**

[Voir le code source sur GitHub](https://github.com/sarrmarietou/nexora-supply-chain)