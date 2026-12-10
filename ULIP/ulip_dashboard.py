"""
ULIP Actuarial Dashboard
------------------------
Streamlit front-end for the 12-notebook educational ULIP case study:
premium allocation, NAV/unit projection, mortality charges, benefits,
charges & expenses, surrender/discontinuance, valuation, profitability,
sensitivity testing and loyalty additions.

Run:   streamlit run ulip_dashboard.py
"""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# Formatting helpers
# ----------------------------------------------------------------------------


def inr(x, decimals=0):
    """Format a number with Indian digit grouping, e.g. ₹12,34,567."""
    if x is None or (isinstance(x, (float, np.floating)) and np.isnan(x)):
        return "n/a"
    neg = x < 0
    s = f"{abs(x):.{decimals}f}"
    ip, _, fp = s.partition(".")
    if len(ip) > 3:
        head, tail = ip[:-3], ip[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        ip = ",".join(groups + [tail])
    out = f"₹{ip}" + (f".{fp}" if fp else "")
    return f"-{out}" if neg else out


def pct(x, d=2):
    return "n/a" if x is None or np.isnan(x) else f"{x:.{d}%}"


# ----------------------------------------------------------------------------
# Assumptions
# ----------------------------------------------------------------------------

FUND_SCENARIOS = {  # Notebook 03
    "Pessimistic": {"Equity": 0.04, "Debt": 0.03, "Balanced": 0.035},
    "Base": {"Equity": 0.10, "Debt": 0.06, "Balanced": 0.08},
    "Optimistic": {"Equity": 0.14, "Debt": 0.08, "Balanced": 0.11},
}

SENSITIVITY_DEFAULTS = pd.DataFrame(  # Notebook 10
    [
        ["Base case", 0.10, 0.06, 1.00, 1.00, 0.0135],
        ["Optimistic", 0.13, 0.08, 1.00, 1.00, 0.0135],
        ["Pessimistic", 0.05, 0.03, 1.00, 1.00, 0.0135],
        ["Higher mortality", 0.10, 0.06, 1.10, 1.00, 0.0135],
        ["Lower mortality", 0.10, 0.06, 0.90, 1.00, 0.0135],
        ["Higher expenses", 0.10, 0.06, 1.00, 1.15, 0.0135],
        ["Higher fund charges", 0.10, 0.06, 1.00, 1.00, 0.0160],
        ["Combined stress", 0.05, 0.03, 1.10, 1.15, 0.0135],
    ],
    columns=[
        "Scenario",
        "Equity return",
        "Debt return",
        "Mortality multiplier",
        "Expense multiplier",
        "FMC",
    ],
)


def default_qx_table(max_age=110):
    """
    ILLUSTRATIVE Gompertz-Makeham placeholder (mu = A + B*c^x), roughly in the
    range of Indian assured-lives tables. It is NOT the IALM 2012-14 table.
    Upload the real table in the sidebar for actual results.
    """
    A, B, c = 0.0004, 3.24e-5, 1.103
    ages = np.arange(0, max_age + 1)
    mu = A + B * c**ages
    qx = np.minimum(1 - np.exp(-mu), 1.0)
    qx[-1] = 1.0
    return dict(zip(ages.tolist(), qx.tolist()))


@dataclass
class Params:
    entry_age: int = 35
    term: int = 20
    premium: float = 100_000
    sum_assured: float = 1_000_000
    alloc_rate: float = 0.03
    admin_monthly: float = 100
    collection: float = 50
    fmc: float = 0.0135
    initial_nav: float = 10
    acq: float = 2_000
    renewal: float = 500
    disc: float = 0.05
    surr: dict = field(default_factory=lambda: {1: 0.05, 2: 0.04, 3: 0.03, 4: 0.02})
    loyalty_rate: float = 0.01
    booster_rate: float = 0.02
    loyalty_years: tuple = (5, 10, 15, 20)
    qtable: dict = field(default_factory=default_qx_table)

    @property
    def admin_annual(self):
        return self.admin_monthly * 12


# ----------------------------------------------------------------------------
# Calculation engine (mirrors the notebooks)
# ----------------------------------------------------------------------------


def project(p: Params, ret: float, fmc: float, qx_mult=1.0, deduct=False):
    """
    Unit-fund projection (Notebooks 03 / 04 / 10).

    deduct=False -> Notebooks 03-09 & 11: FMC is taken through the NAV; admin and
                    mortality charges are tracked as insurer revenue but are NOT
                    removed from the fund.
    deduct=True  -> Notebook 10: admin and mortality charges are cancelled from
                    units at the end of each year as well.
    """
    nav, units = p.initial_nav, 0.0
    rows = []
    for y in range(1, p.term + 1):
        age = p.entry_age + y - 1
        if age not in p.qtable:
            raise ValueError(f"Mortality table has no rate for age {age}.")
        qx = min(p.qtable[age] * qx_mult, 1.0)

        alloc_charge = p.premium * p.alloc_rate
        alloc_prem = p.premium - alloc_charge
        new_units = alloc_prem / nav
        units += new_units

        nav_b = nav * (1 + ret)
        nav_a = nav_b * (1 - fmc)
        fv_b = units * nav_b
        fv_a = units * nav_a
        fmc_rev = fv_b - fv_a

        if deduct:
            fv_admin = max(fv_a - p.admin_annual, 0)
            sar = max(p.sum_assured - fv_admin, 0)
            mc = sar * qx
            fv_end = max(fv_admin - mc, 0)
            units = fv_end / nav_a if nav_a > 0 else 0
        else:
            sar = max(p.sum_assured - fv_a, 0)
            mc = sar * qx
            fv_end = fv_a

        rows.append(
            {
                "Policy Year": y,
                "Age": age,
                "qx": qx,
                "Annual Return": ret,
                "Allocated Premium": alloc_prem,
                "New Units": new_units,
                "Total Units": units,
                "NAV Before FMC": nav_b,
                "NAV After FMC": nav_a,
                "Fund Value Before Charges": fv_b,
                "Fund Value After Charges": fv_end,
                "Sum at Risk": sar,
                "Annual Mortality Charge": mc,
                "Allocation Charge": alloc_charge,
                "Administration Charge": p.admin_annual,
                "FMC Revenue": fmc_rev,
                "Premium Collection Charge": p.collection,
            }
        )
        nav = nav_a
    return pd.DataFrame(rows)


def irr(cashflows, low=-0.99, high=5.0):
    """Bisection IRR, as in the notebooks. Returns NaN if no sign change."""

    def npv(r):
        return sum(cf / (1 + r) ** t for t, cf in enumerate(cashflows))

    lo, hi = npv(low), npv(high)
    if lo * hi > 0:
        return np.nan
    for _ in range(200):
        mid = (low + high) / 2
        m = npv(mid)
        if abs(m) < 1e-8:
            return mid
        if lo * m < 0:
            high, hi = mid, m
        else:
            low, lo = mid, m
    return (low + high) / 2


def analyse(df: pd.DataFrame, p: Params, expense_mult=1.0):
    """Survival, benefits, EPVs, valuation, profit & IRRs (Notebooks 06, 08, 09)."""
    d = df.copy()
    n = len(d)
    qx = d["qx"].values
    y = d["Policy Year"].values
    surv_end = np.cumprod(1 - qx)
    surv_start = np.concatenate([[1.0], surv_end[:-1]])
    death_p = surv_start * qx
    fv = d["Fund Value After Charges"].values

    d["Survival Probability"] = surv_start
    d["Survival to Year End"] = surv_end
    d["Death Probability"] = death_p
    d["Death Benefit"] = np.maximum(p.sum_assured, fv)
    d["Non-Unit Death Benefit"] = np.maximum(p.sum_assured - fv, 0)

    dfb = (1 + p.disc) ** -(y - 1)  # beginning-of-year discount
    dfe = (1 + p.disc) ** -y  # end-of-year discount

    renewal = p.renewal * expense_mult
    acq = p.acq * expense_mult

    d["Expected Death Claim"] = death_p * d["Death Benefit"]
    d["PV Death Benefit"] = d["Expected Death Claim"] * dfe
    d["PV Unit Death Benefit"] = death_p * fv * dfe
    d["PV Non-Unit Death Claim"] = death_p * d["Non-Unit Death Benefit"] * dfe

    d["PV Premium"] = surv_start * p.premium * dfb
    d["PV Allocation Charge"] = surv_start * d["Allocation Charge"] * dfb
    d["PV Collection Charge"] = surv_start * d["Premium Collection Charge"] * dfb
    d["PV Administration Charge"] = surv_start * d["Administration Charge"] * dfe
    d["PV FMC Revenue"] = surv_start * d["FMC Revenue"] * dfe
    d["PV Mortality Charge"] = surv_start * d["Annual Mortality Charge"] * dfe
    d["Renewal Expense"] = renewal
    d["PV Renewal Expense"] = surv_start * renewal * dfe

    mat_fv = fv[-1]
    pv_maturity = surv_end[-1] * mat_fv * (1 + p.disc) ** -p.term

    pv_charge_cols = [
        "PV Allocation Charge",
        "PV Collection Charge",
        "PV Administration Charge",
        "PV FMC Revenue",
        "PV Mortality Charge",
    ]
    pv_charges = d[pv_charge_cols].sum().sum()
    pv_renewal = d["PV Renewal Expense"].sum()
    pv_expenses = acq + pv_renewal
    pv_nu_claims = d["PV Non-Unit Death Claim"].sum()
    pv_unit_death = d["PV Unit Death Benefit"].sum()
    pv_death = d["PV Death Benefit"].sum()

    unit_liab = pv_unit_death + pv_maturity
    non_unit_liab = pv_nu_claims + pv_expenses - pv_charges

    # Shareholder cash flows t = 0..term (Notebook 09)
    cf = np.zeros(p.term + 1)
    cf[0] = d.loc[0, "Allocation Charge"] + d.loc[0, "Premium Collection Charge"] - acq
    for i in range(n):
        yr = int(y[i])
        income = (
            d.loc[i, "Administration Charge"]
            + d.loc[i, "FMC Revenue"]
            + d.loc[i, "Annual Mortality Charge"]
        )
        cf[yr] += surv_start[i] * income - surv_start[i] * renewal
        cf[yr] -= death_p[i] * d.loc[i, "Non-Unit Death Benefit"]
        if i + 1 < n:
            cf[yr] += surv_start[i + 1] * (
                d.loc[i + 1, "Allocation Charge"] + d.loc[i + 1, "Premium Collection Charge"]
            )

    ph_cf = [-p.premium] * p.term + [mat_fv]
    s = {
        "maturity_fv": mat_fv,
        "surv_to_maturity": surv_end[-1],
        "pv_maturity": pv_maturity,
        "pv_death": pv_death,
        "pv_unit_death": pv_unit_death,
        "pv_nu_claims": pv_nu_claims,
        "pv_premiums": d["PV Premium"].sum(),
        "pv_alloc": d["PV Allocation Charge"].sum(),
        "pv_coll": d["PV Collection Charge"].sum(),
        "pv_admin": d["PV Administration Charge"].sum(),
        "pv_fmc": d["PV FMC Revenue"].sum(),
        "pv_mort": d["PV Mortality Charge"].sum(),
        "pv_charges": pv_charges,
        "pv_acq": acq,
        "pv_renewal": pv_renewal,
        "pv_expenses": pv_expenses,
        "unit_liab": unit_liab,
        "non_unit_liab": non_unit_liab,
        "total_liab": unit_liab + non_unit_liab,
        "pv_profit": pv_charges - pv_expenses - pv_nu_claims,
        "sh_cf": cf,
        "sh_irr": irr(list(cf)),
        "ph_irr": irr(ph_cf, high=1.0),
        "total_mort": d["Annual Mortality Charge"].sum(),
    }
    return d, s


def add_surrender(d: pd.DataFrame, p: Params):
    d = d.copy()
    d["Surrender Charge Rate"] = d["Policy Year"].map(p.surr).fillna(0.0)
    fv = d["Fund Value After Charges"]
    d["Surrender Charge"] = fv * d["Surrender Charge Rate"]
    d["Net Surrender Value"] = fv - d["Surrender Charge"]
    d["Discontinuance Charge"] = d["Surrender Charge"]
    d["Discontinuance Fund Value"] = d["Net Surrender Value"]
    return d


def exit_impact(d: pd.DataFrame, p: Params, exit_year: int):
    """Effect of exit on the insurer's future expense margin (Notebook 07)."""
    row = d.loc[d["Policy Year"] == exit_year].iloc[0]
    fut = d.loc[d["Policy Year"] > exit_year].copy()
    if fut.empty:
        return row, 0.0, 0.0, row["Surrender Charge"]
    fut["Total Annual Charges"] = (
        fut["Allocation Charge"]
        + fut["Administration Charge"]
        + fut["FMC Revenue"]
        + fut["Annual Mortality Charge"]
        + fut["Premium Collection Charge"]
    )
    cond = np.concatenate([[1.0], np.cumprod(1 - fut["qx"].values)[:-1]])
    k = (fut["Policy Year"] - exit_year).values
    pv_ch = (cond * fut["Total Annual Charges"].values / (1 + p.disc) ** k).sum()
    pv_ex = (cond * p.renewal / (1 + p.disc) ** k).sum()
    return row, pv_ch, pv_ex, row["Surrender Charge"]


def withdrawal_analysis(d: pd.DataFrame, p: Params, wd_year: int, wd_pct: float):
    """Partial withdrawal and its knock-on effect (Notebook 05)."""
    d = d.copy()
    fv5 = d.loc[d["Policy Year"] == wd_year, "Fund Value After Charges"].iloc[0]
    amount = fv5 * wd_pct
    d["Withdrawal"] = np.where(d["Policy Year"] == wd_year, amount, 0.0)
    impact, after = 0.0, []
    for _, r in d.iterrows():
        if r["Policy Year"] == wd_year:
            impact = amount
        elif r["Policy Year"] > wd_year:
            impact *= (1 + r["Annual Return"]) * (1 - p.fmc)
        after.append(r["Fund Value After Charges"] - impact)
    d["Fund Value After Withdrawal"] = after
    d["Death Benefit After Withdrawal"] = np.maximum(p.sum_assured, d["Fund Value After Withdrawal"])
    d["Sum at Risk After Withdrawal"] = np.maximum(p.sum_assured - d["Fund Value After Withdrawal"], 0)
    d["Mortality Charge After Withdrawal"] = d["Sum at Risk After Withdrawal"] * d["qx"]
    return d, fv5, amount


def loyalty_analysis(d: pd.DataFrame, p: Params):
    """Loyalty additions & wealth booster (Notebook 11)."""
    d = d.copy()
    bal, loy, wb, add_fv = 0.0, [], [], []
    for _, r in d.iterrows():
        yr = int(r["Policy Year"])
        bal *= (1 + r["Annual Return"]) * (1 - p.fmc)
        l_add = (r["Fund Value After Charges"] + bal) * p.loyalty_rate if yr in p.loyalty_years else 0.0
        bal += l_add
        w = p.premium * p.booster_rate if yr == p.term else 0.0
        bal += w
        loy.append(l_add)
        wb.append(w)
        add_fv.append(bal)
    d["Loyalty Addition"] = loy
    d["Wealth Booster"] = wb
    d["Additional Fund Value"] = add_fv
    d["Fund Value With Additions"] = d["Fund Value After Charges"] + d["Additional Fund Value"]
    d["Death Benefit Before Additions"] = np.maximum(p.sum_assured, d["Fund Value After Charges"])
    d["Death Benefit With Additions"] = np.maximum(p.sum_assured, d["Fund Value With Additions"])
    return d


# ----------------------------------------------------------------------------
# UI helpers
# ----------------------------------------------------------------------------


def line_fig(df, x, ycols, title, ytitle="Amount (₹)", names=None):
    fig = go.Figure()
    for c in ycols:
        fig.add_trace(go.Scatter(x=df[x], y=df[c], mode="lines+markers", name=(names or {}).get(c, c)))
    fig.update_layout(
        title=title,
        xaxis_title="Policy Year",
        yaxis_title=ytitle,
        height=420,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(orientation="h", y=-0.2),
    )
    return fig


def show_table(df, money=(), pctc=(), fmt4=(), height=None):
    f = {c: (lambda v: inr(v, 2)) for c in money}
    f.update({c: (lambda v: f"{v:.2%}") for c in pctc})
    f.update({c: (lambda v: f"{v:.6f}") for c in fmt4})
    kw = {"height": height} if height else {}
    st.dataframe(df.style.format(f), hide_index=True, **kw)


def download_csv(df, label, name):
    st.download_button(label, df.to_csv(index=False).encode(), file_name=name, mime="text/csv")


def kv_table(items):
    """items: list of (label, value, kind) -> DataFrame for display."""
    out = []
    for label, val, kind in items:
        if kind == "inr":
            out.append((label, inr(val, 2)))
        elif kind == "pct":
            out.append((label, pct(val)))
        else:
            out.append((label, f"{val:,.6f}"))
    return pd.DataFrame(out, columns=["Component", "Value"])


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------

st.set_page_config(page_title="ULIP Actuarial Dashboard", page_icon="📊", layout="wide")
st.title("📊 ULIP Actuarial Dashboard")
st.caption(
    "Regular-premium unit-linked policy · benefits, charges, valuation, profitability, "
    "sensitivity and loyalty additions. Educational model with deterministic assumptions."
)

# ---------------- Sidebar ----------------
sb = st.sidebar
sb.header("Assumptions")

with sb.expander("Policy", expanded=True):
    entry_age = st.number_input("Entry age", 18, 70, 35)
    term = st.number_input("Policy term = premium term (years)", 5, 40, 20)
    premium = st.number_input("Annual premium (₹)", 10_000, 10_000_000, 100_000, step=10_000)
    sum_assured = st.number_input("Sum assured (₹)", 100_000, 100_000_000, 1_000_000, step=100_000)

with sb.expander("Investment", expanded=True):
    fund = st.selectbox("Fund", ["Equity", "Debt", "Balanced"])
    scen = st.selectbox("Scenario", ["Base", "Pessimistic", "Optimistic", "Custom"])
    if scen == "Custom":
        ret = st.slider("Annual return (%)", 0.0, 20.0, 8.0, 0.25) / 100
    else:
        ret = FUND_SCENARIOS[scen][fund]
        st.caption(f"{fund} / {scen}: **{ret:.2%}** p.a. (Notebook 03)")
    initial_nav = st.number_input("Initial NAV (₹)", 1.0, 1000.0, 10.0)
    basis = st.radio(
        "Charge basis",
        ["Notebooks 03–09 · charges tracked, FMC only through NAV", "Notebook 10 · admin & mortality also deducted from fund"],
        help="The notebooks use two slightly different fund projections. Pick which one drives the dashboard.",
    )
    deduct = basis.startswith("Notebook 10")

with sb.expander("Charges & expenses"):
    alloc_rate = st.number_input("Premium allocation charge (%)", 0.0, 20.0, 3.0, 0.25) / 100
    fmc = st.number_input("Fund management charge (% p.a.)", 0.0, 5.0, 1.35, 0.05) / 100
    admin_monthly = st.number_input("Policy admin charge (₹/month)", 0, 2000, 100)
    collection = st.number_input("Premium collection charge (₹/yr)", 0, 2000, 50)
    acq = st.number_input("Initial acquisition expense (₹)", 0, 100_000, 2_000, step=250)
    renewal = st.number_input("Annual renewal expense (₹)", 0, 20_000, 500, step=50)
    disc = st.number_input("Discount rate (%)", 0.0, 20.0, 5.0, 0.25) / 100

with sb.expander("Surrender charges"):
    surr = {}
    for yr, default in zip(range(1, 5), (5.0, 4.0, 3.0, 2.0)):
        surr[yr] = st.number_input(f"Year {yr} (%)", 0.0, 30.0, default, 0.5, key=f"surr{yr}") / 100
    st.caption("Years 5+ carry no surrender charge.")

with sb.expander("Loyalty additions"):
    loyalty_rate = st.number_input("Loyalty addition (% of fund)", 0.0, 10.0, 1.0, 0.25) / 100
    booster_rate = st.number_input("Wealth booster (% of annual premium)", 0.0, 20.0, 2.0, 0.5) / 100
    loyalty_years = st.multiselect(
        "Loyalty years", list(range(1, int(term) + 1)), [y for y in (5, 10, 15, 20) if y <= term]
    )

with sb.expander("Mortality table"):
    up = st.file_uploader("Upload IALM / own table (.xlsx or .csv with Age, qx)", type=["xlsx", "csv"])
    qtable = default_qx_table()
    if up is not None:
        try:
            raw = pd.read_csv(up) if up.name.endswith(".csv") else pd.read_excel(up)
            raw.columns = [str(c).strip().lower() for c in raw.columns]
            raw = raw.rename(columns={"age": "Age"})
            assert {"Age", "qx"} <= set(raw.columns), "Need columns 'Age' and 'qx'"
            assert raw["qx"].between(0, 1).all(), "qx must be between 0 and 1"
            qtable = dict(zip(raw["Age"].astype(int), raw["qx"].astype(float)))
            st.success(f"Loaded {len(qtable)} ages.")
        except Exception as e:  # noqa: BLE001
            st.error(f"Could not read table: {e}")
    else:
        st.warning("No table uploaded. Using an **illustrative** Gompertz–Makeham curve, not IALM 2012-14.")

p = Params(
    entry_age=int(entry_age), term=int(term), premium=premium, sum_assured=sum_assured,
    alloc_rate=alloc_rate, admin_monthly=admin_monthly, collection=collection, fmc=fmc,
    initial_nav=initial_nav, acq=acq, renewal=renewal, disc=disc, surr=surr,
    loyalty_rate=loyalty_rate, booster_rate=booster_rate,
    loyalty_years=tuple(loyalty_years), qtable=qtable,
)

# ---------------- Core calculation ----------------
try:
    proj = project(p, ret, fmc, deduct=deduct)
except ValueError as e:
    st.error(str(e))
    st.stop()

ana, S = analyse(proj, p)
ana = add_surrender(ana, p)

tabs = st.tabs(
    [
        "Overview",
        "Fund projection",
        "Benefits",
        "Charges & expenses",
        "Surrender",
        "Valuation",
        "Profitability",
        "Sensitivity",
        "Loyalty additions",
        "Notes",
    ]
)

# ---------------- Overview ----------------
with tabs[0]:
    st.subheader(f"{fund} fund · {scen} scenario · {ret:.2%} p.a.")
    c = st.columns(4)
    c[0].metric("Maturity benefit", inr(S["maturity_fv"]))
    c[1].metric("Total premiums paid", inr(p.premium * p.term))
    c[2].metric("Policyholder IRR", pct(S["ph_irr"]))
    c[3].metric("Death benefit (year 1)", inr(ana.loc[0, "Death Benefit"]))
    c = st.columns(4)
    c[0].metric("Net allocated premium / yr", inr(p.premium * (1 - p.alloc_rate)))
    c[1].metric("Total mortality charges", inr(S["total_mort"]))
    c[2].metric("PV non-unit profit", inr(S["pv_profit"]))
    c[3].metric("Survival to maturity", pct(S["surv_to_maturity"]))

    fig = line_fig(
        ana.assign(**{"Cumulative Premiums": p.premium * ana["Policy Year"]}),
        "Policy Year",
        ["Fund Value After Charges", "Death Benefit", "Net Surrender Value", "Cumulative Premiums"],
        "Fund value, death benefit, surrender value and premiums paid",
    )
    st.plotly_chart(fig)
    if S["maturity_fv"] < p.premium * p.term:
        st.warning("Projected maturity value is **below total premiums paid** under these assumptions.")

# ---------------- Fund projection ----------------
with tabs[1]:
    st.subheader("Premium allocation & unit projection")
    alloc = p.premium * p.alloc_rate
    c = st.columns(4)
    c[0].metric("Gross premium", inr(p.premium))
    c[1].metric("Allocation charge", inr(alloc))
    c[2].metric("Net allocated", inr(p.premium - alloc))
    c[3].metric("Units bought (yr 1)", f"{(p.premium - alloc) / p.initial_nav:,.2f}")

    left, right = st.columns(2)
    with left:
        sc_rows = []
        for sn, rets in FUND_SCENARIOS.items():
            dfp = project(p, rets[fund], fmc, deduct=deduct)
            dfp["Scenario"] = sn
            sc_rows.append(dfp)
        sc_all = pd.concat(sc_rows)
        fig = go.Figure()
        for sn in FUND_SCENARIOS:
            s_ = sc_all[sc_all["Scenario"] == sn]
            fig.add_trace(go.Scatter(x=s_["Policy Year"], y=s_["Fund Value After Charges"], name=sn, mode="lines"))
        fig.update_layout(title=f"{fund} fund: scenarios", height=380, xaxis_title="Policy Year",
                          yaxis_title="Fund value (₹)", margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig)
    with right:
        fig = go.Figure()
        for fn in ["Equity", "Debt", "Balanced"]:
            dfp = project(p, FUND_SCENARIOS["Base"][fn], fmc, deduct=deduct)
            fig.add_trace(go.Scatter(x=dfp["Policy Year"], y=dfp["Fund Value After Charges"], name=fn, mode="lines"))
        fig.update_layout(title="Base scenario: fund comparison", height=380, xaxis_title="Policy Year",
                          yaxis_title="Fund value (₹)", margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig)

    st.markdown("**Maturity value by fund and scenario**")
    mat = pd.DataFrame(
        {sn: {fn: project(p, FUND_SCENARIOS[sn][fn], fmc, deduct=deduct)["Fund Value After Charges"].iloc[-1]
              for fn in ["Equity", "Debt", "Balanced"]} for sn in FUND_SCENARIOS}
    )
    st.dataframe(mat.map(lambda v: inr(v)))

    cols = ["Policy Year", "Age", "Allocated Premium", "New Units", "Total Units", "NAV Before FMC",
            "NAV After FMC", "Fund Value Before Charges", "Fund Value After Charges"]
    st.markdown("**Year-by-year projection**")
    show_table(proj[cols], money=["Allocated Premium", "Fund Value Before Charges", "Fund Value After Charges"],
               fmt4=["New Units", "Total Units", "NAV Before FMC", "NAV After FMC"], height=420)
    download_csv(proj, "Download projection (CSV)", "fund_projection.csv")

# ---------------- Benefits ----------------
with tabs[2]:
    st.subheader("Maturity, death and withdrawal benefits")
    c = st.columns(3)
    c[0].metric("Maturity benefit (fund value)", inr(S["maturity_fv"]))
    c[1].metric("EPV maturity benefit", inr(S["pv_maturity"]))
    c[2].metric("EPV death benefits", inr(S["pv_death"]))

    st.markdown("**Death benefit = max(Sum assured, Fund value)**")
    yr_sel = st.slider("Policy year to inspect", 1, p.term, min(5, p.term))
    r = ana.loc[ana["Policy Year"] == yr_sel].iloc[0]
    c = st.columns(4)
    c[0].metric("Age", int(r["Age"]))
    c[1].metric("Fund value", inr(r["Fund Value After Charges"]))
    c[2].metric("Death benefit", inr(r["Death Benefit"]))
    c[3].metric("Sum at risk", inr(r["Sum at Risk"]))

    cols = ["Policy Year", "Age", "qx", "Survival Probability", "Death Probability", "Fund Value After Charges",
            "Sum at Risk", "Annual Mortality Charge", "Death Benefit", "Expected Death Claim"]
    show_table(ana[cols], money=["Fund Value After Charges", "Sum at Risk", "Annual Mortality Charge",
                                 "Death Benefit", "Expected Death Claim"],
               fmt4=["qx", "Survival Probability", "Death Probability"], height=400)

    st.divider()
    st.markdown("### Partial withdrawal")
    c = st.columns(2)
    wd_year = c[0].slider("Withdrawal year", 1, p.term, min(5, p.term))
    wd_pct = c[1].slider("Withdrawal (% of fund value)", 0, 100, 20) / 100
    wd, fv_at, amount = withdrawal_analysis(ana, p, wd_year, wd_pct)
    c = st.columns(4)
    c[0].metric(f"Fund value, year {wd_year}", inr(fv_at))
    c[1].metric("Amount withdrawn", inr(amount))
    c[2].metric("Maturity value after withdrawal", inr(wd["Fund Value After Withdrawal"].iloc[-1]),
                delta=inr(wd["Fund Value After Withdrawal"].iloc[-1] - S["maturity_fv"]))
    c[3].metric("Total mortality charge after",
                inr(wd["Mortality Charge After Withdrawal"].sum()),
                delta=inr(wd["Mortality Charge After Withdrawal"].sum() - S["total_mort"]), delta_color="off")
    st.plotly_chart(line_fig(wd, "Policy Year", ["Fund Value After Charges", "Fund Value After Withdrawal"],
                             "Impact of partial withdrawal on fund value"))

# ---------------- Charges & expenses ----------------
with tabs[3]:
    st.subheader("Policy charges and insurer expenses")
    c = st.columns(3)
    c[0].metric("Total policyholder charges (undiscounted)",
                inr(ana[["Allocation Charge", "Administration Charge", "FMC Revenue",
                         "Annual Mortality Charge", "Premium Collection Charge"]].sum().sum()))
    c[1].metric("PV charge revenue", inr(S["pv_charges"]))
    c[2].metric("PV insurer expenses", inr(S["pv_expenses"]))
    margin = S["pv_charges"] - S["pv_expenses"]

    st.caption("Note: the notebook's Part 6 margin uses a non-survival-weighted PV. This page, like Parts 8–9, weights by survival probability.")
    c = st.columns(2)
    c[0].metric("Net expense margin (PV)", inr(margin))
    c[1].metric("Margin as % of PV charges", pct(margin / S["pv_charges"] if S["pv_charges"] else np.nan))

    summ = pd.DataFrame(
        {
            "Component": ["Premium allocation", "Policy administration", "Fund management", "Mortality",
                          "Premium collection", "Initial acquisition expense", "Annual renewal expense"],
            "Total (undiscounted)": [
                ana["Allocation Charge"].sum(), ana["Administration Charge"].sum(), ana["FMC Revenue"].sum(),
                ana["Annual Mortality Charge"].sum(), ana["Premium Collection Charge"].sum(),
                p.acq, p.renewal * p.term],
            "Present value (survival-weighted)": [S["pv_alloc"], S["pv_admin"], S["pv_fmc"], S["pv_mort"],
                                                    S["pv_coll"], S["pv_acq"], S["pv_renewal"]],
        }
    )
    show_table(summ, money=["Total (undiscounted)", "Present value (survival-weighted)"])

    fig = go.Figure()
    for col, nm in [("Allocation Charge", "Allocation"), ("Administration Charge", "Administration"),
                    ("FMC Revenue", "FMC"), ("Annual Mortality Charge", "Mortality"),
                    ("Premium Collection Charge", "Collection")]:
        fig.add_trace(go.Bar(x=ana["Policy Year"], y=ana[col], name=nm))
    fig.update_layout(barmode="stack", title="Annual charge revenue by type", height=400,
                      xaxis_title="Policy Year", yaxis_title="₹", margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig)

# ---------------- Surrender ----------------
with tabs[4]:
    st.subheader("Surrender and discontinuance")
    exit_year = st.slider("Exit year", 1, p.term, min(3, p.term))
    row, pv_lost, pv_avoid, sc_income = exit_impact(ana, p, exit_year)
    c = st.columns(4)
    c[0].metric("Fund value at exit", inr(row["Fund Value After Charges"]))
    c[1].metric(f"Surrender charge ({row['Surrender Charge Rate']:.1%})", inr(row["Surrender Charge"]))
    c[2].metric("Net surrender value", inr(row["Net Surrender Value"]))
    c[3].metric("Projected maturity less NSV", inr(S["maturity_fv"] - row["Net Surrender Value"]))

    st.markdown("**Insurer: change in simplified future expense margin**")
    c = st.columns(4)
    c[0].metric("Surrender charge income", inr(sc_income))
    c[1].metric("PV future charges lost", inr(pv_lost))
    c[2].metric("PV future expenses avoided", inr(pv_avoid))
    c[3].metric("Change in margin", inr(sc_income - pv_lost + pv_avoid))
    st.caption("Simplified: ignores release of liabilities, reserves, capital and acquisition-cost recovery. "
               "Discontinuance fund value is the amount moved to the discontinued fund; lock-in and "
               "fund returns are not modelled.")

    st.plotly_chart(line_fig(ana, "Policy Year", ["Fund Value After Charges", "Net Surrender Value"],
                             "Fund value vs net surrender value"))
    cols = ["Policy Year", "Fund Value After Charges", "Surrender Charge Rate", "Surrender Charge",
            "Net Surrender Value", "Discontinuance Fund Value"]
    show_table(ana[cols], money=["Fund Value After Charges", "Surrender Charge", "Net Surrender Value",
                                 "Discontinuance Fund Value"], pctc=["Surrender Charge Rate"], height=400)

# ---------------- Valuation ----------------
with tabs[5]:
    st.subheader("Actuarial valuation (unit and non-unit liabilities)")
    c = st.columns(3)
    c[0].metric("Unit fund liability", inr(S["unit_liab"]))
    c[1].metric("Net non-unit liability", inr(S["non_unit_liab"]))
    c[2].metric("Total projected liability", inr(S["total_liab"]))
    st.dataframe(
        kv_table([
            ("EPV future death benefits", S["pv_death"], "inr"),
            ("  of which unit-linked", S["pv_unit_death"], "inr"),
            ("  of which non-unit (sum at risk)", S["pv_nu_claims"], "inr"),
            ("EPV future maturity benefits", S["pv_maturity"], "inr"),
            ("EPV future expenses", S["pv_expenses"], "inr"),
            ("EPV future charges", S["pv_charges"], "inr"),
            ("Unit fund liability", S["unit_liab"], "inr"),
            ("Net non-unit liability = NU death + expenses − charges", S["non_unit_liab"], "inr"),
            ("Total projected liabilities", S["total_liab"], "inr"),
        ]),
        hide_index=True,
    )
    st.caption("A negative non-unit liability means expected charges exceed expected non-unit claims and expenses (a positive reserve credit).")

# ---------------- Profitability ----------------
with tabs[6]:
    st.subheader("Profitability")
    c = st.columns(4)
    c[0].metric("PV non-unit profit", inr(S["pv_profit"]))
    c[1].metric("PV premiums", inr(S["pv_premiums"]))
    c[2].metric("Shareholder IRR", pct(S["sh_irr"]) if not np.isnan(S["sh_irr"]) else "n/a")
    c[3].metric("Policyholder IRR", pct(S["ph_irr"]))
    if np.isnan(S["sh_irr"]):
        st.info("Shareholder IRR is undefined here: the expected cash flows never turn negative, "
                "so there is no investment to earn a return on (same behaviour as Notebook 09).")

    st.dataframe(
        kv_table([
            ("PV of premiums", S["pv_premiums"], "inr"),
            ("PV allocation charges", S["pv_alloc"], "inr"),
            ("PV mortality charges", S["pv_mort"], "inr"),
            ("PV administration charges", S["pv_admin"], "inr"),
            ("PV fund management charges", S["pv_fmc"], "inr"),
            ("PV premium collection charges", S["pv_coll"], "inr"),
            ("PV acquisition expenses", S["pv_acq"], "inr"),
            ("PV renewal expenses", S["pv_renewal"], "inr"),
            ("PV gross death claims", S["pv_death"], "inr"),
            ("PV non-unit death claims", S["pv_nu_claims"], "inr"),
            ("PV non-unit profit", S["pv_profit"], "inr"),
        ]),
        hide_index=True,
    )
    fig = go.Figure(go.Bar(x=list(range(p.term + 1)), y=S["sh_cf"],
                           marker_color=["#2e7d32" if v >= 0 else "#c62828" for v in S["sh_cf"]]))
    fig.update_layout(title="Expected shareholder cash flows", xaxis_title="Year", yaxis_title="₹",
                      height=400, margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig)
    st.caption("Policyholder IRR assumes all premiums are paid and the policyholder survives to maturity. "
               "Excludes tax, capital costs, shareholder investment income and overheads.")

# ---------------- Sensitivity ----------------
with tabs[7]:
    st.subheader("Sensitivity and stress testing")
    st.caption("Edit the scenario table, then results update. Equity and Debt funds are run for each scenario.")
    c = st.columns(2)
    nb10 = c[0].checkbox("Notebook 10 basis (deduct admin & mortality from fund)", value=True)
    sv_year = c[1].slider("Surrender-value year", 1, p.term, min(5, p.term))
    scen_df = st.data_editor(
        SENSITIVITY_DEFAULTS, num_rows="dynamic", hide_index=True,
        column_config={
            "Equity return": st.column_config.NumberColumn(format="%.3f", step=0.005),
            "Debt return": st.column_config.NumberColumn(format="%.3f", step=0.005),
            "FMC": st.column_config.NumberColumn(format="%.4f", step=0.0005),
        },
    ).dropna()

    rows = []
    for _, s_ in scen_df.iterrows():
        for fn, col in [("Equity", "Equity return"), ("Debt", "Debt return")]:
            dfp = project(p, s_[col], s_["FMC"], s_["Mortality multiplier"], deduct=nb10)
            a_, sm = analyse(dfp, p, s_["Expense multiplier"])
            fv_sv = a_.loc[a_["Policy Year"] == sv_year, "Fund Value After Charges"].iloc[0]
            rows.append({
                "Scenario": s_["Scenario"], "Fund": fn,
                "Maturity benefit": sm["maturity_fv"],
                "Total mortality charges": sm["total_mort"],
                f"Surrender value (yr {sv_year})": fv_sv * (1 - p.surr.get(sv_year, 0.0)),
                "PV non-unit profit": sm["pv_profit"],
                "Policyholder IRR": sm["ph_irr"],
            })
    res = pd.DataFrame(rows)
    show_table(res, money=[c_ for c_ in res.columns if c_ not in ("Scenario", "Fund", "Policyholder IRR")],
               pctc=["Policyholder IRR"])
    download_csv(res, "Download sensitivity results (CSV)", "sensitivity.csv")

    metric = st.selectbox("Chart metric", [c_ for c_ in res.columns if c_ not in ("Scenario", "Fund")])
    fig = go.Figure()
    for fn in ["Equity", "Debt"]:
        s_ = res[res["Fund"] == fn]
        fig.add_trace(go.Bar(x=s_["Scenario"], y=s_[metric], name=fn))
    fig.update_layout(barmode="group", title=metric, height=400, margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig)

# ---------------- Loyalty ----------------
with tabs[8]:
    st.subheader("Loyalty additions and wealth booster")
    lo = loyalty_analysis(ana, p)
    orig, adj = lo["Fund Value After Charges"].iloc[-1], lo["Fund Value With Additions"].iloc[-1]
    surv_m = S["surv_to_maturity"]
    yv = lo["Policy Year"].values
    dfe = (1 + p.disc) ** -yv
    dp = lo["Death Probability"].values
    epv_b = (dp * lo["Death Benefit Before Additions"].values * dfe).sum() + surv_m * orig * (1 + p.disc) ** -p.term
    epv_a = (dp * lo["Death Benefit With Additions"].values * dfe).sum() + surv_m * adj * (1 + p.disc) ** -p.term
    c = st.columns(4)
    c[0].metric("Total loyalty additions", inr(lo["Loyalty Addition"].sum()))
    c[1].metric("Wealth booster", inr(lo["Wealth Booster"].sum()))
    c[2].metric("Adjusted maturity value", inr(adj), delta=inr(adj - orig))
    c[3].metric("Extra EPV benefit cost", inr(epv_a - epv_b))
    st.caption("Assumes the insurer funds additions without extra charges, so the extra EPV is a direct reduction to expected profit. "
               "Additions are already inside the adjusted fund value, so they are not added again.")
    st.plotly_chart(line_fig(lo, "Policy Year", ["Fund Value After Charges", "Fund Value With Additions"],
                             "Fund value with and without additions"))
    cols = ["Policy Year", "Fund Value After Charges", "Loyalty Addition", "Wealth Booster",
            "Additional Fund Value", "Fund Value With Additions", "Death Benefit Before Additions",
            "Death Benefit With Additions"]
    show_table(lo[cols], money=cols[1:], height=400)

# ---------------- Notes ----------------
with tabs[9]:
    st.subheader("Model notes")
    st.markdown(
        """
**Structure**: premium paid at start of year; allocation charge deducted first; units bought at opening NAV;
NAV grows by the fund return then FMC is taken through the NAV. Death benefit = max(sum assured, fund value).
Mortality charge = max(SA − FV, 0) × q<sub>x</sub>.

**Discounting**: allocation and collection charges at start of year; admin, FMC, mortality, expenses and claims at year end.
Charges and expenses are weighted by survival probability.

**Two fund bases**: Notebooks 03–09 and 11 leave admin and mortality charges in the fund and track them only as insurer
revenue. Notebook 10 deducts them from units. The sidebar switch lets you pick; Sensitivity has its own switch.

**Known limitations** (as in the notebooks): single policy, deterministic returns, no lapses before the exit-year analysis,
no reserves/capital/tax, premium term equal to policy term, discontinued-fund lock-in not modelled.

**Mortality table**: unless you upload one, the app uses an *illustrative* curve, not IALM 2012-14.
Results will differ from your notebooks until you upload the same table.

**Launch view (Notebook 12)**: conditional. Needs pricing validation, full profit testing, liability valuation,
capital assessment, stochastic modelling, persistency analysis, product governance review and independent validation.
        """,
        unsafe_allow_html=True,
    )
