# MMPF-002: Capital Investment and Financing Decisions – Solved Question Paper (Term-End, December 2024)

**Programme:** MBA | **Time:** 3 Hours | **Maximum Marks:** 100 | **Weightage:** 70%
**Note:** (i) Answer any five questions. (ii) All questions carry equal marks (20 each).

> Model answers based on the IGNOU MMPF-002 blocks. Block 5 (Units 13–15) was not available in the downloaded material. Answers to Q7 and Q8 follow standard references.

---

## Q1. (a) Why is the cost of capital considered as the minimum acceptable rate of return on an investment? (b) XYZ Ltd. – WACC with dividend of 20%, share price Rs. 160, and tax at 50%

### (a) Why the cost of capital is the minimum acceptable rate of return

**Meaning.** The cost of capital is *the minimum rate of return that a firm must earn on its investments so as to keep the value of the enterprise intact*. It is the rate the firm must pay suppliers of capital for the use of their funds. It is expressed as K = R₀ + b + f:
- R₀ = risk-free return;
- b = premium for business risk;
- f = premium for financial risk.

**Why it is the minimum acceptable rate of return (the hurdle or cut-off rate)**
1. **Maintaining share value.** If a project earns exactly the cost of capital, the earnings available to shareholders, and hence the share price, remain unchanged. If it earns less, value falls. If it earns more, value rises. So the cost of capital is the **floor** below which no project should be accepted.
2. **Opportunity cost.** Investors can earn this return elsewhere on investments of similar risk. A firm that cannot match it destroys wealth.
3. **Discount rate in capital budgeting.** It is the rate used to discount future cash flows in **NPV**, and the benchmark against which **IRR** is compared (accept if IRR > k). A project with NPV ≥ 0 at the cost of capital earns at least the minimum required return.
4. **Reflects risk.** Because it includes premiums for business and financial risk, it gives a risk-adjusted standard for evaluating projects of normal risk.
5. **Basis for financing and performance decisions.** It guides the capital-structure choice (minimise WACC), the evaluation of management performance (EVA = NOPAT − WACC × capital), lease-or-buy and dividend decisions.

**Characteristics (Unit 2):**
- It is a rate of return, not a cost as such.
- It relates to long-term funds.
- It is computed from the costs of the individual components (debt, preference, equity, retained earnings), and combined as a weighted average (WACC).

### (b) XYZ Ltd. – Weighted average cost of capital

**Data (Rs. lakh):**
- Equity 400 (shares of Rs. 100 each).
- 12% debentures 400.
- 18% term loan 1,200.
- Total 2,000.
- Dividend 20% p.a., paid consistently.

**Assumptions.** Since dividends are paid at a constant rate, there is no growth, so K_e = D/P. Book-value weights are used, as only balance-sheet figures are given. Before tax, K_d equals the coupon or interest rate.

**(i) Price = par (Rs. 100):** K_e = 20/100 = **20%**

| Source | Amount | Weight | Cost | Weighted cost (Amount × Cost) |
|---|---|---|---|---|
| Equity | 400 | 0.20 | 20% | 80 |
| 12% Debentures | 400 | 0.20 | 12% | 48 |
| 18% Term loan | 1,200 | 0.60 | 18% | 216 |
| **Total** | **2,000** | 1.00 | | **344** |

**WACC = 344 ÷ 2,000 = 17.2%**

**(ii) Price = Rs. 160:** K_e = 20/160 = **12.5%**. Weighted cost of equity = 400 × 12.5% = 50.
**WACC = (50 + 48 + 216) ÷ 2,000 = 314 ÷ 2,000 = 15.7%**

*If equity is weighted at its market value (4 lakh shares × Rs. 160 = Rs. 640 lakh), WACC = (80 + 48 + 216) ÷ 2,240 = **15.36%**.*

A higher share price lowers the cost of equity, because investors are paying more for the same dividend, and so the overall cost of capital falls.

**(iii) Effect of income tax at 50%.** Interest is tax-deductible, so after-tax K_d = K × (1 − 0.5): debentures **6%** and term loan **9%**. Dividends are not deductible, so K_e is unchanged.

| Case | Equity | Debentures | Term loan | Total weighted cost | WACC |
|---|---|---|---|---|---|
| (i) Price Rs. 100 | 400 × 20% = 80 | 400 × 6% = 24 | 1,200 × 9% = 108 | 212 | **10.6%** |
| (ii) Price Rs. 160 | 400 × 12.5% = 50 | 24 | 108 | 182 | **9.1%** |

*(With market-value weighting of equity in case (ii), WACC after tax = 212 ÷ 2,240 = 9.46%.)*

*(All figures verified with Python.)*

**Summary**

| | Without tax | With 50% tax |
|---|---|---|
| Share price Rs. 100 | 17.2% | 10.6% |
| Share price Rs. 160 | 15.7% | 9.1% |

**Interpretation.**
- Taxation sharply reduces WACC, because 80% of the capital is debt and interest gives a tax shield.
- A higher market price reduces the cost of equity.
- The company is heavily levered (debt-equity 4:1), so financial risk is high, and in practice K_e would be higher to reflect this.

*Source: Block 1, Unit 2 – Cost of Capital (2.2 Concept; 2.3 Computing Cost of Capital; 2.4 Weighted Cost of Capital)*

---

## Q2. What is a firm's capital structure? Explain the EBIT-EPS approach to capital structure. Is maximising value the same as maximising EPS?

**Capital structure.**
- A firm's capital structure is the **proportion of different long-term sources of funds**: equity share capital, preference share capital, reserves and retained earnings, and long-term debt (debentures, bonds, term loans).
- The term **financial structure** also includes short-term liabilities.
- A firm wants an **optimum capital structure**: the mix that minimises the overall cost of capital and maximises the market value of the firm (and the price per share), within acceptable risk.
- **Criteria:** cost, risk, control, flexibility and timing.
- **Factors:** stability of earnings, size, age, credit standing, market conditions, taxation, legal requirements and lenders' attitudes.

**EBIT-EPS approach**
- The EBIT-EPS approach analyses the **effect of alternative financing plans on earnings per share** at different levels of EBIT. It is a tool for choosing among debt, preference and equity.
- EPS = [(EBIT − I)(1 − T) − D_p] ÷ N, where I = interest, T = tax rate, D_p = preference dividend and N = number of equity shares.

*Steps:*
1. Estimate the expected EBIT (and its likely range) after the new investment.
2. Compute EPS under each financing alternative.
3. Plot EPS against EBIT for each plan. Each plan gives a straight line. The debt plan has a steeper slope (higher financial leverage) but starts further to the right, because the fixed interest must be covered first.
4. Find the **indifference point**: the EBIT at which two plans give the same EPS.
   (X − I₁)(1 − T) ÷ N₁ = (X − I₂)(1 − T) ÷ N₂
   - Above the indifference point, debt financing gives a higher EPS (**favourable financial leverage**, or trading on equity).
   - Below it, equity gives a higher EPS.
5. Consider the probability that EBIT will fall below the indifference point (risk), and the **financial break-even point** (the EBIT that just covers interest and preference dividend, where EPS = 0).

*Example:* a firm needs Rs. 10 lakh. Equity at Rs. 100 per share (10,000 shares), or 10% debt. With 10,000 existing shares and tax at 50%:
- (X)(0.5) ÷ 20,000 = (X − 1,00,000)(0.5) ÷ 10,000, so X = **Rs. 2,00,000**.
- At an EBIT of Rs. 3,00,000, EPS is Rs. 7.50 with equity and Rs. 10 with debt.

*Merits:* simple; shows the effect of leverage on shareholders' earnings; identifies the range of EBIT over which each plan is better.

*Limitations:*
- It ignores **risk**: the variability of EBIT and higher financial risk.
- It ignores the effect of leverage on the **cost of equity and the P/E ratio**.
- It ignores the timing of returns and dividend policy.
- It considers only the explicit cost of debt.

**Is maximising value the same as maximising EPS? No.**
- **Market value per share = EPS × P/E ratio.** Raising debt may increase EPS, but the extra financial risk makes shareholders demand a higher return. K_e rises and the **P/E multiple falls**. Beyond a point, the fall in P/E outweighs the rise in EPS, so the share price falls even though EPS keeps rising.
- EPS maximisation also ignores the **time value of money** and the **riskiness** of earnings, and can be manipulated by accounting choices.
- **Wealth (value) maximisation** considers the amount, timing and risk of cash flows, and is the accepted objective of financial management. The optimum capital structure is therefore the one that **maximises market value (minimises WACC)**, not the one that maximises EPS.

*Illustration:*

| Debt level | EPS | P/E | Market price |
|---|---|---|---|
| Low | Rs. 5.00 | 12 | Rs. 60 |
| Moderate | Rs. 6.00 | 11 | **Rs. 66** |
| High | Rs. 7.00 | 8 | Rs. 56 |

EPS is maximised at the high debt level, but value is maximised at the moderate level.

**Conclusion.** EBIT-EPS analysis is a useful first screen of financing alternatives, but the final choice should be based on value. Leverage should be raised only while the gain in EPS outweighs the effect of the extra risk on the P/E ratio.

*Source: Block 1, Unit 3 – Capital Structure Decisions (3.2 Conceptual Framework; 3.5 Risk and Capital Structure; 3.6 Theories)*

---

## Q3. What are Project Plan Elements? Describe the Work Breakdown Structure (WBS) and explain how it can be used as a key document to monitor and control a project.

**Project planning.** Project planning consists of six planning sequences:
1. preliminary coordination (objectives and responsibilities);
2. a detailed description of tasks (the work plan);
3. the project budget;
4. the schedule;
5. a description of status reports;
6. plans for project termination.

At the **initial coordination meeting**, called by senior management, technical objectives are set, responsibilities are accepted, and tentative schedules and budgets are drawn up. Participants then prepare detailed plans, which are combined into a **composite project plan**. Each approval "hardens" the plan, and later changes need a formal change order.

**Project plan elements.** Every project plan must contain:

| Element | Content |
|---|---|
| **1. Overview** | A short summary for top management: goals, link to the firm's objectives, managerial structure, major milestones |
| **2. Objectives** | A detailed statement of goals: profit, competitive and technical aims |
| **3. General approach** | Managerial and technical approach; relationship to available technology; any departure from standard practice |
| **4. Contractual aspects** | Agreements with clients and third parties: reporting requirements, technical specifications, delivery schedules, penalties, change and cancellation procedures, subcontractors |
| **5. Schedules** | All schedules and milestone events; task times obtained from those who do the work; a master schedule signed off by those responsible |
| **6. Resources** | The task-wise project budget (capital and expense, one-time and recurring) and cost monitoring and control procedures |
| **7. Personnel** | Manpower needs, special skills, training, recruitment problems and timing, cross-checked with the schedule and budget |
| **8. Evaluation methods** | Standards and procedures for monitoring, collecting, storing and evaluating project history |
| **9. Potential problems** | Contingency plans for likely difficulties: subcontractor default, technical failure, strikes, weather, tight deadlines, resource limits |

**Work Breakdown Structure (WBS) (4.6.4)**
- The WBS is a **hierarchical subdivision of the project** into tasks, sub-tasks, **work packages** and work units. It is a kind of "Gozinto" chart built from the project's action plans. It may be seen as an organisation chart with **tasks in place of people**.
- Each lowest-level element (work package):
  - is relatively short;
  - has a definite beginning and end, and criteria for evaluating performance;
  - can be budgeted in money, man-hours and other resources;
  - can be assigned to one individual or unit;
  - can be scheduled.

*Steps in designing and using the WBS:*
1. Break the project tasks into successively finer levels of detail, using information from those who will do the work, until every task can be individually planned, scheduled, budgeted, monitored and controlled.
2. For each work element:
   - prepare a **work statement** (inputs, specifications, contract terms, end results, vendors and subcontractors);
   - assign **cost account numbers**;
   - identify the resources needed and build a task budget;
   - list the people and organisations responsible, using a **linear responsibility chart** (responsibility matrix) that shows who does, approves and is consulted on what, and highlights interfaces.
3. Review the WBS, budgets and time estimates with those responsible, to get their commitment.
4. Price out the tasks and aggregate them upwards into the project budget.
5. Schedule the work packages (Gantt, PERT/CPM) and integrate them into the master schedule.
6. Use the WBS as the framework for collecting actual cost, time and performance data, and compare it with the plan.
7. Revise as needed through formal change control.

**The WBS as a key document for monitoring and control**
1. **Baseline for comparison.** Each work package has a planned budget, schedule and performance standard. Actuals are collected against the same structure, so **variances** in cost, time and quality can be traced to specific packages and responsible managers.
2. **Responsibility and accountability.** Through the responsibility matrix, everyone knows what they must deliver, by when and at what cost. Deviations are traced to a person or unit.
3. **Cost-accounting structure.** The cost account numbers in the WBS allow costs to be accumulated and rolled up from work packages to the total project.
4. **Earned value analysis.** The budgeted cost of the work actually completed (earned value) is compared with planned value and actual cost:
   - schedule variance SV = EV − PV;
   - cost variance CV = EV − AC;
   - CPI = EV ÷ AC and SPI = EV ÷ PV.
5. **Progress reporting at the right level of detail.** Routine, exception and special reports can be prepared for each level of the hierarchy: detailed for package managers, summarised for top management.
6. **Change and scope control.** Any change in scope is reflected in the WBS, so its effect on cost and time is clear, and "scope creep" is avoided.
7. **Integration.** The WBS links the plan, budget, schedule, organisation and control system into one framework.

**Conclusion.** The project plan elements set out what is to be achieved and how. The WBS turns that plan into manageable, measurable work packages. It is therefore the central document for monitoring and controlling cost, time and performance.

*Source: Block 2, Unit 4 – Project Planning and Formulation (4.6 Planning Project Work; Project Plan Elements; 4.6.4 WBS and Linear Responsibility Charts); Block 2, Unit 6 – Project Implementation and Control*

---

## Q4. What are the different types of Social Cost-Benefit Analysis (SCBA)? In the context of SCBA, describe the concept of market failures.

**Meaning of SCBA.**
- SCBA is a method of evaluating a project from the standpoint of **society as a whole**, not just the investing firm.
- It identifies, measures and compares all **social benefits and social costs** of the project, including external effects. These are valued at **shadow (economic) prices** rather than market prices, and discounted at a social discount rate to find the social NPV.
- It is rooted in welfare economics and is used mainly for public projects (dams, roads, health, education) and for regulating private projects with large external effects.

**Types:**
- **Ex ante** (before the project; aids decision-making);
- **Ex post** (after completion; evaluates outcomes);
- **In medias res** (during implementation);
- **Comparative** (ex ante compared with ex post).

**Steps:**
1. Define the project, its alternatives and the counterfactual.
2. Decide whose costs and benefits count (gainers and losers).
3. Identify the impacts and select indicators.
4. Predict the impacts quantitatively over the project's life.
5. Monetise them.
6. Discount them and compute NPV.
7. Carry out sensitivity analysis and make a recommendation.

**Market efficiency.** In a perfectly competitive market, prices reflect the true social value of goods and resources. The outcome is **Pareto efficient**: no one can be made better off without making someone worse off, where marginal social benefit = marginal social cost. Then private profitability equals social profitability, and SCBA would be unnecessary.

**Market failures** occur when markets do not produce an efficient allocation, so that **market prices do not reflect social costs and benefits**. This is why SCBA uses shadow prices and adds non-market effects.

1. **Market power (monopoly and imperfect competition).**
   - A monopolist restricts output and charges a price above marginal cost, which causes a deadweight loss.
   - Prices of goods produced or used by a project then overstate their social value.
2. **Externalities.** These are costs or benefits that fall on third parties and are not reflected in prices.
   - **Negative:** pollution from a factory, which harms health and agriculture downstream; traffic congestion.
   - **Positive:** a bee-keeper's bees pollinate a neighbour's orchard; a dam controls floods and irrigates fields; education benefits society.
   - Externalities can arise in production or consumption.
   - With a negative externality the market over-produces; with a positive one it under-produces.
   - SCBA explicitly adds external costs and benefits, for example the loss of forests and displacement of people because of a dam.
3. **Public goods.** These are **non-rival** (one person's use does not reduce another's) and **non-excludable** (non-payers cannot be excluded). Examples: national defence, street lighting, flood control.
   - Because of **free riding**, markets under-supply them, and there is no market price to value their benefits.
   - SCBA uses willingness-to-pay, contingent valuation and similar methods.
4. **Incomplete or asymmetric information.**
   - When buyers and sellers have unequal information (as in used cars, insurance or credit markets), **adverse selection** and **moral hazard** arise and markets may fail or misprice.
5. **Other distortions:**
   - taxes, subsidies, tariffs and controlled prices (for example, an overvalued exchange rate, minimum wages above the opportunity cost of labour, subsidised power);
   - unemployment, so the shadow wage is below the market wage;
   - income-distribution concerns that markets ignore.

**Implications for SCBA:**
- Use **shadow prices** (border prices for traded goods, shadow wage rate, shadow exchange rate).
- Include **externalities and public-good benefits**.
- Use a **social discount rate**.
- Weight benefits that go to poorer groups (distributional weights, as in the UNIDO and Little-Mirrlees approaches).

**Indian example.** In evaluating the Sardar Sarovar dam, planners had to weigh irrigation, drinking water and power benefits against the submergence of forests and the displacement of tribal communities. None of these is fully reflected in market prices.

**Conclusion.** Market failures cause a gap between private and social profitability. SCBA corrects for that gap so that society's scarce resources go to projects with the greatest net social benefit.

*Source: Block 2, Unit 7 – Social Cost Benefit Analysis (7.2 Market Efficiency; 7.3 Market Failures; 7.4 Types; 7.5 Steps)*

---

## Q5. What is an Asset Beta? Describe the factors that determine Asset Betas.

**Beta.** Beta (β) measures a security's **systematic (market) risk**: the sensitivity of its returns to market returns. In CAPM, the required return is r = R_f + β(R_m − R_f).

**Equity beta.**
- This is the beta of the firm's **shares**, estimated by regressing the stock's returns on market returns.
- It reflects **both business risk and financial risk**, because shareholders bear the risk of the assets plus the extra risk of leverage.
- The more debt a firm uses, the higher its equity beta.

**Asset beta.**
- This is the beta of the firm's **assets (business)**. It reflects **business risk only**.
- The company cost of capital, used to value new assets of the same risk as existing ones, should be based on the **asset beta**.
- If an investor bought 100% of the debt and 100% of the equity, he would own the assets outright. So:

  **β_asset = β_debt × D/(D + E) + β_equity × E/(D + E)**

- For large blue-chip firms, β_debt ≈ 0, so β_asset = β_equity × E/V.

**Illustration (LMN Ltd., from the unit).**
- β_equity = 0.36, and equity is 35% of market value (debt and preference 65%).
- β_asset = 0 × 0.65 + 0.36 × 0.35 = **0.13** (0.126 rounded).
- With R_f = 7.8% and a market risk premium of 8.3%, the company cost of capital = 7.8% + 0.13 × 8.3% = **8.9%**.
- If β_debt is taken as 0.15, β_asset = 0.15 × 0.65 + 0.126 = **0.22**, and the cost of capital = 7.8% + 0.22 × 8.3% = **9.7%**.

**Equity beta compared with asset beta**

| Basis | Equity beta | Asset beta |
|---|---|---|
| Measures | Risk of the shares | Risk of the business or assets |
| Risk captured | Business + financial risk | Business risk only |
| Effect of leverage | Rises with debt | Not affected by financing |
| Use | Cost of equity | Company or project cost of capital; comparing firms with different leverage |

**Factors determining asset betas (8.6)**
1. **Cyclicality of revenues.**
   - Firms whose sales and earnings depend strongly on the business cycle have high asset betas. Examples: automobiles, steel, airlines, luxury goods, capital goods.
   - Firms selling necessities have low betas. Examples: FMCG staples, utilities, pharmaceuticals.
   - What matters is **correlation with the market**, not the total variability of earnings. A gold-mining company may have highly variable earnings and yet a low beta, because its fortunes are not tied to the economy.
2. **Operating leverage.**
   - Fixed production costs magnify the effect of revenue changes on cash flows, just as debt does for equity.
   - β_asset = β_revenue × [1 + PV(fixed costs) / PV(asset)].
   - Firms with high fixed costs (capital-intensive industries, telecoms, airlines) therefore have higher asset betas than firms with mainly variable costs.
3. **Other factors:**
   - **Growth opportunities:** growth options behave like call options, which are riskier than assets in place.
   - **Nature of the product** and demand elasticity.
   - Pricing power and market structure.
   - Diversification of the business.

**Application.** To estimate the cost of capital for a project in a new line of business:
1. Take the equity betas of comparable listed firms.
2. **Unlever** them to get asset betas.
3. Average them.
4. Use CAPM, or relever to the project's own financing.

**Conclusion.** The equity beta mixes business and financial risk, while the asset beta isolates business risk. Asset betas are determined mainly by revenue cyclicality and operating leverage, and are the correct basis for the company or project cost of capital.

*Source: Block 3, Unit 8 – Investment Decisions: Risk and Uncertainty-1 (8.2 CAPM; 8.3 Measuring Betas; Asset Betas and Equity Betas; 8.6 What Determines Asset Betas)*

---

## Q6. Write short notes on the following

### (a) Warrants
A warrant is an option issued by a company that gives the holder the **right to buy a specified number of its shares at a fixed price within a specified period**. It is similar to a long-dated **call option**, but when it is exercised the company issues **new shares**, so the share count rises and the company receives cash.

**When issued:**
- attached to new issues of debentures or shares as a **"sweetener"**, which lowers the coupon or eases the sale;
- through exchange in a reorganisation;
- by separate sale, for example to promoters to strengthen control (uncommon, and regulated by SEBI's preferential issue rules).

The consideration to the company comes from the sale of the warrant, the exercise price, and the earlier financing it helped raise. A warrant's value depends on the share price, the exercise price, time to expiry and volatility.
- **Merits:** cheaper financing and deferred equity.
- **Demerits:** dilution of EPS and control when warrants are exercised.
- **Indian practice:** NCDs with detachable warrants, and preferential warrants (25% paid upfront, exercisable within 18 months). *(Block 4, Unit 10, 10.2.7)*

### (b) Debentures
A **debenture** is a document issued by a company under its common seal, acknowledging a **debt** and promising to pay **interest** at a fixed rate and to **repay the principal** on a stated date. Debenture-holders are **creditors**, not owners.
- **Types:**
  - secured or unsecured;
  - redeemable or irredeemable (perpetual);
  - registered or bearer;
  - convertible (fully or partly) or **non-convertible (NCDs)**;
  - with or without detachable warrants;
  - zero-coupon or deep-discount;
  - fixed-rate or floating-rate.
- **Features in India:**
  - Issues are governed by the Companies Act, 2013 (Section 71) and the **SEBI (Issue and Listing of Non-Convertible Securities) Regulations, 2021**.
  - A **debenture trustee** is appointed for public issues, and secured debentures need a charge on assets.
  - A credit rating is compulsory for public issues.
  - Issued and held in demat form, and listed on the exchanges.
- **Merits for the company:**
  - Interest is **tax-deductible**, so it is cheaper than equity.
  - No dilution of control.
  - EPS is raised through trading on equity.
  - The company can redeem them when funds are no longer needed.
- **Demerits:**
  - A fixed interest burden whether or not there are profits, which increases financial risk.
  - Charges on assets limit further borrowing.
  - Covenants restrict the firm.
  - Redemption must be planned.
- **For investors:** regular income, priority over shareholders, and security, but no voting rights or share in growth (except convertibles). *(Block 4, Unit 10 – Financing through Domestic Capital Markets)*

### (c) Leasing and Hire Purchase
A **lease** is a contract under which the **lessor** (owner) gives the **lessee** the right to use an asset in return for periodic rentals. An **operating lease** is short-term and the asset is returned (computers, vehicles). A **financial lease** covers most of the asset's life and is a true source of finance. The lessor claims depreciation, and the lessee deducts lease rent for tax. **Hire purchase** is similar, but the hirer **has an option to buy the asset at a token value** at the end, and the hirer claims depreciation. *Advantages:* simple and quick procedure, finance of any size, tax-shield benefits shared through lower rentals, 100% financing, and conservation of credit lines. A lease-vs-borrow analysis compares the PV of after-tax lease rentals with the PV of the after-tax cost of borrowing and owning (in the IGNOU example both were about Rs. 48,985). Users include ONGC, airlines and shipping companies. *(Block 4, Unit 12.2.1)*

### (d) Euro Currency Market
The Euro-currency market is the market for currencies deposited and lent **outside their country of issue**, and therefore outside the legal purview of that country's regulator. Examples are US dollars held in London (Eurodollars) and yen in Singapore. "Euro" simply means "offshore".

**Instruments:**

| Short term (up to 1 year) | Medium term (2–10 years) | Long term (10 years and above) |
|---|---|---|
| Euro loans from banks; **Euro-commercial paper (ECP)** | **Syndicated Euro-loans** at floating rates; **Revolving Underwriting Facilities (RUFs)** | **Eurobonds** (unsecured, usually fixed-rate, bullet repayment, listed in Luxembourg or London); **Euro equities**, including GDRs |

- Interest is a spread over a benchmark: earlier LIBOR, now SOFR and other risk-free rates.
- **Advantages:** large, deep and competitive market; lower cost; few regulatory restrictions; access to global investors.
- **Risks:** exchange-rate risk and interest-rate risk.
- Indian companies access it through ECBs, FCCBs and GDRs, within RBI and FEMA rules. *(Block 4, Unit 11, 11.5)*

---

## Q7. What is Financial Engineering? Discuss the factors contributing to the evolution of Financial Engineering.

> Block 5, Unit 14 was not in the downloaded material. This answer follows standard references (Finnerty; Marshall and Bansal) that the course draws on.

**Meaning.** Financial engineering is *the design, development and implementation of innovative financial instruments and processes, and the formulation of creative solutions to problems in finance* (John Finnerty). It combines finance, economics, mathematics and technology to create new products (securities, derivatives), new processes (trading and settlement systems), and new solutions to corporate problems such as risk management, restructuring and tax-efficient financing.

**Scope:**
- **Corporate finance:** new securities and structures (convertibles, securitisation, LBO financing).
- **Investment and trading:** index products, arbitrage strategies.
- **Risk management:** swaps, options, futures, hedging programmes.
- **Cash management** and process innovation (electronic trading, demat, UPI-based IPO payments).

**Factors contributing to financial engineering**

*A. Environmental (external) factors:*
1. **Price volatility:** volatile interest rates, exchange rates and commodity prices since the 1970s (the end of Bretton Woods, oil shocks) created demand for hedging products.
2. **Globalisation** of markets and cross-border capital flows.
3. **Tax asymmetries:** differences in tax treatment across firms and countries create opportunities for tax-efficient instruments, for example zero-coupon bonds and leasing.
4. **Technological advances:** computing, telecom and the internet allow complex products to be priced and traded cheaply.
5. **Advances in financial theory:** portfolio theory, CAPM, the Black-Scholes and binomial option models, term-structure models.
6. **Regulatory change and deregulation:** rules both prompt innovation (to get around restrictions) and allow it (liberalisation, new SEBI and RBI frameworks).
7. **Competition** among intermediaries and the search for new sources of fee income.
8. **Transaction and information costs:** innovations that lower costs (index funds, securitisation) are valued.

*B. Intra-firm (internal) factors:*
1. **Liquidity needs:** for example, money-market funds and sweep accounts.
2. **Risk aversion** of managers and investors.
3. **Agency costs:** convertibles, warrants and ESOPs align incentives.
4. **Quantitative sophistication** and the training of managers.
5. **Accounting benefits:** off-balance-sheet financing and earnings management.

**Examples of financial engineering in fixed-income securities**

| Instrument | Engineering feature | Problem solved |
|---|---|---|
| **Zero-coupon and deep-discount bonds** | No periodic interest; issued at a deep discount and redeemed at par (for example, IDBI Deep Discount Bonds, 1992) | No reinvestment risk for the investor; cash-flow relief for the issuer |
| **Floating-rate notes / bonds** | Coupon linked to a benchmark (T-bill, MIBOR, repo) plus a spread | Protect against interest-rate risk |
| **Inverse floaters** | Coupon moves opposite to the benchmark | Speculation or hedging of rate views |
| **Callable and puttable bonds** | Embedded options for the issuer (call) or investor (put) | Flexibility to refinance, or protection for investors |
| **Convertible bonds and FCCBs** | Option to convert into equity | Lower coupon; deferred equity |
| **Secured Premium Notes (SPN) with detachable warrants** | No interest during lock-in; premium on redemption; warrant for equity (TISCO, 1992) | Long-term finance for projects with long gestation |
| **STRIPS** | Separate trading of the coupon and principal of G-secs (allowed by RBI) | Creates zero-coupon instruments for liability matching |
| **Inflation-indexed bonds / capital-indexed bonds** | Principal or coupon linked to CPI or WPI | Protect real returns |
| **Mortgage- and asset-backed securities (securitisation)** | Pools of loans converted into tradable pass-through or pay-through certificates | Liquidity for lenders; spreading of risk |
| **Interest-rate swaps, FRAs, interest-rate futures** | Exchange fixed and floating payments | Manage interest-rate exposure |
| **Green bonds and sovereign gold bonds** | Use-of-proceeds restriction; return linked to the gold price | Access ESG investors; reduce physical gold imports |

**Conclusion.** Financial engineering responds to volatility, regulation, taxes and technology by designing instruments that redistribute risk and return more efficiently. Fixed-income innovations, from zero-coupon bonds to securitisation, have widened choices for both issuers and investors. They must, however, be used with good risk control, as the 2008 crisis showed.

*Source: Block 5, Unit 14 – Financial Engineering (text not available; answer from standard references); Block 4, Unit 10 – Financing through Domestic Capital Markets (debt instruments)*

---

## Q8. Explain the corporate form of business organisation and describe the key considerations for the investor relations function. What are the forces that drive the demand for information from the company?

> Block 5, Unit 15 was not in the downloaded material. This answer follows standard references and the course outline.

**Corporate form of business organisation.**
- A company (corporation) is an **artificial legal person** created by law (the Companies Act, 2013). It has:
  - a **separate legal entity** from its members;
  - **perpetual succession**;
  - a common seal;
  - the ability to own property and to sue and be sued in its own name.
- Members have **limited liability**, and their shares are **freely transferable** in public companies.
- Most importantly, **ownership is separated from management**. Thousands of dispersed shareholders own the company, while a professional board and managers run it.
- This form allows huge amounts of capital to be raised from the public, and allows risk to be spread.
- But it also creates an **agency relationship**. Managers (agents) may not always act in the interests of shareholders (principals), and outsiders depend on management for information (**information asymmetry**).
- The investor relations function exists to bridge this gap.

**Meaning of investor relations.**
- **Investor Relations (IR)** is a strategic management function that integrates finance, communication, marketing and compliance.
- Its purpose is to enable the most effective **two-way communication** between a company, the financial community and other stakeholders, so that the company's securities are **fairly valued**.
- IR covers:
  - timely and accurate disclosure;
  - analyst and investor meetings;
  - annual reports and AGMs;
  - earnings calls;
  - websites;
  - shareholder services (transfers, dividends, grievances);
  - feedback to management about how the market perceives the company.

**Why IR is needed.** The corporate form separates ownership from management. Shareholders are dispersed and depend on information supplied by management, which creates an **information asymmetry and agency problem**. Good IR reduces this gap, builds credibility, lowers the cost of capital and widens the investor base.

**Forces driving the demand for information from the company**
1. **Globalisation of capital markets:** foreign institutional investors and overseas listings (ADRs and GDRs) bring international disclosure standards.
2. **Growth of institutional investors:** mutual funds, insurance companies and pension funds demand detailed and regular information and engage actively (stewardship codes).
3. **Regulation:**
   - Companies Act, 2013.
   - **SEBI (LODR) Regulations, 2015:** quarterly results, disclosure of material events, corporate governance reports, the Business Responsibility and Sustainability Report (BRSR).
   - Insider trading regulations, requiring equal access to price-sensitive information.
4. **Corporate governance movement:** independent directors, audit committees, codes of conduct.
5. **Analysts, rating agencies and the media:** they scrutinise performance and need data for valuations and ratings.
6. **Competition for capital:** companies must "sell" their story to attract funds at low cost.
7. **Technology:** the internet and social media make instant disclosure possible and expected.
8. **Shareholder activism and proxy advisory firms**, and the ESG focus of investors.
9. **Corporate events:** mergers, takeovers, buy-backs, IPOs and crises call for intensive communication.

**Nature of information demanded by different stakeholders**

| Stakeholder | Information sought |
|---|---|
| **Equity shareholders and potential investors** | Profitability, EPS, growth prospects, dividend policy, risk, strategy, management quality, governance, valuation drivers, segment data |
| **Institutional investors and analysts** | Detailed financials, forecasts and guidance, capital-allocation plans, industry outlook, ESG performance, access to management |
| **Lenders, debenture-holders and rating agencies** | Liquidity, solvency, cash flows, debt-service coverage, security and covenants, refinancing plans |
| **Employees and unions** | Job security, wages, bonus, ESOPs, the company's stability and growth |
| **Customers** | Continuity of supply, product quality, warranties, financial stability of the supplier |
| **Suppliers and creditors** | Ability to pay, payment record, future order volumes |
| **Government and regulators** | Compliance, taxes, statutory returns, employment, contribution to the economy |
| **Society, community and NGOs** | CSR, environmental impact, safety, ethical conduct (sustainability reports, BRSR) |
| **Stock exchanges and SEBI** | Timely disclosure of material events, shareholding pattern, results, corporate-governance compliance |

**Key considerations for the investor relations function:**
- transparency and timeliness;
- consistency (good and bad news alike);
- equal and fair access, with no selective disclosure;
- credibility;
- proactive two-way communication;
- efficient investor services (SEBI SCORES for grievances).

**Indian example.** Infosys was among the first Indian companies to adopt US GAAP reporting and voluntary detailed disclosures, and to hold quarterly earnings calls. This earned it a reputation for transparency and a premium valuation.

**Conclusion.** Investor relations bridges the information gap between a company and its stakeholders. Global capital, institutional investors, regulators and technology have increased the demand for information, and companies that meet the varied needs of stakeholders transparently gain trust and a lower cost of capital.

*Source: Block 5, Unit 15 – Investor Relations (text not available; answer from standard references)*
