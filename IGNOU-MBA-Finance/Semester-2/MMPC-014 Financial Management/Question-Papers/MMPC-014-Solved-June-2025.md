# MMPC-014: Financial Management — Term-End Examination, June 2025 (Solved)

| Item | Details |
|---|---|
| Course | MMPC-014: Financial Management |
| Term | June 2025 |
| Time / Max. Marks | 3 hours / 100 (weightage 70%) |
| Instructions | Attempt any **five** questions. All questions carry equal marks (20 each). |

> All eight questions are answered for practice; in the exam, answer any five. Numerical answers have been checked with Python. Always attempt the numerical, because full marks are easy to score there.

---

## Q1. What is Time Value of Money? What is its significance? Explain how the time value of money is calculated.

**Meaning.** The **time value of money (TVM)** means that a rupee received today is worth more than a rupee received in the future. There are three reasons:
- **opportunity to earn a return:** ₹100 invested today at 10% becomes ₹110 in a year;
- **inflation:** prices rise, so the same rupee buys less later;
- **risk and uncertainty**, together with a general preference for present consumption.

**Calculations**
- **Future value (compounding):** FV = PV (1 + r)ⁿ.
  *Example:* ₹10,000 at 10% for 5 years gives 10,000 × 1.61051 = **₹16,105**.
- **Present value (discounting):** PV = FV ÷ (1 + r)ⁿ.
  *Example:* ₹1,00,000 receivable after 5 years at 10% has PV = 1,00,000 × 0.621 = **₹62,092**.
- **Future value of an annuity:** FVA = A[(1 + r)ⁿ − 1] ÷ r. **Present value of an annuity:** PVA = A[1 − (1 + r)⁻ⁿ] ÷ r.
- **Multiple compounding:** FV = PV (1 + r/m)^(mn). The **effective annual rate** = (1 + r/m)^m − 1.

**Relevance in financial decision making**
1. **Investment decisions.** DCF methods (NPV, IRR, PI) discount future cash flows. *IGNOU example:* a project costs ₹1,00,000 and gives ₹40,000, ₹50,000 and ₹30,000 at 15%. PV of inflows = 34,800 + 37,800 + 19,740 = ₹92,340, which is less than the cost, so the project is **rejected**, even though the undiscounted inflows of ₹1,20,000 exceed the cost.
2. **Financing decisions.** The cost of debt is the discount rate that equates the net proceeds with the PV of interest and redemption. Lease vs buy, and choosing between loan offers, also rely on TVM.
3. **Valuation** of bonds, preference shares and equity shares (PV of future cash flows) and of whole businesses (DCF valuation).
4. **Working capital decisions:** the value of cash discounts and credit terms (e.g., 2/10 net 30 implies roughly 37% annual cost).
5. **Dividend decisions:** the Gordon and Walter models discount future dividends.
6. **Comparing alternatives:** ₹10 lakh in year 1 is better than ₹10 lakh in year 5, which TVM shows clearly.
7. **Loan amortisation, sinking funds, capital recovery and risk management.**

**Conclusion.** TVM makes cash flows at different dates comparable. It underlies every major financial decision, and is calculated through compounding (future value) and discounting (present value), for single sums, annuities and uneven cash flows.

Source: Block 1, Unit 2 – Time Value of Money (2.2–2.3 Future Value; 2.4 Present Value; 2.5 TVM and its relevance; 2.7 Financial Decisions – Time Value of Money)

---

## Q2. What is the need for valuation of Securities? Discuss the different Business Valuation Approaches.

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

## Q3. What is the significance of Working Capital? What are the determinants of Working Capital?

**Meaning**
- **Gross working capital** is the total investment in current assets (cash, marketable securities, receivables, inventories, prepaid expenses).
- **Net working capital** = current assets − current liabilities. It can be positive or negative and shows the margin of liquidity and the part of current assets financed by long-term funds.

**Significance and importance of working capital (Units 7.2 and 7.7)**

Working capital is the **lifeblood** of a business. Even a well-equipped factory will fail if it lacks:
- (a) enough raw material to process;
- (b) enough cash to pay its bills;
- (c) the ability to wait for a market for its finished goods; and
- (d) the ability to extend credit to customers.

Without adequate working capital, no organisation can carry on its day-to-day activities. Working-capital mismanagement is widely recognised as a **major cause of business failure**, and can lead to *technical insolvency* even in a profitable firm.

**The right amount matters, because both extremes are harmful.**

| Inadequate working capital | Excessive working capital |
|---|---|
| Difficulty meeting day-to-day commitments; operating inefficiencies | Unnecessary build-up of inventory; risk of waste, mishandling and theft |
| Fixed assets under-utilised, which lowers return on investment | Too liberal a credit policy and slack collection, which mean more bad debts |
| Profitable opportunities and cash discounts lost | Idle funds earning nothing, which lowers profitability |
| Loss of reputation; suppliers tighten credit terms | Management complacency and inefficiency |
| Production stoppages; possible technical insolvency | Speculative stock-holding; unsustainable liberal dividends |

**Benefits of adequate working capital**
- **Solvency and goodwill:** prompt payment to suppliers and employees.
- **Easy bank credit** on favourable terms.
- **Cash discounts** on purchases.
- **Uninterrupted production** and full use of fixed assets.
- **Ability to face crises** (recession, strikes, delayed collections) and to grasp opportunities.
- **Regular returns** to investors and a higher morale of management.

Working capital management therefore balances **liquidity against profitability**.

**Determinants of working capital** (IGNOU Sec. 7.8)
1. **Nature of business.** Trading and retail firms need high working capital; public utilities need low; manufacturing firms are in between.
2. **Size or scale of operations.** Larger operations need more.
3. **Length of the manufacturing cycle.** A longer cycle means more WIP and more working capital (e.g., heavy machinery; advances from customers reduce the need).
4. **Business fluctuations.** Seasonal and cyclical demand changes alter temporary working capital.
5. **Production policy.** Steady production with seasonal demand builds up inventory and raises working capital; varying production with demand reduces it.
6. **Turnover of circulating capital.** Faster turnover needs less working capital.
7. **Credit terms.** Liberal credit to customers needs more; generous credit from suppliers needs less.
8. **Growth and expansion.** Growing firms need more working capital, often ahead of sales.
9. **Operating efficiency.** Better use of resources reduces the need.
10. **Price-level changes.** Inflation increases the need.
11. **Other factors:** profit margin and cash generation, dividend and retention policy, depreciation policy, and transport and communication facilities (poor infrastructure means larger stocks).

**Conclusion.** Working capital management balances **liquidity and profitability**. Firms should neither starve operations of funds nor lock up excess funds. Determining the right level means analysing these determinants and the operating cycle.

*Source: Block 2, Unit 7 – Management of Working Capital (7.2–7.10).*

---

## Q4. What are 'Equity Shares' and 'Debentures'? Compare and contrast these two in relation to their advantages and disadvantages.

**Equity shares.** Equity (ordinary) shares are the **ownership capital** of a company. Equity shareholders are the **residual owners**. They have an unrestricted claim on income and assets after all other claims have been met, and they hold the voting power, so they control the company. Equity is **permanent, "risk" capital**. There is no obligation to pay a fixed dividend, and the capital is not repaid during the company's life, except through a buy-back or on winding up. Investors who want cash sell their shares on the stock exchange.

**Debentures.** A debenture is a **document issued by a company acknowledging a debt**. Under the Companies Act, the term includes debenture stock, bonds and other debt securities. Debenture holders are **creditors**, not owners. They receive **fixed interest** whether or not the company earns a profit, and have no voting rights. They have priority over shareholders on liquidation. Debentures are usually **secured** by a charge on the company's assets, through a **debenture trustee** under a trust deed. They are **redeemable** after a fixed period. Variants include secured or unsecured, convertible or non-convertible, redeemable or irredeemable, zero-coupon and deep-discount.

**Advantages and disadvantages to the company (Unit 9.3)**

| | Equity shares | Debentures |
|---|---|---|
| **Advantages** | 1. **Permanent capital.** No repayment, except through a voluntary buy-back. | 1. Long-term funds with a **fixed maturity** that can be matched to the asset's life. |
| | 2. **No fixed burden.** Dividends are paid only when earnings allow, which conserves cash in bad years. | 2. **Cheaper.** Lower risk to investors means a lower rate, and interest is **tax-deductible** (e.g., 10% debt costs 7% after 30% tax). |
| | 3. **Increases debt capacity.** Lenders lend against the equity base. | 3. **No dilution of control.** Debenture holders have no vote. |
| | 4. No charge on assets, so assets stay free for future borrowing. | 4. **Trading on equity.** If ROI is above the interest rate, EPS rises. |
| | 5. Improves creditworthiness and solvency. | 5. Interest is fixed, so in inflation the real burden falls. Flexible through call or redemption options. |
| **Disadvantages** | 1. **Highest cost of capital.** Higher risk, flotation costs, and dividends are not tax-deductible. | 1. **Fixed obligation.** Interest must be paid even in loss years, so they suit firms with stable earnings, not those with fluctuating earnings. |
| | 2. Investors see equity as risky (residual claim, uncertain dividends), so higher returns must be offered. | 2. Raise **financial risk.** Default lets debenture holders sue, appoint a receiver or start insolvency proceedings. |
| | 3. **Dilutes EPS.** New shares may not raise profits at once. | 3. **Assets mortgaged.** Secured debentures restrict further secured borrowing. |
| | 4. **Dilutes promoters' control**, unless they subscribe proportionately or issue costlier non-voting shares. | 4. **Repayment burden** at maturity. A Debenture Redemption Reserve or sinking fund may be needed. |
| | 5. Over-capitalisation risk; possible takeover threat. | 5. Restrictive covenants (dividend limits, debt ratios) reduce managerial freedom. |

**Comparison: equity shares vs debentures**

| Basis | Equity shares | Debentures |
|---|---|---|
| Status of holder | Owner (member) | Creditor (lender) |
| Return | Dividend, variable and not obligatory | Interest, fixed and obligatory |
| Payment out of | Profits after tax (appropriation) | A charge against profit, paid even in a loss year |
| Tax treatment for the company | Dividend not deductible | Interest deductible (tax shield) |
| Voting rights / control | Yes; control the company | No voting rights |
| Security | Unsecured; residual claim | Usually secured by a charge on assets |
| Repayment | Not repayable (permanent), except buy-back or winding up | Redeemable after a fixed period |
| Priority on liquidation | Last | Before shareholders |
| Risk to investor | High | Low |
| Cost to company | Highest | Lowest |
| Effect on financial risk | Reduces it (cushion for lenders) | Increases it (fixed charges) |
| Convertibility | Not applicable | May be convertible into equity |
| Suitable for | New or risky ventures; firms with unstable earnings; long-gestation projects | Established firms with stable earnings and good assets |

**Which to choose.** This depends on the expected return compared with the cost of debt, the stability of earnings, the existing debt level and debt capacity, the desire to keep control, tax rates, and market conditions. Most firms use a **balanced mix**, aiming at the capital structure that minimises the overall cost of capital and maximises value (Unit 10).

Source: Block 3, Unit 9 – Sources of Finance (9.3.1 Equity Capital; 9.3.3 Debentures); Unit 10 – Capital Structure

---

## Q5. Why is dividend decision important for a firm? Explain briefly, different relevance theories of dividend.

**Dividend decision.** A **dividend** is the part of a company's profits distributed to shareholders. The **dividend decision** is how to split earnings available to equity shareholders between:
- **dividends**, paid out now; and
- **retained earnings**, ploughed back as an internal source of finance.

EPS = DPS + retained earnings per share. The **payout ratio** is DPS ÷ EPS. It is one of the three major financial decisions, alongside investment and financing, and is closely linked to the financing decision. In a company, the Board recommends the dividend and the shareholders approve it at the AGM.

**Why the dividend decision is important**
1. **Effect on the value of the firm and share price.** Relevance theorists argue that dividend policy affects market value and the cost of capital: V = f(I, F, D, T, f).
2. **Source of finance.** Retained earnings are the cheapest and most convenient source of finance. There are no flotation costs and no dilution of control. A high payout means more reliance on costly external funds.
3. **Shareholders' expectations.** Many investors (retired people, institutions) need regular income. Dividends also give a **return to owners** for the risk they bear.
4. **Signalling (information content).** A change in dividends signals management's view of future earnings. A cut is read as bad news, an increase as good news. Stable dividends build confidence and support the share price.
5. **Growth versus income trade-off.** Retaining profits finances growth and future capital gains, while paying them out gives current income. The right balance maximises wealth.
6. **Liquidity and solvency.** Dividends need cash. Over-distribution can strain working capital and debt servicing.
7. **Control.** Low retention may force new equity issues, diluting control.
8. **Creditworthiness and market access.** A record of stable dividends improves the company's image and its access to capital markets. "Efficient management of income ... strengthens the financial position, helps withstand fluctuations, enlists shareholder support and facilitates raising funds."
9. **Legal and tax implications.** Companies Act rules on paying dividends out of profits (Section 123); dividends are taxable in the hands of shareholders (since 2020).
10. **Conflicting interests** of directors, employees, shareholders, debenture holders and lenders, and among shareholders themselves (income versus growth), must be balanced. That is why a **stable, long-term policy** is preferred to ad hoc decisions.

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

## Q6. Explain the characteristics of a sound investment appraisal method. Discuss the different discounted cashflow methods of appraising investment proposals.

**Introduction.** Investment proposals involve large sums, carry risk because the future is uncertain, and are often **irreversible**. A firm therefore needs appraisal methods that rank proposals by desirability and separate acceptable projects from unacceptable ones.

**Characteristics of a sound investment appraisal method (Unit 6.6)**
1. It should help **rank** investment proposals in order of desirability.
2. It should provide a technique to **distinguish acceptable from unacceptable** projects (a clear accept or reject rule).
3. It should give a criterion for **choosing among alternative (mutually exclusive) projects**.
4. It should recognise the **time value of money**: bigger benefits are better than smaller ones, and early benefits are better than later ones.
5. It should provide objective criteria for **selecting** proposals.
6. It should consider the **pattern and full stream of cash flows** over the project's whole life, including the salvage value.
7. *(Also desirable:)* it should consider **all cash flows, not accounting profits**; be consistent with the goal of **maximising shareholders' wealth**; allow for **risk**, for example through the discount rate; and be simple to apply.

Appraisal methods fall into two groups:
- **Traditional:** payback period and accounting rate of return. These ignore the time value of money and fail characteristic 4.
- **Discounted cash flow (DCF):** net present value, internal rate of return and profitability index. These satisfy all the characteristics.

**Discounted cash flow methods**

DCF methods discount all future cash flows after tax (CFAT) at the **cost of capital (k)**. This gives their present values, which are then compared with the cost of the investment.

**1. Net present value (NPV)**

NPV = Σ CFATₜ ÷ (1 + k)ᵗ + SV ÷ (1 + k)ⁿ − C₀ (initial outlay; if outlays are spread over time, use their PV)

- **Decision rule:** accept if NPV > 0; reject if NPV < 0; indifferent if NPV = 0. Among mutually exclusive projects, choose the **highest NPV**.
- **Merits:**
  - recognises time value;
  - considers all cash flows;
  - consistent with wealth maximisation (NPV is the addition to the firm's value);
  - NPVs are **additive**;
  - risk can be built into k.
- **Limitations:**
  - k must be estimated;
  - it is an absolute measure, so it is biased towards large projects;
  - it is hard to explain to non-financial managers;
  - projects of unequal lives need adjustment.

*Example:* outlay ₹2,40,000, k = 10%. Cash flows of ₹40,000, ₹60,000, ₹70,000, ₹80,000 and ₹80,000 give PV ₹2,42,810. **NPV = +₹2,810**, so accept.

**2. Internal rate of return (IRR)**
- **Meaning:** IRR is the discount rate at which **PV of inflows = PV of outflows**, i.e., NPV = 0. Σ CFATₜ ÷ (1 + r)ᵗ = C₀. It is the project's own rate of return.
- **Calculation:**
  - for even cash flows, the payback factor (C₀ ÷ annual CFAT) is located in annuity tables;
  - for uneven flows, use trial and error, then interpolate: IRR = L + [NPV_L ÷ (NPV_L − NPV_H)] × (H − L).
- **Decision rule:** accept if IRR > k (the cost of capital, or hurdle rate). Rank projects by IRR.
- **Merits:**
  - considers time value and all cash flows;
  - expressed as a percentage, which managers understand;
  - k is not needed to compute it, only to compare.
- **Limitations:**
  - tedious calculation;
  - assumes reinvestment at the IRR itself (unrealistic);
  - **multiple IRRs** or no IRR when cash flows change sign more than once;
  - may **conflict with NPV** when ranking mutually exclusive projects of different size or timing. In that case NPV is preferred.

**3. Profitability index (PI) or benefit–cost ratio**

PI = PV of cash inflows ÷ PV of cash outflows

- **Decision rule:** accept if PI > 1; reject if PI < 1. Rank by PI, which is useful in **capital rationing**.
- **Merits:**
  - a relative measure, useful when funds are limited;
  - consistent with NPV for accept/reject decisions;
  - considers time value.
- **Limitations:**
  - can conflict with NPV for mutually exclusive projects of different sizes;
  - requires k.

*Example:* PV of inflows ₹2,42,810 ÷ outlay ₹2,40,000 gives PI = 1.012, so accept.

(The **discounted payback period**, the time to recover the outlay from discounted cash flows, is a DCF variant of payback. It is also used as a supplementary measure.)

**Comparison**

| Basis | NPV | IRR | PI |
|---|---|---|---|
| Measure | Absolute (₹) | Relative (%) | Relative (ratio) |
| Accept if | NPV > 0 | IRR > k | PI > 1 |
| Reinvestment assumption | At k (realistic) | At IRR | At k |
| Best for | Mutually exclusive projects; wealth maximisation | Communicating return | Capital rationing |

**Conclusion.** DCF methods meet all the characteristics of a sound appraisal technique because they consider time value, all cash flows and risk. Where the methods conflict, **NPV is the most reliable**, since it measures directly the increase in shareholders' wealth.

Source: Block 2, Unit 6 – Investment Appraisal Methods (6.5 Investment Appraisal Process; 6.6 Investment Appraisal Methods – Characteristics of a Sound Appraisal Method; 6.6.2 Discounted Cash Flow Methods: NPV, IRR, PI; 6.8 Limitations)

---

## Q7. What is Behavioural Finance? Discuss its scope and characteristics. Differentiate between Behavioural Finance and Traditional Finance.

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

**Scope of behavioural finance (Unit 14.2)**
1. **Explaining market anomalies**: bubbles, event effects, calendar effects, excess volatility, momentum and reversal. These are unexplained by standard finance.
2. **Identifying investor personality types**, so that suitable products and hedging instruments can be designed for different biases.
3. **Improving the skills of investment advisers**: understanding clients' goals and biases, giving systematic advice, and creating "win-win" relationships.
4. **Identifying risks and developing hedging strategies**: investments face not only known risks but also behaviour-driven uncertainty.
5. **Explaining corporate behaviour**: managers' overconfidence in mergers and capital budgeting, dividend and timing decisions, IPO under-pricing.
6. **Policy and regulation**: investor-protection measures, disclosure framing and "nudges" (e.g., default enrolment in pension plans).

New branches include:
- **quantitative behavioural finance;**
- **experimental finance;**
- **neuro-finance;**
- **emotional finance.**

**Characteristics of behavioural finance (Unit 14.3)**
1. **Framing (frame dependence).** Decisions depend on how a problem is presented, even when the facts are the same. *Example:* "90% survival rate" versus "10% death rate"; a "₹500 discount" versus "avoid a ₹500 surcharge".
2. **Heuristics.** People use rules of thumb (mental shortcuts) to process information quickly. Examples are anchoring, representativeness and conservatism. These save effort but produce systematic errors.
3. **Emotions.** Fear, greed, hope and regret drive decisions. Keynes called these "animal spirits". Emotions are a main reason for non-rational choices, such as panic selling or euphoric buying.
4. **Impact on market prices.** Because investors' errors are **correlated**, and arbitrage is limited and risky, mispricing can persist. Prices can deviate from fundamental value. Markets are not always efficient.
5. **Investors are "normal", not "rational".** They have limited self-control, are influenced by biases, and make cognitive errors.
6. **Interdisciplinary and descriptive.** It describes how people actually behave, rather than how they should behave, drawing on psychology, sociology and economics.
7. **Based on Prospect Theory.** People judge outcomes as **gains or losses relative to a reference point**, and feel losses more strongly than equal gains (loss aversion).

The building blocks are four **"buckets"** of decision errors:
- **self-deception** (overconfidence; limits to learning);
- **heuristic simplification** (information-processing errors);
- **emotion;**
- **social influence** (herding).

**Traditional (standard) finance vs behavioural finance (Unit 14.6)**

| Basis | Traditional finance | Behavioural finance |
|---|---|---|
| Foundation | MM arbitrage principles; Markowitz portfolio theory; CAPM (Sharpe, Lintner, Black); Black–Scholes–Merton option pricing; **Efficient Market Hypothesis** | **Prospect Theory** (Kahneman and Tversky); cognitive psychology; limits to arbitrage |
| View of investors | **Rational** utility maximisers with perfect self-control, free of cognitive errors | **"Normal"** people affected by greed, fear and biases, with limited self-control |
| Information processing | People process data correctly and without bias | People use heuristics, which lead to biased beliefs and errors |
| Risk and return | Decisions based on objective risk and return | Perception of risk and return depends on how the problem is **framed** (frame dependence) |
| Decision drivers | Reason, logic, independent judgement | Emotions, herd instinct, social influence |
| Markets | **Efficient**: price is an unbiased estimate of intrinsic value | Biases, frame dependence and emotions cause **gaps between price and fundamental value** |
| Price behaviour | Random walk. Extreme moves are corrected quickly by arbitrage. | Investors push prices to **unsustainable levels in both directions** (bubbles and crashes). Prices reflect expectations of tomorrow's price. |
| Method | Quantitative, normative (how people *should* behave) | Psychological, descriptive (how people *actually* behave) |
| Anomalies | Treated as exceptions or random | Explained by biases: momentum, overreaction, calendar effects, bubbles |
| Implication for investors | Hold the market portfolio; you cannot beat the market | Recognise your own biases; use discipline, diversification and rules |

**Relationship.** Behavioural finance does not reject standard finance. It is an **add-on paradigm** that brings human behaviour into the models, making finance a science in its theories and an **art** in its application to real investors.

**Conclusion.** Behavioural finance shows that investors are "normal" rather than fully rational. Recognising one's own biases is the first step to better, more disciplined investment decisions, and it helps explain market anomalies that traditional finance cannot.

Source: Block 5, Unit 14 – Behavioural Finance (14.1 Introduction and Definitions; 14.2 Scope; 14.3 Characteristics; 14.4–14.6 Standard vs Behavioural Finance; 14.9 Decision-making Errors and Biases; 14.10 Heuristics and Biases)

---

## Q8. A company needs ₹5,00,000 for acquiring a new plant. Options: (i) 50,000 equity shares of ₹10 each; (ii) 25,000 equity shares of ₹10 each and 2,500 debentures of ₹100 each bearing 8% interest; (iii) 25,000 equity shares of ₹10 each and 2,500 preference shares of ₹100 each bearing 8% dividend. EBIT is ₹1,00,000 and tax rate 50%. Calculate EPS for each option and suggest which is best.

**Given.** Funds required ₹5,00,000. EBIT ₹1,00,000. Tax rate 50%.
- **Option (i):** 50,000 equity shares of ₹10.
- **Option (ii):** 25,000 equity shares of ₹10 (₹2,50,000) + 2,500 8% debentures of ₹100 (₹2,50,000).
- **Option (iii):** 25,000 equity shares of ₹10 (₹2,50,000) + 2,500 8% preference shares of ₹100 (₹2,50,000).

**Computation of EPS**

| Particulars | (i) All equity (₹) | (ii) Equity + 8% Debentures (₹) | (iii) Equity + 8% Preference (₹) |
|---|---|---|---|
| EBIT | 1,00,000 | 1,00,000 | 1,00,000 |
| Less: Interest on debentures (8% × 2,50,000) | – | 20,000 | – |
| Earnings before tax (EBT) | 1,00,000 | 80,000 | 1,00,000 |
| Less: Tax @ 50% | 50,000 | 40,000 | 50,000 |
| Earnings after tax (EAT) | 50,000 | 40,000 | 50,000 |
| Less: Preference dividend (8% × 2,50,000) | – | – | 20,000 |
| Earnings available to equity shareholders | 50,000 | 40,000 | 30,000 |
| Number of equity shares | 50,000 | 25,000 | 25,000 |
| **EPS = Earnings for equity ÷ No. of shares** | **₹1.00** | **₹1.60** | **₹1.20** |

**Suggestion.** **Option (ii), equity plus 8% debentures, is best**, because it gives the highest EPS of **₹1.60**.

**Reasons**
1. **Favourable financial leverage.** The return on investment is EBIT ÷ capital = 1,00,000 ÷ 5,00,000 = **20%**. The debentures cost only 8% before tax, and **4% after tax** (8% × (1 − 0.5)). The surplus goes to the equity shareholders.
2. **Tax shield.** Interest is tax-deductible: ₹20,000 of interest reduces tax by ₹10,000. The preference dividend is paid out of after-tax profit, with no tax saving. So option (iii) gives a lower EPS (₹1.20) than option (ii), even though both have the same 8% rate and the same number of equity shares.
3. **Option (i)** has no leverage, and the earnings are spread over twice as many shares, so EPS is lowest (₹1.00).

**Caution.** Option (ii) adds **financial risk**: interest of ₹20,000 must be paid whatever the EBIT. DFL = EBIT ÷ (EBIT − I) = 1,00,000 ÷ 80,000 = 1.25. If EBIT fell below 8% of capital employed, leverage would turn unfavourable. Option (ii) should be chosen as long as EBIT is expected to remain comfortably above the interest burden, and the firm can service and repay the debt.

Source: Block 3, Unit 11 – Leverage Analysis (Financial Leverage and EPS); Unit 10 – Capital Structure (10.4 Leverage or Trading on Equity, Illustration 10.1)

---
