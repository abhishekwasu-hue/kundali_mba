# MMPC-010: Managerial Economics – Solved Paper, Term-End Examination December 2022

| Item | Details |
|---|---|
| Course | MMPC-010 Managerial Economics |
| Exam | Term-End Examination, December 2022 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | Attempt **any five** questions. All questions carry equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-010 study material. All numericals were verified with Python.

---

## Q1. Describe derivatives and partial derivatives as optimising techniques used in Managerial Economics.

### Why calculus?
Managers try to **maximise** profit, revenue or output, or **minimise** cost. When these objectives can be expressed as functions (TR = f(Q), TC = g(Q), π = h(Q)), **differential calculus** finds the optimum quickly. The **derivative** is the mathematical counterpart of the economic idea of **marginal** (MR, MC, MP).

### Derivative
- For y = f(x), the **derivative dy/dx** is the **rate of change of y with respect to a very small change in x**. It is the limit of Δy/Δx as Δx → 0, and equals the **slope** of the function at a point.
- **Marginal concepts:** MR = dTR/dQ, MC = dTC/dQ, MP_L = dQ/dL.
- **Basic rules:**
  - constant rule: d(c)/dx = 0;
  - power rule: d(axⁿ)/dx = n·a·xⁿ⁻¹;
  - sum and difference rules;
  - product rule;
  - quotient rule;
  - chain rule.

### Optimisation with one variable
| Condition | Maximum | Minimum |
|---|---|---|
| First order (necessary; **equilibrium**) | dy/dx = 0 | dy/dx = 0 |
| Second order (sufficient; **stability**) | d²y/dx² < 0 | d²y/dx² > 0 |

**Example (IGNOU):** Demand P = 45 − 0.5Q and AC = Q² − 8Q + 57 + 2/Q.
- **Revenue maximisation:** TR = 45Q − 0.5Q². dTR/dQ = 45 − Q = 0 gives **Q = 45**. d²TR/dQ² = −1 < 0, so this is a maximum.
- **Profit maximisation:** TC = Q³ − 8Q² + 57Q + 2, so π = −Q³ + 7.5Q² − 12Q − 2.
  - dπ/dQ = −3Q² + 15Q − 12 = 0, so Q² − 5Q + 4 = 0, giving **Q = 1 or Q = 4**.
  - d²π/dQ² = −6Q + 15. At Q = 1 it is +9 (a minimum, π = −7.5). At Q = 4 it is −9 (a **maximum**).
  - At Q = 4, P = Rs 43 and **π = Rs 6**.
- The first-order condition alone gave two answers. The second-order condition identified the true maximum. This also shows the economic rule **MR = MC with MC rising**.

### Partial derivatives
- Most business functions depend on **several variables**: Q = f(L, K); π = f(X, Y) for two products; Qd = f(P, Y, A).
- A **partial derivative** measures the **rate of change of the function with respect to one variable, holding all other variables constant**. It is written ∂y/∂x₁.
- To compute it, treat the other variables as constants and differentiate in the usual way. Partial derivatives are themselves functions of all the variables.
- **Second-order partial derivatives:** ∂²y/∂x₁², ∂²y/∂x₂², and the **cross-partial** ∂²y/∂x₁∂x₂.
- **Economic meaning:**
  - ∂Q/∂L = MP_L and ∂Q/∂K = MP_K.
  - ∂Qd/∂P, ∂Qd/∂Y and ∂Qd/∂A show the separate effects of price, income and advertising. With P/Q and similar terms, these give elasticities.

**Example (production):** Q = 10L^0.5K^0.5.
- ∂Q/∂L = 5(K/L)^0.5 and ∂Q/∂K = 5(L/K)^0.5.
- At L = 4 and K = 16: Q = 80, **MP_L = 10, MP_K = 2.5**, and MRTS = MP_L/MP_K = 4.

### Optimisation with two or more variables
- **First-order conditions:** all first partial derivatives equal zero (∂π/∂X = 0, ∂π/∂Y = 0).
- **Second-order conditions for a maximum:** π_XX < 0, π_YY < 0, and π_XX·π_YY − (π_XY)² > 0. For a minimum, π_XX > 0 and the same determinant condition.

**Example (two products):** π = 160X − 3X² − 2XY − 2Y² + 120Y − 18.
- ∂π/∂X = 160 − 6X − 2Y = 0
- ∂π/∂Y = 120 − 2X − 4Y = 0
- Solving: **X = 20, Y = 20**, and **π = Rs 2,782**.
- Second order: π_XX = −6 < 0, π_YY = −4, π_XY = −2. Then (−6)(−4) − (−2)² = 20 > 0, so this is a **maximum**.

### Constrained optimisation
When there is a constraint, the **Lagrange multiplier** method forms ℒ = f(x, y) + λ[g(x, y) − c] and sets its **partial derivatives** with respect to x, y and λ to zero. Partial derivatives are therefore also the tool for constrained problems. λ gives the shadow price of the constraint.

### Uses in managerial economics
Profit-maximising output and price; revenue and sales maximisation; cost minimisation (minimum AC where MC = AC); optimal input use (MRP = factor price); multi-product and multi-plant decisions; elasticities; least-cost combinations; advertising budgets.

### Limitations
Calculus requires continuous, differentiable functions. Real data may be discrete, and estimated functions are approximations. Corner solutions and inequality constraints need linear programming.

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Sections 3.3–3.6: Derivatives, Partial Derivatives, Optimisation)

---

## Q2. Briefly explain regression analysis. Describe how the regression analysis is used for managerial decisions.

### Regression analysis
- A statistical technique to estimate the **mathematical relationship between a dependent variable and one or more explanatory variables**, using actual data.
  - **Dependent variable:** the variable to be explained (sales, cost).
  - **Explanatory (independent) variables:** variables believed to cause its variation (price, income, advertising, output).
- **Simple linear regression:** Y = a + bX.
  - **a** is the **intercept**: the value of Y when X = 0. In a cost function, this is fixed cost.
  - **b** is the **slope** = ΔY/ΔX: the change in Y per unit change in X. In a cost function, this is marginal cost.
- **Multiple regression:** Y = a + b₁X₁ + b₂X₂ + … + bₖXₖ.
- **Non-linear (power) forms:** Q = aP^bY^c. Taking logs gives a linear form, and the coefficients are elasticities.
- **Estimation by ordinary least squares (OLS):** choose a and b to minimise Σ(Y − Ŷ)², the sum of squared residuals.
  - b = Σ(X − X̄)(Y − Ȳ)/Σ(X − X̄)²
  - a = Ȳ − bX̄
- **Testing:**
  - **R²** (share of variation explained);
  - **standard errors and t-tests** of coefficients;
  - the **F-test**;
  - signs consistent with theory;
  - checks for multicollinearity, autocorrelation, heteroscedasticity and the identification problem.

### Steps
1. Identify the variables.
2. Collect data (time-series or cross-section).
3. Specify the functional form (linear or power).
4. Estimate by OLS.
5. Test.
6. Use for prediction.

### Illustrative estimate
Price and sales data (P = 10, 12, 14, 16, 18, 20; Q = 100, 92, 85, 76, 70, 61 thousand units) give **Q = 138.52 − 3.857P** with R² = 0.998.
- Each Rs 1 price rise cuts sales by about 3,857 units.
- At P = 15, Q = 80.67 and point elasticity = −3.857 × 15/80.67 = −0.72 (inelastic).

### How regression is used for managerial decisions
| Decision area | Use of regression |
|---|---|
| **Demand forecasting** | Predict sales from price, income, advertising, competitors' prices and season. Basis for production, inventory, capacity, manpower and finance planning |
| **Pricing** | Measure price elasticity. Find whether a price change raises or lowers revenue. Set the profit-maximising price |
| **Advertising and promotion** | Measure the sales response to advertising and optimise the budget |
| **Competitive analysis** | Cross elasticities with rivals' prices show how strongly rivals' moves affect sales |
| **Cost estimation** | Estimate linear, quadratic or cubic cost functions. Find fixed cost, MC, minimum AC, break-even point and economies of scale |
| **Production analysis** | Estimate Cobb–Douglas functions for marginal productivities and returns to scale |
| **Investment and capacity planning** | Long-term causal forecasts (with GDP, population) |
| **Risk and sensitivity** | What-if analysis of changes in key drivers |
| **Performance evaluation** | Compare actual vs predicted results; find the factors behind deviations |

### Limitations
Results depend on data quality and correct specification. They show **association, not necessarily causation**. Relationships may change over time. There are statistical problems (multicollinearity, autocorrelation, identification).

### Conclusion
Regression analysis quantifies relationships between business variables. It turns theory and data into numerical estimates that managers use for forecasting, pricing, promotion, cost control and planning.

**Source:** Block 1, Unit 3 (Sections 3.7–3.9 Regression Analysis); Block 2, Unit 6 – Demand Estimation and Forecasting

---

## Q3. Identify the variables included in demand function and explain its impact on demand.

### Demand function (IGNOU)
> **Qd = f (Po, Pc, Ps, Yd, T, A, CR, R, E, N, O)**

### Variables and impact
| Variable | Impact on demand | Example |
|---|---|---|
| **Po – own price** | Inverse (law of demand); movement along the curve | A higher onion price reduces purchases |
| **Pc – price of complements** | Inverse: a dearer complement reduces demand for both | Higher petrol prices reduce car demand |
| **Ps – price of substitutes** | Direct: a dearer substitute raises demand for this good | Costlier coffee raises tea demand |
| **Yd – disposable income** | Direct for normal goods; inverse for inferior goods. Changes in income tax alter Yd | Rising incomes increase demand for cars and travel; demand for coarse grains falls |
| **T – tastes and preferences** | Shift demand as fashion, social pressure and technology change | Demand for bajra fell as people switched to rice and wheat; less smoking in the West; smart TVs displaced normal TVs |
| **A – advertising** (own, of complements, of substitutes) | Own advertising raises demand; complements' advertising raises it; substitutes' advertising reduces it | Heavy cola advertising |
| **CR – availability of credit** | Direct, mainly for consumer durables | Easy car or home loans and EMI schemes |
| **R – rate of interest** | Inverse for credit-financed purchases | Rising home-loan rates reduce housing demand |
| **E – expectations** (of prices and income) | An expected price rise increases current demand (purchases brought forward) | Stocking cigarettes or alcohol before Budget excise hikes |
| **N – population / number of buyers** | Direct; composition also matters | A larger young population raises smartphone demand |
| **O – other factors** | Season, weather, festivals, government policy, distribution | Umbrellas in the monsoon; sweets at Diwali |

### Movement vs shift
- A change in **own price** gives a **change in quantity demanded** (movement along the curve).
- A change in **any other variable** gives a **change in demand** (shift of the curve: right for an increase, left for a decrease).

### Controllable and uncontrollable variables
- **Controllable:** own price, advertising, product features, credit offers. Car makers now offer finance packages to influence CR and R.
- **Uncontrollable (external):** income, rivals' prices and advertising, tastes, population, interest rates, government policy. These must be **forecast**.

### Use
Estimating the demand function by regression measures the size of each effect (elasticities). This is the basis for forecasting, pricing, advertising and capacity decisions.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis (Section 4.2)

---

## Q4. Briefly explain production function with one variable input.

### Meaning
A production function with **one variable input** is the **short-run production function**: Q = f(L, K̄). Capital (plant, machinery) is **fixed**, and output is changed by varying only **labour** (the variable input). Its behaviour is governed by the **law of variable proportions**, also called the law of diminishing marginal returns.

### Product concepts
- **Total product (TP):** total output from a given quantity of labour.
- **Average product (AP_L) = TP/L.**
- **Marginal product (MP_L) = ΔTP/ΔL** (or ∂Q/∂L): the addition to TP from one more unit of labour.

### Illustration (capital fixed)
| Labour (L) | TP | AP = TP/L | MP = ΔTP | Stage |
|---|---|---|---|---|
| 1 | 10 | 10.00 | 10 | I |
| 2 | 24 | 12.00 | 14 | I |
| 3 | 39 | 13.00 | 15 (max MP) | I |
| 4 | 52 | 13.00 (max AP) | 13 (= AP) | I/II boundary |
| 5 | 60 | 12.00 | 8 | II |
| 6 | 64 | 10.67 | 4 | II |
| 7 | 64 | 9.14 | 0 (TP max) | II/III boundary |
| 8 | 60 | 7.50 | −4 | III |

### The law of variable proportions
"As equal increments of a variable input are added to a fixed input, beyond a point the marginal product of the variable input declines." Technology and the other inputs are held constant.

**Relationships:**
- When **MP > AP, AP rises**. When **MP = AP, AP is at its maximum**. When **MP < AP, AP falls**.
- When **MP > 0, TP rises**. When **MP = 0, TP is at its maximum**. When **MP < 0, TP falls**.
- MP reaches its maximum first, then AP, then TP.

**Three stages of production:**
| Stage | Range | Features | Reason |
|---|---|---|---|
| **I – increasing returns** | From zero to the point where AP is maximum (MP = AP) | TP rises at an increasing then decreasing rate; AP rising; MP > AP | The fixed factor is under-utilised; specialisation and better coordination |
| **II – diminishing returns** | From max AP to the point where MP = 0 (TP max) | TP rises at a diminishing rate; AP and MP both falling; MP positive | The fixed factor becomes relatively scarce |
| **III – negative returns** | Beyond TP max | TP falls; MP negative | Too many workers for the fixed plant (overcrowding) |

**Rational stage:** A firm will operate only in **Stage II** (L = 4 to 7 in the table).
- In Stage I, adding labour raises AP, so it pays to expand.
- In Stage III, MP is negative, so reducing labour would increase output.

The exact point within Stage II depends on prices. The firm hires labour until **MRP_L (= MP_L × MR) = wage** (VMP_L = w under competition).

**Diagram (described):**
- **Upper panel:** TP rises steeply, then more slowly, peaks at L = 7, then falls.
- **Lower panel:** an inverted-U MP curve that peaks first (L = 3), cuts AP at AP's peak (L = 4), and crosses the axis at L = 7. AP is an inverted U.
- Vertical lines at L = 4 and L = 7 separate Stages I, II and III.

### Managerial significance
- Determining the **optimal number of workers** (or variable input) for an existing plant.
- Explains why **short-run MC rises** (MC = w/MP_L) and AVC is U-shaped (AVC = w/AP_L).
- Warns against overcrowding fixed facilities, for example adding workers to a fixed number of machines or adding fertiliser to fixed land.
- Shows when expanding the fixed factor (long-run decision) becomes necessary.

**Source:** Block 3, Unit 7 – Production Function (Production function with one variable input)

---

## Q5. How is Break-even output determined? Explain with the help of break-even chart.

### Break-even output
The **break-even point (BEP)** is the output at which **total revenue equals total cost** (TR = TC). Profit is zero: the firm covers all fixed and variable costs. Below the BEP the firm makes a loss, and above it a profit.

### Algebraic determination (linear model)
Assume constant price P, constant AVC, and fixed TFC:
- TR = P·Q and TC = TFC + AVC·Q.
- At the BEP: P·Q = TFC + AVC·Q.
- **Q_BE = TFC / (P − AVC)**, where (P − AVC) is the **contribution margin per unit**.
- **BEP in sales value** = TFC / P/V ratio, where the P/V ratio = (P − AVC)/P.
- **Output for target profit π\*:** Q = (TFC + π\*)/(P − AVC).
- **Margin of safety** = actual sales − BEP sales.

**IGNOU example:** TFC = Rs 500, P = Rs 5, AVC = Rs 4.
- **Q_BE = 500/(5 − 4) = 500 units.**
- For a profit of Rs 10,000: Q = (500 + 10,000)/1 = **10,500 units**.

**Larger example:** TFC = Rs 2,00,000, P = Rs 50, AVC = Rs 30.
- Q_BE = 2,00,000/20 = **10,000 units** (sales Rs 5,00,000; P/V ratio 40%).
- At 15,000 units: profit = **Rs 1,00,000** and margin of safety = 5,000 units (33.3%).

### Break-even chart
**Construction:**
1. Output on the **x-axis** and costs and revenue (Rs) on the **y-axis**.
2. Draw the **TFC** line horizontally (Rs 2,00,000).
3. Draw the **TC** line starting at Rs 2,00,000 on the y-axis with slope AVC (Rs 30 per unit). At 20,000 units, TC = Rs 8,00,000.
4. Draw the **TR** line from the origin with slope P (Rs 50). At 20,000 units, TR = Rs 10,00,000.
5. **TR cuts TC at the BEP** (10,000 units, Rs 5,00,000).
6. The area between TR and TC **left of the BEP is the loss area**, and **right of the BEP is the profit area**. The angle between TR and TC is the **angle of incidence**: a wider angle means profits rise faster.

**Points read from the chart:**
| Output | TR | TC | Profit/(Loss) |
|---|---|---|---|
| 0 | 0 | 2,00,000 | (2,00,000) |
| 5,000 | 2,50,000 | 3,50,000 | (1,00,000) |
| **10,000** | **5,00,000** | **5,00,000** | **0 – BEP** |
| 15,000 | 7,50,000 | 6,50,000 | 1,00,000 |
| 20,000 | 10,00,000 | 8,00,000 | 2,00,000 |

### Non-linear break-even
If price falls with output (downward-sloping demand) and TC is cubic, TR is a curve and there are **two break-even points**. Profit is maximised between them, where MR = MC.

### Uses of the break-even chart
- profit planning;
- the effect of price changes (a price cut raises the BEP) and cost changes;
- the effect of projected declines in sales;
- make-or-buy and choice of plant (comparing cost structures and operating leverage);
- the margin of safety;
- communicating cost–volume–profit relationships.

### Limitations
- It assumes linear revenue and cost and constant price and AVC, valid only in a relevant range.
- It assumes a single product (or constant mix) and that all output is sold.
- It is static and short-run.
- Fixed costs may be stepped.
- It must therefore be used with caution.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis (Break-even analysis, break-even chart)

---

## Q6. Explain long-run cost functions.

### Meaning
In the long run, **all inputs are variable**, so the firm can choose any plant size, and **there are no fixed costs**. The long run is a **planning horizon**, and the long-run cost curve is called the **planning curve**. It shows the **minimum cost of producing each level of output when the plant size can be optimally adjusted**.

### Derivation of the LRAC (envelope curve)
- Suppose the firm can choose among plant sizes 1 (small) to 4 (very large), with short-run curves SRAC₁ to SRAC₄.
- For each output, it picks the plant with the lowest average cost. *Example:* Q₁ can be produced by plant 1 at C₁ or by plant 2 at C₂ > C₁, so plant 1 is chosen.
- With a few discrete plants, the LRAC is **scalloped**: the lowest segments of the SRACs (plant 1 for 0 to Q₂, plant 2 for Q₂ to Q₃, and so on).
- With many possible plant sizes, the LRAC is a **smooth U-shaped curve tangent to every SRAC**: the **envelope curve**. Firms plan to be on this curve.
- **LRMC** cuts LRAC at its minimum. At that point only, **SRAC = SRMC = LRAC = LRMC** (the optimum plant, SRAC₄).
- **Planning use:** If the firm produces Q\* on SRAC₃ at C₂ while SRAC₄ gives C₁ at Q\*, moving to plant 4 increases profit by **(C₂ − C₁) × Q\***.

### Shape and returns to scale
- **Falling LRAC:** **economies of scale** (increasing returns to scale).
  - Real economies: labour specialisation, technical indivisibility, inventory economies, marketing and managerial economies.
  - Pecuniary economies: bulk discounts, cheaper finance.
- **Minimum LRAC:** the **optimum plant size**, where all economies are exploited.
- **Rising LRAC:** **diseconomies of scale** (decreasing returns): managerial inefficiency, poor control and information feedback, communication and motivation problems.
- Empirical studies often find an **L-shaped LRAC**: costs fall up to the minimum efficient scale, then stay roughly constant.

### Long-run total and marginal cost
- **LRTC = LRAC × Q.** It starts from the origin.
- **LRMC = dLRTC/dQ.** It lies below LRAC while LRAC falls and above it when LRAC rises.
- **Cost elasticity Ec = %ΔTC/%ΔQ = LRMC/LRAC.** Ec < 1 means economies of scale, Ec = 1 constant returns, Ec > 1 diseconomies.

### Economies of scope
Cost savings from producing several products together (shared facilities, distribution, brand): C(X, Y) < C(X) + C(Y). This is another long-run cost advantage.

### Uses
- choice of **plant size** and capacity expansion;
- **minimum efficient scale** and industry structure (few firms if MES is large);
- **long-run pricing** (price must cover LRAC);
- mergers and diversification (economies of scale and scope);
- location and technology decisions.

**Source:** Block 3, Unit 9 – Long Run Cost Analysis (Sections 9.2–9.4)

---

## Q7. Explain different approaches of estimation of cost function. Discuss the functional forms of cost function.

### Approaches to estimating cost functions
The three main approaches are **accounting, engineering and econometric (statistical)**.

**1. Accounting method**
- Used by cost accountants. **Total cost is classified into fixed, variable and semi-variable costs**, which are estimated separately from inspection and experience.
  - Semi-variable costs are fixed over a range of output.
- TC, AC and MC for each output are then found by simple arithmetic.
- **Merits:** simple; uses existing records.
- **Limitations:** cumbersome, since it needs a detailed cost breakdown over a long period; it needs experience over a wide range of outputs; it records accounting (not opportunity) costs.

**2. Engineering method**
- Based on the **physical (technical) relationship between inputs and output** (the production function) and **input prices**.
- Engineers determine the **least-cost input combination** for each output. Each input quantity is multiplied by its price to build the cost function.
- **Assumes constant technology and factor prices**, so it is more relevant for the **short run**.
- **Merits:** useful when good historical data are lacking (e.g., new plants or processes); not limited to past observations.
- **Limitations:** needs sound engineering knowledge and detailed sampling under controlled conditions; ignores non-production costs (marketing, administration); technology and prices change over time.

**3. Econometric (statistical) method**
- The most widely used. **Historical cost and output data** are analysed by **regression**.
- **Data:**
  - **time-series** data of a firm whose capacity has not changed much gives a **short-run** cost function;
  - **cross-section** data of firms of different sizes, or time-series data of the whole industry, gives a **long-run** cost function.
- **Procedure:**
  1. identify the determinants of cost (output, input prices, technology, plant size);
  2. specify the functional form;
  3. estimate the chosen form by regression and choose the best fit using economic theory and statistical inference.

### Functional forms of the cost function
| Form | TC | AC | MC | Shape / interpretation |
|---|---|---|---|---|
| **Linear** | TC = a₁ + b₁Q | a₁/Q + b₁ | **b₁ (constant)** | TC is a straight line. AC declines and flattens towards MC. MC is constant. It fits operations within normal capacity and is used in break-even analysis |
| **Quadratic** | TC = a₂ + b₂Q + c₂Q² | a₂/Q + b₂ + c₂Q | **b₂ + 2c₂Q (rising)** | TC rises at an increasing rate. AC is U-shaped. MC is a rising straight line. Reflects diminishing returns from the start |
| **Cubic** | TC = a₃ + b₃Q + c₃Q² + d₃Q³ (c₃ < 0, d₃ > 0) | a₃/Q + b₃ + c₃Q + d₃Q² | **b₃ + 2c₃Q + 3d₃Q² (U-shaped)** | Inverse-S TC. U-shaped AC and MC: increasing, then diminishing returns. Consistent with traditional theory |

In each form, the constant term (a) is fixed cost (short run). **Example (cubic):** C = 1262 + Q − 0.03Q² + 0.005Q³. At Q = 30, C = 1262 + 30 − 27 + 135 = **Rs 1,400**.

### Problems in estimation
1. Cost and output data must be **properly paired** (same period).
2. Output should be produced at an **even rate** in each period, with the firm fully adjusted and no disruptions (power failures, supply delays). Observations must cover a **wide range of outputs**.
3. **Accounting data** are recorded for other purposes. Implicit costs must be included and costs allocated to the right periods. Depreciation must reflect economic use.
4. **Multi-product firms:** allocating common costs among products is difficult.
5. **Price changes:** cost data must be **deflated** by price indices (wages, equipment) to isolate the cost–output relationship.
6. **Choice of functional form** (linear, quadratic or cubic) must match the economic properties of the data.

**Suitability:** The accounting and engineering methods suit short-run estimates for a firm. Econometric cross-section analysis is used for long-run cost functions. The **survivor technique** (which plant sizes gain market share over time) is another long-run approach.

**Source:** Block 3, Unit 9 – Long Run Cost Analysis (Section 9.7 Estimation of Cost Function)

---

## Q8. Explain the characteristics of monopoly. How is equilibrium output and price determined under monopoly?

### Characteristics of monopoly
1. **Single seller:** the firm is the industry and faces the whole market demand.
2. **No close substitutes:** very low cross elasticity of demand with other products.
3. **Barriers to entry:**
   - legal (patents, licences, government franchises such as Indian Railways);
   - control of key raw materials;
   - natural monopoly from economies of scale (power and water distribution);
   - high capital requirements;
   - brand loyalty and network effects.
4. **Price maker:** controls either price or output (not both), constrained by demand.
5. **Downward-sloping AR (demand) curve, with MR < AR.** MR = P(1 − 1/|e|). The monopolist operates only where demand is **elastic** (MR > 0).
6. **Possibility of price discrimination** when markets can be separated.
7. **Supernormal profits can persist** in the long run.
8. **No supply curve** in the usual sense.

### Equilibrium (profit maximisation)
**Conditions:**
1. **MR = MC** (first order).
2. **MC cuts MR from below** (slope of MC > slope of MR) (second order).

Price is read from the demand (AR) curve at the equilibrium output. So **P > MR = MC**.

### Short-run equilibrium
- Output where MR = SMC. Price from AR.
- **Profit = (P − SAC) × Q.** It may be supernormal, normal or a loss.
- With a loss, the monopolist continues if **P ≥ AVC**, otherwise it shuts down.

**Numerical example:**
- Demand P = 100 − 2Q, so TR = 100Q − 2Q² and **MR = 100 − 4Q**.
- TC = 200 + 20Q, so MC = 20.
- MR = MC: 100 − 4Q = 20, so **Q = 20** and **P = 100 − 40 = Rs 60**.
- TR = 1,200 and TC = 200 + 400 = 600, so **profit = Rs 600**.
- Under perfect competition (P = MC = 20), output would be 40. The monopolist **restricts output** (20 vs 40) and **raises price** (60 vs 20).
- Elasticity at equilibrium: |e| = (1/2)(60/20) = 1.5 > 1, so the monopolist is on the elastic part of demand, as theory predicts.

### Long-run equilibrium
- The monopolist adjusts plant size. Equilibrium is where **MR = LMC = SMC**, and the chosen plant's SAC is tangent to LAC at that output.
- **P ≥ LAC.** Barriers prevent entry, so **supernormal profit persists**.
- The plant need not be optimal (it is not necessarily at minimum LAC). Depending on the size of demand, the monopolist may operate a sub-optimal plant with excess capacity, the optimum plant, or a larger plant beyond the minimum.

**Diagram (described):**
- A downward-sloping AR and a steeper MR below it. U-shaped AC and MC.
- MR = MC at point E, which gives Qₘ. Going up to AR gives Pₘ. AC at Qₘ is C.
- The rectangle (Pₘ − C) × Qₘ is monopoly profit.
- Compared with competitive output (where AR = MC), monopoly output is smaller and price higher. There is a deadweight welfare loss triangle.

### Effects and control
Monopoly causes higher prices, lower output, allocative inefficiency (P > MC), possible X-inefficiency and income redistribution to the monopolist. It may, however, finance R&D and exploit scale economies (natural monopoly). It is controlled by **regulation** (price caps, rate-of-return), **competition law** (Competition Commission of India) and public ownership.

### Conclusion
A monopoly is a single seller with no close substitutes, protected by entry barriers. It maximises profit where MR = MC and charges the price given by demand. It earns supernormal profits that can persist in the long run, with lower output and a higher price than under competition.

**Source:** Block 4, Unit 11 – Market Structure; Pricing under Pure Competition and Pure Monopoly (Characteristics and equilibrium of monopoly)
