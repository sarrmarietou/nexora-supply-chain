import streamlit as st
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from pathlib import Path

# ============================================================
# NEXORA SUPPLY - SUPPLY CHAIN INTELLIGENCE
# ============================================================

st.set_page_config(
    page_title="NEXORA SUPPLY | Supply Chain Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "warehouse" / "supply_chain.duckdb"


@st.cache_resource
def get_connection():
    return duckdb.connect(str(DB_PATH), read_only=True)


con = get_connection()

PALETTE = ["#2563EB", "#06B6D4", "#8B5CF6", "#F59E0B", "#10B981"]

MONTHS_FR = [
    "janv.", "févr.", "mars", "avr.", "mai", "juin",
    "juil.", "août", "sept.", "oct.", "nov.", "déc."
]

MONTHS_FR_FULL = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre"
]

NBSP = "\u00a0"


# ============================================================
# FORMATAGE À LA FRANÇAISE
# ============================================================

def fmt_num(value, decimals=0):
    """27121673.4 -> '27 121 673' (espace insécable, virgule décimale)."""
    if value is None or pd.isna(value):
        value = 0
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "§").replace(".", ",").replace("§", NBSP)


def fmt_eur(value, decimals=0):
    return f"{fmt_num(value, decimals)}{NBSP}€"


def fmt_pct(value, decimals=1):
    return f"{fmt_num(value, decimals)}{NBSP}%"


def fmt_compact_eur(value):
    """874000 -> '874 k€' ; 27100000 -> '27,1 M€'."""
    if value >= 1_000_000:
        return f"{fmt_num(value / 1_000_000, 1)}{NBSP}M€"
    return f"{fmt_num(value / 1_000, 0)}{NBSP}k€"


def month_label(ts, full=False):
    names = MONTHS_FR_FULL if full else MONTHS_FR
    return f"{names[ts.month - 1]} {ts.year}"


def pct_delta(current, previous, label):
    """Texte de variation pour st.metric (vert si positif, rouge si négatif)."""
    if not previous:
        return None
    change = (current - previous) / previous * 100
    return f"{change:+.1f}".replace(".", ",") + f" % {label}"


def year_where(selected_year, column="sales_month"):
    if selected_year == "Toutes les années":
        return ""
    return f"WHERE YEAR({column}) = {int(selected_year)}"


# ============================================================
# IDENTITÉ VISUELLE
# ============================================================

st.markdown("""
<style>

/* ---------------- PAGE PRINCIPALE ---------------- */

.stApp {
    background-color: #F3F6FC;
}

/* Suppression de la barre supérieure Streamlit */
[data-testid="stHeader"] {
    display: none;
}

[data-testid="stToolbar"] {
    display: none;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* Utilisation de l'espace disponible */
.block-container {
    padding-top: 0.7rem !important;
    padding-bottom: 0.7rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 100% !important;
}

/* Espacement général */
div[data-testid="stVerticalBlock"] > div {
    gap: 0.55rem;
}

/* Titres */
h1, h2, h3, h4 {
    color: #101B35 !important;
}

h2 {
    font-size: 1.65rem !important;
    font-weight: 750 !important;
}

h3 {
    font-size: 1.25rem !important;
    font-weight: 700 !important;
}

[data-testid="stCaptionContainer"] {
    margin-top: -5px;
    color: #64748B;
}

/* ---------------- MENU LATÉRAL ---------------- */

[data-testid="stSidebar"] {
    background-color: #101B35;
}

[data-testid="stSidebar"] > div:first-child {
    background-color: #101B35;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #D7E1F2;
}

[data-testid="stSidebar"] hr {
    border-color: #52617D;
    margin-top: 1.2rem;
    margin-bottom: 1.2rem;
}

/* Nom de l'application */
.sidebar-brand {
    font-size: 27px;
    font-weight: 850;
    letter-spacing: 1px;
    color: #FFFFFF;
    margin-bottom: 2px;
}

.sidebar-subtitle {
    font-size: 11px;
    color: #AAB8D0;
    line-height: 1.5;
    margin-top: 0;
    margin-bottom: 5px;
}

/* Signature fixée en bas du menu */
.sidebar-footer {
    position: fixed;
    bottom: 22px;
    left: 18px;
    width: 238px;
    text-align: center;
    padding-top: 13px;
    border-top: 1px solid #52617D;
    color: #AAB8D0 !important;
    font-size: 11px;
    letter-spacing: 0.6px;
    font-weight: 600;
    background-color: #101B35;
    z-index: 999;
}

.sidebar-footer .sim-note {
    font-size: 10px;
    font-weight: 400;
    letter-spacing: 0.2px;
    color: #8FA0BF !important;
    margin-bottom: 8px;
}

/* ---------------- CARTES KPI ---------------- */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 14px 15px;
    border-radius: 12px;
    border: 1px solid #E1E8F2;
    box-shadow: 0 3px 10px rgba(16, 27, 53, 0.04);
    min-height: 118px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricLabel"] {
    font-size: 13px;
    font-weight: 650;
    color: #52617D !important;
}

div[data-testid="stMetricValue"] {
    font-size: 25px;
    font-weight: 750;
    color: #101B35;
}

div[data-testid="stMetricDelta"] {
    font-size: 12px;
    font-weight: 600;
}

/* Accents colorés des cartes KPI */
div[data-testid="stHorizontalBlock"] > div:nth-child(1)
div[data-testid="stMetric"] {
    border-top: 4px solid #2563EB;
}

div[data-testid="stHorizontalBlock"] > div:nth-child(2)
div[data-testid="stMetric"] {
    border-top: 4px solid #06B6D4;
}

div[data-testid="stHorizontalBlock"] > div:nth-child(3)
div[data-testid="stMetric"] {
    border-top: 4px solid #8B5CF6;
}

div[data-testid="stHorizontalBlock"] > div:nth-child(4)
div[data-testid="stMetric"] {
    border-top: 4px solid #F59E0B;
}

/* ---------------- BOUTONS D'AIDE (ⓘ) ---------------- */

div[data-testid="stPopover"] button,
[data-testid="stPopover"] > button {
    background: #FFFFFF;
    border: 1px solid #C9D6EA;
    border-radius: 8px;
    color: #2563EB !important;
    font-weight: 700;
    min-height: 2rem;
    padding: 0.1rem 0.7rem;
}

div[data-testid="stPopover"] button p {
    color: #2563EB !important;
    font-weight: 700;
}

div[data-testid="stPopover"] button svg {
    display: none;
}

/* ---------------- ENCADRÉ D'ANALYSE ---------------- */

.insight-box {
    background: #FFFFFF;
    border: 1px solid #E1E8F2;
    border-left: 4px solid #2563EB;
    border-radius: 10px;
    padding: 12px 16px;
    font-size: 14px;
    line-height: 1.55;
    color: #101B35;
    box-shadow: 0 3px 10px rgba(16, 27, 53, 0.035);
}

/* ---------------- GRAPHIQUES ---------------- */

div[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F2;
    border-radius: 12px;
    padding: 5px;
    box-shadow: 0 3px 10px rgba(16, 27, 53, 0.035);
    overflow: hidden;
}

/* ---------------- TABLEAUX ---------------- */

div[data-testid="stDataFrame"] {
    border: 1px solid #E1E8F2;
    border-radius: 10px;
}

/* ---------------- FILTRES ---------------- */

div[data-baseweb="select"] > div {
    border-radius: 8px;
    border-color: #D9E2EF;
}

/* ---------------- EXPANDERS ---------------- */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F2;
    border-radius: 10px;
}

/* ---------------- BOUTONS ---------------- */

.stButton button {
    border-radius: 8px;
}

/* Adaptation aux écrans moins larges */
@media (max-width: 900px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 19px;
    }

    .sidebar-footer {
        width: 200px;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def show_help(definition):
    """Petit bouton ⓘ avec une définition (utilisé à côté des titres)."""
    with st.popover("ⓘ"):
        st.write(definition)


def kpi_card(column, label, value, definition, delta=None):
    """Carte KPI : l'aide est l'icône native (?) de st.metric,
    et la variation s'affiche en vert / rouge sous la valeur."""
    with column:
        st.metric(
            label=label,
            value=value,
            delta=delta,
            help=definition
        )


def compact_plot(fig, height=300, legend=False):
    fig.update_layout(
        template="plotly_white",
        height=height,
        showlegend=legend,
        separators=", ",  # virgule décimale, espace pour les milliers
        margin=dict(
            l=25,
            r=20,
            t=25,
            b=25
        ),
        font=dict(
            family="Arial",
            color="#101B35",
            size=12
        ),
        title_font=dict(
            size=15,
            color="#101B35"
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF"
    )

    return fig


def load_sales_kpis(where_sql):
    """Retourne (CA, commandes, unités, panier moyen) pour un filtre SQL."""
    row = con.execute(f"""
        SELECT
            SUM(total_revenue),
            SUM(total_orders),
            SUM(total_quantity_sold),
            SUM(total_revenue) / NULLIF(SUM(total_orders), 0)
        FROM main.mart_sales_performance
        {where_sql}
    """).fetchone()

    return tuple(
        0.0 if value is None or pd.isna(value) else float(value)
        for value in row
    )


def build_revenue_insight(monthly):
    """Phrase d'analyse automatique sous le graphique du CA."""
    average = monthly["revenue"].mean()
    peak = monthly.loc[monthly["revenue"].idxmax()]
    low = monthly.loc[monthly["revenue"].idxmin()]
    spread = (peak["revenue"] - low["revenue"]) / average * 100 if average else 0

    parts = [
        f"<b>Lecture du graphique :</b> le chiffre d'affaires mensuel moyen "
        f"est de <b>{fmt_eur(average)}</b>.",
        f"Le pic est atteint en <b>{month_label(peak['sales_month'], True)}</b> "
        f"({fmt_eur(peak['revenue'])}) et le creux en "
        f"<b>{month_label(low['sales_month'], True)}</b> "
        f"({fmt_eur(low['revenue'])}), soit un écart de "
        f"{fmt_pct(spread, 0)} de la moyenne."
    ]

    if len(monthly) >= 12:
        last_6 = monthly["revenue"].tail(6).mean()
        previous_6 = monthly["revenue"].iloc[-12:-6].mean()

        if previous_6:
            change = (last_6 - previous_6) / previous_6 * 100
            direction = "au-dessus" if change >= 0 else "en dessous"
            parts.append(
                f"Sur les 6 derniers mois, le CA moyen est "
                f"<b>{fmt_pct(abs(change))} {direction}</b> "
                f"de celui des 6 mois précédents."
            )

    return " ".join(parts)


# ============================================================
# MENU LATÉRAL
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-brand">NEXORA</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-subtitle">'
        'Plateforme intelligente de pilotage Supply Chain'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption("SUPPLY CHAIN INTELLIGENCE")

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Sélectionner une page",
        [
            "Vue générale",
            "Analyse des ventes",
            "Gestion des stocks",
            "Livraisons",
            "Fournisseurs & Achats"
        ],
        label_visibility="collapsed"
    )

    # Signature et mention des données simulées, tout en bas du menu
    st.markdown(
        '<div class="sidebar-footer">'
        '<div class="sim-note">'
        'Données simulées à des fins de démonstration'
        '</div>'
        'DIRECTED BY MARIETOU SARR'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# PAGE 1 : VUE GÉNÉRALE
# ============================================================

if page == "Vue générale":

    # EN-TÊTE ET FILTRE ANNUEL

    heading_col, filter_col = st.columns([5, 2])

    with heading_col:

        st.markdown(
            "## Vue générale"
        )

        st.caption(
            "Indicateurs clés de performance de la Supply Chain"
        )

    available_years = con.execute("""
        SELECT DISTINCT YEAR(sales_month) AS year
        FROM main.mart_sales_performance
        WHERE sales_month IS NOT NULL
        ORDER BY year DESC
    """).df()

    years = (
        available_years["year"]
        .dropna()
        .astype(int)
        .tolist()
        if not available_years.empty else []
    )

    with filter_col:

        st.markdown("**Période d'analyse**")

        year_options = ["Toutes les années"] + years

        selected_year = st.selectbox(
            "Sélectionner une année",
            year_options,
            label_visibility="collapsed"
        )

    # INDICATEURS KPI

    revenue, orders, quantity, average_order = load_sales_kpis(
        year_where(selected_year)
    )

    # Variation vs année précédente (même période si l'année est incomplète)
    previous_kpis = None
    delta_label = ""
    comparison_note = ""

    if selected_year != "Toutes les années":

        selected = int(selected_year)

        last_month = con.execute(f"""
            SELECT MAX(MONTH(sales_month))
            FROM main.mart_sales_performance
            WHERE YEAR(sales_month) = {selected}
        """).fetchone()[0]

        if last_month:

            candidate = load_sales_kpis(
                f"WHERE YEAR(sales_month) = {selected - 1} "
                f"AND MONTH(sales_month) <= {int(last_month)}"
            )

            if candidate[0] > 0:
                previous_kpis = candidate
                delta_label = f"vs {selected - 1}"

                if int(last_month) < 12:
                    comparison_note = (
                        f"Variations calculées sur la même période que "
                        f"{selected - 1} (janv. – "
                        f"{MONTHS_FR[int(last_month) - 1]})."
                    )

    def delta_for(index, current):
        if previous_kpis is None:
            return None
        return pct_delta(current, previous_kpis[index], delta_label)

    st.markdown(" ")

    col1, col2, col3, col4 = st.columns(4)

    kpi_card(
        col1,
        "Chiffre d'affaires",
        fmt_eur(revenue),
        "Montant total généré par les ventes.",
        delta_for(0, revenue)
    )

    kpi_card(
        col2,
        "Commandes",
        fmt_num(orders),
        "Nombre total de commandes enregistrées.",
        delta_for(1, orders)
    )

    kpi_card(
        col3,
        "Unités vendues",
        fmt_num(quantity),
        "Nombre total d'articles vendus.",
        delta_for(2, quantity)
    )

    kpi_card(
        col4,
        "Panier moyen",
        fmt_eur(average_order, 2),
        "Montant moyen dépensé pour une commande. "
        "Il est calculé en divisant le chiffre d'affaires "
        "par le nombre de commandes.",
        delta_for(3, average_order)
    )

    if comparison_note:
        st.caption(comparison_note)

    st.markdown(" ")

    # GRAPHIQUE D'ÉVOLUTION

    title_col, help_col = st.columns([10, 1])

    title_col.markdown(
        "### Évolution du chiffre d'affaires"
    )

    with help_col:
        show_help(
            "Ce graphique montre comment évoluent les ventes "
            "au fil des mois. La ligne orange en pointillés est la "
            "moyenne mobile sur 3 mois : elle lisse les variations "
            "ponctuelles pour faire apparaître la tendance."
        )

    monthly_conditions = [
        "sales_month IS NOT NULL",
        """
        sales_month < (
            SELECT DATE_TRUNC('month', MAX(order_date))
            FROM main.stg_orders
        )
        """
    ]

    if selected_year != "Toutes les années":
        monthly_conditions.append(
            f"YEAR(sales_month) = {int(selected_year)}"
        )

    monthly_where_sql = " AND ".join(monthly_conditions)

    monthly_sales = con.execute(f"""
        SELECT
            sales_month,
            SUM(total_revenue) AS revenue
        FROM main.mart_sales_performance
        WHERE {monthly_where_sql}
        GROUP BY sales_month
        ORDER BY sales_month
    """).df()

    if not monthly_sales.empty:

        monthly_sales["sales_month"] = pd.to_datetime(
            monthly_sales["sales_month"]
        )

        monthly_sales["month_label"] = monthly_sales["sales_month"].apply(
            month_label
        )

        monthly_sales["ma3"] = (
            monthly_sales["revenue"].rolling(window=3).mean()
        )

        fig = px.line(
            monthly_sales,
            x="sales_month",
            y="revenue",
            markers=True,
            custom_data=["month_label"],
            labels={
                "sales_month": "Mois",
                "revenue": "Chiffre d'affaires (€)"
            }
        )

        fig.update_traces(
            name="Chiffre d'affaires",
            line=dict(
                color="#2563EB",
                width=3
            ),
            marker=dict(
                size=5,
                color="#101B35",
                line=dict(
                    color="#FFFFFF",
                    width=1
                )
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Chiffre d'affaires : %{y:,.0f} €"
                "<extra></extra>"
            )
        )

        # Moyenne mobile sur 3 mois
        if len(monthly_sales) >= 3:
            fig.add_trace(
                go.Scatter(
                    x=monthly_sales["sales_month"],
                    y=monthly_sales["ma3"],
                    mode="lines",
                    name="Moyenne mobile 3 mois",
                    line=dict(
                        color="#F59E0B",
                        width=3,
                        dash="dot"
                    ),
                    hovertemplate=(
                        "Moyenne mobile 3 mois : %{y:,.0f} €"
                        "<extra></extra>"
                    )
                )
            )

        # Annotations du pic et du creux
        peak = monthly_sales.loc[monthly_sales["revenue"].idxmax()]
        low = monthly_sales.loc[monthly_sales["revenue"].idxmin()]

        fig.add_annotation(
            x=peak["sales_month"],
            y=peak["revenue"],
            text=f"<b>Pic</b> : {peak['month_label']}<br>"
                 f"{fmt_compact_eur(peak['revenue'])}",
            showarrow=True,
            arrowhead=2,
            arrowcolor="#10B981",
            ax=0,
            ay=-45,
            font=dict(size=11, color="#065F46"),
            bgcolor="#ECFDF5",
            bordercolor="#10B981",
            borderwidth=1,
            borderpad=3
        )

        fig.add_annotation(
            x=low["sales_month"],
            y=low["revenue"],
            text=f"<b>Creux</b> : {low['month_label']}<br>"
                 f"{fmt_compact_eur(low['revenue'])}",
            showarrow=True,
            arrowhead=2,
            arrowcolor="#DC2626",
            ax=0,
            ay=45,
            font=dict(size=11, color="#991B1B"),
            bgcolor="#FEF2F2",
            bordercolor="#DC2626",
            borderwidth=1,
            borderpad=3
        )

        # Étiquettes de l'axe des mois en français
        step = 6 if len(monthly_sales) > 18 else 3 if len(monthly_sales) > 8 else 1
        tick_dates = monthly_sales["sales_month"].iloc[::step]

        y_min = monthly_sales["revenue"].min()
        y_max = monthly_sales["revenue"].max()

        fig = compact_plot(
            fig,
            height=440,
            legend=True
        )

        fig.update_layout(
            hovermode="closest",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            margin=dict(l=25, r=20, t=45, b=25),
            xaxis=dict(
                showgrid=False,
                title="Mois",
                tickmode="array",
                tickvals=tick_dates.tolist(),
                ticktext=[month_label(d) for d in tick_dates]
            ),
            yaxis=dict(
                gridcolor="#E9EEF6",
                title="Chiffre d'affaires (€)",
                range=[y_min * 0.92, y_max * 1.07]
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Axe vertical tronqué pour mettre en évidence les variations. "
            "Le dernier mois, encore incomplet, est exclu du graphique."
        )

        st.markdown(
            f'<div class="insight-box">'
            f'{build_revenue_insight(monthly_sales)}'
            f'</div>',
            unsafe_allow_html=True
        )

    else:

        st.info(
            "Aucune donnée disponible pour cette sélection."
        )

    # ------------------------------------------------------
    # DEUXIÈME LIGNE : CATÉGORIES ET TOP 5 PRODUITS
    # ------------------------------------------------------

    st.markdown(" ")

    sales_where = year_where(selected_year, "s.sales_month")

    home_category = con.execute(f"""
        SELECT
            COALESCE(p.category, 'Non classé') AS category,
            SUM(s.total_revenue) AS revenue
        FROM main.mart_sales_performance s
        LEFT JOIN main.stg_products p
            ON s.product_id = p.product_id
        {sales_where}
        GROUP BY COALESCE(p.category, 'Non classé')
        ORDER BY revenue DESC
    """).df()

    home_top = con.execute(f"""
        SELECT
            p.product_name,
            SUM(s.total_revenue) AS revenue
        FROM main.mart_sales_performance s
        LEFT JOIN main.stg_products p
            ON s.product_id = p.product_id
        {sales_where}
        GROUP BY p.product_id, p.product_name
        ORDER BY revenue DESC
        LIMIT 5
    """).df()

    home_col1, home_col2 = st.columns(2)

    with home_col1:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown("#### Chiffre d'affaires par catégorie")

        with help_col:
            show_help(
                "Répartition du chiffre d'affaires entre les "
                "grandes familles de produits."
            )

        if not home_category.empty:

            fig_home_cat = px.bar(
                home_category,
                x="category",
                y="revenue",
                color="category",
                text=home_category["revenue"].map(fmt_compact_eur),
                color_discrete_sequence=PALETTE,
                labels={
                    "category": "Catégorie",
                    "revenue": "Chiffre d'affaires (€)"
                }
            )

            fig_home_cat.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            fig_home_cat = compact_plot(fig_home_cat, height=320)

            fig_home_cat.update_layout(
                showlegend=False,
                margin=dict(l=25, r=20, t=35, b=25),
                xaxis=dict(title="Catégorie", showgrid=False),
                yaxis=dict(
                    title="Chiffre d'affaires (€)",
                    gridcolor="#E9EEF6"
                )
            )

            st.plotly_chart(
                fig_home_cat,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.info("Aucune donnée disponible pour cette sélection.")

    with home_col2:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown("#### Top 5 des produits")

        with help_col:
            show_help(
                "Les cinq produits qui génèrent le plus de "
                "chiffre d'affaires sur la période sélectionnée."
            )

        if not home_top.empty:

            home_top = home_top.sort_values("revenue")

            fig_home_top = px.bar(
                home_top,
                x="revenue",
                y="product_name",
                orientation="h",
                text=home_top["revenue"].map(fmt_compact_eur),
                color_discrete_sequence=["#2563EB"],
                labels={
                    "revenue": "Chiffre d'affaires (€)",
                    "product_name": "Produit"
                }
            )

            fig_home_top.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            fig_home_top = compact_plot(fig_home_top, height=320)

            fig_home_top.update_layout(
                margin=dict(l=25, r=60, t=35, b=25),
                xaxis=dict(
                    title="Chiffre d'affaires (€)",
                    gridcolor="#E9EEF6"
                ),
                yaxis=dict(title="")
            )

            st.plotly_chart(
                fig_home_top,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.info("Aucune donnée disponible pour cette sélection.")


# ============================================================
# PAGE 2 : ANALYSE DES VENTES
# ============================================================

elif page == "Analyse des ventes":

    title_col, help_col = st.columns([10, 1])

    title_col.markdown("## Analyse des ventes")

    with help_col:

        with st.popover("ⓘ Aide"):

            st.write(
                "Cette page permet d'étudier les ventes "
                "selon les catégories et les produits."
            )

            st.write(
                "**Catégorie :** famille à laquelle appartient un produit."
            )

            st.write(
                "**Quantité vendue :** nombre d'articles vendus."
            )

            st.write(
                "**Top 10 :** classement des dix produits "
                "qui génèrent le plus de chiffre d'affaires."
            )

    st.caption(
        "Performance commerciale par catégorie et par produit"
    )

    category_sales = con.execute("""
        SELECT
            p.category,
            SUM(s.total_revenue) AS revenue,
            SUM(s.total_quantity_sold) AS quantity
        FROM main.mart_sales_performance s
        LEFT JOIN main.stg_products p
            ON s.product_id = p.product_id
        GROUP BY p.category
        ORDER BY revenue DESC
    """).df()

    col1, col2 = st.columns(2)

    # CHIFFRE D'AFFAIRES PAR CATÉGORIE

    with col1:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown(
            "#### Chiffre d'affaires par catégorie"
        )

        with help_col:
            show_help(
                "Une catégorie regroupe plusieurs produits "
                "qui appartiennent à une même famille."
            )

        fig_category = px.bar(
            category_sales,
            x="category",
            y="revenue",
            color="category",
            text_auto=".2s",
            color_discrete_sequence=PALETTE,
            labels={
                "category": "Catégorie",
                "revenue": "Chiffre d'affaires (€)"
            }
        )

        fig_category = compact_plot(
            fig_category,
            height=300
        )

        fig_category.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            fig_category,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    # QUANTITÉS VENDUES

    with col2:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown(
            "#### Quantités vendues par catégorie"
        )

        with help_col:
            show_help(
                "Ce graphique présente la répartition des articles "
                "vendus entre les différentes catégories."
            )

        fig_quantity = px.pie(
            category_sales,
            names="category",
            values="quantity",
            hole=0.55,
            color_discrete_sequence=PALETTE
        )

        fig_quantity = compact_plot(
            fig_quantity,
            height=300,
            legend=True
        )

        st.plotly_chart(
            fig_quantity,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    # TOP 10 DES PRODUITS

    top_products = con.execute("""
        SELECT
            p.product_name,
            p.category,
            SUM(s.total_revenue) AS revenue,
            SUM(s.total_quantity_sold) AS quantity
        FROM main.mart_sales_performance s
        LEFT JOIN main.stg_products p
            ON s.product_id = p.product_id
        GROUP BY
            p.product_id,
            p.product_name,
            p.category
        ORDER BY revenue DESC
        LIMIT 10
    """).df()

    title_col, help_col = st.columns([10, 1])

    title_col.markdown(
        "#### Top 10 des produits par chiffre d'affaires"
    )

    with help_col:
        show_help(
            "Classement des dix produits qui génèrent "
            "le plus de revenus grâce aux ventes."
        )

    fig_top = px.bar(
        top_products.sort_values("revenue"),
        x="revenue",
        y="product_name",
        color="category",
        orientation="h",
        color_discrete_sequence=PALETTE,
        labels={
            "revenue": "Chiffre d'affaires (€)",
            "product_name": "Produit",
            "category": "Catégorie"
        }
    )

    fig_top = compact_plot(
        fig_top,
        height=330,
        legend=True
    )

    fig_top.update_layout(
        xaxis=dict(
            gridcolor="#E9EEF6",
            title="Chiffre d'affaires (€)"
        ),
        yaxis=dict(
            title=""
        )
    )

    st.plotly_chart(
        fig_top,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    with st.expander("Afficher le détail des performances"):

        display_products = top_products.copy()

        display_products["revenue"] = (
            display_products["revenue"].map(
                lambda x: fmt_eur(x, 2)
            )
        )

        display_products["quantity"] = (
            display_products["quantity"].map(fmt_num)
        )

        display_products = display_products.rename(
            columns={
                "product_name": "Produit",
                "category": "Catégorie",
                "revenue": "Chiffre d'affaires",
                "quantity": "Quantités vendues"
            }
        )

        st.dataframe(
            display_products,
            use_container_width=True,
            hide_index=True,
            height=260
        )


# ============================================================
# PAGE 3 : GESTION DES STOCKS
# ============================================================

elif page == "Gestion des stocks":

    title_col, help_col = st.columns([10, 1])

    title_col.markdown("## Gestion des stocks")

    with help_col:

        with st.popover("ⓘ Aide"):

            st.write(
                "**Stock :** quantité de produits conservée dans un entrepôt."
            )

            st.write(
                "**Stock disponible :** quantité qui peut encore être vendue."
            )

            st.write(
                "**Référence :** code permettant d'identifier un produit."
            )

            st.write(
                "**Rupture de stock :** situation dans laquelle "
                "un produit n'est plus disponible."
            )

            st.write(
                "**Seuil de réapprovisionnement :** niveau de stock "
                "à partir duquel il faut prévoir une nouvelle commande."
            )

            st.write(
                "**Réapprovisionnement :** action de commander "
                "des produits pour reconstituer le stock."
            )

    st.caption(
        "Suivi des disponibilités, des ruptures "
        "et des besoins de réapprovisionnement"
    )

    # DONNÉES

    inventory = con.execute("""
        SELECT *
        FROM main.mart_inventory_analysis
    """).df()

    # FILTRES

    filter_col1, filter_col2 = st.columns(2)

    warehouses = ["Tous les entrepôts"] + sorted(
        inventory["warehouse_location"]
        .dropna()
        .unique()
        .tolist()
    )

    categories = ["Toutes les catégories"] + sorted(
        inventory["category"]
        .dropna()
        .unique()
        .tolist()
    )

    with filter_col1:

        selected_warehouse = st.selectbox(
            "Entrepôt",
            warehouses
        )

    with filter_col2:

        selected_category = st.selectbox(
            "Catégorie",
            categories
        )

    filtered_inventory = inventory.copy()

    if selected_warehouse != "Tous les entrepôts":

        filtered_inventory = filtered_inventory[
            filtered_inventory["warehouse_location"]
            == selected_warehouse
        ]

    if selected_category != "Toutes les catégories":

        filtered_inventory = filtered_inventory[
            filtered_inventory["category"]
            == selected_category
        ]

    # KPI STOCKS

    total_stock = filtered_inventory["stock_quantity"].sum()

    available_stock = filtered_inventory["available_quantity"].sum()

    out_of_stock = (
        filtered_inventory["stock_status"] == "Out of Stock"
    ).sum()

    low_stock = (
        filtered_inventory["stock_status"] == "Low Stock"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    kpi_card(
        col1,
        "Stock total",
        fmt_num(total_stock),
        "Quantité totale de produits enregistrés dans les stocks."
    )

    kpi_card(
        col2,
        "Stock disponible",
        fmt_num(available_stock),
        "Quantité de produits actuellement disponible pour la vente."
    )

    kpi_card(
        col3,
        "Références en rupture",
        fmt_num(out_of_stock),
        "Nombre de produits dont le stock est épuisé."
    )

    kpi_card(
        col4,
        "Stocks faibles",
        fmt_num(low_stock),
        "Nombre de produits dont le niveau de stock est faible."
    )

    st.markdown(" ")

    # GRAPHIQUES AGRANDIS

    chart_col1, chart_col2 = st.columns(2)

    # STOCK DISPONIBLE PAR ENTREPÔT

    with chart_col1:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown(
            "#### Stock disponible par entrepôt"
        )

        with help_col:
            show_help(
                "Un entrepôt est un lieu où les marchandises "
                "sont stockées avant leur distribution."
            )

        warehouse_stock = (
            filtered_inventory
            .groupby(
                "warehouse_location",
                as_index=False
            )
            .agg(
                stock_quantity=("stock_quantity", "sum"),
                available_quantity=("available_quantity", "sum"),
                reserved_quantity=("reserved_quantity", "sum")
            )
        )

        fig_warehouse = px.bar(
            warehouse_stock,
            x="warehouse_location",
            y="available_quantity",
            color="warehouse_location",
            text_auto=True,
            color_discrete_sequence=[
                "#2563EB",
                "#06B6D4",
                "#8B5CF6",
                "#10B981",
                "#F59E0B"
            ],
            labels={
                "warehouse_location": "Entrepôt",
                "available_quantity": "Stock disponible"
            }
        )

        fig_warehouse = compact_plot(
            fig_warehouse,
            height=355
        )

        fig_warehouse.update_layout(
            showlegend=False,
            xaxis=dict(
                title="Entrepôt",
                showgrid=False
            ),
            yaxis=dict(
                title="Quantité disponible",
                gridcolor="#E9EEF6"
            )
        )

        st.plotly_chart(
            fig_warehouse,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    # ÉTAT GÉNÉRAL DES STOCKS

    with chart_col2:

        title_col, help_col = st.columns([10, 1])

        title_col.markdown(
            "#### État général des stocks"
        )

        with help_col:
            show_help(
                "Ce graphique montre la répartition des produits "
                "selon leur niveau de disponibilité."
            )

        status_counts = (
            filtered_inventory["stock_status"]
            .value_counts()
            .reset_index()
        )

        status_counts.columns = [
            "stock_status",
            "count"
        ]

        status_labels = {
            "Healthy Stock": "Stock normal",
            "Low Stock": "Stock faible",
            "Out of Stock": "Rupture de stock"
        }

        status_counts["stock_status"] = (
            status_counts["stock_status"].map(status_labels)
        )

        fig_status = px.pie(
            status_counts,
            names="stock_status",
            values="count",
            hole=0.55,
            color="stock_status",
            color_discrete_map={
                "Stock normal": "#2563EB",
                "Stock faible": "#F59E0B",
                "Rupture de stock": "#DC2626"
            }
        )

        fig_status.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hole=0.55
        )

        fig_status = compact_plot(
            fig_status,
            height=355,
            legend=True
        )

        st.plotly_chart(
            fig_status,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    # ALERTES DE RÉAPPROVISIONNEMENT

    alerts = filtered_inventory[
        filtered_inventory["reorder_alert"] == 1
    ].copy()

    alerts = alerts.sort_values(
        "available_quantity",
        ascending=True
    ).head(10)

    with st.expander(
        f"Alertes de réapprovisionnement ({len(alerts)})"
    ):

        st.caption(
            "Produits qui nécessitent une nouvelle commande "
            "pour éviter une rupture de stock."
        )

        if not alerts.empty:

            alerts_display = alerts[
                [
                    "product_name",
                    "category",
                    "warehouse_location",
                    "available_quantity",
                    "reorder_level",
                    "stock_status"
                ]
            ].copy()

            alerts_display = alerts_display.rename(
                columns={
                    "product_name": "Produit",
                    "category": "Catégorie",
                    "warehouse_location": "Entrepôt",
                    "available_quantity": "Stock disponible",
                    "reorder_level": "Seuil de réapprovisionnement",
                    "stock_status": "Statut"
                }
            )

            alerts_display["Statut"] = (
                alerts_display["Statut"].replace({
                    "Out of Stock": "Rupture",
                    "Low Stock": "Stock faible"
                })
            )

            st.dataframe(
                alerts_display,
                use_container_width=True,
                hide_index=True,
                height=260
            )

        else:

            st.success(
                "Aucune alerte de réapprovisionnement "
                "pour cette sélection."
            )



# ============================================================
# PAGE 4 : LIVRAISONS
# ============================================================

elif page == "Livraisons":

    # --------------------------------------------------------
    # EN-TÊTE
    # --------------------------------------------------------

    title_col, help_col = st.columns([10, 1])

    title_col.markdown("## Performance des livraisons")

    with help_col:
        with st.popover("ⓘ Aide"):
            st.write(
                "**Expédition :** colis confié à un transporteur."
            )
            st.write(
                "**Taux de livraison :** part des expéditions livrées."
            )
            st.write(
                "**En retard :** expédition dont le statut indique un retard."
            )
            st.write(
                "**Délai moyen :** durée entre l'expédition et la livraison."
            )

    st.caption(
        "Suivi des volumes, des statuts et de la ponctualité des livraisons"
    )

    # --------------------------------------------------------
    # CHARGEMENT DES DONNÉES
    # --------------------------------------------------------

    deliveries = con.execute("""
        SELECT
            delivery_id,
            carrier,
            shipping_date,
            delivery_date,
            delivery_status
        FROM main.stg_deliveries
    """).df()

    if deliveries.empty:

        st.warning(
            "Aucune donnée de livraison disponible."
        )

    else:

        deliveries["shipping_date"] = pd.to_datetime(
            deliveries["shipping_date"],
            errors="coerce"
        )

        deliveries["delivery_date"] = pd.to_datetime(
            deliveries["delivery_date"],
            errors="coerce"
        )

        deliveries["shipping_year"] = (
            deliveries["shipping_date"].dt.year
        )

        # ----------------------------------------------------
        # FILTRES
        # ----------------------------------------------------

        st.markdown(" ")

        filter_col1, filter_col2 = st.columns([1, 1])

        available_years = sorted(
            deliveries["shipping_year"]
            .dropna()
            .astype(int)
            .unique()
            .tolist(),
            reverse=True
        )

        year_options = ["Toutes les années"] + available_years

        carrier_options = ["Tous les transporteurs"] + sorted(
            deliveries["carrier"]
            .dropna()
            .unique()
            .tolist()
        )

        with filter_col1:
            selected_year = st.selectbox(
                "Année d'expédition",
                year_options,
                key="delivery_year"
            )

        with filter_col2:
            selected_carrier = st.selectbox(
                "Transporteur",
                carrier_options,
                key="delivery_carrier"
            )

        filtered_deliveries = deliveries.copy()

        if selected_year != "Toutes les années":

            filtered_deliveries = filtered_deliveries[
                filtered_deliveries["shipping_year"]
                == int(selected_year)
            ]

        if selected_carrier != "Tous les transporteurs":

            filtered_deliveries = filtered_deliveries[
                filtered_deliveries["carrier"]
                == selected_carrier
            ]

        st.markdown(" ")

        if filtered_deliveries.empty:

            st.warning(
                "Aucune livraison ne correspond aux filtres sélectionnés."
            )

        else:

            # ------------------------------------------------
            # CALCUL DES INDICATEURS
            # ------------------------------------------------

            total_deliveries = len(filtered_deliveries)

            delivered_count = int(
                (
                    filtered_deliveries["delivery_status"]
                    == "Delivered"
                ).sum()
            )

            delayed_count = int(
                (
                    filtered_deliveries["delivery_status"]
                    == "Delayed"
                ).sum()
            )

            in_transit_count = int(
                (
                    filtered_deliveries["delivery_status"]
                    == "In Transit"
                ).sum()
            )

            delivery_rate = (
                delivered_count / total_deliveries * 100
                if total_deliveries else 0
            )

            completed = filtered_deliveries[
                (
                    filtered_deliveries["delivery_status"]
                    == "Delivered"
                )
                & filtered_deliveries["shipping_date"].notna()
                & filtered_deliveries["delivery_date"].notna()
            ].copy()

            if not completed.empty:

                completed["delivery_days"] = (
                    completed["delivery_date"]
                    - completed["shipping_date"]
                ).dt.total_seconds() / 86400

                average_days = completed["delivery_days"].mean()

            else:

                average_days = 0

            # ------------------------------------------------
            # KPI
            # ------------------------------------------------

            k1, k2, k3, k4 = st.columns(4)

            kpi_card(
                k1,
                "Expéditions",
                fmt_num(total_deliveries),
                "Nombre total d'expéditions correspondant aux filtres."
            )

            kpi_card(
                k2,
                "Taux de livraison",
                fmt_pct(delivery_rate),
                "Pourcentage des expéditions ayant le statut Delivered."
            )

            kpi_card(
                k3,
                "Livraisons en retard",
                fmt_num(delayed_count),
                "Nombre d'expéditions dont le statut est Delayed."
            )

            kpi_card(
                k4,
                "Délai moyen",
                f"{fmt_num(average_days, 1)} jours",
                "Durée moyenne entre l'expédition et la livraison "
                "pour les colis livrés."
            )

            st.markdown(" ")

            # ------------------------------------------------
            # PRÉPARATION DES STATUTS
            # ------------------------------------------------

            status_labels = {
                "Delivered": "Livrée",
                "In Transit": "En transit",
                "Delayed": "En retard",
                "Processing": "En préparation",
                "Cancelled": "Annulée"
            }

            status_colors = {
                "Livrée": "#2563EB",
                "En transit": "#06B6D4",
                "En retard": "#F59E0B",
                "En préparation": "#8B5CF6",
                "Annulée": "#94A3B8"
            }

            status_order = [
                "Delivered",
                "In Transit",
                "Delayed",
                "Processing",
                "Cancelled"
            ]

            status_data = (
                filtered_deliveries["delivery_status"]
                .value_counts()
                .reindex(status_order, fill_value=0)
                .rename_axis("status")
                .reset_index(name="count")
            )

            status_data = status_data[
                status_data["count"] > 0
            ].copy()

            status_data["status_fr"] = (
                status_data["status"].map(status_labels)
            )

            # ------------------------------------------------
            # GRAPHIQUES : DEUX COLONNES ÉQUILIBRÉES
            # ------------------------------------------------

            chart_col1, chart_col2 = st.columns(2, gap="large")

            # ------------------------------------------------
            # GRAPHIQUE 1 : RÉPARTITION DES STATUTS
            # ------------------------------------------------

            with chart_col1:

                title_col, help_col = st.columns([10, 1])

                title_col.markdown(
                    "#### Répartition des statuts"
                )

                with help_col:
                    show_help(
                        "Répartition des expéditions selon leur état : "
                        "livrée, en transit, en retard, en préparation "
                        "ou annulée."
                    )

                if not status_data.empty:

                    fig_status = px.pie(
                        status_data,
                        names="status_fr",
                        values="count",
                        hole=0.64,
                        color="status_fr",
                        color_discrete_map=status_colors,
                        custom_data=["count"]
                    )

                    fig_status.update_traces(
                        textposition="inside",
                        textinfo="percent",
                        insidetextfont=dict(
                            size=12,
                            color="#FFFFFF"
                        ),
                        marker=dict(
                            line=dict(
                                color="#FFFFFF",
                                width=3
                            )
                        ),
                        hovertemplate=(
                            "<b>%{label}</b><br>"
                            "Expéditions : %{value:,.0f}<br>"
                            "Part : %{percent}"
                            "<extra></extra>"
                        ),
                        sort=False
                    )

                    fig_status.add_annotation(
                        text=(
                            f"<b>{fmt_num(total_deliveries)}</b>"
                            "<br><span style='font-size:11px'>Expéditions</span>"
                        ),
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(
                            size=19,
                            color="#101B35",
                            family="Arial"
                        )
                    )

                    fig_status = compact_plot(
                        fig_status,
                        height=370,
                        legend=True
                    )

                    fig_status.update_layout(
                        showlegend=True,
                        legend=dict(
                            orientation="v",
                            yanchor="middle",
                            y=0.5,
                            xanchor="left",
                            x=1.02,
                            font=dict(size=11)
                        ),
                        margin=dict(
                            l=15,
                            r=100,
                            t=25,
                            b=20
                        )
                    )

                    st.plotly_chart(
                        fig_status,
                        use_container_width=True,
                        config={"displayModeBar": False}
                    )

                else:

                    st.info(
                        "Aucun statut de livraison disponible."
                    )

            # ------------------------------------------------
            # GRAPHIQUE 2 : ÉVOLUTION MENSUELLE
            # ------------------------------------------------

            with chart_col2:

                title_col, help_col = st.columns([10, 1])

                title_col.markdown(
                    "#### Évolution mensuelle des expéditions"
                )

                with help_col:
                    show_help(
                        "Ce graphique montre le nombre d'expéditions "
                        "enregistrées chaque mois."
                    )

                monthly_deliveries = (
                    filtered_deliveries
                    .dropna(subset=["shipping_date"])
                    .assign(
                        shipping_month=lambda d: (
                            d["shipping_date"]
                            .dt.to_period("M")
                            .dt.to_timestamp()
                        )
                    )
                    .groupby(
                        "shipping_month",
                        as_index=False
                    )
                    .agg(
                        total_deliveries=(
                            "delivery_id",
                            "count"
                        )
                    )
                    .sort_values("shipping_month")
                )

                if not monthly_deliveries.empty:

                    monthly_deliveries["month_label"] = (
                        monthly_deliveries["shipping_month"]
                        .apply(month_label)
                    )

                    fig_monthly = go.Figure()

                    fig_monthly.add_trace(
                        go.Scatter(
                            x=monthly_deliveries["shipping_month"],
                            y=monthly_deliveries["total_deliveries"],
                            mode="lines+markers",
                            name="Expéditions",
                            line=dict(
                                color="#2563EB",
                                width=3,
                                shape="spline",
                                smoothing=0.7
                            ),
                            marker=dict(
                                size=8,
                                color="#06B6D4",
                                line=dict(
                                    color="#FFFFFF",
                                    width=2
                                )
                            ),
                            fill="tozeroy",
                            fillcolor="rgba(37, 99, 235, 0.08)",
                            customdata=monthly_deliveries[
                                ["month_label"]
                            ],
                            hovertemplate=(
                                "<b>%{customdata[0]}</b><br>"
                                "Expéditions : %{y:,.0f}"
                                "<extra></extra>"
                            )
                        )
                    )

                    fig_monthly = compact_plot(
                        fig_monthly,
                        height=370
                    )

                    # Espacement des libellés de mois
                    step = (
                        6 if len(monthly_deliveries) > 18
                        else 3 if len(monthly_deliveries) > 8
                        else 1
                    )

                    tick_dates = (
                        monthly_deliveries["shipping_month"]
                        .iloc[::step]
                    )

                    fig_monthly.update_layout(
                        showlegend=False,
                        hovermode="x unified",
                        margin=dict(
                            l=45,
                            r=20,
                            t=25,
                            b=45
                        ),
                        xaxis=dict(
                            title="Mois",
                            showgrid=False,
                            tickmode="array",
                            tickvals=tick_dates.tolist(),
                            ticktext=[
                                month_label(date)
                                for date in tick_dates
                            ]
                        ),
                        yaxis=dict(
                            title="Nombre d'expéditions",
                            gridcolor="#E9EEF6",
                            rangemode="tozero",
                            zeroline=False
                        )
                    )

                    st.plotly_chart(
                        fig_monthly,
                        use_container_width=True,
                        config={"displayModeBar": False}
                    )

                else:

                    st.info(
                        "Aucune date d'expédition disponible "
                        "pour construire l'évolution mensuelle."
                    )

            # ------------------------------------------------
            # SYNTHÈSE DE L'ACTIVITÉ
            # ------------------------------------------------

            st.markdown(" ")

            st.markdown("#### Synthèse des livraisons")

            delivered_pct = (
                delivered_count / total_deliveries * 100
                if total_deliveries else 0
            )

            delayed_pct = (
                delayed_count / total_deliveries * 100
                if total_deliveries else 0
            )

            transit_pct = (
                in_transit_count / total_deliveries * 100
                if total_deliveries else 0
            )

            st.markdown(
                f"""
                <div class="insight-box">
                    <b>Lecture de la performance :</b>
                    sur les <b>{fmt_num(total_deliveries)}</b>
                    expéditions sélectionnées,
                    <b>{fmt_pct(delivered_pct)}</b> ont été livrées,
                    <b>{fmt_pct(delayed_pct)}</b> sont en retard
                    et <b>{fmt_pct(transit_pct)}</b> sont encore en transit.
                    Le délai moyen observé pour les livraisons terminées
                    est de <b>{fmt_num(average_days, 1)} jours</b>.
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(" ")

            # ------------------------------------------------
            # DÉTAIL DES LIVRAISONS
            # ------------------------------------------------

            with st.expander("Afficher le détail des livraisons"):

                delivery_display = filtered_deliveries[
                    [
                        "delivery_id",
                        "carrier",
                        "shipping_date",
                        "delivery_date",
                        "delivery_status"
                    ]
                ].copy()

                delivery_display = delivery_display.rename(
                    columns={
                        "delivery_id": "Référence",
                        "carrier": "Transporteur",
                        "shipping_date": "Date d'expédition",
                        "delivery_date": "Date de livraison",
                        "delivery_status": "Statut"
                    }
                )

                delivery_display["Statut"] = (
                    delivery_display["Statut"].map(
                        status_labels
                    ).fillna(delivery_display["Statut"])
                )

                delivery_display["Date d'expédition"] = (
                    delivery_display["Date d'expédition"]
                    .dt.strftime("%d/%m/%Y")
                    .fillna("—")
                )

                delivery_display["Date de livraison"] = (
                    delivery_display["Date de livraison"]
                    .dt.strftime("%d/%m/%Y")
                    .fillna("—")
                )

                st.dataframe(
                    delivery_display,
                    use_container_width=True,
                    hide_index=True,
                    height=300
                )



# ============================================================
# PAGE 5 : FOURNISSEURS & ACHATS
# ============================================================

elif page == "Fournisseurs & Achats":

    title_col, help_col = st.columns([10, 1])
    title_col.markdown("## Fournisseurs & Achats")

    with help_col:
        with st.popover("ⓘ Aide"):
            st.write("**Fournisseur :** entreprise qui fournit les produits ou les marchandises.")
            st.write("**Coût d'achat :** montant dépensé pour acquérir les marchandises.")
            st.write("**Commande en attente :** commande qui n'est pas encore finalisée.")
            st.write("**Coût unitaire moyen :** coût moyen d'une unité achetée.")
            st.write("**Note fournisseur :** évaluation moyenne attribuée au fournisseur.")

    st.caption(
        "Suivi des dépenses, des commandes et de la performance des fournisseurs"
    )

    # --------------------------------------------------------
    # CHARGEMENT DES DONNÉES
    # --------------------------------------------------------

    suppliers = con.execute("""
        SELECT
            supplier_id,
            supplier_name,
            country,
            supplier_rating,
            payment_terms_days,
            total_purchase_orders,
            total_quantity_ordered,
            total_procurement_cost,
            average_unit_cost,
            completed_orders,
            pending_orders
        FROM main.mart_supplier_performance
    """).df()

    procurement = con.execute("""
        SELECT
            procurement_month,
            product_id,
            product_name,
            category,
            supplier_id,
            supplier_name,
            warehouse_id,
            total_purchase_orders,
            total_quantity_ordered,
            total_procurement_cost,
            average_unit_cost,
            completed_orders,
            pending_orders
        FROM main.mart_procurement_analysis
    """).df()

    if suppliers.empty or procurement.empty:

        st.warning(
            "Les données fournisseurs ou achats ne sont pas disponibles."
        )

    else:

        procurement["procurement_month"] = pd.to_datetime(
            procurement["procurement_month"],
            errors="coerce"
        )

        procurement["procurement_year"] = (
            procurement["procurement_month"].dt.year
        )

        # ----------------------------------------------------
        # FILTRES
        # ----------------------------------------------------

        years = sorted(
            procurement["procurement_year"]
            .dropna()
            .astype(int)
            .unique()
            .tolist(),
            reverse=True
        )

        countries = sorted(
            suppliers["country"]
            .dropna()
            .unique()
            .tolist()
        )

        filter_col1, filter_col2 = st.columns(2)

        with filter_col1:

            selected_year = st.selectbox(
                "Année des achats",
                ["Toutes les années"] + years,
                key="procurement_year_filter"
            )

        with filter_col2:

            selected_country = st.selectbox(
                "Pays des fournisseurs",
                ["Tous les pays"] + countries,
                key="supplier_country_filter"
            )

        filtered_procurement = procurement.copy()
        filtered_suppliers = suppliers.copy()

        if selected_year != "Toutes les années":

            filtered_procurement = filtered_procurement[
                filtered_procurement["procurement_year"]
                == int(selected_year)
            ]

        if selected_country != "Tous les pays":

            filtered_suppliers = filtered_suppliers[
                filtered_suppliers["country"] == selected_country
            ]

            allowed_supplier_ids = filtered_suppliers[
                "supplier_id"
            ].unique()

            filtered_procurement = filtered_procurement[
                filtered_procurement["supplier_id"].isin(
                    allowed_supplier_ids
                )
            ]

        # ----------------------------------------------------
        # INDICATEURS CLÉS
        # ----------------------------------------------------

        # On conserve uniquement les fournisseurs présents
        # dans les achats correspondant aux filtres.
        active_supplier_ids = filtered_procurement[
            "supplier_id"
        ].dropna().unique()

        filtered_suppliers = filtered_suppliers[
            filtered_suppliers["supplier_id"].isin(
                active_supplier_ids
            )
        ]

        total_suppliers = filtered_suppliers["supplier_id"].nunique()

        total_orders = filtered_procurement[
            "total_purchase_orders"
        ].sum()

        total_spend = filtered_procurement[
            "total_procurement_cost"
        ].sum()

        total_quantity = filtered_procurement[
            "total_quantity_ordered"
        ].sum()

        average_unit_cost = (
            total_spend / total_quantity
            if total_quantity else 0
        )

        k1, k2, k3, k4 = st.columns(4)

        kpi_card(
            k1,
            "Fournisseurs",
            fmt_num(total_suppliers),
            "Nombre de fournisseurs présents dans la sélection."
        )

        kpi_card(
            k2,
            "Commandes d'achat",
            fmt_num(total_orders),
            "Nombre de commandes d'achat comptabilisées."
        )

        kpi_card(
            k3,
            "Coût total des achats",
            fmt_eur(total_spend),
            "Montant total des achats sur la période sélectionnée."
        )

        kpi_card(
            k4,
            "Coût unitaire moyen",
            fmt_eur(average_unit_cost, 2),
            "Coût total des achats divisé par la quantité totale commandée."
        )

        st.markdown(" ")

        # ----------------------------------------------------
        # GRAPHIQUES
        # ----------------------------------------------------

        chart_col1, chart_col2 = st.columns(2)

        # DÉPENSES PAR CATÉGORIE

        with chart_col1:

            st.markdown("#### Dépenses par catégorie")

            category_spend = (
                filtered_procurement
                .groupby("category", as_index=False)
                .agg(
                    total_cost=(
                        "total_procurement_cost",
                        "sum"
                    )
                )
                .sort_values(
                    "total_cost",
                    ascending=False
                )
            )

            fig_category = px.bar(
                category_spend,
                x="category",
                y="total_cost",
                color="category",
                text_auto=".2s",
                color_discrete_sequence=PALETTE,
                labels={
                    "category": "Catégorie",
                    "total_cost": "Coût des achats (€)"
                }
            )

            fig_category = compact_plot(
                fig_category,
                height=355
            )

            fig_category.update_layout(
                showlegend=False,
                xaxis_title="Catégorie",
                yaxis_title="Coût des achats (€)"
            )

            st.plotly_chart(
                fig_category,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        # ÉVOLUTION MENSUELLE

        with chart_col2:

            st.markdown("#### Évolution mensuelle des achats")

            monthly_procurement = (
                filtered_procurement
                .dropna(subset=["procurement_month"])
                .groupby(
                    "procurement_month",
                    as_index=False
                )
                .agg(
                    total_cost=(
                        "total_procurement_cost",
                        "sum"
                    )
                )
                .sort_values("procurement_month")
            )

            fig_monthly = px.line(
                monthly_procurement,
                x="procurement_month",
                y="total_cost",
                markers=True,
                labels={
                    "procurement_month": "Mois",
                    "total_cost": "Coût des achats (€)"
                }
            )

            fig_monthly.update_traces(
                line=dict(
                    color="#2563EB",
                    width=3
                ),
                marker=dict(
                    size=5,
                    color="#06B6D4"
                )
            )

            fig_monthly = compact_plot(
                fig_monthly,
                height=355
            )

            fig_monthly.update_layout(
                xaxis_title="Mois",
                yaxis_title="Coût des achats (€)"
            )

            st.plotly_chart(
                fig_monthly,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        # ----------------------------------------------------
        # CLASSEMENT DES FOURNISSEURS
        # ----------------------------------------------------

        st.markdown("#### Classement des fournisseurs")

        st.caption(
            "Les 10 fournisseurs ayant les montants d'achats les plus élevés."
        )

        supplier_performance = (
            filtered_procurement
            .groupby(
                ["supplier_id", "supplier_name"],
                as_index=False
            )
            .agg(
                total_cost=(
                    "total_procurement_cost",
                    "sum"
                ),
                total_orders=(
                    "total_purchase_orders",
                    "sum"
                ),
                total_quantity=(
                    "total_quantity_ordered",
                    "sum"
                ),
                pending_orders=(
                    "pending_orders",
                    "sum"
                )
            )
        )

        supplier_performance = supplier_performance.merge(
            filtered_suppliers[
                [
                    "supplier_id",
                    "country",
                    "supplier_rating",
                    "payment_terms_days"
                ]
            ],
            on="supplier_id",
            how="left"
        )

        supplier_performance = (
            supplier_performance
            .sort_values(
                "total_cost",
                ascending=False
            )
            .head(10)
        )

        supplier_display = supplier_performance.rename(
            columns={
                "supplier_name": "Fournisseur",
                "country": "Pays",
                "supplier_rating": "Note",
                "payment_terms_days": "Délai de paiement (jours)",
                "total_orders": "Commandes d'achat",
                "total_quantity": "Quantités commandées",
                "total_cost": "Coût total (€)",
                "pending_orders": "Commandes en attente"
            }
        )

        if not supplier_display.empty:

            supplier_display["Coût total (€)"] = (
                supplier_display["Coût total (€)"]
                .map(lambda value: fmt_eur(value, 2))
            )

            supplier_display["Note"] = (
                supplier_display["Note"]
                .map(
                    lambda value: (
                        f"{fmt_num(value, 2)}/5"
                        if pd.notna(value)
                        else "—"
                    )
                )
            )

            supplier_display = supplier_display.drop(
                columns=["supplier_id"]
            )

            st.dataframe(
                supplier_display,
                use_container_width=True,
                hide_index=True,
                height=350
            )

        else:

            st.info(
                "Aucun fournisseur ne correspond aux filtres sélectionnés."
            )