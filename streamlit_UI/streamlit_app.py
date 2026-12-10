import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

import altair as alt
import pandas as pd
import streamlit as st

from main import ServiceNowAssistant


# =========================================================
# 1. SAARTHI BRAND IDENTITY
# =========================================================

AUBERGINE = "#301934"
DEEP_PLUM = "#211426"
PLUM = "#725477"
TANGERINE = "#F28C28"
LIGHT_ORANGE = "#3A2A3D"
IVORY = "#17121B"
WHITE = "#F4EDF5"
MUTED = "#B9AABD"
BORDER = "#44364A"

PALETTE = [
    AUBERGINE,
    TANGERINE,
    "#B68BC0",
    "#D8A06B",
    "#92729D",
    "#D8C7D7",
]

BRAND_NAME = "SAARTHI"

BRAND_FULL_NAME = (
    "ServiceNow Analytics and AI Reasoning "
    "for Ticket Handling and Insights"
)


# =========================================================
# 2. STREAMLIT CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SAARTHI | ServiceNow AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 3. GLOBAL STYLING
# =========================================================

st.markdown(
    """
    <style>

    @import url(
    'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Cormorant+Garamond:ital,wght@1,400;1,500&family=DM+Sans:wght@400;500;600;700&display=swap'
    );

    :root {
        --aubergine: #F4EDF5;
        --deep-plum: #17121B;
        --plum: #B9AABD;
        --orange: #F28C28;
        --light-orange: #3A2A3D;
        --ivory: #17121B;
        --white: #F4EDF5;
        --muted: #B9AABD;
        --border: #44364A;
        --surface: #241B29;
        --surface-raised: #34263A;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 78% 8%,
                rgba(114, 84, 119, 0.18) 0%,
                transparent 34%
            ),
            radial-gradient(
                circle at 12% 88%,
                rgba(242, 140, 40, 0.055) 0%,
                transparent 30%
            ),
            #17121B;
        color: var(--aubergine);
    }

    /* GLOBAL TYPOGRAPHY */

    h1, h2, h3, h4, h5, h6,
    p, label, li, [data-testid="stMarkdownContainer"] {
        color: var(--aubergine);
    }

    h1, h2, h3 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        letter-spacing: -0.045em;
        font-weight: 700;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: rgba(23, 18, 27, 0.75);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: #1D1622;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: transparent;
        color: var(--aubergine);
        border: 1px solid transparent;
        border-radius: 999px;
        text-align: left;
        padding: 0.65rem 0.9rem;
        font-size: 0.82rem;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: var(--light-orange);
        border-color: rgba(242,140,40,0.3);
        color: #F4EDF5;
        transform: translateX(2px);
    }

    .brand-container {
        padding: 0.7rem 0 1.5rem;
    }

    .sidebar-footer {
        border-top: 1px solid var(--border);
        padding-top: 1.2rem;
        margin-top: 2rem;
        color: var(--muted);
        font-size: 0.72rem;
    }

    /* HERO */

    .hero {
        position: relative;
        overflow: hidden;
        background:
            radial-gradient(
                circle at 90% 10%,
                rgba(242,140,40,0.14),
                transparent 38%
            ),
            linear-gradient(135deg, #2B2031 0%, #241B29 58%, #211A27 100%);
        border: 1px solid #49384E;
        border-radius: 30px;
        padding: 3.5rem 3.2rem;
        margin-bottom: 2.5rem;
        box-shadow: 0 14px 45px rgba(0,0,0,0.22);
    }

    .hero-eyebrow {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.67rem;
        font-weight: 700;
        letter-spacing: 0.17em;
        color: #C2AEC8;
        text-transform: uppercase;
        margin-bottom: 1.5rem;
    }

    .hero h1 {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #F4EDF5 !important;
        font-size: clamp(2.5rem, 5vw, 4.8rem);
        font-weight: 700;
        letter-spacing: -0.065em;
        line-height: 1.04;
        margin: 0;
    }

    .hero h1 span {
        color: var(--orange);
        font-family: 'Cormorant Garamond', serif;
        font-style: italic;
        font-weight: 500;
        letter-spacing: -0.035em;
    }

    .hero p {
        color: #C4B7C8;
        font-size: 0.96rem;
        max-width: 620px;
        line-height: 1.85;
        margin-top: 1.4rem;
    }

    .hero-brand {
        color: #B9AABD;
        font-size: 0.75rem;
        letter-spacing: 0.04em;
        margin-top: 1.5rem;
        line-height: 1.6;
    }

    /* SECTION HEADINGS */

    .section-heading {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.25rem;
        font-weight: 700;
        letter-spacing: -0.04em;
        color: #F4EDF5;
        margin: 2rem 0 0.35rem;
    }

    .section-subtitle {
        font-size: 0.83rem;
        color: var(--muted);
        margin-bottom: 1.2rem;
    }

    /* FEATURE CARDS */

    .feature-card {
        background: #241B29;
        border: 1px solid #44364A;
        border-radius: 24px;
        padding: 1.5rem;
        min-height: 155px;
        transition: all 0.25s ease;
        box-shadow: 0 5px 22px rgba(0,0,0,0.14);
    }

    .feature-card:hover {
        border-color: rgba(242,140,40,0.55);
        box-shadow: 0 12px 30px rgba(0,0,0,0.24);
        transform: translateY(-3px);
    }

    .feature-icon {
        display: inline-flex;
        background: #3A2A3D;
        color: #F28C28;
        padding: 0.7rem;
        border-radius: 50%;
        font-size: 1.1rem;
        margin-bottom: 1rem;
    }

    .feature-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        color: #F4EDF5;
        font-size: 0.98rem;
        letter-spacing: -0.025em;
    }

    .feature-desc {
        color: var(--muted);
        font-size: 0.8rem;
        line-height: 1.7;
        margin-top: 0.5rem;
    }

    /* METRICS */

    .stat-card {
        background: #241B29;
        border: 1px solid #44364A;
        border-radius: 22px;
        padding: 1.4rem;
        min-height: 110px;
        box-shadow: 0 5px 22px rgba(0,0,0,0.14);
    }

    .stat-label {
        color: var(--muted);
        font-family: 'DM Sans', sans-serif;
        font-size: 0.65rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        font-weight: 700;
    }

    .stat-value {
        color: #F4EDF5;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.05em;
        margin-top: 0.5rem;
    }

    /* CHAT */

    [data-testid="stChatMessage"] {
        background: #241B29;
        border: 1px solid #44364A;
        border-radius: 22px;
        padding: 1.1rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 5px 22px rgba(0,0,0,0.14);
    }

    /* FIXED BOTTOM CHAT AREA — the sticky container behind the input */
    [data-testid="stBottom"] {
        background: #17121B !important;
        background-color: #17121B !important;
        border-top: 1px solid #342638 !important;
    }

    [data-testid="stBottom"] > div,
    [data-testid="stBottom"] [data-testid="stBottomBlockContainer"],
    [data-testid="stBottom"] [data-testid="stVerticalBlock"] {
        background: #17121B !important;
        background-color: #17121B !important;
    }

    [data-testid="stBottom"] [data-testid="stChatInput"] {
        background: #241B29 !important;
    }

    /* CHAT INPUT — style both the Streamlit wrapper and BaseWeb's inner field */
    [data-testid="stChatInput"] {
        background: #241B29 !important;
        border: 1px solid #44364A !important;
        border-radius: 999px !important;
        box-shadow: 0 5px 25px rgba(0,0,0,0.18);
        overflow: hidden;
    }

    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] textarea {
        background: #241B29 !important;
        color: #F4EDF5 !important;
        border: none !important;
        box-shadow: none !important;
        font-family: 'DM Sans', sans-serif !important;
    }

    [data-testid="stChatInput"] textarea {
        caret-color: var(--orange) !important;
        -webkit-text-fill-color: #F4EDF5 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #B9AABD !important;
        -webkit-text-fill-color: #B9AABD !important;
        opacity: 1;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: var(--orange) !important;
        box-shadow: 0 0 0 3px rgba(242,140,40,0.14);
    }

    [data-testid="stChatInput"] button {
        color: #F28C28 !important;
        background: transparent !important;
    }

    /* RESULT LABELS */

    .pill {
        display: inline-block;
        background: #3A2A3D;
        color: #F4EDF5;
        border: 1px solid rgba(242,140,40,0.24);
        border-radius: 999px;
        padding: 0.35rem 0.8rem;
        font-family: 'DM Sans', sans-serif;
        font-size: 0.65rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-right: 0.4rem;
        margin-bottom: 0.6rem;
    }

    .pill.muted {
        background: #302638;
        border-color: #49384E;
        color: #C2B2C7;
    }

    .error-card {
        background: #3A2528;
        color: #FFE8E5;
        border: 1px solid #75444A;
        border-radius: 20px;
        padding: 1rem 1.2rem;
    }

    /* BUTTONS */

    .stButton > button {
        border-radius: 999px;
        padding: 0.65rem 1.2rem;
        font-family: 'DM Sans', sans-serif;
        font-weight: 600;
        transition: all 0.2s ease;
        border: 1px solid #49384E;
        background: #2B2131;
        color: #F4EDF5;
    }

    .stButton > button:hover {
        border-color: var(--orange);
        background: #3A2A3D;
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"] {
        background: var(--orange);
        border: 1px solid var(--orange);
        color: #211426;
    }

    .stButton > button[kind="primary"]:hover {
        background: #FFA548;
        border-color: #FFA548;
        color: #211426;
    }

    /* TABLES */

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 20px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] * {
        color: #F4EDF5;
    }

    /* MISC */

    hr {
        border-color: var(--border);
    }

    [data-testid="stSpinner"] {
        color: var(--orange);
    }

    [data-testid="stAlert"] {
        background: #302638;
        color: #F4EDF5;
        border: 1px solid #49384E;
    }

    @media (max-width: 768px) {
        .hero {
            padding: 2rem 1.5rem;
        }

        .hero h1 {
            font-size: 2.5rem;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 4. BACKEND INITIALIZATION
# =========================================================

@st.cache_resource
def get_assistant():
    return ServiceNowAssistant()


assistant = get_assistant()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending" not in st.session_state:
    st.session_state.pending = None


# =========================================================
# 5. CONSTANTS
# =========================================================

CATEGORY_LABELS = {
    "conversation": "Conversation",
    "analytical": "Analytics",
    "operational": "Record Lookup",
    "error": "Error",
}

SUGGESTIONS = [
    "Show me the number of incidents by priority and identify which priority has the highest incident volume.",
    "Perform root cause analysis for incident INC0000601 and summarize the likely cause and recommended next steps.",
    "Find incidents related to SAP access issues, identify recurring symptoms and common causes, and summarize the key findings.",
]

FEATURES = [
    {
        "icon": "◈",
        "title": "Intelligent Analytics",
        "description": (
            "Explore incident counts, priority distribution, "
            "comparisons and operational trends."
        ),
    },
    {
        "icon": "✳",
        "title": "AI-Powered RCA",
        "description": (
            "Investigate incidents and understand potential "
            "root causes through AI reasoning."
        ),
    },
    {
        "icon": "⌕",
        "title": "Ticket Intelligence",
        "description": (
            "Retrieve incident, change and problem records "
            "using natural language."
        ),
    },
]


# =========================================================
# 6. CHART HELPERS
# =========================================================

def extract_frame(result: dict):
    """Extract chart-ready data from analytical results."""

    for r in result.get("results") or []:
        group_by = r.get("group_by") or []
        rows = r.get("rows") or []

        if r.get("success") and group_by and len(rows) > 1:
            df = pd.DataFrame(rows)

            x = group_by[0]

            if len(group_by) > 1:
                x = " / ".join(group_by)
                df[x] = df[group_by].astype(str).agg(" · ".join, axis=1)

            return df, x, "value"

    data = result.get("data") or {}
    viz = result.get("visualization") or {}

    lists = {
        k: v for k, v in data.items()
        if isinstance(v, list)
    }

    if len(lists) >= 2 and len({len(v) for v in lists.values()}) == 1:
        df = pd.DataFrame(lists)
        cols = list(df.columns)

        x = viz.get("x") if viz.get("x") in cols else cols[0]
        y = viz.get("y") if viz.get("y") in cols else cols[1]

        return df, x, y

    scalars = {
        k: v for k, v in data.items()
        if isinstance(v, (int, float)) and not isinstance(v, bool)
    }

    if len(scalars) > 1:
        df = pd.DataFrame({
            "label": list(scalars.keys()),
            "value": list(scalars.values()),
        })

        return df, "label", "value"

    return None

def draw_chart(df, x, y, kind, title):

    df = df.copy()
    df[y] = pd.to_numeric(df[y], errors="coerce")
    df = df.dropna(subset=[y])

    if df.empty:
        st.info("No valid numerical data available.")
        return

    if kind == "pie":

        total = df[y].sum()

        if total > 0:
            df["percentage"] = (df[y] / total) * 100
        else:
            df["percentage"] = 0.0

    # Display actual field names as axis titles
    x_title = x.replace("_", " ").title()
    y_title = y.replace("_", " ").title()

    # =====================================================
    # PIE CHART
    # =====================================================

        
    if kind == "pie":

        chart = (
            alt.Chart(df)
            .mark_arc(
                innerRadius=65,
                outerRadius=125,
                stroke="#241B29",
                strokeWidth=2,
            )
            .encode(
                theta=alt.Theta(
                    field=y,
                    type="quantitative",
                    title=y_title,
                ),
                color=alt.Color(
                    field=x,
                    type="nominal",
                    scale=alt.Scale(range=PALETTE),
                    legend=alt.Legend(
                        title=x_title,
                        orient="right",
                        labelColor="#F4EDF5",
                        titleColor="#F4EDF5",
                        labelFont="DM Sans",
                        titleFont="DM Sans",
                        labelFontSize=12,
                        titleFontSize=13,
                        symbolSize=120,
                    ),
                ),
                tooltip=[
                    alt.Tooltip(
                        field=x,
                        type="nominal",
                        title=x_title,
                    ),
                    alt.Tooltip(
                        field=y,
                        type="quantitative",
                        title="Incident Count",
                        format=","
                    ),
                    alt.Tooltip(
                        field="percentage",
                        type="quantitative",
                        title="Percentage",
                        format=".2f"
                    )
                ]
            )
        )

        text_chart = (
            alt.Chart(df)
            .mark_text(
                color="#FFFFFF",
                fontSize=13,
                fontWeight="bold",
            )
            .encode(
                theta=alt.Theta(
                    field=y,
                    type="quantitative",
                    stack=True,
                ),
                radius=alt.value(95),
                text=alt.Text(
                    field="percentage",
                    type="quantitative",
                    format=".1f"
                )
            )
        )

        chart = chart + text_chart


    # =====================================================
    # LINE CHART
    # =====================================================

    elif kind == "line":

        chart = (
            alt.Chart(df)
            .mark_line(
                color="#B68BC0",
                strokeWidth=3,
                point=alt.OverlayMarkDef(
                    color=TANGERINE,
                    size=100,
                    filled=True,
                ),
            )
            .encode(
                x=alt.X(
                    field=x,
                    type="nominal",
                    sort=None,
                    title=x_title,
                    axis=alt.Axis(
                        labels=True,
                        labelAngle=0,
                        labelColor="#F4EDF5",
                        labelFontSize=12,
                        titleColor="#F28C28",
                        titleFontSize=13,
                        titlePadding=15,
                        domain=True,
                        ticks=True,
                        grid=False,
                    ),
                ),
                y=alt.Y(
                    field=y,
                    type="quantitative",
                    title=y_title,
                    axis=alt.Axis(
                        labels=True,
                        labelColor="#F4EDF5",
                        labelFontSize=12,
                        titleColor="#F28C28",
                        titleFontSize=13,
                        titlePadding=15,
                        tickCount=5,
                        domain=True,
                        ticks=True,
                        grid=True,
                    ),
                ),
                tooltip=[
                    alt.Tooltip(field=x, type="nominal", title=x_title),
                    alt.Tooltip(
                        field=y,
                        type="quantitative",
                        title=y_title,
                        format=",",
                    ),
                ],
            )
        )

    # =====================================================
    # BAR CHART
    # =====================================================

    else:

        chart = (
            alt.Chart(df)
            .mark_bar(
                cornerRadiusTopLeft=6,
                cornerRadiusTopRight=6,
            )
            .encode(
                x=alt.X(
                    field=x,
                    type="nominal",
                    sort=None,
                    title=x_title,
                    axis=alt.Axis(
                        labels=True,
                        labelAngle=0,
                        labelColor="#F4EDF5",
                        labelFontSize=12,
                        titleColor="#F28C28",
                        titleFontSize=13,
                        titlePadding=15,
                        domain=True,
                        ticks=True,
                        grid=False,
                    ),
                ),
                y=alt.Y(
                    field=y,
                    type="quantitative",
                    title=y_title,
                    axis=alt.Axis(
                        labels=True,
                        labelColor="#F4EDF5",
                        labelFontSize=12,
                        titleColor="#F28C28",
                        titleFontSize=13,
                        titlePadding=15,
                        tickCount=5,
                        domain=True,
                        ticks=True,
                        grid=True,
                    ),
                ),
                color=alt.condition(
                    alt.datum[y] == float(df[y].max()),
                    alt.value(TANGERINE),
                    alt.value(WHITE),
                ),
                tooltip=[
                    alt.Tooltip(field=x, type="nominal", title=x_title),
                    alt.Tooltip(
                        field=y,
                        type="quantitative",
                        title=y_title,
                        format=",",
                    ),
                ],
            )
        )

    # =====================================================
    # GLOBAL STYLING
    # =====================================================

    chart = (
        chart
        .properties(
            height=380,
            width="container",
            background="transparent"
        )
        .configure_view(
            fill="#211426",
            strokeOpacity=0
        )
        .configure_axis(
            labelColor="#F4EDF5",
            titleColor="#F28C28",
            gridColor="#44364A",
            domainColor="#725477",
            tickColor="#725477"
        )
        .configure_legend(
            labelColor="#F4EDF5",
            titleColor="#F28C28"
        )
    )

    st.altair_chart(
        chart,
        theme=None,
        use_container_width=True,
    )



# =========================================================
# 7. RESULT RENDERING
# =========================================================

def stat_cards(data):

    scalars = {
        k: v for k, v in data.items()
        if isinstance(v, (int, float)) and not isinstance(v, bool)
    }

    if not scalars:
        return

    cols = st.columns(min(len(scalars), 3))

    for col, (key, val) in zip(cols, list(scalars.items())[:3]):

        shown = (
            f"{val:,.1f}"
            if isinstance(val, float) and not float(val).is_integer()
            else f"{int(val):,}"
        )

        if "percent" in key.lower():
            shown += "%"

        with col:
            st.html(
                f"""
                <div class="stat-card">
                    <div class="stat-label">
                        {key.replace("_", " ")}
                    </div>
                    <div class="stat-value">{shown}</div>
                </div>
                """
            )


def render_assistant(msg):

    result = msg.get("result", {})
    category = result.get("category", "error")

    pills = (
        f'<span class="pill">'
        f'{CATEGORY_LABELS.get(category, category)}'
        f'</span>'
    )

    if category == "operational":

        operation = (
            result.get("operation") or ""
        ).replace("_", " ")

        if operation:
            pills += (
                f'<span class="pill muted">{operation}</span>'
            )

        pills += (
            f'<span class="pill muted">'
            f'{result.get("records_used", 0)} records'
            f'</span>'
        )

    st.html(pills)

    if not result.get("success", False):

        st.html(
            f'<div class="error-card">{msg["content"]}</div>'
        )
        return

    st.markdown(msg["content"])

    if category == "analytical":

        viz = result.get("visualization") or {}
        kind = viz.get("type", "none")
        data = result.get("data") or {}

        frame = extract_frame(result)
        if kind in ("bar", "pie", "line") and frame is not None:

            df, x, y = frame

            draw_chart(
                df,
                x,
                y,
                kind,
                viz.get("title", "Analytical Insights"),
            )

        else:
            stat_cards(data)

        if frame is not None and kind == "table":

            st.dataframe(
                frame[0],
                hide_index=True,
                use_container_width=True,
            )


# =========================================================
# 8. SIDEBAR
# =========================================================

LOGO_SVG = f"""
<svg width="46" height="34"
     viewBox="0 0 46 34"
     fill="none"
     xmlns="http://www.w3.org/2000/svg"
     aria-label="थी">

    <!-- Top shirorekha bar with subtle guiding arch -->
    <path d="M4 6.5H42"
          stroke="{TANGERINE}"
          stroke-width="3.2"
          stroke-linecap="round"/>

    <path d="M27 6.5C27 2.2 35.5 2.2 35.5 6.5"
          stroke="{TANGERINE}"
          stroke-width="2.4"
          stroke-linecap="round"/>

    <!-- Chariot canopy / upper curve of थ -->
    <path d="M10 15.5C10 10.5 20.5 10.5 20.5 15.5C20.5 19.5 12.5 20.5 12.5 24.5C12.5 27.5 18.5 28 21.5 25"
          stroke="{TANGERINE}"
          stroke-width="3.2"
          stroke-linecap="round"
          stroke-linejoin="round"/>

    <!-- Vertical pillar / ई stem -->
    <path d="M35.5 6.5V30.5"
          stroke="{TANGERINE}"
          stroke-width="3.2"
          stroke-linecap="round"/>

    <!-- Minimalist chariot wheel accent at the lower base -->
    <circle cx="15.5" cy="26.5" r="4.2"
            stroke="#F4EDF5"
            stroke-width="2.2"/>

    <circle cx="15.5" cy="26.5" r="1.2"
            fill="{TANGERINE}"/>
</svg>
"""


# =========================================================
# 8. SIDEBAR
# =========================================================

# Load Devanagari support in your Section 3 @import url(...) as well:
# 'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Cormorant+Garamond:ital,wght@1,400;1,500&family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@600;700;800&display=swap'

with st.sidebar:

    # SAARTHI LOGO (SAAR + Devanagari 'थी')
    st.html(
        f"""
        <div style="
            background: {LIGHT_ORANGE};
            border: 1px solid rgba(242, 140, 40, 0.25);
            padding: 14px 16px;
            border-radius: 20px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        ">
            <div style="
                display: flex;
                align-items: baseline;
                gap: 2px;
                line-height: 1.05;
            ">
                <span style="
                    color: #F4EDF5;
                    font-family: 'Plus Jakarta Sans', sans-serif;
                    font-size: 25px;
                    font-weight: 800;
                    letter-spacing: -0.045em;
                ">SAAR</span>

                <span style="
                    color: {TANGERINE};
                    font-family: 'Noto Sans Devanagari', sans-serif;
                    font-size: 25px;
                    font-weight: 800;
                    line-height: 1;
                ">थी</span>
            </div>

            <div style="
                color: #C2B2C7;
                font-family: 'DM Sans', sans-serif;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 0.14em;
                text-transform: uppercase;
            ">
                Analytics &amp; Reasoning · The Guide
            </div>
        </div>
        """
    )

    st.markdown("")

    # NEW CONVERSATION
    if st.button("＋ New conversation", use_container_width=True):

        st.session_state.messages = []
        assistant.history = []
        st.rerun()

    # SIDEBAR FOOTER
    st.html(
        """
        <div class="sidebar-footer">
            <div style="color:#F28C28;font-weight:600;">
                SAARTHI AI WORKSPACE
            </div>

            <div style="margin-top:7px;">
                Intelligent reasoning for your
                ServiceNow ecosystem.
            </div>

            <div style="margin-top:14px;">
                VERSION 1.0 · ENTERPRISE AI
            </div>
        </div>
        """
    )

# =========================================================
# 9. MAIN LANDING EXPERIENCE
# =========================================================

if not st.session_state.messages:

    # HERO SECTION
    st.html(
        """
        <div class="hero">

            <div class="hero-eyebrow">
                ✦ INTELLIGENCE · ANALYTICS · AUTOMATION
            </div>

            <h1>
                Navigate complexity.<br>
                Discover <span>clarity.</span>
            </h1>

            <p>
                Meet your intelligent ServiceNow co-pilot.
                Investigate incidents, understand operational
                patterns, generate insights and perform
                AI-powered root cause analysis.
            </p>

            <div class="hero-brand">
                <strong>SAARTHI</strong> —
                ServiceNow Analytics and AI Reasoning
                for Ticket Handling and Insights
            </div>

        </div>
        """
    )

    # FEATURE SECTION HEADING
    st.html(
        '<div class="section-heading">Your intelligence workspace</div>'
    )

    st.html(
        '<div class="section-subtitle">'
        'Everything you need to understand your service desk.'
        '</div>'
    )

    # FEATURE CARDS
    cols = st.columns(3)

    for col, feature in zip(cols, FEATURES):

        with col:

            st.html(
                f"""
                <div class="feature-card">

                    <div class="feature-icon">
                        {feature["icon"]}
                    </div>

                    <div class="feature-title">
                        {feature["title"]}
                    </div>

                    <div class="feature-desc">
                        {feature["description"]}
                    </div>

                </div>
                """
            )

    # START CONVERSATION
    st.html(
        '<div class="section-heading">'
        'Start a conversation'
        '</div>'
    )

    st.html(
        '<div class="section-subtitle">'
        'Choose a starting point or ask your own question.'
        '</div>'
    )

    prompt_cols = st.columns(3)

    for i, suggestion in enumerate(SUGGESTIONS[:4]):

        with prompt_cols[i % 3]:

            if st.button(
                f"✦  {suggestion}",
                key=f"home_{i}",
                use_container_width=True,
            ):
                st.session_state.pending = suggestion
                st.rerun()


# =========================================================
# 10. CONVERSATION HISTORY
# =========================================================

else:

    st.html(
        f"""
        <div style="margin-bottom:25px;">

            <div class="hero-eyebrow">
                SAARTHI / AI WORKSPACE
            </div>

            <h1 style="
                font-size:2.1rem;
                margin-bottom:5px;
                color:{WHITE};
            ">
                Your conversation.
                <span style="color:{TANGERINE};">
                    Your insights.
                </span>
            </h1>

            <p style="color:{MUTED};font-size:0.9rem;">
                {BRAND_FULL_NAME}
            </p>

        </div>
        """
    )

    for msg in st.session_state.messages:

        if msg["role"] == "user":

            with st.chat_message("user", avatar="👤"):
                st.markdown(msg["content"])

        else:

            with st.chat_message("assistant", avatar="✨"):
                render_assistant(msg)


# =========================================================
# 11. CHAT INPUT AND QUERY PROCESSING
# =========================================================

pending = st.session_state.pop("pending", None)

prompt = st.chat_input(
    "Ask SAARTHI about incidents, changes, problems or insights..."
)

if prompt is None:
    prompt = pending

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="✨"):

        with st.spinner(
            "SAARTHI is reasoning through your request..."
        ):

            try:
                result = assistant.process_query(prompt)

            except Exception as exc:

                result = {
                    "success": False,
                    "category": "error",
                    "answer": f"An error occurred: {str(exc)}",
                }

        answer = (
            result.get("answer")
            or "No response generated."
        )

        assistant_message = {
            "role": "assistant",
            "content": answer,
            "result": result,
        }

        render_assistant(assistant_message)

    st.session_state.messages.append(assistant_message)

    st.rerun()
