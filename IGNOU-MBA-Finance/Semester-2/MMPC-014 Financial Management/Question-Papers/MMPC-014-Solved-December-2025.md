# MMPC-014: Financial Management — Term-End Examination, December 2025 (Solved)

| Item | Details |
|---|---|
| Course | MMPC-014: Financial Management |
| Term | December 2025 |
| Time / Max. Marks | 3 hours / 100 (weightage 70%) |
| Instructions | Attempt any **five** questions. All questions carry equal marks (20 each). |

> All eight questions are answered for practice; in the exam, answer any five. Numerical answers have been checked with Python. Always attempt the numerical, because full marks are easy to score there.

---

## Q1. What is 'Financial Management'? In what ways is the role of a Finance Manager different from that of an Accountant?

**Meaning of financial management.** Financial management is the managerial activity concerned with the **planning, procurement, allocation and control of a firm's financial resources**, so as to maximise the wealth of its shareholders. It answers three questions:
- **Investment decision:** in which assets should funds be invested? This covers capital budgeting and working capital.
- **Financing decision:** how should funds be raised? This is the debt–equity mix, or capital structure.
- **Dividend decision:** how much profit should be distributed, and how much retained?

Some authors add the **liquidity decision** as a separate area.

**From the traditional to the modern approach**
- **Traditional approach** (up to the mid-1950s): concerned only with *raising* funds, and with episodic events such as promotion, mergers and reorganisation. It took an outsider's (lender's) viewpoint.
- **Modern approach:** analytical and decision-oriented. It covers both the **acquisition and the efficient use** of funds, judged against the goal of **wealth maximisation**. It balances return and risk: *Return = Risk-free rate + Risk premium*.

**Role (responsibilities) of the finance manager (Unit 1.10)**
1. Estimating capital requirements for projects and arranging funds for them.
2. Maintaining **liquidity and solvency** to meet short- and long-term obligations.
3. Liaising with stock exchanges, shareholders, bankers and financial institutions.
4. Estimating risk and proposing risk-reduction strategies.
5. Framing credit policy.
6. Reporting to external agencies (financial institutions, tax authorities, government).
7. Complying with tax laws, SEBI and other regulations.
8. Arranging internal audit and controls.
9. Deciding **dividend policy**.

All of this is done within the law, with the aim of maximising shareholder wealth.

**How the finance manager's role differs from the accountant's (Unit 1.11)**

| Basis | Accountant | Finance manager |
|---|---|---|
| **Treatment of funds** | **Accrual basis.** Revenue is recognised at the point of sale and expenses when incurred, whether or not cash has moved. | **Cash-flow basis.** Revenue counts when cash is actually received, and expenses when cash is paid. Solvency depends on cash. |
| **Primary function** | **Collecting, recording and presenting** financial data (books, financial statements, MIS reports) | **Planning, controlling and decision-making** using that data. "Finance begins where accounting ends." |
| **Time orientation** | Mainly historical: reports what has happened | Forward-looking: forecasts, budgets, projects future cash flows |
| **Focus** | Accuracy, compliance with accounting standards (Ind AS) and the Companies Act; true and fair view | Value creation: NPV, cost of capital, risk–return trade-off, share price |
| **Key questions** | What were profits? What is the financial position? | Which project to accept? How to finance it? How much dividend to pay? |
| **Treatment of risk and time value** | Generally ignores time value and risk (book values) | Explicitly uses time value of money and risk (discounting, beta, sensitivity analysis) |
| **Measure of performance** | Accounting profit, EPS, book value | Cash flows, market value, wealth (NPV, EVA) |
| **Output** | Financial statements, tax returns, cost reports | Capital budgets, financing plans, dividend policy, cash budgets, risk-management strategies |
| **Typical position** | Controller or Chief Accountant (records, audit, tax) | Treasurer or CFO (funds, investments, banking and investor relations) |

**Example.** A firm sells goods worth ₹10 lakh on 3 months' credit in March.
- The **accountant** records ₹10 lakh of sales and the resulting profit in March.
- The **finance manager** knows no cash will come in until June. They must arrange working-capital finance for salaries and supplier payments in April and May, and decide whether a 2% cash discount for early payment is cheaper than a bank overdraft.

**The two roles are complementary.** Accounting is a vital *input* to finance. Its statements give data on past performance, ratios and the position for planning. In small firms one person may do both. In large firms the **Controller** handles accounting functions and the **Treasurer** handles finance functions, both reporting to the CFO.

**Conclusion.** Financial management is a decision-making discipline aimed at maximising value. The accountant provides the scorecard. The finance manager uses it, together with cash-flow, time-value and risk analysis, to decide where funds come from, where they go, and how returns are shared.

Source: Block 1, Unit 1 – Financial Management: An Introduction (1.2 Nature of Finance Function; 1.3 Approaches; 1.4 Financial Decisions; 1.9 Organisation Structure; 1.10 Role of Finance Manager; 1.11 Finance and Related Disciplines – Finance and Accounting)

---

## Q2. "Systematic risk is non-diversifiable whereas non-systematic risk is diversifiable." Discuss this statement with reference to financial management of a Multinational Company (MNC). Also discuss in brief the causes of risk in an MNC.

**Risk** in finance is the variability of actual returns around expected returns. Total risk, measured by the standard deviation of returns, has two parts:

**Total risk = Systematic (market) risk + Unsystematic (specific) risk**

**Classification: systematic vs unsystematic risk (Unit 3.4).** Market, interest-rate and inflation risks are **external and pervasive**. Business and financial risks are **internal** to a firm. So:

**Total risk = Systematic risk + Unsystematic risk**

| Basis | Systematic risk | Unsystematic risk |
|---|---|---|
| Meaning | Variability due to factors affecting **all firms** in the market | Variability due to **firm- or industry-specific** factors |
| Diversifiable? | **No**: non-diversifiable, market risk | **Yes**: diversifiable, unique risk |
| Control | Beyond the control of the firm | Can be controlled or reduced by the firm or by diversification |
| Measured by | **Beta** (β) | Residual variance |
| Rewarded? | Yes: investors demand a risk premium for it (CAPM: k = Rf + β(Rm − Rf)) | No: it can be diversified away at little cost, so the market does not pay for it |
| Examples | Change in interest-rate policy; rise in corporate tax; deficit financing; inflation; restrictive credit policy of the central bank; FII outflows | Strike at the company; loss of a key R&D expert; a strong new competitor; loss of a big contract; a breakthrough innovation; shortage of the firm's raw material |

**Why the statement holds: the effect of diversification.** As more securities are added to a portfolio, the firm-specific ups and downs of individual securities offset one another, because they are not perfectly correlated. Portfolio variance falls steeply at first and then levels off at the **market (systematic) risk** level, which no amount of diversification can remove.

```
Portfolio risk (σ)
 |\
 | \        Unsystematic (diversifiable) risk
 |  \__
 |     \____
 |----------\_______________________  <- Systematic (non-diversifiable) risk
 |____________________________________ Number of securities / markets
```

Because unsystematic risk can be eliminated cheaply, investors are compensated only for **systematic risk**. CAPM expresses this: k = Rf + β(Rm − Rf).

**Application to the financial management of an MNC**

An MNC is in effect a **portfolio of businesses spread across countries, currencies and markets**. This changes how both kinds of risk affect it.

1. **International diversification lowers total risk.** National economies are not perfectly correlated. A recession in Europe may coincide with growth in Asia, and a monsoon failure in India does not affect US sales. Part of what is "systematic" for a purely domestic firm, such as a country's business cycle, interest rates, inflation or tax policy, becomes **diversifiable** for an MNC operating in many countries. MNC cash flows are therefore usually more stable, which can lower the cost of capital and raise debt capacity.

2. **Some risk is still non-diversifiable.**
   - **Global** systematic risk remains: worldwide recessions (2008), pandemics (COVID-19), oil shocks, global interest-rate cycles (US Fed policy), and the rising correlation of world markets in a crisis.
   - The MNC's **global beta** (its sensitivity to the world market portfolio) determines its required return.

3. **Unsystematic risks specific to the MNC must be managed, not just diversified:**
   - project-specific risk (a plant failure in one country);
   - counterparty and default risk of foreign customers;
   - management and agency risk in distant subsidiaries.

   Shareholders can diversify these by holding many shares. The MNC still manages them through risk assessment, insurance, contracts and internal controls, because they affect cash flows and the cost of financial distress.

4. **Implications for financial decisions:**
   - **Capital budgeting:** foreign projects are evaluated with **country-risk-adjusted discount rates** or adjusted cash flows. Only the systematic part should raise the discount rate; diversifiable risks belong in the cash-flow estimates.
   - **Financing:** borrowing in the currency of the foreign revenues (a natural hedge), and choosing the debt mix by subsidiary.
   - **Working capital:** leading and lagging payments, netting, and central cash pools.
   - **Hedging:** forwards, futures, options and swaps for currency and interest-rate exposures.

**Causes (sources) of risk in an MNC**
1. **Foreign-exchange risk.**
   - *Transaction exposure:* receivables and payables in foreign currency.
   - *Translation exposure:* consolidating foreign subsidiaries' statements.
   - *Economic exposure:* long-run competitiveness when exchange rates change.
2. **Political or country risk:** expropriation or nationalisation, war, civil unrest, change of government, repudiation of debt, blocked funds, restrictions on repatriation of profits.
3. **Regulatory and legal risk:** different company, tax, labour and environmental laws; transfer-pricing rules; sanctions; data-localisation requirements.
4. **Interest-rate and inflation differentials** between countries, which affect costs, pricing and the real value of cash flows.
5. **Market (economic) risk:** business cycles and demand conditions in host countries; global recessions.
6. **Cultural and operational risk:** differences in language, culture, business practices and management; control of distant subsidiaries (agency problems).
7. **Liquidity and financing risk:** access to local capital markets, currency convertibility, capital controls.
8. **Credit risk** of foreign customers and partners.
9. **Taxation risk:** double taxation, withholding taxes, changes in treaties.
10. **Natural disasters and pandemics** disrupting global supply chains.

**General causes of risk (Unit 3):**
- the wrong method, period or quantity of investment;
- interest-rate risk;
- the nature of the instrument, the industry or the business;
- national and international factors;
- natural calamities.

**Conclusion.** For an MNC, geographic diversification turns many domestic "systematic" risks into diversifiable ones and stabilises cash flows. Global market risk remains, and it determines the required return. The finance manager's task is to price systematic risk correctly and to manage the remaining firm-specific exposures (currency, political, regulatory) through hedging, insurance and sound structuring.

Source: Block 1, Unit 3 – Risk and Return (3.1 Concept of Investment Risk; 3.2 Evolution of Risk Connotations; 3.3 Sources of Risk – incl. other risks of foreign investment; 3.4 Types of Risk – Systematic and Unsystematic, Causes of Risk)

---

## Q3. Explain the features of an appropriate capital structure and discuss the determinants of capital structure of a firm.

**Meaning.** **Capital structure** is the mix, or proportion, of the different long-term sources of finance in total capitalisation:
- equity share capital;
- preference share capital;
- retained earnings and reserves;
- debentures, bonds and long-term loans.

Its key aspect is the **debt–equity ratio**. **Capital structure planning** means designing a suitable mix for the firm's own circumstances. The target is the **optimum capital structure**, where the overall cost of capital is lowest and the market value of shares is highest. This is achieved when the marginal costs of all sources are equal.

**Importance of capital structure planning**
1. **Maximises shareholders' wealth.** The right debt–equity mix raises EPS (through trading on equity) and the market price of shares.
2. **Minimises the cost of capital.** Debt is cheaper (interest is tax-deductible), but too much debt raises the cost of both debt and equity. Planning finds the lowest WACC.
3. **Maintains solvency.** Debt is kept within the firm's debt capacity, so interest and principal can be paid from cash flows. This avoids financial distress and insolvency.
4. **Flexibility.** Unused borrowing capacity and a sound structure let the firm raise funds quickly when opportunities arise.
5. **Control.** It protects existing owners against dilution.
6. **Uses funds efficiently.** An unplanned structure, common in small firms that grow without planning, leads to idle or costly funds and serious problems later.
7. **Supports growth and investor confidence.** A balanced structure earns a better credit rating and easier access to capital markets.

**Features of an appropriate capital structure (Unit 10.3)**

A sound capital structure is designed in the interest of the **equity shareholders**, who are the ultimate owners, so as to maximise the long-term market price of their shares. In practice there is a *range* of acceptable structures. If the industry's debt-to-capital ratio is 60%, a band of about 45–75% may be acceptable to shareholders. Within that band the firm should prefer the upper end, to use favourable leverage, subject to the features below.

1. **Profitability (return).** The structure should be the most advantageous possible. It should make effective use of **financial leverage at the lowest possible cost**, maximising EPS.
2. **Solvency (risk).** Excessive debt threatens solvency, so debt should be used prudently. It should not exceed the **debt capacity** set by the firm's ability to generate future cash flows. The firm must be able to pay interest regularly and repay principal at maturity.
3. **Flexibility.** The structure should adapt to changing conditions. It should be possible to raise more funds, or to retire debt and change the mix, at **minimum cost and delay**. Reserve borrowing capacity should be kept.
4. **Control.** The structure should involve minimal dilution of control. Equity issues give voting rights to new shareholders; debt does not.
5. **Conservatism and simplicity.** It should not be too complex, and should keep a margin of safety.
6. **Liquidity and capacity.** Funds should be adequate for current and future needs.

The weight given to each feature varies from firm to firm and over time. For example, one company may value flexibility above control, and another may value solvency above all.

**Determinants of capital structure (Unit 10.4)**

1. **Financial leverage (trading on equity).** Fixed-cost funds (debt, preference capital) raise EPS when the return on assets exceeds their cost. Debt has a stronger effect because it is cheaper and interest is tax-deductible. This is analysed through **EBIT–EPS analysis**. *IGNOU Illustration 10.1* (₹2 lakh capital, EBIT ₹50,000, tax 50%):

   | Plan | Mix | EPS |
   |---|---|---|
   | A | All equity | ₹1.25 |
   | B | 50% debt, 30% preference, 20% equity | ₹3.20 |
   | C | 80% debt, 20% equity | ₹4.25 |

   Leverage also adds **financial risk**, so it should be used only where the gain in EPS outweighs the extra risk.

2. **Cost of capital.** Debt is cheaper than preference capital, which is cheaper than equity. Retained earnings are cheaper than a new issue (no flotation costs, no personal tax). But beyond a point, more debt raises the cost of both debt and equity, so the WACC falls and then rises. The mix should minimise the WACC.

3. **Cash-flow ability to service debt.** Stable, adequate cash flows (utilities, FMCG) can support more debt. Firms with volatile cash flows should borrow less. Cash-flow analysis (debt-service coverage) sets the safe limit.

4. **Control.** Promoters who want to retain control prefer debt or preference shares to fresh equity. Too much debt, however, may give lenders control through covenants or nominee directors.

5. **Flexibility.** The structure should keep the option to raise funds later. Redeemable or convertible instruments and unused borrowing capacity help.

6. **Size of the company.** Small firms have limited access to capital markets and rely on owners' funds and retained earnings. Large firms can raise debt and equity on better terms.

7. **Marketability and capital-market conditions.** Investor appetite for equity or debt at the time of the issue: in a buoyant equity market, equity; when interest rates are low, debt.

8. **Other factors:**
   - nature and stability of the business (business risk);
   - growth rate;
   - **tax rate** (a higher rate makes debt more attractive);
   - **flotation costs**;
   - legal and regulatory requirements (SEBI, RBI norms, lenders' covenants);
   - asset structure (tangible assets support secured debt);
   - industry norms;
   - credit rating;
   - management's attitude to risk;
   - period and purpose of the finance.

Because these factors are qualitative and partly psychological, two similar firms may choose different structures.

**Conclusion.** The ideal capital structure balances **return (leverage), risk (solvency), cost, control and flexibility**. It should be planned at promotion, and every later financing decision should move the firm towards its target structure.

Source: Block 3, Unit 10 – Capital Structure (10.2 Concept and Capital Structure Planning; 10.3 Features of an Appropriate Capital Structure; 10.4 Determinants of Capital Structure)

---

## Q4. "Financial leverage is like a double-edged weapon; it can have both favourable as well as unfavourable impact on shareholders' earning." Explain by giving a suitable example.

**Meaning.** **Financial leverage**, or **trading on equity**, is the use of **fixed-charge sources of funds** (debt, and preference capital) in the capital structure to increase the return to equity shareholders. The fixed charge (interest) must be paid whatever the level of EBIT. Changes in EBIT therefore cause **proportionately larger changes in EPS**.

**Measures**
- **Degree of financial leverage:** DFL = % change in EPS ÷ % change in EBIT = **EBIT ÷ (EBIT − I)**. With preference dividend: EBIT ÷ [EBIT − I − Dp/(1 − t)].
- Debt ratio and debt–equity ratio; interest coverage = EBIT ÷ I.

**Why it is "double-edged"**
- **Favourable (positive) leverage:** when the **return on investment (ROI) > cost of debt**, the surplus earned on borrowed funds goes to the equity shareholders. EPS and ROE rise, helped further by the tax deductibility of interest.
- **Unfavourable (negative) leverage:** when **ROI < cost of debt**, interest still has to be paid. The shortfall comes out of the shareholders' earnings, and EPS falls more sharply than in an unlevered firm.
- **Neutral:** when ROI = cost of debt, leverage makes no difference.
- **Risk:** leverage also magnifies the *variability* of EPS (financial risk). If EBIT falls below the interest charge, there is a loss and a risk of insolvency.

**Illustration.** Two firms each need ₹10,00,000.
- **Firm A (unlevered):** all equity, 1,00,000 shares of ₹10.
- **Firm B (levered):** ₹5,00,000 equity (50,000 shares of ₹10) and ₹5,00,000 of 10% debentures. Interest = ₹50,000.
- Tax rate 30%.

| Particulars | ROI 20%: Firm A | ROI 20%: Firm B | ROI 10%: Firm A | ROI 10%: Firm B | ROI 5%: Firm A | ROI 5%: Firm B |
|---|---|---|---|---|---|---|
| EBIT (₹) | 2,00,000 | 2,00,000 | 1,00,000 | 1,00,000 | 50,000 | 50,000 |
| Less: Interest | – | 50,000 | – | 50,000 | – | 50,000 |
| EBT | 2,00,000 | 1,50,000 | 1,00,000 | 50,000 | 50,000 | 0 |
| Less: Tax @ 30% | 60,000 | 45,000 | 30,000 | 15,000 | 15,000 | 0 |
| EAT | 1,40,000 | 1,05,000 | 70,000 | 35,000 | 35,000 | 0 |
| No. of shares | 1,00,000 | 50,000 | 1,00,000 | 50,000 | 1,00,000 | 50,000 |
| **EPS (₹)** | **1.40** | **2.10** | **0.70** | **0.70** | **0.35** | **0.00** |
| ROE | 14% | 21% | 7% | 7% | 3.5% | 0% |

**Interpretation**
1. **ROI 20% > cost of debt 10% (favourable).** Firm B's EPS (₹2.10) is **50% higher** than Firm A's (₹1.40). Debt costs only 10% (7% after tax) but earns 20%, and the surplus goes to B's equity holders.
2. **ROI 10% = cost of debt (neutral).** Both firms have EPS of ₹0.70, so leverage has no effect.
3. **ROI 5% < cost of debt (unfavourable).** Firm B's EPS falls to **zero**, while Firm A still earns ₹0.35. The whole EBIT is used to pay interest. If EBIT fell any further, Firm B would make a **loss**, and could default.
4. **Magnified variability.** When EBIT falls 50% (₹2,00,000 to ₹1,00,000):
   - Firm A's EPS falls 50% (₹1.40 to ₹0.70);
   - Firm B's EPS falls **66.7%** (₹2.10 to ₹0.70).

   DFL of Firm B at EBIT ₹2,00,000 = 2,00,000 ÷ 1,50,000 = **1.33**, and 50% × 1.33 = 66.7%. At EBIT ₹1,00,000, DFL = 1,00,000 ÷ 50,000 = **2.0**. The nearer EBIT is to the interest charge, the greater the leverage and the risk.

(The IGNOU illustration makes the same point. With ₹2 lakh capital and EBIT of ₹50,000 (25% return), EPS rises from ₹1.25 with all equity to ₹4.25 with 80% debt at 10%.)

**Lessons for the finance manager**
- Use debt only when the expected ROI is **comfortably and stably above the cost of debt**, and cash flows can service interest and repayment.
- Firms with stable earnings (utilities, FMCG) can use more leverage. Cyclical firms (steel, autos, airlines) should be cautious.
- Combine financial leverage with operating leverage carefully. **Combined leverage = DOL × DFL** measures total risk.
- Use EBIT–EPS analysis and the **indifference point** to choose between financing plans.

**Conclusion.** Financial leverage is like a double-edged sword. In good times (ROI > cost of debt) it raises EPS and shareholders' returns. In bad times (ROI < cost of debt) it reduces EPS faster, and can wipe it out, raising the risk of insolvency. Prudent use, within the firm's debt capacity, is the key.

Source: Block 3, Unit 11 – Leverage Analysis (11.2–11.4 Financial Leverage, Measures and Effects; 11.6 Combined Leverage); Unit 10 – Capital Structure (Illustration 10.1)

---

## Q5. What is 'Behavioural Finance'? Discuss some of the biases that influence investment decisions of investors.

**Meaning.** Behavioural finance is the study of **how psychological factors (cognitive errors, emotions and social influences) affect the financial decisions of investors and practitioners, and through them the behaviour of markets**.
- **Traditional finance** (mid-1950s onwards) assumes rational investors and efficient markets.
- **Psychologists** (Kahneman and Tversky's **Prospect Theory**, 1979) showed that people often decide irrationally.
- **Behavioural finance** combines psychology, sociology and finance to explain market **anomalies** such as bubbles, crashes, over- and under-reaction, and calendar effects, which standard theory cannot.

**Definitions**
- **Sewell:** "the study of the influence of psychology on the behaviour of financial practitioners and the subsequent effect on markets."
- **Shefrin:** "the application of psychology to financial behaviour – the behaviour of investment practitioners."
- **Olsen:** behavioural finance seeks to understand and predict the systematic financial-market implications of psychological decision processes.
- **Belsky and Gilovich:** it combines psychology and economics to explain why and how people make seemingly irrational decisions when they save, invest, spend and borrow.

It rests on two pillars: **cognitive psychology** (how people think) and **limits to arbitrage** (why mispricing can persist).

**Decision-making errors and biases (Units 14.9–14.10)**

Biases may be:
- **cognitive:**
  - rigidity of view: representativeness, confirmation, conservatism;
  - information processing: anchoring, mental accounting, framing;
- **emotional:** loss aversion, over-optimism, overconfidence, self-attribution, self-control, home bias.

The main biases that hinder rational investment decisions are:

1. **Representativeness.** Judging by appearance or stereotype rather than statistical probability. *Example:* assuming a good company is always a good stock, and buying past winners at inflated prices.
2. **Anchoring.** Fixing on an irrelevant or initial number, such as the purchase price or a past high, and adjusting too little to new information. *Example:* "I'll sell when it gets back to ₹500."
3. **Overconfidence.** Overestimating one's own knowledge and forecasting ability. It leads to excessive trading, under-diversification, speculative bubbles and excess volatility. Studies find it is more common in men.
4. **Loss aversion.** The pain of a loss is about twice the pleasure of an equal gain (Kahneman and Tversky). Investors hold losing stocks too long and sell winners too early (the **disposition effect**).
5. **Regret aversion.** Avoiding decisions that may cause regret. Investors do not sell losers so they need not admit a mistake, or they follow the crowd so they will not feel alone if wrong.
6. **Confirmation bias.** Seeking and accepting only information that supports existing beliefs, and ignoring contrary evidence. The remedy is a "dissenting voice of reason".
7. **Hindsight bias.** "I knew it all along." Believing past events were predictable leads to overconfidence about predicting the future.
8. **Herding.** Following the crowd on the assumption that others know better, out of social pressure. It causes unjustified rallies and sell-offs, and bubbles (dot-com, 2008).
9. **Mental accounting.** Treating money differently according to its source or label (bonus, salary, "house money"). *Example:* keeping low-yield savings while paying high-interest debt.
10. **Gambler's fallacy.** Believing that past random events change future probabilities. *Example:* "It has fallen for five days, so it must rise now."
11. **Money illusion.** Thinking in nominal rather than real (inflation-adjusted) terms.
12. **Experiential (recency or availability) bias.** Giving too much weight to recent or vivid events. *Example:* avoiding equities for years after a crash.
13. **Familiarity (home) bias.** Preferring familiar companies, one's employer's shares, or domestic markets, which leads to poor diversification.
14. **Framing, self-attribution and status-quo bias** also distort choices.

**How to overcome them:**
- follow a written investment plan and asset allocation;
- diversify;
- set stop-loss and target levels;
- focus on facts and fundamentals rather than price noise;
- admit and learn from mistakes;
- avoid trading on emotion;
- keep a long investment horizon.

**Conclusion.** Behavioural finance shows that investors are "normal" rather than fully rational. Recognising one's own biases is the first step to better, more disciplined investment decisions, and it helps explain market anomalies that traditional finance cannot.

Source: Block 5, Unit 14 – Behavioural Finance (14.1 Introduction and Definitions; 14.2 Scope; 14.3 Characteristics; 14.4–14.6 Standard vs Behavioural Finance; 14.9 Decision-making Errors and Biases; 14.10 Heuristics and Biases)

---

## Q6. What is meant by 'Valuation of a firm'? Discuss different approaches of business valuation.

**Meaning of valuation.** Valuation is the process of estimating the **economic worth (intrinsic value)** of an asset, a security or a whole business. The basic principle is that **the value of an asset equals the present value of the cash flows it is expected to generate**, discounted at a rate that reflects their risk:

V₀ = CF₁/(1 + r) + CF₂/(1 + r)² + … + CFₙ/(1 + r)ⁿ

**Valuation of a firm** means estimating the value of the entire business:
- **enterprise value** = value of equity + debt − cash; or
- **equity value**, the value that belongs to shareholders.

It is based on the firm's earning power, assets and market comparables. There is no single "correct" value. Each valuation depends on its purpose and circumstances, and should be:
- fair and reasonable;
- transparent;
- unbiased;
- realistic;
- able to withstand critical scrutiny;
- prepared by a multidisciplinary team;
- supported by a thorough report.

**Need for valuation**
1. **Investment decisions.** Investors buy a security only if its **intrinsic value ≥ market price**. They compare the expected return with the required return.
2. **Market prices are unreliable guides.** Stock-exchange prices change daily with demand and supply, and with sentiment from investors all over the world. Many companies and assets are **unlisted** and have no market price at all.
3. **Mergers, acquisitions, demergers and takeovers:** fixing the purchase consideration and the **swap (exchange) ratio**.
4. **Raising capital:** pricing IPOs and private placements, ESOPs, and valuing a start-up for venture capital.
5. **Legal and regulatory requirements:**
   - buy-backs;
   - preferential allotment;
   - FEMA pricing for share transfers between residents and non-residents;
   - income-tax (fair market value);
   - insolvency (fair value and liquidation value under the IBC);
   - stamp duty and wealth or estate matters.
6. **Protection of minority shareholders:** fair value in squeeze-outs, mergers and sell-offs.
7. **Lending and collateral:** banks value assets and shares that are pledged.
8. **Financial reporting:** fair-value accounting (Ind AS), impairment testing, purchase-price allocation.
9. **Internal management:** measuring value creation (value-based management, EVA), strategic planning, divestment decisions.
10. **Disputes and litigation:** partnership dissolution, family settlements, damages.

**Different expressions of value (Unit 4.4)**

| Concept | Meaning |
|---|---|
| **Fair market value** | The price at which a willing buyer and a willing seller would exchange, both informed and under no compulsion |
| **Book value** | Net worth per the balance sheet: total assets − total liabilities, at historical cost |
| **Intrinsic value** | PV of expected future earnings or cash flows at the required rate of return: the "true" economic worth |
| **Replacement value** | Current cost of acquiring an equivalent new asset (differs from reproduction cost) |
| **Liquidation value** | Net amount realised if the firm is closed and its assets sold piecemeal (orderly or forced) |
| **Going-concern value** | Value of the business as an operating whole. If it is below liquidation value, the firm is "worth more dead than alive". |

**Business valuation approaches (Unit 4.5)**

**1. Income approach.** Value is the **present value of future benefits**.
- **(a) Earnings capitalisation method.**
  - How it works: sustainable (normalised) earnings are divided by a **capitalisation rate** (discount rate − sustainable growth rate): Value = Earnings ÷ (k − g).
  - When to use: if current operations represent the future (a stable, mature business).
  - Example: maintainable profit of ₹50 lakh, k = 15%, g = 5% gives Value = 50 ÷ 0.10 = ₹500 lakh.
- **(b) Discounted cash flow (DCF) method.**
  - How it works: forecast **free cash flows** after operating expenses, taxes, and investment in working capital and capital expenditure. Discount them at the cost of capital (WACC for the firm; cost of equity for equity), and add a **terminal value**.
  - When to use: if future returns will differ from current operations (growth firms, start-ups, turnarounds).
  - Example: what deposit at 8% will allow withdrawals of ₹5,000 in 3 years and ₹7,000 in 6 years? PV = 5,000 × 0.794 + 7,000 × 0.630 = ₹8,380.
- The **dividend discount model** (e.g., Gordon: P₀ = D₁ ÷ (k − g)) is a related form for equity shares.
- **Merits:** theoretically sound; uses time value and risk; values the future.
- **Limitations:** very sensitive to forecasts, the discount rate and the terminal value.

**2. Market approach (relative valuation).**
- Based on the **principle of substitution**: the firm is valued by comparison with similar listed companies or recent transactions, using **multiples**:
  - **P/E** (price ÷ earnings);
  - **P/BV** (price ÷ book value);
  - **EV/EBITDA**;
  - EV/Sales;
  - industry-specific multiples (EV per subscriber, per tonne of capacity).
- *Example:* if comparable firms trade at 20 times earnings and the target earns ₹10 crore, its value ≈ ₹200 crore, adjusted for size, growth and risk.
- **Used for:** listed-company comparisons, IPO pricing, closely held firms and real estate.
- **Merits:** simple; reflects current market sentiment.
- **Limitations:** truly comparable firms are hard to find; it imports market mispricing.

**3. Asset approach (cost or net asset value approach).**
- Also based on substitution: a buyer will not pay more than the cost of an equivalent substitute.
- **Net Asset Value (NAV)** = fair (market or replacement) value of all assets − all liabilities. NAV per share = NAV ÷ number of shares.
- Variants: **book value**, **replacement value** and **liquidation value**.
- **Suitable for:**
  - asset-heavy businesses (real estate, investment and holding companies, shipping);
  - loss-making firms;
  - liquidation.
- **Limitations:** ignores earning power and intangibles such as goodwill and brand. There is subjectivity in choosing and valuing assets.

| Approach | Basis | Best suited to |
|---|---|---|
| Income | PV of future earnings or cash flows | Going concerns with predictable cash flows |
| Market | Multiples of comparable firms or transactions | Firms with good listed peers |
| Asset | Fair value of net assets | Asset-intensive, holding or liquidating firms |

In practice valuers often use **more than one approach** and take a weighted average or a range (e.g., in merger swap ratios).

**Conclusion.** Valuation turns expected future benefits into a present worth. It is needed whenever ownership changes hands, capital is raised, or investment and regulatory decisions are made. The income, market and asset approaches look at the firm from different angles, and a sound valuation reconciles them.

Source: Block 1, Unit 4 – Valuation of Securities (4.2 Genesis of Valuation; 4.3 Need for Valuation; 4.4 Various Expressions of Value; 4.5 Business Valuation Approaches – Income, Market, Asset; 4.8 General Valuation Framework)

---

## Q7. What is meant by 'Relevance of Dividend'? Discuss any two theories of relevance of dividend.

**Relevance vs irrelevance.** Theories of dividend fall into two groups:
- **relevance theories** (Traditional, Walter, Gordon): dividend policy affects the value of the firm;
- **irrelevance theory** (Modigliani–Miller): it does not.

"Relevance of dividend" means that **the market price of the share, and so shareholders' wealth, changes with the dividend payout**. The optimal policy is then the one that maximises share price.

### Traditional theory (Graham and Dodd)
"The stock market is overwhelmingly in favour of liberal dividends as against niggardly dividends." Investors value current dividends more than uncertain future capital gains, so higher payout means a higher share price.

**P = m (D + E/3)**, where P = market price, D = DPS, E = EPS and m = multiplier.

Since E = D + R (retained earnings per share), P = m(4D/3 + R/3). Dividends carry **four times** the weight of retained earnings.

*Example:* m = 10, E = ₹12.
- D = ₹8: P = 10 × (8 + 4) = ₹120.
- D = ₹4: P = 10 × (4 + 4) = ₹80.

**Limitation:** the weights are subjective and not derived objectively.

### Walter's Model (James E. Walter)
The choice between dividend and retention depends on the firm's **return on investment (r)** compared with its **cost of capital (k)**.

**Assumptions**
- Investment is financed only from retained earnings; there is no external finance.
- r and k are constant.
- Earnings are either fully distributed or reinvested.
- EPS and DPS are constant.
- The firm has an infinite life.

**Formula**

P = [D + (E − D) r/k] ÷ k

**Example (IGNOU Illustration 12.2):** E = ₹5, D = ₹3, r = 15%, k = 10%.
P = [3 + 2 × (0.15/0.10)] ÷ 0.10 = (3 + 3) ÷ 0.10 = **₹60**.
At D = ₹5, P = ₹50. At D = 0, P = 5 × 1.5 ÷ 0.10 = **₹75**.
So for a growth firm, retention increases value.

| Firm | Condition | Optimum payout |
|---|---|---|
| Growth | r > k | 0% (retain all) |
| Normal | r = k | Irrelevant |
| Declining | r < k | 100% |

**Criticism:** the model assumes no external financing and constant r and k, and it ignores risk.

### Gordon's Model (Myron Gordon, dividend capitalisation model)
The value of a share equals the present value of an infinite stream of growing dividends.

**Assumptions**
- The firm is all-equity.
- Only retained earnings finance growth.
- r and k are constant, and k > g.
- The retention ratio b is constant.
- Growth g = br.
- There are no taxes, and the firm is perpetual.

**Formula**

P₀ = E₁(1 − b) ÷ (k − br)

**Example (IGNOU Table 12.2):** EPS = ₹12, k = 12%, payout 30% (b = 0.7).
- Growth firm, r = 16%: g = 0.7 × 0.16 = 0.112. P = 12 × 0.3 ÷ (0.12 − 0.112) = 3.6 ÷ 0.008 = **₹450**.
- Normal firm, r = 12%: g = 0.084. P = 3.6 ÷ 0.036 = **₹100** (the same at every payout).
- Declining firm, r = 9%: g = 0.063. P = 3.6 ÷ 0.057 = **₹63**. At 90% payout the price rises to ₹97.

The conclusions are the same as Walter's. Gordon adds the **"bird-in-hand" argument**: uncertainty grows with time, so investors discount distant dividends at a higher rate and prefer current dividends. On this argument, dividends matter even when r = k.

**Note on irrelevance.** Modigliani and Miller (1961) argue that, in perfect capital markets with no taxes or flotation costs, dividend policy does not affect value: a dividend is offset exactly by a fall in the ex-dividend price. Real-world imperfections (taxes, flotation costs, information content and clientele effects) are why the relevance theories remain important in practice.

Source: Block 4, Unit 12 – Dividend Theories (12.1 Introduction; 12.2 Theories of Dividend; 12.3 Relevance Theories – Traditional, Walter's Model, Gordon's Model; 12.4 MM Irrelevance Theory); Unit 13 – Dividend Policies (13.1)

---

## Q8. With the help of the following data, compute the Weighted Average Cost of Capital using book value weights (book value in ₹ million): Equity shares (₹100 each) 100 at 14% after-tax cost; 9% Cumulative Preference Shares 40 at 9%; 11% Debentures 160 at 7.7%; Retained Earnings 40 at 14%.

**Concept.** The **weighted average cost of capital (WACC)** is the overall cost of all long-term funds. It is the average of the after-tax specific costs, weighted by each source's proportion in total capital:

**WACC (Kₒ) = Σ (wᵢ × kᵢ)**, where wᵢ = book value of the source ÷ total book value.

**Calculation (₹ million, book-value weights)**

| Source | Book value (₹ mn) | Weight (w) | After-tax cost (k) | Weighted cost (w × k) | Total cost (BV × k, ₹ mn) |
|---|---|---|---|---|---|
| Equity shares (₹100 each) | 100 | 0.2941 | 14.0% | 4.118% | 14.00 |
| 9% Cumulative preference shares | 40 | 0.1176 | 9.0% | 1.059% | 3.60 |
| 11% Debentures | 160 | 0.4706 | 7.7% | 3.624% | 12.32 |
| Retained earnings | 40 | 0.1176 | 14.0% | 1.647% | 5.60 |
| **Total** | **340** | **1.0000** | | **10.447%** | **35.52** |

**WACC = 35.52 ÷ 340 = 0.10447, or about 10.45%**

**Checks**
- Weights: 100/340 = 0.2941; 40/340 = 0.1176; 160/340 = 0.4706.
- The 7.7% after-tax cost of the 11% debentures implies a 30% tax rate: 11% × (1 − 0.30) = 7.7%.
- Retained earnings carry the same cost as equity (14%), since they belong to equity shareholders (opportunity cost).
- Preference dividend is not tax-deductible, so its cost stays at 9%.

**Interpretation.** The company must earn at least **10.45%** on its investments to maintain its market value. This is the **hurdle (cut-off) rate** for capital budgeting. Debt is the cheapest source (7.7%) because interest is tax-deductible, and its large weight (47%) pulls the WACC well below the cost of equity (14%).

**Note.** Book-value weights are easy to compute and stable. **Market-value weights** are theoretically better, because they reflect current investor valuations, but they fluctuate.

Source: Block 2, Unit 5 – Cost of Capital (5.2 Cost of Capital; 5.6 Computing Specific Costs; 5.7 Weighted Cost of Capital – book value and market value weights)

---
