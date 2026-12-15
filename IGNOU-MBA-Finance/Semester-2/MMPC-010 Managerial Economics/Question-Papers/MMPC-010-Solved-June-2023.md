# MMPC-010: Managerial Economics – Solved Paper, Term-End Examination June 2023

| Item | Details |
|---|---|
| Course | MMPC-010 Managerial Economics |
| Exam | Term-End Examination, June 2023 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | Attempt **any five** questions. All questions carry equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-010 study material. All numericals were verified with Python.

---

## Q1. Explain Equi-Marginal Principle of the firm. How is it different from discounting principle of the firm?

### The equi-marginal principle
**Statement:** A scarce input (labour, capital, budget, time) should be allocated among alternative activities so that the **value of the marginal product (marginal benefit) of the last unit is the same in every use**:

> **VMP_A = VMP_B = VMP_C = …**

If costs per unit differ, the condition is **MP_A/P_A = MP_B/P_B** (marginal benefit per rupee equal).

**Logic:** If the last unit of a resource earns more in A than in B, shifting a unit from B to A raises total return. Diminishing marginal returns ensure that, as the resource is shifted, its marginal value falls in A and rises in B. The process stops when the marginal values are equal. At that point **total return is maximised** and no reallocation can improve it.

**Example:**
- A firm has 10 salespersons for two regions. The value of sales added by the last salesperson is Rs 60,000 in region A and Rs 40,000 in region B. Moving one person from B to A raises total sales by about Rs 20,000.
- Reallocation continues until the marginal values are equal (say Rs 50,000 in each).
- The same logic applies to dividing an advertising budget between TV and digital media, or capital between divisions.

**Applications:**
- allocation of budgets among departments, products, markets and media;
- the least-cost input combination (MP_L/w = MP_K/r);
- consumer equilibrium (MU_x/P_x = MU_y/P_y);
- multi-plant output allocation (equal MC in each plant);
- price discrimination (MR equal in each market).

**Limitations:** marginal values are hard to measure; resources may be indivisible; the time dimension of returns is ignored unless discounted values are used.

### The discounting principle
**Statement:** "A rupee today is worth more than a rupee tomorrow." Future costs and revenues must be **converted to present value** before they are compared:

> **PV = FVₙ / (1 + i)ⁿ**

**Example:** At 10%, Rs 1,10,000 receivable after one year has a PV of Rs 1,00,000. A project costing Rs 1,00,000 today that returns Rs 1,05,000 next year has PV 95,455 < cost, so it should be rejected even though nominal returns exceed cost.

**Applications:** capital budgeting (NPV, IRR), comparing projects with different cash-flow timings, valuation of the firm (PV of future profits), lease-or-buy, credit sales vs cash.

### Difference between the two principles
| Basis | Equi-marginal principle | Discounting principle |
|---|---|---|
| Problem addressed | **Allocation** of a scarce resource **among competing uses** at a point in time | **Comparison of values at different points in time** |
| Dimension | Cross-sectional (across activities) | Inter-temporal (across time periods) |
| Core idea | Equalise marginal returns (per rupee) in all uses | Future money is worth less; convert to present value using the interest/discount rate |
| Rule | VMP_A = VMP_B = … (or MP/P equal) | Accept if PV of benefits ≥ PV of costs (NPV ≥ 0) |
| Basis | Law of diminishing marginal returns | Time value of money (interest, risk, time preference) |
| Typical use | Budget allocation, input mix, product/market allocation, consumer equilibrium | Investment appraisal, valuation, long-term decisions |
| Example | Allocating an ad budget between TV and digital | Choosing between a project paying more later and one paying less now |

**Link between them:** When resources are allocated across time periods or across projects with returns in different years, the marginal returns compared under the equi-marginal principle must be **discounted values**. The two principles are complementary.

### Conclusion
The equi-marginal principle guides how to divide scarce resources among uses: equate marginal returns. The discounting principle guides how to compare money across time: convert to present value. Together with incremental reasoning and opportunity cost, they form the core decision principles of managerial economics.

**Source:** Block 1, Unit 1 – Scope of Managerial Economics (Basic principles); Unit 2 (Value of the firm)

---

## Q2. How is decision taken under risk? Describe how decision tree helps in strategic decision making? Explain with examples.

### Decision under risk
**Risk** exists when a decision can lead to more than one outcome and the **probabilities** of these outcomes are known or can be estimated. (Under **uncertainty**, the probabilities are unknown.)

**Elements:**
- **Strategies:** the alternative courses of action (build a modern plant, launch a marketing programme, redesign the product).
- **States of nature:** future conditions outside the manager's control (recession, normal, boom; the rate of inflation).
- **Outcomes (payoffs):** the result of each strategy and state combination.

**Risk–return evaluation statistics:**
- **Expected value** μ = Σ pᵢXᵢ (expected return)
- **Standard deviation** σ = √Σ pᵢ(Xᵢ − μ)² (absolute risk)
- **Coefficient of variation** v = σ/μ (risk per rupee of return)

**IGNOU example:** Two investments, each costing Rs 100. Probabilities of no, moderate and rapid inflation are 0.2, 0.5 and 0.3.
- **Investment I:** outcomes 100, 200, 400. **μ = 240, σ = 111.36, v = 0.46.**
- **Investment II:** outcomes 150, 200, 250. **μ = 205, σ = 35, v = 0.17.**
- I has the higher return but is riskier. A young entrepreneur (risk seeker) may prefer I. A retiree investing for retirement (risk averse) may prefer II. "Generally higher returns are associated with higher risk."

**Decision rules under risk:**
- maximise expected value (risk-neutral);
- maximise expected utility (reflects risk attitude);
- mean–variance dominance;
- the coefficient of variation;
- risk-adjusted discount rate;
- certainty-equivalent approach;
- sensitivity and simulation;
- **decision trees** for sequential decisions.

### Decision tree
A **decision tree** is a diagram tracing **sequences of decisions and chance events (states of nature)** to their final outcomes.
- **Decision nodes (squares):** points where the manager chooses. These branches have no probabilities.
- **Chance nodes (circles):** points where nature or competitors determine the event. These branches carry probabilities that sum to 1.
- **Terminal outcomes (payoffs)** at the ends of branches.
- The **probability of an outcome** is the **product of the probabilities along its path**.
- The tree is solved by **backward induction (roll-back)**: compute expected values at chance nodes, then choose the best branch at each decision node.

**IGNOU illustration:**
- A firm entering a new market decides whether to build a **small or a large plant** (a decision, with no probabilities).
- Chance events follow: the **competitor's reaction** (a national, regional or new advertising programme) and **economic conditions** (recession, normal, boom). Their probabilities depend on plant size.
- *Example:* With a large plant, there is a 70% chance the competitor responds with national advertising and a 30% chance of a boom. The probability of the outcome on that path is **0.7 × 0.3 = 0.21**.

**Worked example (sequential decision):** Payoffs in Rs lakh. P(high demand) = 0.6 and P(low demand) = 0.4.
| Strategy | High demand (0.6) | Low demand (0.4) | Expected value |
|---|---|---|---|
| Build large plant | 200 | −40 | 0.6(200) + 0.4(−40) = **104** |
| Build small plant (no expansion) | 90 | 40 | 0.6(90) + 0.4(40) = **70** |
| Build small plant, **expand if demand is high** (second decision: expand = 150 vs stay = 90, so expand) | 150 | 40 | 0.6(150) + 0.4(40) = **106** |

- By rolling back, the second-stage decision node chooses "expand" (150 > 90).
- The **small plant with an expansion option** (EV 106) beats the large plant (EV 104), and it carries much less downside risk (the worst case is +40 instead of −40).
- The decision tree reveals the **value of flexibility**, which a single-stage payoff table hides.

### How decision trees help strategic decision-making
1. **Structure complex, sequential decisions** (invest now, expand later; launch, then respond to competitors). They help to "isolate each chain and follow it through to the very end".
2. **Combine decisions with chance events and probabilities** in a clear picture.
3. **Compute expected values** systematically by roll-back.
4. **Show the risk profile:** the range of outcomes and the worst case for each strategy.
5. **Value options and flexibility:** staged investment, pilot projects, test marketing.
6. **Incorporate competitor reactions:** game-like sequences, as in chess. IGNOU's chess example: white moves e4, black replies e5, d5, c5 or e6, and so on. Nature can be treated as a player.
7. **Improve communication** and documentation of the reasoning.

**Applications:** plant size and capacity expansion, new product launch with test marketing, R&D project stages, entering new markets, oil exploration (drill or not), litigation vs settlement.

**Limitations:** trees grow large quickly; probabilities and payoffs are subjective estimates; using EV alone ignores risk attitude (expected utility can be used instead).

### Conclusion
Under risk, managers estimate probabilities, compute expected values and measures of dispersion, and choose according to their risk attitude. Decision trees extend this analysis to sequential strategic decisions. They map choices and chance events, compute the expected value of each path, and reveal the value of flexibility.

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Section 3.10 Decision under Risk; Decision Tree)

---

## Q3. Identify the variables included in demand function and explain its impact on demand.

### Demand function
> **Qd = f (Po, Pc, Ps, Yd, T, A, CR, R, E, N, O)**

The function lists the variables believed to influence demand for a product. Different products have different relevant variables.

### Variables and their impact
1. **Own price (Po):** inverse relation (**law of demand**). A higher price means lower quantity demanded, because of substitution and income effects and diminishing marginal utility. A change in Po causes a **movement along** the demand curve.
   - Exceptions: Giffen goods, Veblen (prestige) goods, expectations of further price rises.
2. **Price of complements (Pc):** inverse relation. If petrol becomes dearer, demand for cars falls. If printer cartridges become dearer, demand for printers falls.
3. **Price of substitutes (Ps):** direct relation. If coffee becomes dearer, demand for tea rises. If one airline raises fares, demand for rival airlines rises.
4. **Disposable income (Yd):** income after taxes.
   - For **normal goods**, a direct relation (rising incomes increase demand for cars, travel and branded goods).
   - For **inferior goods**, an inverse relation.
   - Tax changes alter Yd and hence demand.
5. **Tastes and preferences (T):** changes in fashion, social attitudes and technology shift demand.
   - Bajra demand fell as Indians switched to rice and wheat.
   - Tobacco demand fell in the USA and Europe as smoking became socially unacceptable.
   - Smart TVs replaced ordinary TVs.
6. **Advertising (A):**
   - Own advertising raises own demand.
   - Advertising of complements raises demand for both.
   - Advertising of substitutes lowers own demand.
   - The net effect depends on all three, which matters for the firm's advertising strategy.
7. **Availability of credit (CR):** easier credit raises demand, especially for **consumer durables** such as cars, homes and appliances.
8. **Rate of interest (R):** the price of credit. Higher rates reduce credit-financed demand (home loans, car loans). Car manufacturers now offer finance packages to bring CR and R partly under their control.
9. **Expectations (E):** about future prices and incomes.
   - An expected price rise brings purchases forward, raising current demand. Example: buying cigarettes or alcohol before Budget excise increases.
   - An expected income rise also increases current demand.
10. **Population / number of consumers (N):** size, growth and composition (age, gender, urban–rural). More consumers raise market demand. A young population raises demand for education and smartphones.
11. **Other factors (O):** season and weather (umbrellas in the monsoon, ACs in summer), festivals (gold and clothes at Diwali), government policy (subsidies, bans), distribution reach, product quality and design.

### Summary table
| Variable | Direction of effect on Qd |
|---|---|
| Own price ↑ | ↓ (movement along the curve) |
| Price of complement ↑ | ↓ (shift left) |
| Price of substitute ↑ | ↑ (shift right) |
| Disposable income ↑ | ↑ normal goods / ↓ inferior goods |
| Favourable taste change | ↑ |
| Own advertising ↑ / rival advertising ↑ | ↑ / ↓ |
| Credit availability ↑ | ↑ |
| Interest rate ↑ | ↓ |
| Expected future price ↑ | ↑ now |
| Population ↑ | ↑ |

### Managerial significance
- Firms can **control** own price, advertising, quality and credit schemes. They must **forecast** income, competitors' actions, tastes, interest rates and population.
- Regression estimates of the demand function measure each variable's impact (elasticities). This supports forecasting, pricing, promotion and capacity decisions.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis (Section 4.2)

---

## Q4. Differentiate between the following: (a) Income elasticity of demand (b) Cross elasticity of demand. Explain their application in managerial decision making.

### (a) Income elasticity of demand (E_Y)
- **Responsiveness of quantity demanded to a change in consumers' income**, other things being constant:
  - **E_Y = %ΔQ / %ΔY** (point: (dQ/dY)(Y/Q); arc: mid-point formula).
- **Classification:**
  - **E_Y > 0:** normal goods.
    - E_Y > 1: **income elastic (luxuries)**, such as exotic vacations and big cars.
    - 0 < E_Y < 1: **income inelastic (necessities)**, such as basic food.
  - **E_Y < 0:** **inferior goods**, which consumers buy less of as income rises.
  - E_Y = 1: unitary income elasticity.

### (b) Cross (price) elasticity of demand (E_XY)
- **Responsiveness of quantity demanded of one good (A) to a change in the price of another good (B):**
  - **E_c = %ΔQ_A / %ΔP_B**.
- **Classification:**
  - **E_c > 0:** **substitutes**. A rise in the price of sugar increases sales of sugar substitutes.
  - **E_c < 0:** **complements**. Cheaper cassette players increase cassette-tape sales.
  - **E_c = 0:** **independent goods**. The price of eggs does not affect calculator sales.
- Cross elasticities **need not be symmetrical**. IGNOU example: two Delhi dailies (LOI and HOI). The effect of HOI's price on LOI's demand need not equal the reverse effect.
- The **size** of E_c measures the closeness of substitutes, and hence the degree of competition and market definition.

### Differences
| Basis | Income elasticity | Cross elasticity |
|---|---|---|
| Independent variable | Consumer income (Y) | Price of another good (P_B) |
| Formula | %ΔQ_A / %ΔY | %ΔQ_A / %ΔP_B |
| Sign tells | Normal (+) vs inferior (−); luxury (> 1) vs necessity (< 1) | Substitutes (+) vs complements (−) vs independent (0) |
| Relationship studied | Between demand and purchasing power | Between two related products |
| Main uses | Forecasting with income growth; business-cycle planning; product positioning | Competitive analysis; pricing of a product line; market definition; anti-trust |

### Applications in managerial decision-making
**Income elasticity**
1. **Sales forecasting:** IGNOU example: income is projected to rise 4.5%, current sales are 2,00,000 units and E_Y = 1.2. %ΔQ = 1.2 × 4.5 = **5.4%**. Next year's sales = 1.054 × 2,00,000 = **2,10,800 units**.
2. **Business-cycle planning:** Sellers of luxuries (E_Y > 1) gain fast in booms but suffer heavily in recessions. Sellers of necessities gain little in prosperity but are "recession proof". This guides capacity, inventory and diversification decisions.
3. **Product and market strategy:** Target high-income segments with high-E_Y products. Upgrade products as incomes rise (from inferior to normal brands). Plan exits from inferior-good markets in growing economies.
4. **Location and expansion:** Choose markets with fast income growth for luxury products.

**Cross elasticity**
1. **Pricing a product line:** For a firm making related products (car models, soap brands, razors), cutting the price of one model may reduce sales of a related model (cannibalisation). Pricing must consider the whole line.
2. **Competitive strategy:** A high positive E_c with a rival's product means a rival's price cut will hurt sales. The firm must monitor and respond.
3. **Complementary pricing:** Price one good low to boost a complement (printers and cartridges, razors and blades, consoles and games).
4. **Market definition and competition policy:** Products with high cross elasticity are in the same market. Regulators use this to judge mergers and monopoly power.
5. **Diversification and bundling decisions.**

### Conclusion
Income elasticity measures how demand responds to income and classifies goods as luxuries, necessities or inferior goods. Cross elasticity measures how demand responds to the prices of related goods and identifies substitutes and complements. Both are essential for forecasting, pricing, product-line management and competitive strategy.

**Source:** Block 2, Unit 5 – Demand Elasticity (Sections 5.7–5.8)

---

## Q5. Differentiate between economic costs and accounting costs. Explain with illustrations.

### Accounting costs
- **Actual (outlay / acquisition) costs** of resources purchased from others, recorded in the books: raw materials, wages, rent, interest paid, depreciation, taxes.
- Accountants take a **retrospective view** to report financial position, profit or loss, and tax liability.
- They are also called **explicit costs**.
- *Illustration:* hiring a worker at Rs 150 a day for 10 days gives an accounting cost of Rs 1,500. Fifteen workers at Rs 100 a day for 10 days gives Rs 15,000.

### Economic costs
- **All costs of using resources, measured by their opportunity cost**: **explicit costs plus implicit costs**.
- **Implicit costs** are the value of resources owned by the firm or its owners in their next-best use: the owner's forgone salary, interest on own capital, rent on own premises, and normal profit.
- Economists take a **forward-looking** view: what costs will be under alternative decisions. They often value resources at **replacement / current** cost rather than historical cost.
- *Illustration:* Mr Ram leaves a Rs 5 lakh job to run his own business. The accounting cost of his labour is 0, but the economic (opportunity) cost is **Rs 5 lakh a year**.

### Illustration – accounting vs economic profit (IGNOU: Mr Raj)
| | Accountant (Rs) | Economist (Rs) |
|---|---|---|
| Sales | 8,00,000 | 8,00,000 |
| Cost of goods sold | 6,00,000 | 6,00,000 |
| Salaries | 40,000 | 40,000 |
| Depreciation | 10,000 | 10,000 |
| **Explicit costs** | **6,50,000** | **6,50,000** |
| Implicit: owner's salary as manager | – | 50,000 |
| Implicit: interest on owner's equity | – | 25,000 |
| **Total costs** | 6,50,000 | **7,25,000** |
| **Profit** | **Accounting profit 1,50,000** | **Economic profit 75,000** |

### Another illustration – historical vs replacement cost
A firm bought raw material for Rs 1,00,000. Its current market (replacement) price is Rs 1,70,000. For pricing a new order:
- The **accountant** uses Rs 1,00,000.
- The **economist** uses **Rs 1,70,000**, since that is what the material could be sold for or would cost to replace.
- The difference of Rs 70,000 is the opportunity cost ignored by historical costing. Using historical cost in inflationary times can lead to under-pricing.

### Differences
| Basis | Accounting costs | Economic costs |
|---|---|---|
| Coverage | Explicit costs only | Explicit + implicit (opportunity) costs |
| Time orientation | Past (historical records) | Future (decision-relevant) |
| Valuation | Historical / acquisition cost | Opportunity / replacement cost |
| Purpose | Financial statements, taxation, legal reporting | Managerial decisions: pricing, output, investment, entry and exit |
| Profit concept | Accounting profit = TR − explicit costs | Economic profit = TR − (explicit + implicit); normal profit is a cost |
| Sunk costs | Recorded | Ignored for decisions (irrelevant) |
| Objectivity | Objective, verifiable | Partly estimated |

### Significance for managers
- A firm with positive accounting profit may have **negative economic profit**, meaning owners could do better elsewhere. Decisions on continuing a business, accepting orders and investing should use economic costs.
- Accounting data remain the base for economic cost estimates and are required for legal purposes.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis (Sections 8.2–8.4)

---

## Q6. Explain short-run cost functions.

### Meaning
A **cost function** expresses cost as a function of output: **C = f(Q)**, given input prices and technology. The **short run** is a period in which some inputs (plant, machinery, key staff) are **fixed** and others (labour, materials, power) are **variable**. Short-run cost functions are derived from the short-run production function. With fixed input prices, **diminishing returns** to the variable factor cause **increasing marginal cost**.

### Components
1. **Total fixed cost (TFC):** does not vary with output, and is incurred even at zero output (rent, depreciation, insurance, interest, salaries of permanent staff). The graph is a **horizontal line**.
2. **Total variable cost (TVC):** varies with output (materials, wages, power). It is 0 at Q = 0. It first rises at a decreasing rate (increasing returns), then at an increasing rate (diminishing returns), giving an inverse-S shape.
3. **Total cost (TC) = TFC + TVC:** the TVC curve shifted up by TFC.
4. **Average fixed cost (AFC) = TFC/Q:** falls continuously (a rectangular hyperbola).
5. **Average variable cost (AVC) = TVC/Q:** U-shaped.
6. **Average total cost (ATC) = TC/Q = AFC + AVC:** U-shaped. Its minimum occurs at a larger output than the minimum of AVC.
7. **Marginal cost (MC) = ΔTC/ΔQ = ΔTVC/ΔQ:** U-shaped. It cuts AVC and ATC from below at their minima. MC is unaffected by fixed cost.

### Numerical illustration
| Q | TFC | TVC | TC | AFC | AVC | ATC | MC |
|---|---|---|---|---|---|---|---|
| 0 | 100 | 0 | 100 | – | – | – | – |
| 1 | 100 | 50 | 150 | 100.0 | 50.0 | 150.0 | 50 |
| 2 | 100 | 90 | 190 | 50.0 | 45.0 | 95.0 | 40 |
| 3 | 100 | 120 | 220 | 33.3 | 40.0 | 73.3 | 30 |
| 4 | 100 | 160 | 260 | 25.0 | 40.0 | 65.0 | 40 |
| 5 | 100 | 220 | 320 | 20.0 | 44.0 | 64.0 | 60 |
| 6 | 100 | 300 | 400 | 16.7 | 50.0 | 66.7 | 80 |

MC is lowest at Q = 3. AVC is lowest at Q = 3–4 (Rs 40). ATC is lowest at Q = 5 (Rs 64), where MC (60) is close to ATC.

### Functional forms of the short-run cost function
| Form | Equation | MC | Shapes |
|---|---|---|---|
| **Linear** | TC = a + bQ | MC = b (constant) | AVC = MC = b; ATC falls continuously. Used in break-even analysis (relevant range) |
| **Quadratic** | TC = a + bQ + cQ² | MC = b + 2cQ (rising) | AVC rises linearly; ATC is U-shaped |
| **Cubic** | TC = a + bQ − cQ² + dQ³ | MC = b − 2cQ + 3dQ² (U-shaped) | Inverse-S TC; U-shaped AVC, ATC and MC (the traditional theory). Example: C = 1262 + Q − 0.03Q² + 0.005Q³, so at Q = 30, C = Rs 1,400 |

In each form, **a = TFC**.

### Diagrams (described)
1. **Total cost panel:** a horizontal TFC line; TVC from the origin with an inverse-S shape; TC parallel to TVC at a vertical distance equal to TFC.
2. **Per-unit panel:** AFC falling hyperbola; U-shaped AVC and ATC (the gap between them, AFC, narrows); U-shaped MC passing through the minima of AVC and ATC.

### Uses in managerial decisions
- **Output and pricing:** MR = MC; price floor = minimum AVC (the **shut-down point**).
- **Break-even analysis:** Q_BE = TFC/(P − AVC).
- **Operating leverage**, special orders, overtime decisions, flexible budgeting and cost control.

### Conclusion
Short-run cost functions describe how fixed, variable, average and marginal costs change with output for a given plant. Their shapes follow from the law of variable proportions. They underpin daily operating decisions on output, pricing, break-even and shut-down.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis (Section 8.9 Short Run Cost Functions)

---

## Q7. Explain the different types of market structures with the help of examples.

### Basis of classification
Markets are classified by four characteristics:
1. number and size distribution of sellers;
2. number and size distribution of buyers;
3. product differentiation;
4. conditions of entry and exit.

These give four basic types.

### 1. Perfect competition
- **Features:** a very large number of small buyers and sellers; **homogeneous** product; free entry and exit; perfect knowledge; each firm a **price taker** facing a horizontal demand curve (P = AR = MR).
- **Equilibrium:** P = MC. In the long run, P = minimum LAC, with normal profit only.
- **Examples (close approximations):** wheat and rice in mandis, vegetables in local markets, shares of a company on the stock exchange, foreign exchange.

### 2. Monopoly
- **Features:** a **single seller**; no close substitutes; **entry blocked** (patents, licences, control of resources, natural monopoly); price maker with a downward-sloping demand curve (MR < AR); supernormal profits possible in the long run; price discrimination possible.
- **Examples:** Indian Railways, electricity distribution in a city, a patented drug, local water supply.

### 3. Monopolistic competition
- **Features:** **many sellers** of **differentiated** products (close substitutes); fairly free entry; some price control; heavy advertising and non-price competition. Long-run normal profit with excess capacity.
- **Examples:** restaurants, garments, toothpastes (various brands), soaps, beauty salons, coaching centres, mobile accessories.

### 4. Oligopoly
- **Features:** **few large sellers**; homogeneous (pure) or differentiated products; significant entry barriers; **mutual interdependence**, so strategic behaviour, price rigidity (kinked demand), collusion (cartels), price leadership and game theory apply.
- **Examples:** telecom (Jio, Airtel, Vi), cement, steel, aviation, automobiles, cola drinks (Coca-Cola and Pepsi), tyres.
- **Duopoly** (two sellers) is a special case.

### Other structures
- **Monopsony:** a single buyer (e.g., a sole large employer in a town; a large steel plant buying from local suppliers).
- **Oligopsony:** few buyers (sugar mills buying cane).
- **Bilateral monopoly:** a single seller facing a single buyer.

### Comparative summary
| Feature | Perfect competition | Monopolistic competition | Oligopoly | Monopoly |
|---|---|---|---|---|
| Number of sellers | Very many | Many | Few | One |
| Product | Homogeneous | Differentiated | Homogeneous or differentiated | Unique |
| Entry | Free | Easy | Restricted | Blocked |
| Price control | None | Some | Considerable, interdependent | Considerable |
| Demand curve of firm | Horizontal | Downward, elastic | Kinked / indeterminate | Downward (market demand) |
| Non-price competition | None | High | High | Low |
| Long-run profit | Normal | Normal | Supernormal possible | Supernormal possible |
| Example | Wheat market | Restaurants | Telecom, cement | Indian Railways |

### Managerial relevance
Market structure determines a firm's pricing freedom, the importance of rivals' reactions, the role of advertising, entry strategy and regulatory exposure (Competition Act, 2002).

**Source:** Block 4, Units 10–12 – Market Structure; Pricing under different market structures

---

## Q8. Differentiate between monopolistic competition and oligopoly markets giving real life examples.

### Monopolistic competition
A market with **many firms** selling **differentiated products** that are close substitutes, with **free entry and exit**. Each firm has a small monopoly over its brand but faces strong competition from substitutes.
- **Real-life examples:** restaurants and cafés in a city; readymade garments; toothpaste and shampoo brands; salons; tuition centres; bakery and sweet shops; mobile-cover sellers.

### Oligopoly
A market dominated by **a few large firms**, each with a significant share, so that each firm's decisions **affect the others**. This creates **mutual interdependence** and strategic behaviour.
- **Real-life examples:** Indian telecom (Jio, Airtel, Vi); airlines (IndiGo, Air India group); cement (UltraTech, Ambuja–ACC, Shree); passenger cars (Maruti, Hyundai, Tata, Mahindra); cola drinks (Coca-Cola, PepsiCo); steel; tyres; aircraft manufacture (Boeing–Airbus duopoly).

### Differences
| Basis | Monopolistic competition | Oligopoly |
|---|---|---|
| Number of firms | Many; each with a small share | Few; each with a large share |
| Interdependence | Little – firms act independently | **High** – each considers rivals' reactions (strategic behaviour, game theory) |
| Product | Differentiated (brands, quality, location) | Homogeneous (cement, steel) or differentiated (cars, soft drinks) |
| Entry and exit | Relatively free; low barriers | Significant barriers: scale economies, capital, patents, brand loyalty, licences, strategic deterrence |
| Demand curve of the firm | Downward sloping, highly elastic, **determinate** | **Indeterminate**, depends on rivals' reactions; often **kinked** (Sweezy) |
| Pricing behaviour | Each firm sets price by MR = MC; some independent price competition | **Price rigidity**; non-price competition; collusion (cartels), **price leadership** (dominant or barometric); price wars when cooperation breaks down |
| Advertising / selling costs | Important, to differentiate the brand | Very heavy, often defensive (cola and telecom advertising wars) |
| Long-run profit | **Normal profit** (free entry; AR tangent to LAC) | **Supernormal profits can persist** because of barriers |
| Efficiency | Excess capacity; P > MC | P > MC; possible inefficiency; but scale economies may lower costs |
| Models | Chamberlin's group equilibrium | Kinked demand, cartel, price leadership, Cournot, Bertrand, game theory (Prisoner's dilemma) |
| Concentration | Low concentration ratio | High concentration ratio (e.g., top-4 share > 60%) |
| Example of strategic behaviour | A new café cuts coffee prices; others barely notice | Jio's 2016 free-data launch forced Airtel and Vi to cut tariffs sharply (price war); later the operators raised tariffs at about the same time (tacit coordination) |

### Similarities
- Both are forms of **imperfect competition**: downward-sloping demand, P > MC, and some price-setting power.
- Both use **product differentiation and advertising**.
- Both are more common in reality than perfect competition or pure monopoly.

### Conclusion
Monopolistic competition has many small firms with differentiated products, free entry and normal long-run profits. Oligopoly has a few large interdependent firms behind entry barriers. Their strategic behaviour leads to price rigidity, collusion or price wars, and they may earn sustained supernormal profits.

**Source:** Block 4, Unit 12 – Pricing under Monopolistic and Oligopolistic Competition
