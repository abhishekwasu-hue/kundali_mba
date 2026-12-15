# MMPF-002: Capital Investment and Financing Decisions – Solved Question Paper (Term-End, June 2026)

**Time:** 3 Hours | **Maximum Marks:** 100 | **Weightage:** 70%
**Note:** Attempt any five questions. All questions carry equal marks.

> Model answers based on IGNOU MMPF-002 Blocks 1–4. Questions 6(iii) and 7 come from Block 5 (Strategic Financing Decisions), which was not in the downloaded material. Those answers follow standard references.

---

## Q1. Explain the concept of cost of capital and discuss how it is classified. How is the cost of long-term debt calculated?

**Concept.** Cost of capital is the **minimum rate of return a firm must earn on its investments so that the market value of its shares stays unchanged**. It is the price the firm pays suppliers of funds and the **hurdle or discount rate** in capital budgeting. It has three parts: K = R₀ (risk-free return) + b (business-risk premium) + f (financial-risk premium). It is a rate of return rather than a cost, it relates to long-term funds, and it is calculated from the costs of the individual sources.

**Classification (Unit 2.2.2)**

| Basis | Types | Meaning |
|---|---|---|
| Explicit vs implicit | **Explicit cost:** the discount rate that equates the PV of cash inflows from financing with the PV of outflows (interest, dividends, repayment). **Implicit cost:** the opportunity cost, i.e. the return on the best alternative foregone (for example, retained earnings). | Explicit relates to **raising** funds; implicit relates to **using** funds |
| Average vs marginal | **Average:** the weighted cost of all existing funds. **Marginal:** the weighted cost of **new** funds raised. | Marginal is used for new projects |
| Historical vs future | Historical is the cost incurred in the past. Future is the expected cost of new funds. | Future cost is relevant for decisions |
| Specific vs combined | Specific is the cost of each source (K_d, K_p, K_e, K_r). Combined is the overall WACC. | Combined is used as the cut-off rate |

**Cost of long-term debt.** Interest is tax-deductible, so the **after-tax** cost is used.

1. **Perpetual or irredeemable debt at par:** K_d = R (1 − T). *Example:* 10% debentures, T = 60%, so K_d = 4%.
2. **Issued at a premium or discount:** K_d = I (1 − T) / NP. *Example:* Rs. 1 lakh of 10% debentures, T = 60%. At a 10% discount: 10,000 × 0.4 / 90,000 = **4.44%**. At a 10% premium: 4,000 / 1,10,000 = **3.63%**.
3. **Redeemable debt (yield-to-maturity approximation):**
   K_d = [I (1 − T) + (RV − NP)/n] / [(RV + NP)/2]
   *Example:* 10% debentures of Rs. 100 issued at Rs. 95, redeemable after 10 years, T = 50%. K_d = [5 + 0.5] / 97.5 = **5.64%**. (The IGNOU text uses a variant that gives 5.385%.)
4. **Exact (IRR) method:** K_d is the rate that equates the net proceeds with the PV of after-tax interest plus principal repayments: NP = Σ [I_t(1 − T) + P_t] / (1 + K_d)^t. *Unit example:* Rs. 2 lakh of 11% debentures, issue cost Rs. 10,000, repayable in 5 instalments, T = 60%, gives **K_d ≈ 13.18%**.
5. **Flotation costs** reduce the net proceeds and so raise K_d.
6. **Effect of tax:** with 10% interest, the effective cost is 10% at 0% tax, 7.5% at 25% tax and 5% at 50% tax. The higher the tax rate, the cheaper debt becomes.

**Conclusion.** Debt is usually the cheapest source because of the tax shield. However, excessive debt raises financial risk and therefore the cost of equity, which is why the WACC must be considered as a whole.

*Source: Block 1, Unit 2 – Cost of Capital (2.2, 2.3.1)*

---

## Q2. How are cash flows for capital budgeting estimated? Explain the present value method and the internal rate of return method for evaluating capital investment proposals.

**Estimating cash flows (Unit 5.5)**
- Use **incremental, after-tax cash flows**, as if the project were all-equity financed. This keeps the investment decision separate from the financing decision. Interest is reflected in the discount rate, not deducted from the cash flows.
- **Operating cash flow:** ΔCF = (1 − T)(ΔR − ΔVC − ΔFCC − ΔDep) + ΔDep = **(1 − T) ΔEBIT + ΔDep**. Equivalently, ΔCF = ΔNI + ΔDep + (1 − T) Δ interest.
- *IGNOU example:* ΔR 1,45,000; ΔVC 90,000; ΔFCC 10,000; ΔDep 15,000; T = 40%. ΔCF = 0.6 × 30,000 + 15,000 = **Rs. 33,000**.
- **Components:** (i) **initial outlay**: cost of the asset, installation, additional working capital, less any sale proceeds of an old asset adjusted for tax; (ii) **annual operating cash flows** over the life; (iii) **terminal cash flow**: salvage value net of tax plus recovery of working capital.
- **Principles:** ignore sunk costs; include opportunity costs and side effects (cannibalisation); account for inflation consistently; use the timing of cash flows, not accounting profits.

**Present value (NPV) method**
- NPV = Σ CF_t / (1 + k)^t − I₀, where k is the cost of capital.
- **Accept if NPV > 0.** For mutually exclusive projects, choose the highest NPV.
- NPV equals the increase in shareholders' wealth. A zero-NPV project just pays lenders and shareholders their required returns and recovers the capital.
- *Merits:* considers all cash flows and the time value of money; uses a market-determined discount rate; obeys **value additivity**. Unit 5 notes that it is the only method satisfying all four properties of an ideal criterion.
- *Limitations:* needs an estimate of k; gives an absolute figure, which can be misleading when comparing projects of different size (the profitability index helps).
- *Example (Unit 5, Project C):* outflow 1,500; inflows 150, 300, 450, 600, 1,875 at 10% give **NPV = Rs. 796.28**.

**Internal rate of return (IRR) method**
- IRR is the rate r at which Σ CF_t / (1 + r)^t = I₀, i.e. NPV = 0. It is found by trial and error and interpolation: IRR = L + [NPV_L / (NPV_L − NPV_H)] × (H − L).
- **Accept if IRR > cost of capital.**
- *Merits:* a percentage measure that managers find easy to read; uses all cash flows and the time value of money.
- *Limitations:* assumes reinvestment at the IRR itself; unconventional cash flows (sign changes) can produce **multiple IRRs or none**; with mutually exclusive projects of different scale or timing, IRR can **conflict with NPV**, in which case NPV should be followed; violates value additivity.

**NPV vs IRR:** both give the same accept/reject decision for independent conventional projects, but they may rank mutually exclusive projects differently. NPV is theoretically superior.

*Source: Block 2, Unit 5 – Investment Appraisal: Evaluation Criteria (5.5, 5.6)*

---

## Q3. What is the purpose of control in projects? Explain the three main types of control systems used in project implementation.

**Meaning and purpose.** Control is the last step of the plan–monitor–control cycle. It means **comparing actual performance with the plan and acting to reduce the difference**. Reporting performance, comparing actual with planned, and explaining variances are all part of control.

**The two purposes of control** are:
1. **Regulation:** keeping the project on its time, cost and performance targets by changing activities.
2. **Stewardship (conservation)** of the organisation's assets:
   - **Physical assets:** preventive maintenance, timing of replacement, receiving and inspecting inventory.
   - **Human resources:** developing people; projects give wide experience quickly.
   - **Financial resources:** budgets, capital-expenditure controls and audits.

**Three main types of control processes (Unit 6.7)**

**1. Cybernetic (steering) control**
- The most common type. Its key feature is **automatic operation through feedback**.
- Elements: process output → **sensor** (measures) → **comparator** (compares with the standard) → **decision maker** (decides whether the deviation is significant) → **effector** (acts on inputs or process).
- It is a **negative feedback loop**: deviation in one direction triggers correction in the other, roughly in proportion to its size. Examples are thermostats and cost-variance tracking with automatic alerts.
- *Information needed:* clear standards, continuous measurement of output, and defined tolerance limits.

**2. Go/no-go control**
- **Tests whether a specific precondition or specification has been met** before work continues. The result is pass or fail. Example: every part of a jet engine must pass its quality test before assembly.
- The plan, budget and schedule with their **milestones** act as checkpoints. Penalty clauses for late delivery or cost overrun are related.
- It operates only when the controller applies it, often periodically. Controls should be tied to real events and milestones, not just the calendar, so that errors do not pile up between checks.
- Principle: "**Never let the boss be surprised**." An early-warning culture is essential.
- *Information needed:* precise specifications and milestone dates, and test results at each checkpoint.

**3. Post-control (post-project control)**
- Applied **after the project is completed**. The aim is not to change the past but to **improve future projects** ("those who cannot remember the past are condemned to repeat it").
- It takes the form of a formal **post-control report** with four sections: (a) the project objectives, including approved changes and key assumptions; (b) milestones, checkpoints and budgets, i.e. actual against plan with deviations flagged; (c) the final report on project results, covering favourable and unfavourable variances and their causes; (d) recommendations for improving future projects.
- *Information needed:* the full project history, status reports, variance explanations and the lessons learned.

**Design of control systems.** A control system should be flexible, cost-effective, useful, ethical, timely, simple and easy to maintain, and should cover performance, cost and time.

*Source: Block 2, Unit 6 – Project Implementation and Control (6.6, 6.7, 6.8)*

---

## Q4. What is Social Cost-Benefit Analysis (SCBA)? Discuss the basic steps involved in conducting SCBA.

**Meaning.** SCBA evaluates a project from the point of view of **society as a whole**, not just its investors. It is based on **welfare economics**. Ordinary (financial) cost-benefit analysis measures only monetary revenues and costs to the investor. SCBA adds:
- the impact on input and output markets;
- **shadow prices**, used where market prices do not reflect true value;
- non-market valuation of externalities and public goods.

It is needed because markets fail through **market power, externalities, public goods and incomplete or asymmetric information**. Governments and multilateral agencies (World Bank, ADB) use it for dams, roads, irrigation and similar projects. *Example:* a multipurpose dam benefits farmers, power users and flood control, but displaces upstream residents.

**Types of SCBA:** ex ante (before the project), ex post (after completion), in medias res (midway), and comparative.

**Seven basic steps (Unit 7.5)**
1. **Define the policy or project alternatives and the counterfactual.** Identify the problem or opportunity. The counterfactual is the "do nothing" or "do minimum" baseline against which costs and benefits are measured. It may itself change over time. Include the economically best alternative even if it does not fit the stated policy.
2. **Identify who gains and who loses.** Define the reference group (usually the nation), including taxpayers, consumers, producers and displaced persons.
3. **Identify costs and benefits (impact categories), classify them and select measurement indicators.** List all impacts, both market and non-market: time saved, lives saved, pollution, employment.
4. **Predict the impacts quantitatively over the project's life**, for each period (for example, traffic volumes or tonnes of emissions). This is often the hardest step.
5. **Monetise all impacts** using market prices where valid, **shadow prices** where markets are distorted, and non-market methods (willingness to pay, contingent valuation, hedonic pricing, travel cost) for intangibles.
6. **Discount benefits and costs to present values using a social discount rate and compute NPV** (also B/C ratio and economic IRR). Recommend the alternative with the highest positive social NPV.
7. **Perform sensitivity analysis.** Vary key assumptions (discount rate, shadow prices, quantities) to test how robust the NPV is. Probabilistic or Monte Carlo methods may be used.

(Some versions add a final step: **make a recommendation** based on NPV and sensitivity, taking distributional and non-quantified effects into account.)

**Conclusion.** SCBA ensures that scarce public resources go to projects with the greatest net benefit to society. Valuing intangibles and choosing the social discount rate remain its main difficulties.

*Source: Block 2, Unit 7 – Social Cost Benefit Analysis (7.1–7.5)*

---

## Q5. Explain the application of probability distribution and sensitivity analysis in determining project risk.

**Project risk** is the variability of actual cash flows around the expected cash flows. The greater the dispersion, the higher the risk.

**A. Probability distribution approach**
1. For each year, estimate possible cash flows under different states (deep recession, mild recession, normal, minor boom, major boom) and assign probabilities that add up to 1.
2. **Expected cash flow:** CF̄ = Σ CFₓ Pₓ.
3. **Standard deviation:** σ = √Σ (CFₓ − CF̄)² Pₓ. The wider the distribution, the larger σ.
4. **Coefficient of variation:** CV = σ / CF̄, the risk per unit of return, which lets projects of different size be compared.
5. Using the normal distribution, about 68% of outcomes fall within ±1σ, 95% within ±2σ and 99% or more within ±3σ. This gives the probability that NPV will be below zero.

*IGNOU illustration:*

| State | Probability | A (Rs.) | B (Rs.) |
|---|---|---|---|
| Deep recession | 0.10 | 3,000 | 2,000 |
| Mild recession | 0.20 | 3,500 | 3,000 |
| Normal | 0.40 | 4,000 | 4,000 |
| Minor boom | 0.20 | 4,500 | 5,000 |
| Major boom | 0.10 | 5,000 | 6,000 |
| **Expected value** | | **4,000** | **4,000** |
| **σ** | | **548** | **1,095** |
| **CV** | | **0.14** | **0.27** |

Both have the same expected value, but B's dispersion is twice as large, so **B is riskier**. A risk-averse firm would prefer A. For a multi-period project, expected NPV = Σ CF̄_t / (1 + R_f)^t − I₀, and σ_NPV is calculated depending on whether cash flows are independent or correlated across years.

**B. Sensitivity analysis ("what-if" analysis)**
1. Start with a **base-case NPV** using expected values. In the ABC example, the base NPV was about Rs. 11.47 million.
2. Change **one input at a time** (units sold, price, variable cost, cost of capital) by ±5% and ±10%, keeping others constant, and recompute NPV.
3. Plot NPV against each variable. **The steeper the line, the more sensitive the project is to that variable.**

*ABC example (Unit 9, NPV in Rs. '000):*

| Change | Units sold | Variable cost | Cost of capital |
|---|---|---|---|
| −10% | 7,549 | 19,416 | 13,109 |
| 0 | 11,468 | 11,468 | 11,468 |
| +10% | 15,476 | 3,519 | 9,946 |

NPV is most sensitive to variable cost, fairly sensitive to volume, and least sensitive to the cost of capital. Management should therefore focus forecasting and control effort on variable costs.
- **Uses:** identifies critical variables; finds break-even values (the change that makes NPV = 0); compares the riskiness of projects (steeper lines mean more risk).
- **Limitations:** changes one variable at a time and ignores correlations; ignores the probability of each change. Scenario analysis and **Monte Carlo simulation** overcome these limitations by combining sensitivity with probability distributions.

**Conclusion.** Probability distributions measure **how much** risk a project carries. Sensitivity analysis shows **where** the risk comes from. Used together, they support better risk-adjusted investment decisions.

*Source: Block 3, Unit 9 – Project Evaluation under Risk and Uncertainty (9.2.1, 9.2.2)*

---

## Q6. Write short notes on any four of the following:

### (i) Leasing and Hire Purchase
A **lease** is a contract under which the **lessor** (owner) gives the **lessee** the right to use an asset in return for periodic rentals. An **operating lease** is short-term and the asset is returned (computers, vehicles). A **financial lease** covers most of the asset's life and is a true source of finance. The lessor claims depreciation, and the lessee deducts lease rent for tax. **Hire purchase** is similar, but the hirer **has an option to buy the asset at a token value** at the end, and the hirer claims depreciation. *Advantages:* simple and quick procedure, finance of any size, tax-shield benefits shared through lower rentals, 100% financing, and conservation of credit lines. A lease-vs-borrow analysis compares the PV of after-tax lease rentals with the PV of the after-tax cost of borrowing and owning (in the IGNOU example both were about Rs. 48,985). Users include ONGC, airlines and shipping companies. *(Block 4, Unit 12.2.1)*

### (ii) Suppliers' Credit
This is long-term credit (often 5–8 years) given by the **supplier of equipment** to the buyer, with deferred payments instead of a bank loan or lease. *Advantages:* no intermediary, so lower cost; the supplier may be cash-rich, better rated, or located where interest rates are low; export-credit agencies (such as EXIM banks) refinance suppliers. The supplier can discount or securitise the receivables. In foreign trade it forms part of **trade credit** under the ECB framework (suppliers' credit vs buyers' credit). *Risks:* currency exposure and possibly higher embedded prices. *(Block 4, Unit 12.2.2; Unit 11.7)*

### (iii) Leveraged Buyout (LBO)
An LBO is the **acquisition of a company (or division) financed largely by borrowed money**, typically 60–90% debt. The **target's own assets and future cash flows serve as security** and repay the debt. Buyers may be private-equity firms or management (a **management buyout, MBO**). Typical targets have stable cash flows, low existing debt, saleable assets and scope for cost cutting. After the buyout the company is often taken private, restructured, deleveraged and later sold or re-listed (exit). *Benefits:* a small equity outlay gives high return on equity, the interest tax shield, and better management incentives. *Risks:* heavy interest burden, default risk if cash flows fall, and asset-stripping concerns. Indian example: Tata Steel's acquisition of Corus (2007) used substantial acquisition debt raised through an SPV. *(Block 5, Unit 13 – Capital Restructuring; based on standard references)*

### (iv) External Commercial Borrowings (ECB)
ECBs are **commercial loans raised by eligible resident entities from recognised non-resident lenders**. They are attractive because of **lower interest rates** abroad.
- **Currency:** any freely convertible currency or Indian rupees (masala bonds).
- **Forms:** bank loans, floating or fixed-rate notes and bonds (not fully convertible), trade credit beyond 3 years, FCCBs, FCEBs, financial leases.
- **Eligible borrowers:** all entities eligible for FDI, plus port trusts, SEZ units, SIDBI and EXIM Bank. For rupee ECBs, micro-finance entities are also eligible.
- **Minimum average maturity:** 1 to 10 years depending on borrower and purpose.
- **All-in-cost ceiling** and **end-use restrictions** apply (for example, no real-estate speculation or on-lending for equity investment).
- Raised through the **automatic route** or the **approval route** under RBI and FEMA. *Risk:* foreign exchange exposure, so hedging is needed. *(Block 4, Unit 11.7)*

### (v) Venture Capital
Venture capital is **equity or quasi-equity finance for early-stage, high-risk, high-growth unlisted ventures**, often built around a novel idea, with a horizon of **3–7 years**. The VC typically holds **20–50%**, takes no collateral, and provides **hands-on** support (board seat, mentoring, networks). *Process:* deal origination, then screening and a **term sheet**, then due diligence, then the investment agreement, then monitoring, then **exit** (promoter buy-back, IPO, or sale in an M&A deal). The VC "backs the promoter first, then the project". Returns come from a few big successes that offset many failures. In India it is regulated as **Alternative Investment Funds (SEBI AIF Regulations, 2012)**. SIDBI's Fund of Funds and start-up funding (for example, Flipkart and Zomato in their early stages) are examples. *(Block 4, Unit 12.2.4)*

---

## Q7. Discuss various forms of mergers. What are the driving forces for mergers and acquisitions?

> Block 5 (Unit 13 – Capital Restructuring) was not in the downloaded material. This answer follows standard references.

**Meaning.** A **merger** is the combination of two or more companies into one. In **amalgamation or absorption**, one company survives. In **consolidation**, a new company is formed. An **acquisition (takeover)** is the purchase of a controlling stake in another company, which may continue as a separate entity. In India, mergers are governed by Sections 230–240 of the **Companies Act, 2013** (NCLT approval), the **SEBI Takeover Code (SAST) 2011**, and the Competition Act, 2002.

**Forms of mergers**

| Form | Meaning | Example (India) |
|---|---|---|
| **Horizontal** | Firms in the **same line of business** and stage of production; increases market share and scale | Vodafone India + Idea Cellular (2018); HDFC Ltd + HDFC Bank (2023) |
| **Vertical** | Firms at **different stages** of the same value chain. **Backward:** towards suppliers. **Forward:** towards distribution. | A steel company buying iron-ore mines; a refinery acquiring petrol pumps |
| **Conglomerate** | Firms in **unrelated** businesses; diversification of risk | Acquisitions by diversified groups (for example, Tata or Reliance) of companies in unrelated sectors |
| **Concentric / congeneric** | Firms in **related** industries sharing technology or markets but not identical products | A bank acquiring an insurance or AMC business |
| **Reverse merger** | A loss-making or smaller (often parent or unlisted) firm absorbs a profitable or listed one, or a company merges into its subsidiary, to use tax losses or gain a listing | ICICI Ltd merging into ICICI Bank (2002) |
| Also | Friendly vs hostile takeovers; cash vs stock deals; demergers and spin-offs as the opposite of mergers | L&T cement demerger into UltraTech (2004) |

**Driving forces (motives) for M&A**

*A. Value-creation (synergy) motives:* value of the combined firm > value of A + value of B.
1. **Operating synergies and economies of scale:** lower cost per unit in production, distribution, R&D and administration.
2. **Economies of scope and complementary resources:** combining technology, brands and distribution networks.
3. **Revenue enhancement and market power:** larger market share, pricing power, cross-selling.
4. **Faster growth and market entry:** buying is quicker than building new capacity, brands or licences, and gives entry into new geographies (for example, Tata Motors acquiring Jaguar Land Rover).
5. **Vertical integration:** secures supply and distribution, and reduces transaction costs.

*B. Financial motives*
6. **Financial synergy:** lower cost of capital, larger debt capacity, better credit rating.
7. **Tax benefits:** carry-forward of accumulated losses and unabsorbed depreciation (Section 72A of the Income Tax Act).
8. **Use of surplus cash** and diversification of risk (debated, since shareholders can diversify themselves).
9. **Undervalued targets:** buying assets below replacement cost (a low Tobin's q).

*C. Strategic and managerial motives*
10. **Acquiring technology, talent and intellectual property.**
11. **Removing inefficient management** (the market for corporate control).
12. **Defensive consolidation** against competition or global players, and survival in mature industries.
13. **Managerial motives** (empire building, hubris), which may destroy value.

*D. Environmental drivers:* globalisation and liberalisation (post-1991 India), deregulation, technological change, easier finance (PE and LBO funds), and government-led consolidation (for example, public sector bank mergers in 2019–20).

**Assessing value addition.** A merger adds value only if **NPV of the merger = synergy − premium paid − costs > 0**. The exchange ratio is set using EPS, market price, book value and DCF values.

**Conclusion.** Mergers are a major tool of corporate restructuring. Success depends on realistic synergy estimates, a fair price and effective post-merger integration.

*Source: Block 5, Unit 13 – Capital Restructuring (text not available; answer from standard references)*

---

## Q8. Evaluation of financing alternatives (EPS and market price)

**Present capital structure (Rs.)**

| Source | Amount | Annual charge |
|---|---|---|
| Equity shares (40,000 of Rs. 100) | 40,00,000 | – |
| Retained earnings | 20,00,000 | – |
| 9% preference shares | 24,00,000 | Dividend 2,16,000 |
| 7% debentures | 16,00,000 | Interest 1,12,000 |
| **Total capital employed** | **1,00,00,000** | |

**Assumptions:** after the expansion, capital employed = Rs. 1.5 crore, and it continues to earn **12%**, so **EBIT = Rs. 18,00,000**. Tax rate is 40%. The P/E ratios are given.

New finance of Rs. 50 lakh:
- (i) 40,000 equity shares at Rs. 125 (premium of Rs. 25) = Rs. 50 lakh, so total equity shares = 80,000
- (ii) 12% preference shares of Rs. 50 lakh, so extra dividend = Rs. 6,00,000
- (iii) 8% debentures of Rs. 50 lakh, so extra interest = Rs. 4,00,000

**Computation of EPS and market price (Rs.)**

| Particulars | (i) Equity | (ii) 12% Preference | (iii) 8% Debentures |
|---|---|---|---|
| EBIT (12% of 1.5 crore) | 18,00,000 | 18,00,000 | 18,00,000 |
| Less: interest on 7% debentures | 1,12,000 | 1,12,000 | 1,12,000 |
| Less: interest on 8% debentures | – | – | 4,00,000 |
| EBT | 16,88,000 | 16,88,000 | 12,88,000 |
| Less: tax @ 40% | 6,75,200 | 6,75,200 | 5,15,200 |
| PAT | 10,12,800 | 10,12,800 | 7,72,800 |
| Less: preference dividend (9% on 24 lakh) | 2,16,000 | 2,16,000 | 2,16,000 |
| Less: new 12% preference dividend | – | 6,00,000 | – |
| **Earnings for equity shareholders** | **7,96,800** | **1,96,800** | **5,56,800** |
| No. of equity shares | 80,000 | 40,000 | 40,000 |
| **EPS** | **9.96** | **4.92** | **13.92** |
| P/E ratio | 21.4 | 17.0 | 15.7 |
| **Market price per share (EPS × P/E)** | **213.14** | **83.64** | **218.54** |

(Present EPS, before expansion = [(12,00,000 − 1,12,000) × 0.6 − 2,16,000] / 40,000 = Rs. 10.92.)

**Recommendation.** **Alternative (iii), 8% debentures**, gives the highest EPS (Rs. 13.92) and the **highest market price (Rs. 218.54)**, so it maximises shareholder wealth. The equity option is a close second (Rs. 213.14) because of its high P/E, while preference shares greatly dilute earnings and should be rejected. Debt works well here because the return on capital (12%) is well above the **after-tax** cost of debt (8% × 0.6 = 4.8%), so trading on equity is favourable. The higher financial risk is already reflected in the lower P/E of 15.7. The final decision should also consider the firm's debt capacity, interest coverage and the control preferences of existing shareholders.

*Source: Block 1, Unit 3 – Capital Structure Decisions (EBIT-EPS analysis, risk and capital structure)*
