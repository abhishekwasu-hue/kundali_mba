# MMPC-010: Managerial Economics – Solved Paper, Term-End Examination December 2024

| Item | Details |
|---|---|
| Course | MMPC-010 Managerial Economics |
| Exam | Term-End Examination, December 2024 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | Attempt **any five** questions. All questions carry equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-010 study material. All numericals were verified with Python.

---

## Q1. Explain the scope of Managerial Economics. Describe how is Managerial Economics linked with other disciplines.

### Meaning
Managerial economics is **economics applied to problems of choice and allocation of scarce resources by the firm**.
- **Spencer and Siegelman:** "the integration of economic theory with business practice for the purpose of facilitating decision making and forward planning by management".
- **Douglas:** "the application of economic principles and methodologies to the decision-making process within the firm under conditions of uncertainty".

It is applied, micro-economic, normative (prescriptive) and decision-oriented.

### Scope of managerial economics
**(a) Four groups of decision problems (IGNOU)**
1. **Resource allocation:** using scarce resources efficiently, for example production programming and transportation problems. Within the firm, resources are allocated by managers, not the market.
2. **Inventory and queuing problems:** optimum stocks of raw materials and finished goods; whether to add machines or labour to reduce waiting lines.
3. **Pricing problems:** choice of pricing methods and price levels.
4. **Investment problems:** allocating resources over time, for example new plants, how much to invest, and sources of funds.

**(b) Subject areas covered**
| Area | Managerial use |
|---|---|
| The firm and its objectives | Profit maximisation, value maximisation, sales maximisation, satisficing; agency problems |
| Demand analysis, estimation and forecasting | Choosing products, planning output, elasticity-based pricing |
| Production and cost analysis | Input combination, short-run and long-run costs, scale economies, plant size |
| Pricing theory and policies | Prices under different market structures; pricing strategies (cost-plus, discrimination, peak-load, transfer pricing) |
| Profit analysis and break-even | Profit planning under uncertainty; cost control |
| Capital budgeting | Investment appraisal using discounting (NPV, IRR) |
| Competition and market structure | Entry barriers, game theory, strategic behaviour |
| Risk and uncertainty | Expected value, decision trees, risk attitudes |
| Macro environment | National income forecasting, business cycles, government policy as inputs to planning |

### Links with other disciplines
| Discipline | Linkage |
|---|---|
| **Microeconomic theory** | The **root** of managerial economics: theory of demand, production, cost, price theory and market structures, applied to real business problems |
| **Macroeconomic theory** | Of limited but important use, chiefly **national income forecasting** and business-condition analysis as inputs for forecasting product demand; also inflation, interest rates, fiscal and monetary policy |
| **Operations research** | Finding the best of all possibilities. **Linear programming** for product mix, machine scheduling and distribution; also inventory and queuing models |
| **Theory of decision making** | Deals with choice under **uncertainty** and **multiple goals**, whereas traditional theory assumes a single goal. Decision trees and utility analysis |
| **Statistics and econometrics** | Empirical testing of theory. Estimation of demand and cost functions (regression), forecasting, probability for risk analysis. Managerial economics "is heavily dependent on statistical methods" |
| **Mathematics** | Calculus for optimisation (marginal analysis, Lagrange multipliers), algebra, matrix methods |
| **Management theory** | Organisation theorists' "**satisficing**" vs profit "maximising"; behavioural theories of the firm |
| **Accounting** | Accounting data are the "language of business" and the raw material for cost and profit analysis. **Managerial accounting** has grown out of this link, although economic costs (opportunity cost) differ from accounting costs |
| **Finance, marketing, HR** | Capital budgeting and cost of capital; pricing and demand; labour productivity and wage decisions |

### Conclusion
Managerial economics covers the economic side of all major business decisions: demand, production, cost, pricing, profit, investment and competition. It draws theory from micro and macro economics and tools from mathematics, statistics, OR, decision theory and accounting. It sits at the meeting point of economics and management.

**Source:** Block 1, Unit 1 – Scope of Managerial Economics (Sections 1.3–1.5)

---

## Q2. Differentiate between the following with the help of an example: (a) Unconstrained Optimization Technique (b) Constrained Optimization Technique

### Optimisation
Optimisation finds the values of **choice variables** within the **feasible set** that maximise or minimise an **objective function** (profit, revenue, cost, utility).

### (a) Unconstrained optimisation
- The objective function is optimised **without any restriction** on the choice variables.
- **Conditions** for y = f(x):
  | Order | Condition | Maximum | Minimum |
  |---|---|---|---|
  | First order (necessary; **equilibrium** condition) | dy/dx = 0 | dy/dx = 0 | dy/dx = 0 |
  | Second order (sufficient; **stability** condition) | sign of d²y/dx² | **< 0** | **> 0** |
- The first-order condition alone does not guarantee an optimum.

**Example (IGNOU):** Demand P = 45 − 0.5Q and AC = Q² − 8Q + 57 + 2/Q.

*(i) Maximise total revenue.*
- TR = PQ = 45Q − 0.5Q².
- dTR/dQ = 45 − Q = 0 gives **Q = 45**.
- d²TR/dQ² = −1 < 0, so this is a maximum. P = 45 − 22.5 = Rs 22.5, and TR = Rs 1,012.5.

*(ii) Maximise profit.*
- TC = AC × Q = Q³ − 8Q² + 57Q + 2.
- π = TR − TC = 45Q − 0.5Q² − Q³ + 8Q² − 57Q − 2 = −Q³ + 7.5Q² − 12Q − 2.
- dπ/dQ = −3Q² + 15Q − 12 = 0, which gives Q² − 5Q + 4 = 0, so (Q − 4)(Q − 1) = 0 and **Q = 1 or 4**.
- d²π/dQ² = −6Q + 15. At Q = 1 it is +9 > 0 (a **minimum**, π = −7.5). At Q = 4 it is −9 < 0 (a **maximum**).
- **Profit is maximised at Q = 4**: P = Rs 43, TR = 172, TC = 166, **π = Rs 6**.

### (b) Constrained optimisation
- The objective function is optimised **subject to one or more constraints**. Examples: a budget, a capacity limit, a fixed input, a minimum output requirement.
  - A consumer maximises utility subject to income.
  - A firm maximises output subject to a cost budget, or minimises cost for a given output.
  - A firm maximises sales subject to a minimum profit (Baumol).
- **Methods:**
  - **Substitution:** solve the constraint for one variable and substitute it into the objective, which converts the problem to an unconstrained one.
  - **Lagrange multiplier method:** form ℒ = f(x, y) + λ[g(x, y) − c] and set ∂ℒ/∂x = ∂ℒ/∂y = ∂ℒ/∂λ = 0.
  - **λ (the Lagrange multiplier)** measures the change in the optimum value of the objective per unit relaxation of the constraint (a **shadow price**).
  - **Linear programming** for linear objectives with inequality constraints.

**Example 1 (IGNOU):** Maximise y = −x² + 8x + 20 = −(x − 4)² + 36.
- **Unconstrained**, the maximum is 36 at x = 4.
- With the **constraint x = 2**, the maximum is y = −4 + 16 + 20 = **32 at x = 2**.
- Lagrangian: ℒ = −x² + 8x + 20 + λ(x − 2). ∂ℒ/∂x = −2x + 8 + λ = 0 and ∂ℒ/∂λ = x − 2 = 0, so x = 2 and λ = −4.
- The constraint reduces the attainable maximum from 36 to 32.

**Example 2 (consumer):** Maximise U = xy subject to 2x + 4y = 40.
- ℒ = xy + λ(40 − 2x − 4y). ∂ℒ/∂x: y = 2λ. ∂ℒ/∂y: x = 4λ. Substituting into the budget: 8λ + 8λ = 40, so λ = 2.5.
- **x = 10, y = 5, U = 50.**
- λ = 2.5 is the marginal utility of money: one more rupee of income raises U by about 2.5.

### Difference
| Basis | Unconstrained | Constrained |
|---|---|---|
| Restrictions | None on choice variables | Subject to resource, budget or technical constraints |
| Method | First- and second-order derivative conditions | Substitution, Lagrange multiplier, linear programming |
| Optimum | Global or "free" optimum (e.g., Q = 4 for profit) | Best value within the feasible region; may be below the free optimum (32 < 36) |
| Extra information | – | λ gives the shadow price of the constraint |
| Business examples | Profit-maximising output, revenue-maximising price | Output maximisation with a fixed budget, least-cost input mix, utility with income, product mix with limited machine hours |
| Realism | Less realistic (resources are rarely unlimited) | More realistic for managers |

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Optimisation techniques)

---

## Q3. Explain the relationship between demand, price elasticity and revenue with the help of diagrammatic representation.

### Key relations
- **Demand (AR) curve:** P = f(Q), downward sloping. For a firm, **AR = P**.
- **Total revenue:** TR = P × Q. **Marginal revenue:** MR = ΔTR/ΔQ.
- **Price elasticity:** |e| = (ΔQ/Q)/(ΔP/P).
- **Fundamental relation:** **MR = P(1 − 1/|e|)**, that is, **MR = AR (|e| − 1)/|e|**.

### What follows
| Elasticity | MR | Effect of a price cut on TR | Effect of a price rise on TR |
|---|---|---|---|
| |e| > 1 (elastic) | MR > 0 | TR **rises** | TR **falls** |
| |e| = 1 (unitary) | MR = 0 | TR **unchanged** (TR at maximum) | TR unchanged |
| |e| < 1 (inelastic) | MR < 0 | TR **falls** | TR **rises** |

### Linear demand – worked example
Demand P = 100 − 2Q, so TR = 100Q − 2Q² and MR = 100 − 4Q.

| Q | P | TR | MR | |e| = (1/2)(P/Q) | Range |
|---|---|---|---|---|---|
| 10 | 80 | 800 | 60 | 4.0 | Elastic |
| 20 | 60 | 1,200 | 20 | 1.5 | Elastic |
| **25** | **50** | **1,250 (max)** | **0** | **1.0** | **Unitary** |
| 30 | 40 | 1,200 | −20 | 0.67 | Inelastic |
| 40 | 20 | 800 | −60 | 0.25 | Inelastic |

**Diagram (described):**
- **Upper panel (price on y, Q on x):** the straight demand line from P = 100 to Q = 50. The MR line starts at the same intercept (100) with **twice the slope** and cuts the Q-axis at Q = 25, the mid-point of demand. Above the mid-point of D, |e| > 1. At the mid-point (Q = 25, P = 50), |e| = 1. Below it, |e| < 1. At the price intercept |e| = ∞, and at the quantity intercept |e| = 0.
- **Lower panel (TR on y, Q on x):** an **inverted-U TR curve**. It rises while MR > 0 (elastic range), **peaks at Q = 25** where MR = 0 and |e| = 1, and falls while MR < 0 (inelastic range).

### Special cases
- **Perfectly elastic demand** (horizontal, perfect competition): P = AR = MR. TR is a straight line from the origin.
- **Unit-elastic demand** (rectangular hyperbola, PQ = constant): TR is constant at every price and MR = 0.
- **Perfectly inelastic demand** (vertical): TR rises in proportion to price.

### Managerial implications
1. A firm with pricing power should **never operate on the inelastic part** of its demand curve. Raising price there increases TR and reduces cost (lower output), so profit rises. Profit-maximising output (MR = MC > 0) always lies in the elastic range.
2. **Revenue (sales) maximisers** (Baumol) produce where MR = 0, that is, |e| = 1.
3. **Price cuts or discounts** raise revenue only for elastic products (e.g., consumer durables, airline tickets). **Price increases** raise revenue for inelastic products (e.g., salt, petrol, essential medicines; governments tax such goods).
4. **Price discrimination:** charge higher prices in less elastic markets.

**Source:** Block 2, Unit 5 – Demand Elasticity (Price elasticity and revenue); Block 2, Unit 4

---

## Q4. Write short notes on the following demand forecasting techniques: (a) Expert opinion (b) Surveys

### (a) Expert opinion
- Forecasts based on the **collective judgement of knowledgeable persons**:
  - top executives (jury of executive opinion);
  - **sales personnel** (sales-force composite);
  - outside **consultants** and industry experts.
- These forecasts are not always based on "hard data", but insiders' insights are of great value, especially for new products or when no data exist.
- **Delphi technique:** used to improve expert judgement. It works through **anonymous, iterative rounds**.
  - IGNOU example: six experts forecast next year's sales.
  - Round 1: two say +8%, three say +5%, one says 0%.
  - Each expert sees the others' responses and revises.
  - Round 2: one says +2%, one +5%, two +6%, two +7%.
  - The process repeats until consensus or until there is little further change.
  - Experts are forced to consider why their view differs, which makes forecasts more precise with each round. Anonymity avoids domination by senior members.
- **Advantages:** quick; uses experience; useful when data are lacking; considers qualitative factors.
- **Limitations:**
  - **Expense**, since top experts command high fees, and there is an opportunity cost of using busy managers.
  - Subjectivity and bias.
  - Some experts refuse to be influenced, so later rounds change little.
  - Quality depends on the experts' skill.

**Source:** Block 2, Unit 6 – Demand Estimation and Forecasting

### (b) Surveys
- **Surveys of plans and intentions:** plans form the basis of future actions.
  - **Surveys of managerial plans** (e.g., capital expenditure budgets planned in advance) forecast demand for capital goods.
  - **Consumer intention surveys** ask households about planned purchases.
- **Existing surveys:**
  - NCAER's survey of Market Information of Households;
  - private agencies such as ORG-MARG and TNS India;
  - RBI's consumer-confidence and industrial-outlook surveys.
- **Own surveys** are used especially for **new or modified products** where there are no past data. Firms survey households about anticipated demand and the **demographic profile** of likely buyers (age, education, income).
- **Types:**
  - complete enumeration (census);
  - **sample survey**;
  - end-use survey (demand from user industries).
- **Requirements for meaningful surveys:**
  - precisely worded, unambiguous questions;
  - a **representative sample** of potential customers;
  - administration methods that give accurate, honest responses (personal interview, mail, telephone, online).
- **Advantages:** direct information from buyers; useful for new products and short-term forecasts.
- **Limitations:**
  - costly and time-consuming;
  - **stated intentions may not equal actual purchases**;
  - sampling and response errors;
  - less useful for the long term.

**Source:** Block 2, Unit 6 – Demand Estimation and Forecasting

---

## Q5. Describe Production Isoquant. How does the Marginal Rate of Technical Substitution (MRTS) explain the relationship between labour and capital? Explain using diagram.

### Production isoquant
An **isoquant** ("equal quantity") is a curve showing all **combinations of two inputs (labour L and capital K)** that produce the **same level of output**, given the technology. It is the producer's counterpart of the consumer's indifference curve, but it is labelled with measurable output (e.g., Q = 100 units).

**Example – isoquant for Q = 100 units:**
| Combination | Labour (L) | Capital (K) | ΔK | ΔL | MRTS_LK = −ΔK/ΔL |
|---|---|---|---|---|---|
| A | 1 | 12 | – | – | – |
| B | 2 | 8 | −4 | 1 | 4 |
| C | 3 | 5 | −3 | 1 | 3 |
| D | 4 | 3 | −2 | 1 | 2 |
| E | 5 | 2 | −1 | 1 | 1 |

### Properties of isoquants
1. **Downward sloping:** to keep output constant, more L requires less K.
2. **Convex to the origin** because of **diminishing MRTS**.
3. **Higher isoquants represent higher output.** An **isoquant map** shows Q₁ < Q₂ < Q₃.
4. **Isoquants do not intersect.**
5. Shapes:
   - Perfect substitutes give a straight-line isoquant (constant MRTS).
   - Perfect complements (fixed proportions) give an L-shaped isoquant.
   - The usual case is a smooth convex curve.
6. **Economic region:** bounded by **ridge lines** joining points where MP_L = 0 or MP_K = 0. Outside this region, an input has negative marginal product, so a rational firm stays inside.

### Marginal rate of technical substitution (MRTS)
- **MRTS_LK** is the **amount of capital that can be given up for one additional unit of labour while keeping output unchanged**. It is the **absolute slope of the isoquant**: MRTS_LK = −ΔK/ΔL.
- Along an isoquant, the output lost from less K equals the output gained from more L: ΔK·MP_K + ΔL·MP_L = 0, so **MRTS_LK = MP_L / MP_K**.
- **Diminishing MRTS:** As labour is substituted for capital, labour becomes relatively abundant (its MP falls) and capital becomes scarce (its MP rises). Each extra unit of L can therefore replace **less and less K** (4, 3, 2, 1 in the table). This makes the isoquant **convex**. It reflects the fact that L and K are imperfect substitutes.
- **What MRTS shows about L and K:**
  - the **degree of substitutability** between labour and capital (measured by the elasticity of substitution);
  - the **relative productivities** of the two inputs at each combination;
  - the trade-off the firm faces when changing technique, for example mechanising (more K, less L) or using labour-intensive methods.

### Least-cost combination (producer's equilibrium)
- **Isocost line:** C = wL + rK, with slope −w/r.
- The firm reaches the lowest cost for a given output (or the maximum output for a given cost) where the **isoquant is tangent to the isocost**: **MRTS_LK = MP_L/MP_K = w/r**, or MP_L/w = MP_K/r. This is the equi-marginal principle.
- If wages rise relative to the cost of capital, the isocost becomes steeper and the firm substitutes capital for labour (moving up the isoquant).

**Diagram (described):** Labour on the x-axis and capital on the y-axis. A convex isoquant Q = 100 passes through A (1,12), B (2,8), C (3,5), D (4,3) and E (5,2). The steps ΔK shrink as L increases. A straight isocost line touches the isoquant at the equilibrium point E*, where the slopes are equal. Higher isoquants (Q = 150, 200) lie further out.

**Source:** Block 3, Unit 7 – Production Function (Isoquants, MRTS, producer's equilibrium)

---

## Q6. Explain break-even chart as an analytical tool frequently employed by managerial economists.

### Break-even analysis
Break-even (cost–volume–profit) analysis studies the relationship between **costs, revenue, output and profit**. The **break-even point (BEP)** is the output at which **TR = TC** (zero profit). A **break-even chart** shows this graphically.

### Construction of the chart (linear case)
Assumptions: constant price P, constant AVC, fixed TFC.
1. **x-axis:** output (units). **y-axis:** revenue and cost (Rs).
2. **TFC line:** horizontal at the level of fixed cost.
3. **TC line:** starts at TFC on the y-axis and rises with slope AVC (TC = TFC + AVC·Q).
4. **TR line:** starts from the origin with slope P (TR = P·Q).
5. **TR and TC intersect at the BEP.** To the left of the BEP is the **loss area**. To the right is the **profit area**. The vertical gap between TR and TC measures profit or loss.

### Formulae
- **Q_BE = TFC / (P − AVC)**. P − AVC is the contribution margin per unit.
- **Sales at BEP** = Q_BE × P = TFC / P/V ratio, where the P/V ratio = (P − AVC)/P.
- **Output for target profit π\*:** Q = (TFC + π\*)/(P − AVC).
- **Margin of safety** = actual sales − break-even sales.

### Example
TFC = Rs 2,00,000, P = Rs 50, AVC = Rs 30. Contribution = Rs 20 per unit.
- **Q_BE = 2,00,000 / 20 = 10,000 units.** BEP sales = **Rs 5,00,000**. P/V ratio = 40%.
- At 15,000 units: profit = 15,000 × 20 − 2,00,000 = **Rs 1,00,000**. Margin of safety = 5,000 units (33.3% of sales).
- For a target profit of Rs 1,50,000: Q = 3,50,000/20 = **17,500 units**.
- IGNOU's simple case: TFC = 500, P = 5, AVC = 4 gives Q_BE = 500, and a Rs 10,000 profit needs 10,500 units.

### Uses for managerial economists
1. **Profit planning:** output needed for a target profit; profit at different volumes.
2. **Effect of projected changes in sales** (e.g., a decline) on profit.
3. **Pricing decisions:** how the BEP changes with price. A price cut raises the BEP.
4. **Cost changes:** the effect of higher wages or raw-material prices (a higher AVC), or of a new machine (higher TFC, lower AVC).
5. **Make-or-buy, plant expansion, choice of technology:** comparing cost structures. This is linked to **operating leverage**: DOL = Q(P − AVC)/[Q(P − AVC) − TFC].
6. **Margin of safety and risk assessment.**
7. **Product-mix and dropping-product decisions** (multi-product BEP with a weighted contribution).
8. **Communicating** the cost–volume–profit picture to non-specialists.

### Non-linear break-even chart
With a downward-sloping demand (TR curved) and a cubic TC, there are **two break-even points**. Profit is maximised between them, where the vertical distance TR − TC is greatest (MR = MC).

### Limitations
- It assumes **constant price and AVC** (linear relations), which holds only over a relevant range.
- It assumes a constant product mix, that all output is sold (no inventory change), and fixed costs constant at all outputs.
- It is static and short-run. It ignores demand conditions and risk.
- So it must be used with care, within the relevant range.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis (Break-even analysis, operating leverage)

---

## Q7. Differentiate between the following: (a) Effect of a change in demand on price and quantity (b) Effect of a change in supply on price and quantity

### Market equilibrium
Equilibrium price P* and quantity Q* occur where **Qd = Qs**, the intersection of the demand and supply curves. A **change in demand** (shift of the demand curve) or a **change in supply** (shift of the supply curve) caused by non-price factors moves the equilibrium. This is **comparative static analysis**.
- Distinguish a **change in quantity demanded or supplied** (a movement along a curve, caused by the product's own price) from a **change in demand or supply** (a shift of the whole curve, caused by "shifter" variables).

### (a) Effect of a change in demand (supply constant)
- **Demand shifters:** income, prices of substitutes and complements, tastes, advertising, population, expectations, credit.
- **Increase in demand** (D shifts right, to D₁): at the old price there is **excess demand**. Price is bid up. **Both equilibrium price and quantity rise.**
- **Decrease in demand** (D shifts left): excess supply. **Both price and quantity fall.**
- **So price and quantity move in the same direction.**
- **The size of the effect depends on supply elasticity:**
  - **Elastic (flat) supply:** mostly quantity rises, with little price change.
  - **Inelastic (steep) supply:** mostly price rises (e.g., onions in a shortage season, or housing in cities).
  - **Perfectly inelastic supply:** only price changes.
  - **Perfectly elastic supply:** only quantity changes.
- **Example:** During summer, demand for air-conditioners rises, so both prices and sales rise.

### (b) Effect of a change in supply (demand constant)
- **Supply shifters:** input prices, technology, taxes and subsidies, weather, number of sellers, prices of related products, expectations.
- **Increase in supply** (S shifts right): excess supply at the old price, so price falls. **Price falls and quantity rises.**
- **Decrease in supply** (S shifts left): **price rises and quantity falls.**
- **So price and quantity move in opposite directions.**
- **The size of the effect depends on demand elasticity:**
  - **Inelastic demand:** a large price change and a small quantity change. This is why a bumper crop can reduce farmers' total revenue.
  - **Elastic demand:** mainly a quantity change.
- **Example:** A good monsoon increases the supply of food grains, so prices fall and quantity sold rises. An OPEC output cut reduces supply, so crude prices rise.

### Comparison
| Basis | Change in demand | Change in supply |
|---|---|---|
| Curve that shifts | Demand curve | Supply curve |
| Causes | Income, tastes, related prices, population, expectations | Input costs, technology, taxes, weather, number of firms |
| Increase → | **P ↑, Q ↑** | **P ↓, Q ↑** |
| Decrease → | **P ↓, Q ↓** | **P ↑, Q ↓** |
| Direction of P and Q | Same direction | Opposite directions |
| Elasticity that decides the split | Elasticity of **supply** | Elasticity of **demand** |
| Example | Festive demand for gold, so gold price and sales rise | New technology lowers the cost of LED TVs, so price falls and sales rise |

### Simultaneous changes
If both curves shift:
- Demand ↑ and supply ↑: Q rises; the price effect is indeterminate.
- Demand ↑ and supply ↓: P rises; the quantity effect is indeterminate.
- The result depends on the relative size of the shifts.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis (Change in demand vs quantity demanded; market equilibrium)

---

## Q8. Write short notes on the following: (a) Game Theory (Prisoner's dilemma) (b) Price Leadership

### (a) Game Theory – Prisoner's Dilemma
- **Game theory** analyses strategic decisions where each player's payoff depends on the others' choices. It is very relevant in **oligopoly** because of interdependence. Its elements are players, strategies, payoffs, and equilibrium (**Nash equilibrium**: no player can gain by changing strategy alone).
- **IGNOU's story:** Two suspects (an orchestra conductor and "Tchaikovsky") are held separately.
  - If one confesses and the other does not, the confessor gets 1 year and the other 25 years.
  - If both confess, each gets 10 years.
  - If neither confesses, each gets 3 years.

  | | Conductor: Not confess (cooperate) | Conductor: Confess |
  |---|---|---|
  | **Tchaikovsky: Not confess** | 3, 3 | 25, 1 |
  | **Tchaikovsky: Confess** | 1, 25 | **10, 10** |

  - Whatever the other does, **confessing is better** for each player (1 < 3 and 10 < 25). Confession is a **dominant strategy**.
  - Both confess and get 10 years each, although both would be better off (3 years) by cooperating. **Individual rationality leads to a collectively worse outcome.**
- **Business application:**
  - Two firms each choose a high or low price. Both keeping prices high maximises joint profit, but each is tempted to cut price to gain customers. Both end up cutting, and profits fall. This explains **price wars** and the instability of cartels. Examples: telecom tariff wars, airline fare wars.
  - Advertising wars are similar.
- **Escaping the dilemma:**
  - **Repeated games** allow collusion to be sustained.
  - Robert Axelrod's **tit-for-tat** strategy: cooperate first, then copy the rival's last move. It is nice, retaliatory, forgiving and clear. (Example: tacit truces in First World War trenches.)
  - Contracts and commitments, and price-matching guarantees.

**Source:** Block 4, Unit 12 – Pricing under Monopolistic and Oligopolistic Competition

### (b) Price Leadership
- A form of **tacit (informal) collusion in oligopoly** used to avoid tough price competition. **One firm sets the price and the others follow.** It is common in cigarettes, steel, cement, airlines and banking interest rates.
- **Forms:**
  1. **Dominant-firm price leadership:** the **largest firm** sets price. It allows for the supply of small firms, which act as price takers, and maximises its profit on the residual demand. Small firms that do not conform risk a price war they cannot survive. It is close to monopoly. *IGNOU example:* in Indian airlines, the dominant carrier sets fares and the others follow.
  2. **Low-cost firm price leadership:** the most **efficient, lowest-cost firm** sets a price that maximises its profit. Higher-cost firms must follow, even if their profits are lower.
  3. **Barometric price leadership:** a firm (not necessarily the largest) that **best reads market conditions** (costs, demand) announces price changes. Others follow because the leader's judgement reflects the market, as with the prime lending rates of a leading bank.
- **Advantages:** avoids price wars, gives price stability, and is legal if there is no explicit agreement.
- **Problems:** followers may not follow (cheating); identifying the leader; differences in costs and products; and it may be seen as anti-competitive.

**Source:** Block 4, Unit 12 – Pricing under Monopolistic and Oligopolistic Competition (Price leadership)
