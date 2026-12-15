# MMPC-010: Managerial Economics – Solved Paper, Term-End Examination June 2025

| Item | Details |
|---|---|
| Course | MMPC-010 Managerial Economics |
| Exam | Term-End Examination, June 2025 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | Attempt **any five** questions. All questions carry equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-010 study material. All numericals were verified with Python.

---

## Q1. How is present value calculated under the discounting principle? Explain with the help of an example.

### The discounting principle
"A rupee today is worth more than a rupee tomorrow." Money received today can be invested to earn interest, so it grows by the future date. Future receipts are also uncertain, and people prefer present consumption. **Future cash flows must therefore be converted into their present value (PV)** before they can be compared with present outlays or with each other. The rate used is the **discount rate**, which is the opportunity cost of funds (interest rate or required rate of return).

### Formulae
- **Compounding (future value):** FV = PV (1 + i)ⁿ
- **Discounting (present value):** **PV = FVₙ / (1 + i)ⁿ**, where 1/(1+i)ⁿ is the **discount factor**.
- **PV of a stream of cash flows:** PV = Σ Rₜ / (1 + i)ᵗ
- **PV of an annuity** (equal R for n years): PV = R × [1 − (1+i)⁻ⁿ] / i
- **PV of a perpetuity:** PV = R / i
- **Net present value:** NPV = Σ Rₜ/(1+i)ᵗ − initial cost. Accept the project if NPV > 0.

### Example 1 – single sum
Rs 1,10,000 to be received after one year, with i = 10%:
PV = 1,10,000 / 1.10 = **Rs 1,00,000**.
A rational manager is indifferent between Rs 1,00,000 now and Rs 1,10,000 after a year. Any amount above Rs 1,00,000 today is preferable.

### Example 2 – project decision
A machine costs Rs 1,40,000 and yields net cash inflows of Rs 50,000, Rs 60,000 and Rs 70,000 at the end of years 1, 2 and 3. Discount rate 10%.

| Year | Cash inflow (Rs) | Discount factor 1/(1.1)ᵗ | PV (Rs) |
|---|---|---|---|
| 1 | 50,000 | 0.9091 | 45,454.55 |
| 2 | 60,000 | 0.8264 | 49,586.78 |
| 3 | 70,000 | 0.7513 | 52,592.04 |
| **Total PV** | 1,80,000 | | **1,47,633.36** |
| Less: cost | | | 1,40,000.00 |
| **NPV** | | | **+7,633.36** |

The undiscounted inflows (Rs 1,80,000) exceed the cost by Rs 40,000, but in present-value terms the surplus is only Rs 7,633. NPV is positive, so the machine is worth buying. If the discount rate were much higher, NPV could become negative. This shows why discounting matters.

### Uses in managerial decisions
Capital budgeting (NPV, IRR, profitability index); comparing projects with different timings of cash flows; lease vs buy; valuation of bonds, shares and firms (value of the firm = PV of expected future profits); deciding instalment versus cash prices.

### Conclusion
Under the discounting principle, future values are divided by (1 + i)ⁿ to obtain present value. This makes amounts at different dates comparable and is the basis of sound investment decisions.

**Source:** Block 1, Unit 1 – Scope and Methods of Managerial Economics (Discounting principle); Unit 2 – Objective of the Firm (value of the firm)

---

## Q2. How is decision taken under risk? Differentiate between risk averse and risk-seeking behaviour.

### Decision under risk
- **Certainty:** the outcome of each alternative is known.
- **Risk:** several outcomes are possible and their **probabilities are known or can be estimated** (from past data or judgement).
- **Uncertainty:** the probabilities are unknown.

**Key terms:**
- **Strategy:** an alternative course of action, for example building a modern plant, launching a new marketing programme, or redesigning the product.
- **State of nature:** a future condition outside the manager's control that affects results, for example boom, normal or recession; no, moderate or rapid inflation.
- **Outcome (payoff):** the gain or loss from a strategy and state-of-nature combination. These are arranged in a **payoff matrix**.

### Risk–return evaluation statistics
1. **Expected value (return):** μ = Σ pᵢ Xᵢ
2. **Standard deviation (absolute risk):** σ = √[Σ pᵢ (Xᵢ − μ)²]
3. **Coefficient of variation (risk per rupee of return):** v = σ/μ

**IGNOU example:** Two investments, each costing Rs 100 for a 5-year life. Probabilities: no inflation 0.2, moderate 0.5, rapid 0.3. Outcomes are the PV of net profits.

| State (p) | Investment I | Investment II |
|---|---|---|
| No inflation (0.2) | 100 | 150 |
| Moderate (0.5) | 200 | 200 |
| Rapid (0.3) | 400 | 250 |
| **Expected value μ** | 0.2(100)+0.5(200)+0.3(400) = **240** | 0.2(150)+0.5(200)+0.3(250) = **205** |
| **σ** | √[0.2(140)²+0.5(40)²+0.3(160)²] = √12,400 = **111.36** | √[0.2(55)²+0.5(5)²+0.3(45)²] = √1,225 = **35** |
| **CV = σ/μ** | **0.46** | **0.17** |

Investment I has a higher expected return (240 vs 205) but much higher risk, both absolute (σ) and per rupee (CV 0.46 vs 0.17). There is a **risk–return trade-off**. The choice depends on the decision-maker's **attitude towards risk**.

**Other techniques:**
- Expected-value rule (risk-neutral).
- **Expected utility** (maximise Σ pᵢ U(Xᵢ)).
- Mean–variance (μ–σ) rules: choose higher μ for the same σ, or lower σ for the same μ.
- CV for alternatives of different size.
- **Risk-adjusted discount rate**, **certainty-equivalent** approach.
- **Decision trees** for sequential decisions.
- Sensitivity and simulation analysis.

### Risk-averse vs risk-seeking behaviour
| Basis | Risk averter | Risk seeker | Risk neutral |
|---|---|---|---|
| Choice between investments with the **same expected return** | Selects the **less risky** one | Selects the **riskier** one | **Indifferent** |
| Utility of money | **Diminishing marginal utility** – concave utility function | **Increasing marginal utility** – convex utility function | Constant marginal utility – linear |
| Certainty equivalent vs expected value | CE < expected value (pays a **risk premium** to avoid risk) | CE > expected value | CE = expected value |
| Typical behaviour | Buys insurance; prefers FDs, blue chips; diversifies; demands a higher return for higher risk | Gambles and buys lottery tickets; speculative trading; start-ups and venture bets | Decides purely on expected monetary value |
| In the example above | Likely to choose **Investment II** (lower CV) | Likely to choose **Investment I** (higher return, higher risk) | Chooses Investment I (higher μ) |

Most managers and investors are **risk averse** for large stakes, but the same person may seek risk for small stakes (buying a lottery ticket while also buying insurance).

### Conclusion
Under risk, managers estimate probabilities of outcomes, compute the expected value, standard deviation and coefficient of variation, and then choose according to their risk preference. A risk averter trades some return for safety. A risk seeker accepts higher variability for a chance of higher gains.

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Section 3.10 Decision under Risk)

---

## Q3. Write short notes on the following: (a) Income as a determinant of demand (b) Tastes and Preferences as determinants of demand

### (a) Income as a determinant of demand
- The **demand function** is Qd = f(Pₓ, Y, Pᵣ, T, A, E, N, …). Consumer **income (Y)** is a key shift factor. A change in income **shifts the demand curve**.
- **Income elasticity of demand:** E_Y = %ΔQ / %ΔY.
- **Classification of goods:**
  | Type | E_Y | Effect of rising income | Examples |
  |---|---|---|---|
  | **Normal goods** | > 0 | Demand rises | Most goods |
  | – Necessities | 0 < E_Y < 1 | Demand rises less than proportionately | Food grains, soap, basic clothing |
  | – Luxuries | E_Y > 1 | Demand rises more than proportionately | Cars, air travel, branded jewellery, restaurants |
  | **Inferior goods** | < 0 | Demand falls | Coarse grains, low-quality goods, public-bus travel when people shift to cars |
- **Engel's law:** As income rises, the **proportion** of income spent on food falls.
- **Income distribution** also matters. A more equal distribution raises demand for mass-consumption goods.
- **Managerial use:**
  - forecasting demand as GDP and per-capita incomes grow;
  - product-line planning (luxury products in high-income markets);
  - recession planning, since luxury and durable demand falls sharply;
  - market segmentation by income class (premium vs economy brands).
- **Example:** India's rising middle-class income boosted demand for two-wheelers, cars, air travel and packaged foods.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis; Unit 5 – Demand Elasticity

### (b) Tastes and Preferences as determinants of demand
- **Tastes and preferences (T)** reflect consumers' likes and dislikes for products. They are shaped by:
  - fashion, customs, habits, culture and religion;
  - lifestyle;
  - advertising and branding;
  - demonstration effects and social influences;
  - health awareness;
  - age and gender.
- A favourable change in tastes **shifts demand to the right** at every price. An unfavourable change shifts it to the left.
- **Examples:**
  - Growing health consciousness raised demand for organic food, millets, green tea and fitness products, and reduced demand for sugary drinks.
  - Fashion cycles in garments.
  - The shift from feature phones to smartphones.
  - The jute-to-plastic packaging shift.
- **Related effects:**
  - *Bandwagon effect:* buying because others buy.
  - *Snob effect:* demand falls as a product becomes common.
  - *Veblen effect:* conspicuous consumption, where demand rises with price.
- **Managerial implications:**
  - Firms try to **shape tastes** through advertising, brand building, celebrity endorsements and product innovation.
  - Market research tracks preference changes.
  - Tastes are difficult to quantify. Demand models use proxies such as advertising expenditure, time trends and survey indices.
  - Products must be redesigned as tastes change, otherwise demand declines.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis (Determinants of demand)

---

## Q4. Describe the estimation of demand using regression analysis. Explain how regression analysis is used for managerial decision-making.

### Regression analysis
**Regression analysis** is a statistical technique for estimating the **mathematical relationship between a dependent variable and one or more explanatory (independent) variables**.
- **Simple regression:** Y = a + bX. Here a is the **intercept** (the value of Y when X = 0) and b is the **slope** (ΔY/ΔX).
- **Multiple regression:** Y = a + b₁X₁ + b₂X₂ + … + bₖXₖ.

### Steps in estimating demand by regression
1. **Identify the variables (specify the model).** The dependent variable is quantity demanded (Qd). Explanatory variables are those suggested by theory: own price, income, prices of substitutes and complements, advertising, population, tastes (proxies), and seasonal dummies.
2. **Collect data.**
   - **Time-series data:** the same firm or market over several periods.
   - **Cross-section data:** many markets or consumers at one time.
   - Sources: company records, surveys, government statistics.
   - Adjust for inflation (use real prices or income) and convert qualitative variables to dummies.
3. **Specify the functional form.**
   - **Linear:** Q = a + bP + cY + dA. Coefficients show the absolute change in Q per unit change in each X.
   - **Power (multiplicative):** Q = aP^b Y^c. Take logs: ln Q = ln a + b ln P + c ln Y. Here **b and c are directly the elasticities** (constant elasticity).
4. **Estimate the parameters** by **ordinary least squares (OLS)**, which minimises Σ(Y − Ŷ)².
   - b = Σ(X − X̄)(Y − Ȳ) / Σ(X − X̄)²
   - a = Ȳ − bX̄
5. **Test the results:**
   - **Signs** match theory (negative for price, positive for income for normal goods).
   - **t-tests** for significance of coefficients.
   - **R²** (coefficient of determination): the proportion of variation explained.
   - **F-test** for overall significance.
   - Standard error of the estimate.
   - Check for problems: multicollinearity, autocorrelation, heteroscedasticity, the identification problem.
6. **Use the equation** for forecasting and decisions.

### Worked example (illustrative data; computed by OLS)
| Price P (Rs) | 10 | 12 | 14 | 16 | 18 | 20 |
|---|---|---|---|---|---|---|
| Quantity Q ('000 units) | 100 | 92 | 85 | 76 | 70 | 61 |

- P̄ = 15, Q̄ = 80.67. Σ(P−P̄)(Q−Q̄) = −270 and Σ(P−P̄)² = 70.
- **b = −270/70 = −3.857** and **a = 80.67 − (−3.857 × 15) = 138.52**.
- **Estimated demand: Q = 138.52 − 3.857P**, with R² = 0.998.
- **Interpretation:** each Rs 1 rise in price reduces demand by about 3,857 units.
- **Forecast:** at P = Rs 15, Q = 80.67 thousand units.
- **Point elasticity at P = 15:** e = b × P/Q = −3.857 × 15/80.67 = **−0.72**. Demand is inelastic here, so a small price rise would increase total revenue.

### Uses of regression analysis in managerial decision-making
| Use | Explanation |
|---|---|
| **Demand forecasting** | Predict sales for production, inventory, capacity and manpower planning |
| **Measuring elasticities** | Price, income, cross and advertising elasticities for pricing and marketing decisions |
| **Pricing decisions** | Estimate the effect of price changes on volume and revenue; set profit-maximising price (MR = MC) |
| **Advertising and promotion budgets** | Estimate the sales response to advertising |
| **Cost estimation** | Estimate cost functions (C = a + bQ, or cubic) to find fixed cost, marginal cost and break-even point |
| **Production function estimation** | Cobb–Douglas, to measure returns to scale and input productivity |
| **Capacity and investment planning** | Long-term trend and causal forecasts |
| **Identifying key drivers** | Which variables significantly affect sales (income, competitor price, season) |
| **What-if analysis** | Effect of changes in income or competitor prices on demand |

**Limitations:**
- It needs adequate, reliable data.
- It assumes the past relationship continues.
- It shows association, not necessarily causation.
- Statistical problems (multicollinearity, autocorrelation, identification) can arise.

### Conclusion
Regression analysis turns past data into a quantitative demand equation, through specification, data collection, functional form, OLS estimation and testing. It gives managers numerical estimates for forecasting, elasticity measurement, pricing, promotion and cost decisions.

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Sections 3.7–3.9 Regression Analysis); Block 2, Unit 6 – Demand Estimation and Forecasting

---

## Q5. Explain the following in short run using diagrams: (a) TC = TFC + TVC (b) ATC = AFC + AVC

### Short run
In the short run, some inputs (plant, machinery, management) are **fixed**, and others (labour, raw materials, power) are **variable**. Costs are therefore divided into fixed and variable components.

### (a) TC = TFC + TVC
- **Total fixed cost (TFC):** costs that **do not change with output** and are incurred even at zero output (rent, depreciation, interest on capital, salaries of permanent staff, insurance). Diagram: a **horizontal straight line** parallel to the output axis.
- **Total variable cost (TVC):** costs that **vary with output** (raw materials, direct labour, power, fuel). TVC = 0 at zero output. Diagram: TVC **starts at the origin** and rises. It first rises at a **decreasing rate** (increasing returns to the variable factor), then at an **increasing rate** (diminishing returns), giving an inverse-S shape.
- **Total cost (TC) = TFC + TVC.** Diagram: TC has **the same shape as TVC** but starts from the level of TFC on the cost axis. The **vertical distance between TC and TVC is constant and equal to TFC** at every output.

**Diagram (described):** Output (Q) is on the x-axis and cost on the y-axis. TFC is a horizontal line at height F. TVC is an inverse-S curve from the origin. TC is the TVC curve shifted up by F, so it runs parallel to TVC, starting at F.

**Numerical illustration** (TFC = 100):
| Q | TFC | TVC | TC | AFC | AVC | ATC | MC |
|---|---|---|---|---|---|---|---|
| 0 | 100 | 0 | 100 | – | – | – | – |
| 1 | 100 | 50 | 150 | 100.0 | 50.0 | 150.0 | 50 |
| 2 | 100 | 90 | 190 | 50.0 | 45.0 | 95.0 | 40 |
| 3 | 100 | 120 | 220 | 33.3 | 40.0 | 73.3 | 30 |
| 4 | 100 | 160 | 260 | 25.0 | 40.0 | 65.0 | 40 |
| 5 | 100 | 220 | 320 | 20.0 | 44.0 | 64.0 | 60 |
| 6 | 100 | 300 | 400 | 16.7 | 50.0 | 66.7 | 80 |

### (b) ATC = AFC + AVC
Dividing TC = TFC + TVC by Q gives **ATC = AFC + AVC**.
- **AFC = TFC/Q:** falls continuously as output rises, because fixed cost is spread over more units. It approaches the x-axis but never touches it. It is a **rectangular hyperbola** (AFC × Q = constant).
- **AVC = TVC/Q:** **U-shaped.** It falls at first (increasing returns to the variable factor), reaches a minimum, then rises (diminishing returns), reflecting the **law of variable proportions**.
- **ATC (AC) = AFC + AVC:** **U-shaped.** It is the vertical sum of AFC and AVC. The **gap between ATC and AVC = AFC**, which narrows as output rises because AFC falls. ATC reaches its minimum **at a higher output than AVC** (in the table, AVC is lowest at Q = 3–4 and ATC at Q = 5), because falling AFC continues to offset rising AVC for a while.
- **MC = ΔTC/ΔQ = ΔTVC/ΔQ:** U-shaped. It **cuts AVC and ATC from below at their minimum points**.

**Diagram (described):** Output on the x-axis and cost per unit on the y-axis. AFC is a downward-sloping hyperbola. AVC is a U-curve. ATC is a higher U-curve whose distance above AVC shrinks with output. MC is a U-curve passing through the minima of AVC and ATC.

### Managerial significance
- The minimum of AVC is the **shut-down point**.
- The minimum of ATC is the long-run break-even point under competition.
- Spreading fixed costs (raising output) lowers AFC.
- Short-run pricing must at least cover AVC.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis

---

## Q6. Explain long-run cost functions.

### Meaning
In the long run, **all inputs are variable**. The firm can choose any plant size, so **there are no fixed costs** in the long run. The long run is a **planning horizon**, and the long-run cost curve is called the **planning curve**. It shows the **minimum cost of producing each output when the firm can adjust its plant size optimally**.

### Derivation of LRAC – the envelope curve
- Suppose the firm can choose among plant sizes 1 (small), 2 (medium), 3 (large) and 4 (very large), each with its own short-run average cost curve (SRAC₁…SRAC₄).
- For each output, the firm chooses the plant giving the lowest average cost. *Example:* output Q₁ costs C₁ with plant 1 and C₂ with plant 2. Since C₁ < C₂, plant 1 is chosen and that point lies on the LRAC.
- With few discrete plant sizes, the LRAC is **scalloped**, made of the lowest segments of the SRACs.
- With **many plant sizes**, only a point or tiny arc of each SRAC touches the long-run curve. The **LRAC becomes a smooth U-shaped curve tangent to all the SRACs**. This is the **envelope curve**.
- **LRMC** is derived from LRAC. It cuts LRAC at its minimum point. At that point only: **SRAC = SRMC = LRAC = LRMC**, at the optimum plant (SRAC₄ in IGNOU's figure).

### Shape of LRAC and returns to scale
- **Falling part:** **economies of scale** (increasing returns to scale) from specialisation, technical indivisibilities, and managerial, marketing and financial economies.
- **Minimum point:** the **optimum plant size**, where all economies are fully exploited.
- **Rising part:** **diseconomies of scale** (decreasing returns), mainly from managerial inefficiencies, poorer control and feedback, communication and coordination problems.
- **Empirical evidence:** many industries show an **L-shaped LRAC**. Costs fall up to the **minimum efficient scale (MES)** and then stay roughly constant over a wide range.

### Long-run total and marginal cost
- **LRTC = LRAC × Q.** It starts from the origin (no fixed cost). It rises at a decreasing rate during economies of scale and at an increasing rate during diseconomies.
- **LRMC = ΔLRTC/ΔQ.** It is below LRAC while LRAC falls and above it while LRAC rises.
- **Cost elasticity Ec = %ΔTC/%ΔQ = LRMC/LRAC.** Ec < 1 means economies of scale. Ec > 1 means diseconomies.

### Uses of long-run cost functions
1. **Choosing plant size:** If the firm produces Q* on SRAC₃ at cost C₂ but SRAC₄ gives C₁ < C₂ at that output, expanding the plant raises total profit by (C₂ − C₁) × Q*.
2. **Capacity expansion and investment decisions.**
3. **Optimum firm size and industry structure:** a large MES relative to market demand leads to natural monopoly or oligopoly.
4. **Make-or-buy and merger decisions** (scale economies).
5. **Pricing for long-run survival:** price must cover LRAC.

### Estimation
Long-run cost functions are estimated by:
- **cross-section regression** across plants of different sizes;
- the **engineering method** (technical estimates);
- the **survivor technique** (Stigler): sizes whose share of industry output grows are efficient.

### Conclusion
The long-run cost function is the firm's planning curve, the envelope of short-run curves. Its U or L shape reflects economies and diseconomies of scale. It guides decisions on plant size, expansion and optimum scale.

**Source:** Block 3, Unit 9 – Long Run Cost Analysis (Sections 9.2–9.3)

---

## Q7. Explain the characteristics of Monopoly. How is equilibrium price and output determined under monopoly in the long run?

### Meaning
**Monopoly** is a market with a **single seller** of a product that has **no close substitutes**, protected by **barriers to entry**. The firm is the industry.

### Characteristics of monopoly
1. **Single seller (firm = industry):** the monopolist faces the entire market demand.
2. **No close substitutes:** cross elasticity of demand with other goods is very low.
3. **Barriers to entry**, which can be:
   - **legal:** patents, copyrights, licences, government franchise (e.g., Indian Railways);
   - **control of essential raw materials**;
   - **economies of scale** leading to a natural monopoly (power and water distribution);
   - large capital requirements, brand loyalty, network effects.
4. **Price maker:** the monopolist sets price **or** quantity, but not both, because it is constrained by the demand curve.
5. **Downward-sloping demand (AR) curve,** with **MR below AR**. MR = P(1 − 1/|e|). The monopolist always produces on the **elastic** part of demand (where MR > 0).
6. **Possibility of supernormal profit even in the long run**, because entry is blocked.
7. **Price discrimination is possible** if markets can be separated.
8. **No supply curve:** there is no unique price–quantity relation independent of demand.
9. **Imperfect information** for buyers; little or no rivalry.

### Equilibrium conditions
- **Profit maximisation:** **MR = MC**, with MC cutting MR from below (rising MC or MC slope > MR slope).
- Price is read from the demand curve: **P > MR = MC**, so P > MC. There is allocative inefficiency and a deadweight loss.

### Long-run equilibrium of the monopolist
- In the long run, the monopolist can **adjust plant size**. Entry is blocked, so **supernormal profit can persist**.
- **Condition:** **MR = LMC = SMC**. Price P is on AR at that output, and **P ≥ LAC** (otherwise it leaves the industry).
- At equilibrium output Qₘ, the monopolist operates the plant (SAC) that is **tangent to LAC at Qₘ**. SMC = LMC = MR at Qₘ.
- **Long-run profit** = (P − LAC) × Qₘ > 0 as long as demand allows.

**Diagram (described):**
- Price/cost on the y-axis and output on the x-axis.
- A downward-sloping AR (D) and a steeper MR below it. U-shaped LAC and LMC, with an SAC and SMC tangent to LAC at Qₘ.
- MR intersects LMC (and SMC) at point E, which gives Qₘ. Going up to AR gives price Pₘ.
- Average cost at Qₘ is C (on LAC = SAC). The rectangle Pₘ–C × Qₘ is supernormal profit.

**Features of long-run equilibrium:**
1. **Supernormal profits persist** because of barriers to entry. Under perfect competition, entry would eliminate them.
2. The monopolist **need not produce at the minimum point of LAC**. It may operate:
   - a **sub-optimal plant below capacity** (if demand is small: falling part of LAC), which leaves **excess capacity**;
   - the **optimal plant at minimum LAC** (if MR = LMC there);
   - a **super-optimal plant beyond the minimum** (if demand is large: rising part of LAC).
3. **Output is lower and price higher** than under perfect competition (P > LMC). There is a deadweight welfare loss.
4. If the monopolist is making losses (P < LAC) in the long run, it will exit.

### Regulation
Because of these effects, monopolies are regulated through price caps, rate-of-return regulation and competition law (Competition Commission of India), or by public ownership.

### Conclusion
A monopoly is a single seller with no close substitutes, protected by entry barriers and with price-making power. In the long run, it sets output where MR = LMC = SMC and charges the price given by demand. Supernormal profits can persist, and the plant need not be of optimum size.

**Source:** Block 4, Unit 11 – Market Structure and Barriers to Entry; Pricing under Pure Competition and Pure Monopoly (Section 11.5 and monopoly equilibrium)

---

## Q8. Explain third degree price discrimination giving real life examples.

### Meaning
**Third-degree price discrimination (market segmentation)** means charging **different prices to different groups (segments) of buyers** for the same product. The groups are based on **what type of consumer is buying** (identifiable attributes such as age, occupation, location or time), not on how much is bought. Costs of supply are the same.

### Conditions
1. **Monopoly power:** the seller has control over price.
2. **Separable markets with no resale (arbitrage):** goods sold in the cheap market cannot be resold in the dear market. This is enforced through ID checks, photo passes, and the personal nature of services.
3. **Different price elasticities of demand** in the segments.
4. Segmentation cost < extra profit.

### Equilibrium (profit maximisation)
- **Total output:** where aggregate MR (MR₁ + MR₂, summed horizontally) = MC.
- **Allocation between markets:** **MR₁ = MR₂ = MC**.
- Since MR = P(1 − 1/|e|), **P₁(1 − 1/e₁) = P₂(1 − 1/e₂)**. The **higher price is charged in the market with less elastic demand**.

**Example:** MC = Rs 20. Market A has |e| = 2 and Market B has |e| = 4.
- P_A = 20/(1 − ½) = **Rs 40**.
- P_B = 20/(1 − ¼) = **Rs 26.67**.
- The less elastic market A pays more.

### Real-life examples
| Basis of segmentation | Examples |
|---|---|
| **Age / status** | Senior-citizen and student concessions in railways, buses, airlines; children's tickets in cinemas and amusement parks; student discounts on software |
| **Customer type** | Business vs leisure travellers (airline fare classes, refundable fares); corporate vs individual pricing; academic vs commercial software licences |
| **Geography** | Lower prices of drugs or books in India than in the US; export prices below domestic prices (dumping); urban vs rural pricing; different state-wise prices of cement |
| **Time (peak-load pricing)** | Delhi Metro fares higher in peak hours; hill-station hotels costlier in summer; surge pricing by Uber/Ola; matinée vs evening shows; off-season airfares; electricity time-of-day tariffs |
| **End use** | Electricity tariffs for domestic, commercial and industrial use; domestic vs commercial LPG cylinders; subsidised fertiliser-grade urea vs industrial urea |
| **Membership / channel** | Members-only prices (Amazon Prime), app-only discounts, loyalty programmes |
| **Dual pricing** | Different entry fees for Indian and foreign tourists at the Taj Mahal and other monuments |

**IGNOU illustration:** Students pay for travel themselves and have elastic demand. Business travellers charge fares to their employers and have inelastic demand. The travel company therefore prices higher to business travellers and lower to students. Delhi Metro's Dwarka–Saket fare (Rs 45 in the 9–11 a.m. rush versus Rs 40 later) reflects **inelastic rush-hour demand**.

### Dangers and limits
- **Arbitrage:** students reselling cheap tickets. Sellers prevent this with ID checks and photo passes.
- **Rivals undercutting** the high-price segment.
- Possible only in **imperfectly competitive markets** with entry barriers (brands, differentiation, scale economies, patents).

### Welfare aspects
- It can increase total output and serve low-income groups who would otherwise be priced out (cheaper fares for students, cheaper medicines in poor countries).
- It transfers part of consumer surplus to producers.
- It may be considered unfair.

### Conclusion
Third-degree price discrimination divides the market into groups with different elasticities and charges more to the less elastic group, with MR equal in all markets. It is widely practised in transport, entertainment, utilities, tourism and pharmaceuticals.

**Source:** Block 4, Unit 13 – Pricing Strategies (Sections 13.3–13.4)
