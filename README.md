# Life Insurance Pricing, Reserving Engine

# 📊 ULIP Actuarial Dashboard
<img width="1849" height="941" alt="image" src="https://github.com/user-attachments/assets/69b42b81-f6ff-4415-9bb6-445d65801edb" />

An interactive actuarial modelling and financial analysis application for a **Unit Linked Insurance Plan (ULIP)**, developed using Python and Streamlit.

The dashboard brings together key actuarial calculations from a 12-notebook educational ULIP case study into a single interactive application. It enables users to explore policy pricing assumptions, investment fund projections, mortality charges, policyholder benefits, actuarial liabilities, insurer profitability, and sensitivity analysis.

The project demonstrates the application of actuarial mathematics, life insurance modelling, financial mathematics, and data visualization in a practical insurance product analysis environment.

---

## 🚀 Project Overview

A Unit Linked Insurance Plan (ULIP) combines life insurance protection with market-linked investment.

This project develops an interactive modelling framework to analyse both the policyholder's investment outcomes and the insurer's financial position.

Users can modify policy assumptions, investment returns, mortality rates, charges, and expenses to observe their impact on projected fund values, insurance benefits, liabilities, and profitability.

### Key Objectives

- Model regular-premium ULIP policies.
- Project investment fund values and accumulated units.
- Calculate mortality charges and insurance benefits.
- Analyse surrender and partial withdrawal scenarios.
- Estimate actuarial liabilities using present value techniques.
- Evaluate insurer profitability and shareholder returns.
- Perform sensitivity and stress testing under different assumptions.

---

## ✨ Key Features

The dashboard contains 10 interactive sections.

### 1. Overview
- Projected maturity benefit.
- Total premiums paid.
- Policyholder Internal Rate of Return (IRR).
- First-year death benefit.
- Total mortality charges.
- Present value of non-unit profit.
- Probability of survival to maturity.

### 2. Fund Projection
- Premium allocation and allocation charges.
- Unit accumulation.
- Net Asset Value (NAV) projection.
- Fund value before and after Fund Management Charges (FMC).
- Equity, Debt, and Balanced fund comparisons.
- Pessimistic, Base, and Optimistic investment scenarios.

### 3. Benefits Analysis
- Maturity benefit projection.
- Death benefit calculation.
- Sum at Risk (SAR).
- Survival and death probabilities.
- Expected death claims.
- Partial withdrawal analysis and its impact on future fund values.

### 4. Charges and Expenses
Analysis of the following policy charges:

- Premium allocation charges.
- Policy administration charges.
- Fund Management Charges.
- Mortality charges.
- Premium collection charges.

Insurer expenses include:
- Initial acquisition expenses.
- Annual renewal expenses.

Both undiscounted amounts and survival-weighted present values are calculated.

### 5. Surrender and Discontinuance
- Surrender charge calculation.
- Net Surrender Value (NSV).
- Discontinuance fund value.
- Future charges lost due to policy exit.
- Future expenses avoided.
- Simplified impact of surrender on insurer profitability.

### 6. Actuarial Valuation
Estimation of projected insurance liabilities:

- Expected Present Value (EPV) of death benefits.
- Unit-linked death benefit liability.
- Non-unit death claim liability.
- EPV of maturity benefits.
- EPV of future expenses.
- EPV of future policy charges.
- Total projected liabilities.

### 7. Profitability Analysis
Evaluate the financial performance of the insurance product using:

- Present value of premiums.
- Present value of different policy charges.
- Present value of acquisition and renewal expenses.
- Present value of death claims.
- Non-unit profit.
- Expected shareholder cash flows.
- Shareholder IRR.
- Policyholder IRR.

The model distinguishes policyholder investment returns from the insurer's shareholder returns.

### 8. Sensitivity and Stress Testing
Evaluate the impact of changing assumptions under different scenarios:

- Base case.
- Optimistic investment returns.
- Pessimistic investment returns.
- Higher mortality.
- Lower mortality.
- Higher expenses.
- Higher fund management charges.
- Combined stress scenario.

The scenario table is editable, allowing users to introduce their own assumptions and compare the results.

### 9. Loyalty Additions and Wealth Booster
- Loyalty additions at selected policy anniversaries.
- Wealth booster at maturity.
- Additional fund value accumulation.
- Adjusted maturity benefits.
- Impact of additional benefits on expected insurer profitability.

### 10. Model Notes
Documentation of calculation methodologies, projection assumptions, model differences, and known limitations.

---

## 🧮 Model Assumptions

The dashboard provides configurable policy assumptions.

| Parameter | Default Assumption |
|---|---:|
| Entry Age | 35 years |
| Policy Term | 20 years |
| Premium Payment Term | 20 years |
| Annual Premium | ₹1,00,000 |
| Sum Assured | ₹10,00,000 |
| Initial NAV | ₹10 |
| Premium Allocation Charge | 3% |
| Monthly Administration Charge | ₹100 |
| Annual Premium Collection Charge | ₹50 |
| Fund Management Charge | 1.35% |
| Initial Acquisition Expense | ₹2,000 |
| Annual Renewal Expense | ₹500 |
| Discount Rate | 5% |

### Investment Fund Assumptions

The model supports three investment funds with three deterministic return scenarios.

| Fund | Pessimistic | Base | Optimistic |
|---|---:|---:|---:|
| Equity | 4% | 10% | 14% |
| Debt | 3% | 6% | 8% |
| Balanced | 3.5% | 8% | 11% |

These are hypothetical modelling assumptions and are not guaranteed investment returns.

### Surrender Charge Assumptions

| Policy Year | Surrender Charge |
|---|---:|
| 1 | 5% |
| 2 | 4% |
| 3 | 3% |
| 4 | 2% |
| 5 onwards | 0% |

### Loyalty Addition Assumptions

- Loyalty addition: 1% of the relevant fund value.
- Wealth booster: 2% of annual premium.
- Loyalty addition years: 5, 10, 15 and 20.

All assumptions can be modified through the dashboard sidebar.

---

## ⚙️ Actuarial Methodology

The application incorporates several actuarial and financial modelling techniques.

**1. Fund Projection**

The investment fund is projected using annual premium allocation, unit accumulation, investment returns, and fund management charges.

**2. Mortality Modelling**

Mortality charges are calculated using the Sum at Risk:

\[
SAR_x=\max(SA-FV_x,0)
\]

\[
MC_x=SAR_x \times q_x
\]

Where:

- \(SA\) = Sum Assured
- \(FV_x\) = Fund Value
- \(q_x\) = Mortality rate at age \(x\)
- \(MC_x\) = Mortality Charge

**3. Insurance Benefits**

The death benefit is modelled as:

\[
DB_x=\max(SA,FV_x)
\]

The maturity benefit is based on the projected fund value.

**4. Survival and Death Probabilities**

The model calculates annual survival and death probabilities using the mortality rates.

\[
{}_tp_x=\prod_{k=0}^{t-1}(1-q_{x+k})
\]

**5. Actuarial Valuation**

Future benefits, claims, charges, and expenses are discounted to calculate their expected present values.

**6. Profitability Analysis**

The model evaluates non-unit profit using:

\[
Profit=PV(Charges)-PV(Expenses)-PV(NonUnitClaims)
\]

Shareholder IRR is calculated from expected shareholder cash flows using a bisection-based IRR algorithm.

---

## 🛠️ Technology Stack

| Technology | Application |
|---|---|
| Python | Core programming and actuarial calculations |
| NumPy | Numerical computations |
| Pandas | Data manipulation and financial projections |
| Streamlit | Interactive web application |
| Plotly | Interactive charts and visualizations |
| OpenPyXL | Excel mortality table support |



The mortality table is optional and can be uploaded directly through the dashboard.

---

## 💻 Installation and Setup

### Prerequisites

- Python 3.10 or later.
- pip package manager.
- Git (optional).

### 1. Clone the Repository

```bash
git clone https://github.com/Pathaan/Life_Insurance_Engine.git
```

```bash
cd ULIP-Actuarial-Dashboard
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
streamlit run ulip_dashboard.py
```

The application will open in your default browser.

---

## 📋 Mortality Table Upload

The application supports CSV and Excel mortality tables.

Users can upload their own mortality assumptions through the sidebar.

The required data structure is:

| Age | qx |
|---:|---:|
| 35 | 0.0012 |
| 36 | 0.0013 |
| 37 | 0.0014 |
| 38 | 0.0015 |

The mortality rate (`qx`) must be between 0 and 1.

**Important:** If no mortality table is uploaded, the application uses an illustrative Gompertz–Makeham mortality model. This is not the IALM 2012–14 table.

For actuarial analysis using a particular mortality basis, upload the corresponding validated mortality table.

---

## ⚠️ Model Limitations

This is an educational actuarial modelling project, not a production-ready insurance pricing or valuation system.

Current limitations include:

- Single-policy modelling.
- Deterministic investment returns.
- No stochastic investment simulation.
- No policy lapse modelling before the selected exit-year analysis.
- No explicit reserve release, capital requirement, or solvency modelling.
- No taxation or shareholder overhead modelling.
- Premium payment term is assumed equal to policy term.
- Discontinued-fund lock-in and fund returns are not modelled.
- Illustrative mortality assumptions are used unless an external mortality table is uploaded.

The application also supports two different fund projection bases to reflect differences in the underlying educational notebooks. These should be reviewed before comparing results across sections.

### Further Development

Potential future enhancements include:

- Stochastic investment return modelling.
- Policy-level cash flow modelling.
- Lapse and persistency modelling.
- Regulatory reserve and solvency calculations.
- Capital requirement assessment.
- Monte Carlo simulation.
- Model validation and reconciliation against independent actuarial calculations.
- Deployment and automated testing.

---

## 🎯 Learning Outcomes

This project demonstrates practical application of:

- Life insurance mathematics.
- Actuarial cash flow modelling.
- Mortality and survival analysis.
- Unit-linked insurance product modelling.
- Financial mathematics and discounting.
- Expected present value calculations.
- Insurance liability valuation.
- Insurance profitability analysis.
- Internal Rate of Return calculations.
- Sensitivity and stress testing.
- Python-based financial application development.

---

## ⚖️ Disclaimer

This project is intended solely for educational, research, and actuarial learning purposes.

All investment returns, charges, expenses, and mortality assumptions are illustrative unless otherwise specified.

The calculations are not intended to represent an actual insurance product, regulatory valuation, official actuarial pricing basis, or investment recommendation.

Independent actuarial validation is necessary before any real-world insurance application.

---





### 3. Folder structure
```
life-engine/
├── engine/          # core Python package
├── notebooks/       # 6 notebooks (theory, validation, analysis)
├── app/             # Streamlit app (imports engine)
├── data/            # life tables, synthetic portfolio, exported results
├── powerbi/         # .pbix file + screenshots
├── tests/
└── README.md
```
### 4. Development roadmap
 6 core notebooks plus 1 optional showcase. 

1. Life table and mortality: build lx, dx, qx, ex from a standard table, fractional-age assumptions, and (optionally) mortality improvement.
2.  APVs and premiums: commutation functions, term, whole life, endowment, annuities, and net and gross premiums.
3.  Reserves: prospective vs retrospective (showing they agree), recursive reserves, and surrender or paid-up values.
4.  Profit testing: cash flow projection, profit signature, IRR, NPV, break-even year.
5.  Sensitivity and scenarios: ±20% mortality, ±1% interest, lapse and expense shocks, with a tornado-style chart of which assumption matters most.
6.  Validation: reproduce textbook examples, with unit tests showing your results match to several decimals.
7.  Optional, advanced: multi-state Markov model, or Monte Carlo with stochastic interest.



Recommendation: Start with a simple 20-year term assurance product, annual premiums, annual benefits and an assumed mortality table. Complete pricing and reserving before introducing unit-linked products or complex stochastic models.


## 👨‍💻 Author

**Md Shahrukh**

Actuarial Science | Data Analytics | Python | Insurance Modelling
