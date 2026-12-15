# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, June 2023

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:**
- (i) There are seven questions in total. Answer any **five**.
- (ii) All questions carry equal marks (20 each).
- (iii) Calculators are allowed.

> All seven questions are answered. All numerical answers were checked with Python.

---

## Q1. Why is forecasting so important in business? Identify the application of forecasting for short-term and medium-term decisions.

### Meaning
**Forecasting** is the scientific estimation of future values of variables such as demand, sales, costs and prices, using past data together with a well-defined model or assumptions. IGNOU distinguishes it from **prediction**, a subjective estimate based on a person's intuition. Forecasting is objective and repeatable; in practice it is often refined by managerial judgement.

### Importance of forecasting in business
1. **Basis of all planning:** the demand forecast drives production, purchasing, manpower, financial and marketing plans.
2. **Long lead times:** capacity, recruitment and inventory decisions take time to implement, so they must anticipate future conditions.
3. **Handling uncertainty:** demand is affected by competitors' prices, advertising, weather, population and economic conditions; forecasting reduces (but cannot remove) this uncertainty.
4. **Efficient use of resources:** avoids excess stocks, idle capacity and overtime, as well as shortages and lost sales.
5. **Financial planning:** cash budgets, working capital and borrowing needs.
6. **Pricing, distribution and promotion** decisions (e.g. umbrella makers plan for the monsoon; consumer-durable firms plan for Diwali).
7. **Control:** forecasts become benchmarks for comparing actual performance; forecast control signals when a method needs revision.

### Applications for medium-term decisions (roughly 3 months to 2 years)
- **Aggregate production planning:** the production level of a plant over the next year.
- **Manpower requirements:** recruitment, training, temporary workers and overtime.
- **Inventory policy:** stock levels and order quantities for raw materials and finished goods.
- **Annual budgets** (sales, production, cash), **sales targets** and territory planning.
- **Capacity adjustment:** extra shifts, subcontracting, supplier contracts.
- *Methods:* regression on historical data, causal/econometric models, time series decomposition, buyer-intention surveys.
- *Example:* a fan manufacturer forecasting monthly demand for the next year to build stock before summer.

### Applications for short-term decisions (days to about 3 months)
- **Daily/weekly production planning and scheduling;** job sequencing.
- **Inventory replenishment** and purchase orders.
- **Workforce scheduling** (bank counters, call centres, hospital shifts).
- **Daily cash requirements** (ATM cash loading, branch cash).
- **Transport and dispatch planning.**
- *Methods:* simple and weighted averages, **moving averages, exponential smoothing**, short-term time series and Box-Jenkins models.
- *Example:* a dairy forecasting tomorrow's milk demand route-wise; a quick-commerce company forecasting hourly orders to plan delivery riders.

### Conclusion
Forecasting is important because every business decision concerns the future. Medium-term forecasts support tactical planning of production, manpower, inventory and budgets, while short-term forecasts support day-to-day scheduling and replenishment.

*Source: Block 4, Unit 13 – Business Forecasting (13.1 Introduction; 13.3 Forecasting for medium and short-term decisions)*

---

## Q2. The overall percentage of failures in a certain examination is 40. What is the probability that out of a group of 6 candidates at least 4 passed the examination?

### Identify the distribution
Each candidate either passes or fails, the probability is constant and candidates are independent, so this is a **Bernoulli process** and X = number passing ~ **Binomial(n = 6, p)**.
- Probability of failure q = 0.40, so probability of passing **p = 0.60**.

  P(X = r) = ⁶Cᵣ (0.6)ʳ (0.4)⁶⁻ʳ

### At least 4 passed: P(X ≥ 4) = P(4) + P(5) + P(6)
- P(4) = ⁶C₄ (0.6)⁴ (0.4)² = 15 × 0.1296 × 0.16 = **0.31104**
- P(5) = ⁶C₅ (0.6)⁵ (0.4)¹ = 6 × 0.07776 × 0.4 = **0.18662**
- P(6) = ⁶C₆ (0.6)⁶ = 1 × 0.046656 = **0.04666**

  **P(X ≥ 4) = 0.31104 + 0.18662 + 0.04666 = 0.54432 ≈ 0.544**

**Answer:** the probability that at least 4 of the 6 candidates pass is about **0.544 (54.4%)**.

*Source: Block 2, Unit 6 – Discrete Probability Distributions (Bernoulli process; Binomial distribution)*

---

## Q3. Calculate Bowley's measure of skewness from the following data.

| Commission (₹) | No. of salesmen (f) | cf |
|---|---|---|
| 1,000–1,200 | 4 | 4 |
| 1,200–1,400 | 10 | 14 |
| 1,400–1,600 | 16 | 30 |
| 1,600–1,800 | 29 | 59 |
| **1,800–2,000** | **52** | **111** ← Q₁ class |
| **2,000–2,200** | **80** | **191** ← Median class |
| **2,200–2,400** | **32** | **223** ← Q₃ class |
| 2,400–2,600 | 23 | 246 |
| 2,600–2,800 | 17 | 263 |
| 2,800–3,000 | 7 | 270 |
| **Total** | **N = 270** | |

Formula: Value = L + [(position − cf)/f] × h, with h = 200.

**Q₁:** position N/4 = 67.5 → class 1,800–2,000 (cf 59 < 67.5 ≤ 111).
  Q₁ = 1,800 + [(67.5 − 59)/52] × 200 = 1,800 + 32.69 = **₹1,832.69**

**Median (Q₂):** position N/2 = 135 → class 2,000–2,200 (111 < 135 ≤ 191).
  Md = 2,000 + [(135 − 111)/80] × 200 = 2,000 + 60 = **₹2,060.00**

**Q₃:** position 3N/4 = 202.5 → class 2,200–2,400 (191 < 202.5 ≤ 223).
  Q₃ = 2,200 + [(202.5 − 191)/32] × 200 = 2,200 + 71.875 = **₹2,271.88**

**Bowley's coefficient of skewness:**

  Sk_B = (Q₃ + Q₁ − 2 Md)/(Q₃ − Q₁)
  = (2,271.88 + 1,832.69 − 2 × 2,060)/(2,271.88 − 1,832.69)
  = (4,104.57 − 4,120)/439.18
  = −15.43/439.18
  **= −0.035**

**Interpretation:** the coefficient is very close to zero and slightly negative. The distribution of commission is **almost symmetrical, with a very slight negative skew**: the median is marginally closer to Q₃ than to Q₁ (Q₃ − Md = 211.88 vs Md − Q₁ = 227.31).

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (Quartiles; 4.11 Relative skewness – Bowley's coefficient)*

---

## Q4. "The success of collecting data through a questionnaire depends mainly on how skilfully and imaginatively the questionnaire has been designed." In view of the statement, explain the designing of a questionnaire.

### Introduction
In the questionnaire method of collecting primary data, the investigator prepares a list of questions and records the answers (by personal interview, mail or telephone). A badly designed questionnaire will never gather the relevant data, so its design is the key to a successful survey. A survey design involves (a) designing the questionnaire, (b) pre-testing it, and (c) editing the primary data.

### Points to be kept in mind in designing a questionnaire (IGNOU)
1. **Covering letter:** explain the purpose of the study, assure confidentiality, and give some motivation or inducement for responding, so that the respondent feels a sense of involvement.
2. **Minimum number of questions:** the fewer the questions, the better the response and completeness. As a rough guide, 15–40 questions; if more than 25, divide the questionnaire into parts.
3. **Simple, short and unambiguous questions:** avoid vague words. Instead of "Are you literate?", ask about the highest qualification: (a) high school (b) graduation (c) post-graduation. Prefer yes/no or multiple-choice questions; generally avoid open-ended questions.
4. **Avoid sensitive or personal questions** (income, profits, private life). If they are essential, assure strict confidentiality.
5. **No calculations:** questions should not require the respondent to calculate (ask for monthly expenditure categories rather than "what percentage of income do you spend on food?").
6. **Logical arrangement:** questions should follow a natural sequence so the respondent need not refer back. Start with easy introductory questions, then vital questions, and end with light questions so the overall impression is pleasant.
7. **Cross-checks:** include questions that test the reliability of answers, e.g. with a question on income ask "Are you an income-tax assessee?"
8. **Footnotes / instructions:** clarify possible doubts, e.g. in income classes ₹1,000–2,000 and ₹2,000–3,000, state where a person earning exactly ₹2,000 belongs.

### Other good practices
- Avoid **leading** or loaded questions ("Don't you think our brand is the best?") and double-barrelled questions ("Is the product cheap and durable?").
- Use **mutually exclusive and exhaustive** answer options (add "Others, please specify").
- Use appropriate **scales** (e.g. a 5-point Likert scale) for attitudes.
- Ensure a neat, attractive layout with enough space for answers; code answers for tabulation.
- **Pre-test (pilot survey)** on a small group to detect confusing questions, then revise.

### Example (consumer survey for a new soap)
1. Name, age group, city (introductory) → 2. Which soap brand do you use now? (multiple choice) → 3. What do you consider while buying soap: price, fragrance, skin care, brand? (rank) → 4. Would you try a new ayurvedic soap at ₹40? (Yes/No/Maybe) → 5. Suggestions (light, optional).

### Conclusion
A skilfully designed questionnaire (short, clear, logical, non-offensive and pre-tested) improves the response rate and accuracy of the data. Since the data collected can never be better than the questions asked, the success of a survey depends heavily on questionnaire design.

*Source: Block 1, Unit 1 – Collection of Data (1.3 Methods of collecting primary data; 1.4 Designing of questionnaire)*

---

## Q5. A sample of 100 students has mean height 64 inches and S.D. 4 inches. Can it reasonably be regarded that the population mean height is 66 inches? (At α = 0.05, critical Z = ±1.96.)

### Step 1 – Hypotheses
- **H₀: μ = 66 inches**
- **H₁: μ ≠ 66 inches** (two-tailed test)

### Step 2 – Test statistic
Large sample (n = 100), so the Z-test is used, with s estimating σ.

  SE = s/√n = 4/√100 = 4/10 = 0.4

  Z = (x̄ − μ₀)/SE = (64 − 66)/0.4 = −2/0.4 = **−5.0**

### Step 3 – Decision rule
At α = 0.05 (two-tailed), reject H₀ if Z < −1.96 or Z > +1.96.

### Step 4 – Decision
|Z| = 5.0 > 1.96, so **H₀ is rejected**.

### Conclusion
The sample mean of 64 inches is five standard errors below 66 inches, which is far too large a difference to be due to chance. It **cannot reasonably be regarded that the population mean height is 66 inches**; the population mean is significantly lower.

*(95% confidence interval for μ: 64 ± 1.96 × 0.4 = 63.22 to 64.78 inches, which does not contain 66.)*

*Source: Block 3, Unit 11 – Testing of Hypotheses (Test for population mean, large sample); Unit 10 – Sampling Distributions*

---

## Q6. Find the coefficient of correlation for the following data.

| X | Y | X² | Y² | XY |
|---|---|---|---|---|
| 1 | 12 | 1 | 144 | 12 |
| 2 | 11 | 4 | 121 | 22 |
| 3 | 13 | 9 | 169 | 39 |
| 4 | 15 | 16 | 225 | 60 |
| 5 | 14 | 25 | 196 | 70 |
| 6 | 17 | 36 | 289 | 102 |
| 7 | 16 | 49 | 256 | 112 |
| 8 | 19 | 64 | 361 | 152 |
| 9 | 18 | 81 | 324 | 162 |
| **ΣX = 45** | **ΣY = 135** | **ΣX² = 285** | **ΣY² = 2085** | **ΣXY = 731** |

n = 9; X̄ = 5; Ȳ = 15.

**Karl Pearson's coefficient:**

  r = [nΣXY − ΣXΣY]/√{[nΣX² − (ΣX)²][nΣY² − (ΣY)²]}
  = [9(731) − 45(135)]/√{[9(285) − 45²][9(2085) − 135²]}
  = [6,579 − 6,075]/√{[2,565 − 2,025][18,765 − 18,225]}
  = 504/√(540 × 540)
  = 504/540
  **r = 0.933**

*(Check by deviations from means: Σxy = 56, Σx² = 60, Σy² = 60, so r = 56/√(60 × 60) = 0.933.)*

**Interpretation:** there is a **very high positive correlation** between X and Y: as X increases, Y tends to increase. r² = 0.871, so about 87% of the variation in Y is associated with variation in X.

*Source: Block 4, Unit 14 – Correlation (14.2 The correlation coefficient)*

---

## Q7. Write short notes on any three of the following.

### (a) Mathematical properties of the arithmetic mean
1. **Sum of deviations from the mean is zero:** Σ(x − x̄) = 0.
2. **Sum of squared deviations from the mean is minimum:** Σ(x − x̄)² < Σ(x − A)² for any A ≠ x̄ (the basis of least squares and of the standard deviation).
3. **Combined mean:** x̄₁₂ = (n₁x̄₁ + n₂x̄₂)/(n₁ + n₂), so means of sub-groups can be combined.
4. **Effect of change of origin and scale:** if each value is increased by a constant, the mean increases by that constant; if multiplied by a constant, the mean is multiplied by it. This makes short-cut (assumed-mean, step-deviation) methods possible.
5. **Total = n × mean:** Σx = n x̄; a missing total can be found from the mean.
- *Limitations:* affected by extreme values; cannot be computed for open-end classes without assumptions; may not be an actual value in the data.
*Source: Block 1, Unit 3 – Measures of Central Tendency*

### (b) Bernoulli process
An experiment is a **Bernoulli process** if:
1. Each trial has only **two mutually exclusive and collectively exhaustive outcomes** (success/failure).
2. The **probability of success p remains constant** from trial to trial (q = 1 − p).
3. **Trials are independent.**
- *Examples:* tossing a coin; testing items from a stable production process (defective/non-defective); a customer buying or not buying.
- Random variables arising from it: the number of successes in n trials → **binomial distribution**, P(r) = ⁿCᵣ pʳ qⁿ⁻ʳ (mean np, variance npq); the number of trials to get r successes → **Pascal distribution**.
*Source: Block 2, Unit 6 – Discrete Probability Distributions*

### (c) Decision tree approach
- A graphical method for **sequential decision problems**, where decisions are taken in stages and each decision is followed by uncertain events.
- **Elements:** decision nodes (squares) with branches for alternative acts; chance nodes (circles) with branches for possible outcomes and their probabilities; payoffs at the ends of branches.
- **Solution by backward induction ("rolling back"):** start from the right; at each chance node compute the expected monetary value (EMV); at each decision node choose the branch with the highest EMV and prune the others; continue to the first decision.
- *Example:* a firm decides whether to test-market a product (cost ₹2 lakh) before deciding on a national launch; the tree shows whether the information from the test is worth its cost.
- *Merits:* clear visual structure; handles multi-stage decisions; shows the value of information. *Limitations:* becomes complex with many stages; needs probabilities and payoffs; EMV ignores risk attitude (utility can be used instead).
*Source: Block 2, Unit 8 – Decision Theory (8.4 Decision tree approach)*

### (d) Non-probability sampling
- Units are selected by the **judgement or convenience** of the investigator; the probability of selection of each unit is unknown, so **sampling error cannot be measured** and bias is possible.
- **Types:** (i) **Convenience sampling**: whoever is easily available (shoppers at a few retail shops); (ii) **Judgement sampling**: experts choose the units (useful for rare events or extreme views); (iii) **Quota sampling**: sample matches population proportions on selected characteristics (e.g. 20% high, 30% middle, 50% low income), but units within quotas are chosen by the interviewer; (iv) snowball sampling.
- *Merits:* cheap, quick, no sampling frame needed, useful in exploratory research and pilot studies. *Demerits:* not representative; results cannot be generalised with known precision.
*Source: Block 3, Unit 9 – Sampling Methods*

### (e) Least squares criterion
- When a line Ŷ = a + bX is fitted to data, each point has a residual e = Y − Ŷ.
- The **least squares criterion** chooses a and b to **minimise Σe² = Σ(Y − a − bX)²**. Squaring stops positive and negative errors from cancelling and penalises large errors more heavily.
- Setting the partial derivatives to zero gives the **normal equations**: ΣY = na + bΣX and ΣXY = aΣX + bΣX². Hence b = [nΣXY − ΣXΣY]/[nΣX² − (ΣX)²], a = Ȳ − bX̄.
- The fitted line passes through (X̄, Ȳ), and Σe = 0. It is used for regression, trend fitting and forecasting.
*Source: Block 4, Unit 15 – Regression (Least squares criterion)*
