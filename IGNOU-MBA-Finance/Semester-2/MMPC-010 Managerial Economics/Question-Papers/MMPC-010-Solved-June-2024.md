# MMPC-010: Managerial Economics – Solved Paper, Term-End Examination June 2024

| Item | Details |
|---|---|
| Course | MMPC-010 Managerial Economics |
| Exam | Term-End Examination, June 2024 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | Attempt **any five** questions. All questions carry equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-010 study material. All numericals were verified with Python.

---

## Q1. Discuss in detail value maximization as an objective of the firm. Give examples.

### From profit maximisation to value maximisation
Traditional theory assumes the firm maximises **profit** (TR − TC) in a single period. In practice, most firms **sacrifice short-term profit to increase long-term profit**. They spend heavily now on R&D, new capital equipment, brand building and market development, which yields returns later. Single-period profit maximisation cannot explain such behaviour. The modern theory therefore states that the **objective of the firm is to maximise its wealth or value**.

### Value of the firm
The value of the firm is the **present (discounted) value of all expected future profits**:

> **Value = π₁/(1+r) + π₂/(1+r)² + … + πₙ/(1+r)ⁿ = Σ πₜ/(1+r)ᵗ = Σ (TRₜ − TCₜ)/(1+r)ᵗ**

where πₜ is the expected profit in year t, r is the appropriate discount rate (reflecting the cost of capital and risk), and n is the time horizon. For a listed company, value is reflected in its **share price and market capitalisation** (shareholder wealth maximisation).

**Example:** Expected profits of Rs 10 lakh, 12 lakh and 15 lakh over three years, with r = 10%:
Value = 10/1.1 + 12/1.21 + 15/1.331 = 9.09 + 9.92 + 11.27 = **Rs 30.28 lakh**.

### How each part of the firm influences value (from the equation)
| Component | How it can be increased | Who contributes |
|---|---|---|
| **TR** ↑ | Better products, pricing, advertising, distribution, new markets | Marketing managers, sales representatives |
| **TC** ↓ | Efficient production, cost control, better technology | Production managers, manufacturing engineers |
| **r** ↓ (lower risk and cost of capital) | Sound financing, risk management, stable earnings | Financial managers |
| Future π ↑ and the timing of π | Innovation, new products, cost-reducing processes | R&D personnel |

Every department affects the value of the firm. Value maximisation therefore provides a **common, integrating goal**.

### Superiority over simple profit maximisation
1. **Considers the time value of money** through discounting.
2. **Considers risk:** a riskier profit stream is discounted at a higher r.
3. **Long-term orientation:** justifies investments in R&D, brand building, training and capacity that reduce current profit.
4. **Objective and measurable** for listed firms (share price).
5. **Consistent with investment decisions** (NPV > 0 raises value).
6. **Serves owners' interests**, and indirectly other stakeholders, since a firm cannot raise long-run value while neglecting customers, employees or society.

### Examples
- **Pharmaceutical firms** spend large sums for years on drug development (low current profit) to earn patented-drug profits later.
- **E-commerce and technology firms** (e.g., Amazon in its early years, Indian start-ups) accepted losses to build market share and networks, while their market valuation rose.
- **Reliance Jio** offered free or very cheap services initially, sacrificing short-term profit to gain a large subscriber base and long-term value.
- **Tata Steel or Maruti** investing in new plants: current profits fall because of depreciation and interest, but the expected PV of future profits rises.
- **Dividend vs retention:** a firm retains earnings for projects with returns above r, which raises value.

### Constraints and criticisms
- **Constraints:** resource limits (capital, skilled labour, technology), legal and regulatory constraints (environment, labour laws, minimum wages), and contractual obligations.
- **Agency problem:** managers (agents) may pursue their own goals (salary, power, prestige, sales or growth, as in Baumol, Marris and Williamson) instead of owners' value. Remedies include boards of directors, stock options, performance pay and the threat of takeovers.
- **Other objectives:** sales maximisation, growth, **satisficing** (Simon), social responsibility.
- Future profits and the discount rate are hard to estimate.

### Conclusion
Value maximisation, maximising the present value of expected future profits, is the dominant modern objective of the firm. It incorporates time, risk and long-term strategy, links the work of every department, and explains behaviour that short-run profit maximisation cannot.

**Source:** Block 1, Unit 2 – The Firm: Stakeholders, Objectives and Decision Issues (Section 2.3 Value Maximisation)

---

## Q2. Discuss the importance of regression analysis for a manager. Explain the process of specifying the regression equation.

### Meaning
**Regression analysis** estimates the **mathematical relationship between a dependent variable and one or more explanatory variables** from data. The simple linear form is Y = a + bX (a is the intercept, b is the slope). The multiple form is Y = a + b₁X₁ + … + bₖXₖ. Parameters are estimated by **ordinary least squares (OLS)**, which minimises the sum of squared residuals.

**Example (IGNOU):** A cost function C = a + bQ + cQ² + dQ³ estimated as C = 1262 + Q − 0.03Q² + 0.005Q³. At Q = 30, C = 1262 + 30 − 27 + 135 = **Rs 1,400**.

### Importance of regression analysis for a manager
1. **Demand estimation and forecasting:** quantify how sales depend on price, income, advertising and competitors' prices. This is the basis for production, inventory, capacity and manpower planning.
2. **Measuring elasticities:** price, income, cross and advertising elasticities, read directly from log-linear (power) regressions. Used for pricing and promotion decisions.
3. **Cost estimation:** estimate fixed and marginal cost (e.g., C = a + bQ, where b is MC) for pricing, break-even and output decisions.
4. **Production function estimation:** Cobb–Douglas to measure marginal products and returns to scale.
5. **Testing hypotheses:** is the effect of advertising significant? (t-test, R², F-test).
6. **Identifying the key drivers** of sales or costs, so effort and budgets can be concentrated on them.
7. **What-if and sensitivity analysis:** for example, the effect of a 10% price cut, or of a competitor's price change.
8. **Replacing guesswork with objective, quantitative evidence** in decision-making.

### Process of specifying the regression equation (IGNOU steps)
**Step 1 – Identify the variables.**
- Decide the **range of variables likely to affect demand**: own price, advertising, prices of substitutes and complements, income, cost and availability of credit (for consumer durables), population, and special "other" factors (season, festivals, tastes).
- The choice is guided by economic theory and knowledge of the market. It must be made before proceeding.

**Step 2 – Collect data.**
- Assemble quantitative data on each variable.
- **Own variables** (own price, advertising) are available from company records.
- **Competitors' prices** can be observed in retail markets over time. Competitors' product designs can be studied by buying their products (which may be expensive).
- **Confidential data** (rivals' advertising budgets, new product plans) may be impossible to get and may have to be left out.
- **Income, population, interest rates and credit** data come from government statistics.
- **Tastes and expectations** are hard to measure. Survey data are often qualitative and must be **converted** (indices, dummy variables).
- Choose **time-series** or **cross-section** data, and adjust for inflation.

**Step 3 – Specify the functional form.**
- **Linear demand function:** Q = a + bP + cA (+ dY + ePs …). The coefficients b and c show the absolute impact of a unit change in price and advertising on Q.
- **Power (exponential / multiplicative) function:** Q = aP^b A^c.
  - Taking logs gives the **log-linear form**: log Q = log a + b log P + c log A, which is linear in parameters and can be estimated by OLS.
  - **b and c are directly the elasticities** (constant elasticity).
- The choice depends on theory, the scatter of data (straight or curved), and convenience of interpretation.

**Step 4 – Estimate the equation** by OLS using software (Excel, SPSS, etc.):
- b = Σ(X−X̄)(Y−Ȳ)/Σ(X−X̄)² and a = Ȳ − bX̄.

**Step 5 – Evaluate the results:**
- signs and size of coefficients;
- **standard errors and t-tests** (|t| > about 2 indicates significance);
- **R²** (explanatory power);
- the **F-statistic**;
- problems such as **multicollinearity**, **autocorrelation**, heteroscedasticity, and the **identification problem** (separating demand from supply).

**Step 6 – Use the equation** for prediction: substitute values of the independent variables to forecast demand.

### Conclusion
For a manager, regression analysis turns data into measurable relationships for forecasting, pricing, costing and planning. Its usefulness depends on correct specification: choosing the right variables, gathering good data, and selecting the proper (linear or power) functional form.

**Source:** Block 1, Unit 3 – Basic Concepts and Techniques (Sections 3.7–3.9); Block 2, Unit 6 – Demand Estimation and Forecasting

---

## Q3. Differentiate between market demand curve and individual demand curve. Explain with examples.

### Individual demand curve
- Shows the **quantities of a good that one consumer (or household) is willing and able to buy at different prices** during a period, other things (income, tastes, prices of related goods) being constant.
- Derived from the consumer's utility maximisation (MU_x/P_x = MU_y/P_y). Slopes downward because of diminishing marginal utility and the income and substitution effects.

### Market demand curve
- Shows the **total quantity demanded by all consumers in the market at each price**.
- It is the **horizontal summation** of individual demand curves: at each price, the quantities demanded by all buyers are added. Qd_market(P) = Σ qᵢ(P).

### Example (horizontal summation)
| Price (Rs) | Consumer A | Consumer B | Consumer C | **Market demand** |
|---|---|---|---|---|
| 10 | 2 | 1 | 0 | **3** |
| 8 | 3 | 2 | 1 | **6** |
| 6 | 4 | 4 | 2 | **10** |
| 4 | 6 | 5 | 4 | **15** |

Consumer C buys nothing at Rs 10 but enters at Rs 8. As price falls, **new buyers enter** the market. This makes the market demand curve **flatter (more elastic)** than individual curves.

**Diagram (described):** Three panels show the downward-sloping individual curves d_A, d_B and d_C. A fourth panel shows the market curve D, obtained by adding the quantities horizontally at each price. D lies further to the right and is flatter.

### Differences
| Basis | Individual demand curve | Market demand curve |
|---|---|---|
| Scope | One consumer | All consumers in the market |
| Derivation | From the consumer's preferences and budget (utility analysis) | **Horizontal sum** of individual curves |
| Determinants | Price, the individual's income, tastes, related prices, expectations | All individual determinants **plus number of buyers (population), income distribution, demographic composition** |
| Shape / elasticity | May be steep; may have kinks (a consumer may not buy at high prices) | Smoother and generally **flatter / more elastic** (new buyers enter at lower prices) |
| Shifts | When the individual's income or tastes change | Also when population changes, new consumers enter, or income distribution changes |
| Use | Consumer behaviour theory | Market price determination (with market supply); demand forecasting; firm's sales potential |
| Example | A household's monthly demand for milk: 30 litres at Rs 50, 40 litres at Rs 40 | A city's total milk demand: 10 lakh litres a day at Rs 50, 13 lakh litres at Rs 40 |

### Firm vs market demand
A **firm's demand curve** is a share of market demand. Its share depends on market structure: horizontal under perfect competition, the market curve itself under monopoly, and a share under oligopoly and monopolistic competition.

### Managerial relevance
Firms estimate market demand to judge the size and growth of the market, then estimate their own share. Segment-wise individual demand (by income, age or region) helps in segmentation, pricing and promotion.

**Source:** Block 2, Unit 4 – Demand Concepts and Analysis

---

## Q4. Explain the following techniques of demand forecasting: (i) Expert opinion (ii) Surveys

### Introduction
Forecasts may be made by the firm's own economists, by forecasting consultants, or based on government information. "A forecast cannot be better than the data from which it is derived." Three important sources of data are **expert opinion, surveys and market experiments**. Other techniques include trend projection, smoothing, barometric indicators and econometric models.

### (i) Expert opinion
**Meaning:** Forecasts based on the **collective judgement of knowledgeable persons**. This may be:
- managers conferring on economic conditions (jury of executive opinion);
- the company's **sales force** estimating their territories' prospects (sales-force composite);
- **outside consultants** with industry knowledge.

Although not always based on hard data, the insights of people close to the industry are very valuable, especially for new products and turning points.

**Delphi technique:**
- **Anonymous, iterative** rounds of forecasts by a panel, with **controlled feedback** of others' responses.
- **IGNOU example:** six experts forecast next year's sales growth.
  - Round 1: 8%, 8%, 5%, 5%, 5%, 0%.
  - After seeing each other's views, Round 2: 2%, 5%, 6%, 6%, 7%, 7%.
  - Iterations continue until **consensus** or until there is little further change.
- Each expert must consider **why** his judgement differs from others, so forecasts should become more precise with each round. Anonymity removes the influence of dominant personalities.

**Merits:** uses experience and judgement; quick; possible when data are absent; considers qualitative factors such as policy changes.

**Limitations:**
- **Expensive:** top experts command large fees, and using busy managers has an opportunity cost.
- Results depend on the skill and insight of the experts.
- Subjective bias. Some experts refuse to be influenced, so later rounds change little.

### (ii) Surveys
**Meaning:** Collecting information directly from those who make the decisions, on the principle that **plans generally form the basis of future actions**.

**Types:**
- **Surveys of managerial plans:** for example, capital expenditure plans of large corporations, made well in advance, give a good forecast of demand for capital goods.
- **Consumer surveys of buying intentions:** households are asked about planned purchases (cars, durables).
- **Published surveys:** NCAER's survey of Market Information of Households; private agencies such as ORG-MARG and TNS India; RBI consumer-confidence surveys.
- **Own surveys by the firm:** especially for **new or modified products**, where no past data exist. These identify the **demographic characteristics** (age, education, income) of likely buyers and how their decisions are made.
- **Census vs sample** survey; **end-use** survey for intermediate goods.

**Requirements for meaningful surveys:**
- **precisely worded, unambiguous questions**;
- a **representative sample** of potential customers;
- an administration method (personal, telephone, mail, online) that produces **accurate responses**.

**Merits:** first-hand information; useful for new products and short-term forecasts; reveals buyer profiles.

**Limitations:**
- **costly and time-consuming**;
- **intentions may not translate into purchases**;
- respondents may give socially desirable answers;
- sampling errors;
- less reliable for long-term forecasts.

### Comparison
| Basis | Expert opinion | Surveys |
|---|---|---|
| Source | Executives, sales force, consultants, Delphi panel | Buyers (households, firms) |
| Nature | Judgemental | Direct (stated intentions or plans) |
| Best for | New situations, turning points, long-term views | New products, short-term demand, capital goods |
| Main risk | Bias, cost of experts | Intentions ≠ actual behaviour; cost |

**Source:** Block 2, Unit 6 – Demand Estimation and Forecasting

---

## Q5. Explain the types of statistical analysis. Discuss the limitations of different types of statistical analysis.

### Context
After choosing the **functional form** of a production (or cost) function, for example Cobb–Douglas Q = A K^α L^β (estimated in log form: log Q = log A + α log K + β log L), the next step is to choose the **type of statistical analysis** for estimation. There are three types.

### (a) Time-series analysis
- Uses data on the **inputs used and outputs produced over a number of past periods**. *Example:* labour, capital and raw materials used in the steel industry, and steel output, each year from 1970 to 2000. Regression is then used to estimate the input–output relationship.
- **Appropriate for:** a **single firm that has not undergone significant technological change** during the period.
- **Problems for an industry:** firms change capacity, inputs and outputs at different paces.

### (b) Cross-section analysis
- Uses data on **inputs and outputs of different firms (or sectors, plants) at one point in time**. *Example:* labour, capital and raw materials used, and output, of various steel firms in 2020.
- Regression across firms estimates the production function.
- It avoids the changing-technology problem of time series, but assumes all firms use similar technology and operate efficiently.

### (c) Engineering analysis
- Uses **technical information supplied by engineers or agricultural scientists**, gathered by **experiment** or from experience with day-to-day working of the technical process.
- Used when time-series and cross-section data do not suffice.
- **Advantage:** the range of applicability is known, and it is **not restricted to the narrow range of actually observed values**.

### Limitations
1. **Narrow range of observations (time series and cross-section):** estimates are valid only within the observed range. **Extrapolation may mislead.** For example, MP may fall sharply above 85% capacity utilisation, but a function estimated from data in the 70–85% range would not show this.
2. **Constant-technology assumption (time series):** it assumes all observations come from the **same production function**. Firms continually adopt better, faster or cheaper methods, which creates new production functions. *Remedy:* include technology (time) as an explanatory variable.
3. **Efficiency assumption:** the theoretical production function includes **only efficient (least-cost) input combinations**. Years of below-normal (inefficient) production should be excluded, but time-series data rarely meet this criterion. Cross-section data also mix efficient and inefficient firms.
4. **Engineering data are narrow in scope:** they concentrate on **manufacturing** activities and say nothing about the firm's **marketing or financial** activities, which also affect production. They can also be costly and may ignore managerial and behavioural factors.
5. **Conceptual and statistical measurement problems:**
   - *Output:* physical units are fine for one product. For multi-product firms, a weighted average (cost weights) or deflated value series is needed. One must choose between gross value and **net value added** (preferable where raw-material intensity is high).
   - *Inputs:* measuring capital (heterogeneous machines, depreciation, utilisation) and labour quality.
   - *Statistical problems:* multicollinearity between K and L, autocorrelation, errors in variables.
6. **Cross-section-specific problems:** differences among firms in management quality, location, product mix and accounting practices; and the assumption that all firms are on the same function.

### Conclusion
Time-series, cross-section and engineering analyses each provide a way to estimate production (and cost) functions, but each has limitations: a narrow observed range, changing technology, inefficiency in the data, the limited scope of engineering data, and measurement problems. Managers should combine methods and interpret estimates within their range of validity.

**Source:** Block 3, Unit 7 – Production Function (Estimation of production function; types of statistical analyses and their limitations)

---

## Q6. Briefly differentiate between short-run cost functions and long-run cost functions. Also use diagrams to illustrate your answer.

### Short-run cost functions
- **Short run:** at least one input (plant size, machinery) is **fixed**. Output can be changed only by varying variable inputs.
- **Cost components:**
  - TC = TFC + TVC;
  - AFC (falls continuously);
  - **AVC, ATC and SMC are U-shaped** because of the **law of variable proportions** (diminishing returns to the variable factor);
  - SMC cuts AVC and ATC at their minimum points.
- **Diagram (described):** Output on the x-axis and cost on the y-axis. TFC is horizontal. TVC is an inverse-S curve from the origin. TC runs parallel to TVC, starting at TFC. In the per-unit panel, AFC is a falling hyperbola, AVC and ATC are U-curves (ATC's minimum lies to the right of AVC's), and SMC is a U-curve through both minima.

### Long-run cost functions
- **Long run:** **all inputs are variable**, so the firm can choose any plant size. There are **no fixed costs**. It is a **planning horizon**, and the LRAC is the **planning curve**.
- **LRAC is the envelope** of the SRAC curves. For each output, it shows the lowest average cost obtainable by choosing the best plant size.
- **Diagram (described):** Several SRAC curves (SRAC₁…SRAC₄) for successively larger plants. With few plant sizes, the LRAC is scalloped (the lowest segments). With many plant sizes, it is a smooth U-shaped curve tangent to each SRAC.
  - On the falling part of LRAC, tangency is on the falling part of each SRAC (an under-utilised plant).
  - On the rising part, tangency is on the rising part of each SRAC.
  - At the minimum of LRAC, the **optimum plant** (SRAC₄) is tangent at its own minimum, and **SRAC = SRMC = LRAC = LRMC**.
- **LRTC = LRAC × Q** starts from the origin. LRMC cuts LRAC at its minimum.
- The U-shape reflects **returns to scale**: economies of scale (falling LRAC), the optimum scale, then diseconomies (rising LRAC, mainly managerial). Empirically, LRAC is often **L-shaped** beyond the minimum efficient scale.

### Differences
| Basis | Short-run cost function | Long-run cost function |
|---|---|---|
| Time | Period with at least one fixed input | Period long enough to vary all inputs |
| Fixed costs | Exist (TFC, AFC) | None – all costs variable |
| Governing law | **Law of variable proportions** (diminishing returns) | **Returns to scale** (economies/diseconomies of scale) |
| Shape of AC | U-shaped, relatively steep | U-shaped (or L-shaped), flatter – the envelope of SRACs |
| Plant | Given plant, operated at different intensities | Choice among plant sizes |
| Starting point of TC | TFC (positive intercept) | Origin |
| Decision use | **Operating decisions:** output, pricing, shut-down (P < AVC), break-even, overtime, special orders | **Planning decisions:** plant size, expansion, technology choice, location, investment |
| Called | Operating curve | Planning curve |
| Example | Rent of the existing factory is fixed; wages and materials vary with output this month | Deciding whether to build a 1-lakh or a 5-lakh-tonne cement plant |

### Relationship
- LRAC ≤ SRAC at every output. They are equal only at the tangency point for each plant.
- If expected output differs from the output for which the current plant is optimal, the firm should **change plant size** in the long run to move onto the LRAC. Profit per unit rises by the cost difference.

**Source:** Block 3, Unit 8 – Short Run Cost Analysis (Section 8.8 Short-run and long-run costs); Unit 9 – Long Run Cost Analysis (Section 9.2)

---

## Q7. Briefly explain the important entry barriers. What are the factors determining conditions of entry?

### Conditions of entry
**Conditions of entry** refer to the **ease or difficulty with which new firms can enter** an industry.
- Over the long term, the **number of firms, seller concentration and degree of competition** depend on entry conditions: free entry gives many sellers, and restricted entry gives few.
- Difficult entry gives incumbents more freedom in pricing and output.
- A new entrant brings new goods and services, new technology and managerial techniques, changes in the balance between sectors, and more opportunities.

### Factors determining conditions of entry
1. **Legal barriers:**
   - **patents** (exclusive right to the patent holder or licensee, e.g., a patented drug for about 12–20 years);
   - **industrial licensing** and **reservation of products** (common in India in the 1970s–80s);
   - government monopolies (Indian Railways).
2. **Initial capital cost:** basic industries such as coal, steel and power need huge capital, so few firms exist. Non-durable consumer goods need little capital, so there are many firms.
3. **Vertical integration:** integrated firms produce both raw material or intermediate product and the final product (SAIL and TISCO in steel; DMart in retail). A new entrant must enter at several stages, so its capital needs rise.
4. **Optimum (minimum efficient) scale of production:** if the scale at which LRAC is minimum is large relative to the market, only a few firms can operate efficiently (electricity generation, aircraft production).
5. **Product differentiation:** a market leader with many variants (e.g., a breakfast-cereal firm with over 40 varieties) crowds retail shelf space, which raises the cost of entry. Brand loyalty built by **heavy advertising** (as with soft-drink majors) makes entry difficult even for an equally good product.

### Important entry barriers (classification)
**(a) Natural barriers – economies of scale**
- When LRAC falls over a large range of output relative to market demand, small entrants face very high average costs, so entry is unprofitable. This leads to **natural monopoly** (power transmission, railways, aircraft manufacture).
- Technological progress can erode them (telecom is no longer a natural monopoly).

**(b) Legal barriers**
- Patents, copyrights, trademarks, licences, franchises, and government regulation and permits.

**(c) Strategic barriers** (created deliberately by incumbents' behaviour):
- **Entry-limit pricing:** the incumbent sets price **below the short-run profit-maximising level** so that an entrant could not cover its costs. This requires a **cost advantage** (lower LRAC).
  - IGNOU example: profit-maximising price Rs 100 at 50,000 units with LRAC Rs 80 gives profit (100 − 80) × 50,000 = **Rs 10,00,000**.
  - The limit price is Rs 90 at 70,000 units, giving profit (90 − 80) × 70,000 = **Rs 7,00,000**. This is lower, but it protects the market from entrants, who would otherwise take away share.
- **Building excess capacity:** signals readiness to raise output and cut price if entry occurs (a capacity barrier).
- **Multiple products / economies of scope:** joint production lowers costs.
- **New product development and brand proliferation:** offering many substitutes (e.g., many soap brands for different segments) leaves no niche for entrants.
- **Industry standards and high switching costs:** e.g., Microsoft Windows compatibility.
- **Heavy advertising and brand loyalty.**
- **Control of essential inputs or distribution channels**, and exclusive dealing.

**(d) Other barriers:** absolute cost advantages (learning curve, access to cheap raw materials or finance); network effects; government policies such as tariffs and FDI caps.

### Conclusion
Entry conditions shape market structure in the long run. They are determined by legal rules, capital needs, vertical integration, minimum efficient scale and product differentiation. Barriers may be natural (scale economies), legal (patents, licences) or strategic (limit pricing, excess capacity, brand proliferation, switching costs). Managers use them to protect market share and profits.

**Source:** Block 4, Unit 10 – Market Structure and Barriers to Entry (Sections 10.2–10.5)

---

## Q8. What is Monopolistic Competition? Explain price and output determination under monopolistic competition in the short-run.

### Meaning
**Monopolistic competition** (Chamberlin, 1933) is a market with **many sellers** of **differentiated but close-substitute products**, and **free entry and exit**. It combines elements of monopoly (each firm has a brand, giving some price-setting power) and competition (many firms and close substitutes).

**Examples:** restaurants, garments, toothpaste and soap brands, beauty salons, coaching institutes, mobile handsets.

### Characteristics
1. **Large number of firms**, each with a small market share. Firms act independently, with little interdependence.
2. **Product differentiation:** real (quality, design, features) or perceived (brand, packaging, advertising, location, service). Each firm is a "mini-monopolist" of its own brand.
3. **Downward-sloping but highly elastic demand (AR)** curve, because close substitutes exist. MR < AR.
4. **Free entry and exit** in the long run.
5. **Selling costs:** heavy advertising and sales promotion to shift demand and make it less elastic.
6. **Non-price competition** (quality, service, advertising) alongside price competition.
7. **Group** instead of industry, since products are not identical.

### Short-run price and output determination
- Each firm maximises profit where **MR = SMC** (with MC rising through MR). Price is set from its demand curve at that output.
- In the short run, the number of firms and plant sizes are fixed, so the firm may earn:
  1. **Supernormal profit:** P > SAC at equilibrium output.
  2. **Normal profit:** P = SAC (AR tangent to SAC).
  3. **Loss:** P < SAC. It continues producing if **P ≥ AVC**, covering variable cost and part of fixed cost. If P < AVC, it shuts down.

**Diagram (described) – supernormal profit case:**
- Price/cost on the y-axis and output on the x-axis.
- A **downward-sloping, fairly flat AR (demand)** curve with **MR** below it.
- U-shaped **SAC** and **SMC** curves.
- **MR = SMC** at point E gives output Q₁. Going up to AR gives price P₁.
- At Q₁, SAC = C₁ < P₁. **Profit = (P₁ − C₁) × Q₁** (the shaded rectangle).

**Loss case:** demand lies below SAC at the MR = MC output. The loss is (C₁ − P₁) × Q₁. The firm stays in the short run if P₁ ≥ AVC.

**Numerical illustration:**
- Demand P = 50 − 0.5Q, so MR = 50 − Q. SMC = 10 + 0.5Q.
- MR = MC: 50 − Q = 10 + 0.5Q gives **Q = 26.67** and **P = Rs 36.67**.
- If SAC at this output is Rs 30, profit = (36.67 − 30) × 26.67 ≈ **Rs 177.8**.

### Short run vs long run
- **Short-run supernormal profits attract new firms**, which introduce close substitutes. Each existing firm's demand shifts **left** and becomes more elastic until **AR is tangent to LAC**: P = LAC, giving **only normal profit**, with MR = LMC.
- Losses cause exit until normal profit is restored.
- The long-run tangency occurs on the **falling part of LAC**, so firms operate with **excess capacity**. P > MC, so there is no allocative efficiency.

### Managerial implications
- Firms rely on **differentiation and advertising** to make demand less elastic and to keep earning profits.
- **Pricing** has some freedom but is limited by close substitutes.
- **Short-run profits are temporary**, so continuous innovation is needed.

### Conclusion
Monopolistic competition has many firms selling differentiated products with free entry. In the short run, each firm acts like a small monopolist, producing where MR = MC and charging the price given by its demand curve. It may earn profits or incur losses. In the long run, entry and exit reduce profit to normal, with excess capacity.

**Source:** Block 4, Unit 12 – Pricing under Monopolistic and Oligopolistic Competition (Monopolistic competition: short-run and long-run equilibrium)
