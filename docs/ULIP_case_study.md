 **Term Life Insurance to Unit Linked Insurance Plan (ULIP)**.

Unlike pure term insurance, a ULIP combines life insurance protection with market-linked investment. Your actuarial model will therefore need to account for mortality charges, fund management charges, policy administration charges, fund values, investment returns, surrender benefits and death benefits.

# **Comprehensive Actuarial Case Study: ULIP Pricing, Valuation & Financial Modelling**



Advanced

Actuarial + Investment Modelling



## **Case study: ABC Life Insurance Ltd. – 20-Year Unit Linked Insurance Plan**

ABC Life Insurance Ltd. intends to launch a 20-year ULIP product for individuals aged 35 years.

You have been appointed as an actuarial analyst to develop a complete ULIP modelling framework covering policy pricing, premium allocation, investment fund projections, mortality charges, policyholder benefits, expenses, profitability and risk assessment.

Your model must evaluate both the policyholder's investment outcome and the insurer's financial position.

## **Part 1. Product specifications**

| Parameter            | Assumption               |
| -------------------- | ------------------------ |
| Entry age            | 35 years                 |
| Policy term          | 20 years                 |
| Premium payment term | 20 years                 |
| Annual premium       | ₹1,00,000                |
| Sum assured          | ₹10,00,000               |
| Premium frequency    | Annual                   |
| Premium payment      | Beginning of year        |
| Policy type          | Regular premium ULIP     |
| Investment strategy  | Equity / Debt / Balanced |
| Maturity benefit     | Fund value               |
| Death benefit        | As per policy terms      |
| Currency             | INR                      |

For this educational model, assume the death benefit is the higher of the sum assured or fund value, subject to the policy's contractual conditions.

## **Part 2. Premium allocation and fund value**

The insurer deducts premium allocation charges before investing the remaining premium.

Assume:

| Charge                       | Rate                   |
| ---------------------------- | ---------------------- |
| Premium allocation charge    | 3%                     |
| Policy administration charge | ₹100 monthly           |
| Fund management charge       | 1.35% annually         |
| Mortality charge             | Age-dependent          |
| Surrender charge             | As specified in Part 8 |

Calculate:

1. Gross annual premium.
2. Premium allocation charge.
3. Net allocated premium.
4. Units purchased.
5. Net asset value (NAV).
6. Total fund value.
7. Monthly and annual policy charges.

Use:

\\[ Allocated\ Premium=P(1-a) \\]

Where \\(P\\) is the gross premium and \\(a\\) is the allocation charge.

\\[ Units\ Purchased=\frac{Allocated\ Premium}{NAV} \\]

## **Part 3. Investment fund modelling**

The policyholder can invest in three different funds.

| Fund          | Assumed annual return |
| ------------- | --------------------- |
| Equity fund   | 10%                   |
| Debt fund     | 6%                    |
| Balanced fund | 8%                    |

These are hypothetical deterministic returns, not guaranteed returns.

Calculate:

1. Annual fund growth.
2. Fund value before charges.
3. Fund value after charges.
4. Units accumulated.
5. NAV development.
6. Total fund value over 20 years.

Also develop three investment scenarios:

- Optimistic: higher investment returns.
- Base: expected investment returns.
- Pessimistic: lower investment returns.

## **Part 4. Mortality modelling and mortality charges**

Use an appropriate mortality table to calculate annual mortality probabilities.

Assume mortality charges are calculated on the sum at risk.

For this case study, define:

\\[ Sum\ at\ Risk_t=\max(SA-FV_t,0) \\]

Where:

- \\(SA\\) = Sum assured.
- \\(FV_t\\) = Fund value at the relevant valuation time.

Calculate:

1. Annual mortality probability \\(q_x\\).
2. Annual survival probability \\(p_x\\).
3. Expected number of deaths.
4. Expected number of surviving policyholders.
5. Sum at risk.
6. Annual mortality charge.
7. Total mortality charges over the policy term.

For a simplified annual model:

\\[ MortalityCharge_t=SumAtRisk_t\times q_x \\]

In a real ULIP, the insurer's contractual mortality charge rate, policy duration, age and timing conventions must be used. The mortality probability is not automatically the same as the actual charge rate.

## **Part 5. Policyholder benefit calculations**

Calculate the following benefits.

**A. Maturity benefit**

At the end of 20 years:

\\[ MaturityBenefit=FundValue\_{20} \\]

**B. Death benefit**

Under the illustrative higher-of-benefit design:

\\[ DeathBenefit_t=\max(SA,FV_t) \\]

Calculate the expected death benefit for each policy year.

**C. Partial withdrawal**

Assume partial withdrawals are permitted after five policy years, subject to policy conditions.

Calculate:

- Available withdrawal amount.
- Remaining fund value.
- Effect on future benefits.
- Effect on sum at risk.

## **Part 6. ULIP charges and expense modelling**

Model the following charges:

| Charge                      | Assumption     |
| --------------------------- | -------------- |
| Premium allocation          | 3%             |
| Policy administration       | ₹100 monthly   |
| Fund management             | 1.35% annually |
| Mortality                   | Age-dependent  |
| Initial acquisition expense | ₹2,000         |
| Annual renewal expense      | ₹500           |
| Premium collection          | ₹50 annually   |

Calculate:

1. Total charges deducted from policyholder funds.
2. Present value of future expenses.
3. Revenue generated by each charge.
4. Insurer's acquisition and maintenance costs.
5. Net expense margin.

Avoid double counting fund management and other policyholder charges as insurer profit: distinguish gross charges, actual expenses and retained margins.

## **Part 7. Actuarial valuation and liability modelling**

Develop a valuation model for the insurer.

Calculate:

1. Expected present value of future death benefits.
2. Expected present value of future maturity benefits.
3. Expected present value of future expenses.
4. Expected present value of future charges.
5. Policyholder fund liabilities.
6. Insurer's non-unit liability, where applicable.
7. Total projected liabilities.

Distinguish unit-linked fund liabilities from the insurer's non-unit liabilities and use an appropriate valuation basis.

## **Part 8. Surrender and discontinuance benefits**

Assume the policyholder surrenders the policy before maturity.

For this educational example, use the following illustrative surrender charge schedule:

| Policy year | Surrender charge |
| ----------- | ---------------- |
| 1           | 5%               |
| 2           | 4%               |
| 3           | 3%               |
| 4           | 2%               |
| 5 onward    | 0%               |

Calculate:

1. Fund value on surrender.
2. Surrender charge.
3. Net surrender value.
4. Discontinuance fund value.
5. Effect of surrender on insurer profitability.
6. Effect of early discontinuance on policyholder benefits.

These are hypothetical charges. Actual ULIP discontinuance rules and lock-in requirements must follow the applicable regulations and product contract.

## **Part 9. Bonus and loyalty additions**

Unlike traditional participating life insurance, ULIPs generally do not declare conventional reversionary or terminal bonuses.

However, some products may offer loyalty additions or wealth boosters under specified conditions.

For an optional illustrative extension, assume:

- Loyalty addition: 1% of fund value.
- Eligibility: Every five completed policy years.
- Wealth booster: 2% of annual premium at maturity.

Calculate:

1. Loyalty additions at years 5, 10, 15 and 20.
2. Wealth booster at maturity.
3. Additional fund value.
4. Effect on insurer profitability.

Treat these as explicitly defined product benefits, not guaranteed universal ULIP features.

## **Part 10. Profitability analysis**

Evaluate whether the ULIP is financially sustainable for the insurer.

Calculate:

- Present value of premiums.
- Present value of mortality charges.
- Present value of policy administration charges.
- Present value of fund management charges.
- Acquisition expenses.
- Renewal expenses.
- Death claim outgo.
- Non-unit profit.
- Shareholder profit.
- Internal rate of return.

Separate policyholder investment returns from the insurer's shareholder returns.

## **Part 11. Sensitivity and stress testing**

Evaluate the following scenarios:

| Scenario            | Assumption                                   |
| ------------------- | -------------------------------------------- |
| Base case           | Equity 10%, Debt 6%                          |
| Optimistic          | Equity 13%, Debt 8%                          |
| Pessimistic         | Equity 5%, Debt 3%                           |
| Higher mortality    | Mortality +10%                               |
| Lower mortality     | Mortality -10%                               |
| Higher expenses     | Expenses +15%                                |
| Higher fund charges | FMC increases by 0.25 percentage points      |
| Combined stress     | Lower returns, higher mortality and expenses |

Analyse the impact on:

- Fund value.
- Maturity benefit.
- Death benefit.
- Mortality charges.
- Surrender value.
- Insurer profitability.
- Policyholder investment outcome.

## **Part 12. Risk management and actuarial recommendations**

Prepare an actuarial report addressing:

1. Is the ULIP financially sustainable?
2. Are the policy charges sufficient to cover expenses?
3. How does market volatility affect policyholder outcomes?
4. What is the impact of mortality experience?
5. How do surrender and discontinuance affect profitability?
6. How should investment risk be communicated to policyholders?
7. Should the insurer offer multiple investment funds?
8. How should the insurer manage asset-liability risks?
9. What assumptions should be monitored?
10. Would you recommend launching this ULIP?

## **Expected technical implementation**

I recommend developing the project in Python using the following structure:

| Module                    | Implementation      |
| ------------------------- | ------------------- |
| Mortality model           | NumPy, Pandas       |
| Premium allocation        | Python              |
| Unit and NAV calculations | NumPy               |
| Investment projection     | NumPy               |
| Mortality charges         | Actuarial functions |
| Cash flow modelling       | Pandas              |
| Profitability             | NumPy, SciPy        |
| Sensitivity analysis      | Matplotlib          |
| Dashboard                 | Streamlit           |

## **Important: Three modelling distinctions**

1. **Traditional participating insurance:** Bonuses are declared under the participating policy's terms.
2. **ULIP:** Investment returns are reflected through the fund value and NAV. Loyalty additions may apply if specified in the contract.
3. **Term insurance:** Provides life protection without an investment fund or conventional maturity benefit in a pure term design.

## **My suggested implementation order**

1. **Stage 1 – Core ULIP engine**

   Premium allocation, units, NAV and fund value.
2. **Stage 2 – Actuarial engine**

   Mortality table, sum at risk, mortality charges and death benefits.
3. **Stage 3 – Financial modelling**

   Expenses, fund charges, surrender and maturity benefits.
4. **Stage 4 – Valuation and profitability**

   Cash flows, liabilities, non-unit reserves and shareholder profit.
5. **Stage 5 – Advanced analytics**

   Stress testing, investment scenarios and Streamlit dashboard.

**One important recommendation:** Since you are developing an actuarial portfolio, keep this ULIP project separate from your existing term assurance engine. Together, they will demonstrate knowledge of both traditional life insurance mathematics and investment-linked insurance modelling.