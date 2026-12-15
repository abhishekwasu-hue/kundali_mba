# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, June 2024

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:**
- Section A has six questions, each carrying 15 marks. Attempt any **four**.
- Section B is **compulsory** and carries 40 marks. Attempt both questions (20 marks each).
- Use of calculator is permissible.

> All numerical answers were checked with Python.

---

# Section A

## Q1. "Primary data may either be collected through the observation method or through the questionnaire method." Explain, in view of the statement, any one method in brief.

### Primary data
**Primary data** are original data collected for the first time by the investigator (or his agents) for the specific purpose of the enquiry, e.g. a company surveying customers about a new product. Once used by someone else, the same data become secondary data. IGNOU states that primary data may be collected by the **observation method** or the **questionnaire method**. Both are explained below (the question asks for any one; the questionnaire method is the more widely used).

### (A) Questionnaire method (main answer)
The investigator draws up a **questionnaire** containing all the relevant questions and records the respondents' answers. Because the observation method is often inaccurate, the questionnaire method is the most widely used. It can be administered in three ways:

**1. Personal interview:** the interviewer meets the respondent face to face, asks the questions and records the answers.
- *Merits:* most accurate and reliable; the interviewer can explain questions, clear doubts, cross-check answers and observe reactions; high response rate; suitable for illiterate respondents.
- *Limitations:* time-consuming and costly when respondents are many and widely scattered; interviewer bias is possible.
- *Example:* a bank's survey of rural borrowers by field staff.

**2. Mail questionnaire:** the questionnaire is mailed (or attached to products or inserted in newspapers and magazines, or today e-mailed/online) and respondents fill it in and return it.
- *Merits:* cheap, suitable for a very large and geographically scattered population; respondents answer at their convenience and without interviewer influence.
- *Limitations:* only for literate respondents; low and slow response; questions may be misunderstood; no control over who answers.
- *Example:* a warranty-registration card with a few questions on buying motives.

**3. Telephone interviews:** the investigator asks the questions over the telephone.
- *Merits:* less expensive and fast; wide reach.
- *Limitations:* only those with telephones can be covered; only a few short questions can be asked; no visual cues.
- *Example:* a customer-satisfaction call after a car service.

**General limitations:** respondents may be unwilling to share sensitive information (income, age, personal life); questions may be interpreted differently, causing errors.

**Designing the survey:** define the objectives and population, decide the sample, draft clear, short, unambiguous and logically sequenced questions (avoid leading and personal questions), pre-test (pilot) the questionnaire, collect, edit and tabulate the data.

### (B) Observation method (in brief)
The investigator **asks no questions**; he simply observes the phenomenon and records the data, personally or with mechanical/electronic devices (CCTV, traffic counters, footfall counters, people meters for TV viewing).
- *Merits:* records actual behaviour rather than what people say; no dependence on the respondent's willingness or memory.
- *Limitations:* attitudes, motives and opinions cannot be observed; physical limitations of the observer cause errors; can be slow and costly.
- *Example:* counting how many shoppers pick up a product from a new shelf display in a supermarket.

### Conclusion
The choice between methods depends on the information needed, the respondents, the budget and time. Often both are combined, e.g. a store observes shopping behaviour and then interviews a sample of shoppers.

*Source: Block 1, Unit 1 – Collection of Data (1.2 Primary and secondary data; 1.3 Methods of collecting primary data)*

---

## Q2. Seven methods of imparting business education were ranked by MBA students of two universities. Calculate the rank correlation coefficient.

| Method | Rank A (R₁) | Rank B (R₂) | d = R₁ − R₂ | d² |
|---|---|---|---|---|
| I | 2 | 1 | 1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | 3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | 2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| **Total** | | | **0** | **Σd² = 28** |

**Spearman's rank correlation coefficient:**

  rₛ = 1 − 6Σd²/[n(n² − 1)] = 1 − (6 × 28)/[7 × 48] = 1 − 168/336 = **0.50**

**Interpretation:** there is a **moderate positive correlation** between the two universities' rankings. Students of both universities broadly agree on the relative merits of the teaching methods (method VII is ranked 6th by both; I and II are near the top for both), but there are notable differences (methods III and V). The agreement is partial, not strong.

*Source: Block 4, Unit 14 – Correlation (Rank correlation)*

---

## Q3. The total burning time of a light bulb is exponentially distributed with a mean time between failures of 1000 hours. What is the probability that a bulb will burn more than 1000 hours? (e⁻¹ = 0.368)

### Exponential distribution
If T is exponential with mean 1/λ, then
- p.d.f.: f(t) = λe^(−λt), t ≥ 0
- **P(T > t) = e^(−λt)** and P(T ≤ t) = 1 − e^(−λt)

### Solution
Mean = 1/λ = 1000 hours, so λ = 1/1000 = 0.001 per hour.

  P(T > 1000) = e^(−λ × 1000) = e^(−0.001 × 1000) = e^(−1) = **0.368**

**Answer:** there is a **36.8%** chance that a bulb burns for more than 1000 hours.

**Interpretation:** although the *mean* life is 1000 hours, only about 37% of bulbs exceed the mean, because the exponential distribution is highly positively skewed: many bulbs fail early and a few last very long. (The exponential distribution is "memoryless": the probability of surviving another 1000 hours is 0.368 whatever the bulb's present age.)

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Exponential distribution)*

---

## Q4. Explain why forecasting is so important in business. Identify the applications of forecasting for medium- and short-term decisions.

### Meaning
**Forecasting** is the scientific estimation of future values (demand, sales, costs, prices) using past data and a defined model or assumptions. It is objective and repeatable, unlike a **prediction**, which is a subjective hunch.

### Importance of forecasting
1. **Starting point of planning:** production, purchase, manpower, finance and marketing plans all depend on the sales forecast.
2. **Long lead times:** decisions taken now (capacity, recruitment, inventory) bear fruit later, so they must be based on expected future conditions.
3. **Reduces uncertainty:** demand depends on competitors, prices, advertising, weather and the economy; forecasting gives a reasoned estimate of these effects.
4. **Optimum use of resources:** avoids over-production and idle capacity as well as stock-outs and lost sales.
5. **Financial planning:** cash budgets, working-capital needs and borrowing.
6. **Pricing, distribution and promotion policies** (e.g. timing of festive-season campaigns).
7. **Control:** forecasts become standards against which actual performance is compared.

### Applications for medium-term decisions (about a year or so)
- **Aggregate production planning:** the production levels of the plant for the coming year.
- **Manpower planning:** recruitment, training, overtime or temporary staff.
- **Inventory policy:** levels of raw material and finished goods stocks; order quantities.
- **Annual budgeting:** sales, production, expense and cash budgets.
- **Capacity adjustments:** subcontracting, additional shifts.
- **Sales targets and territory planning; supplier contracts; advertising budgets.**
- *Methods:* regression on historical data, causal/econometric models, time series decomposition (trend and seasonal indices), surveys of buyer intentions, sales-force composite.
- *Example:* a cement company forecasting monthly demand for the next year (with monsoon seasonality) to plan production and maintenance shutdowns.

### Applications for short-term decisions (days to a few months)
- **Daily/weekly production scheduling** and assignment of jobs to machines.
- **Inventory replenishment** and purchase orders.
- **Staffing of shifts** (e.g. bank tellers, call-centre agents, hospital nurses).
- **Cash management:** daily cash requirements at ATMs and branches.
- **Logistics:** dispatch planning and vehicle routing.
- *Methods:* simple and weighted averages, **moving averages**, **exponential smoothing**, short-term time series (Box-Jenkins) models.
- *Example:* a dairy cooperative forecasting next day's milk demand in each city zone; an e-commerce firm forecasting daily orders during a sale to plan delivery staff.

### Conclusion
Forecasting is indispensable because almost every business decision is about the future. For medium- and short-term decisions, quantitative methods based on past data (regression, time series, moving averages, exponential smoothing) give reliable forecasts that guide production, inventory, staffing and finance.

*Source: Block 4, Unit 13 – Business Forecasting (13.1 Introduction; 13.3 Forecasting for medium and short-term decisions)*

---

## Q5. Explain the concept of sampling distribution. Also state why we need to study sampling distributions.

### Concept
- A **statistic** is any quantity calculated from sample values x₁, x₂, …, xₙ (e.g. sample mean x̄, sample variance s², sample proportion p̄, sample median).
- Different random samples from the same population give different values of the statistic. Therefore **a sample statistic is itself a random variable** with its own probability distribution.
- The probability distribution of a sample statistic, taken over all possible samples of a given size, is called its **sampling distribution**.
- *IGNOU example:* the weight of containers filled by an automatic machine. Each sample of n containers gives a mean weight; the distribution of these means over all possible samples is the sampling distribution of the mean.
- The **standard deviation of a sampling distribution** is called the **standard error (SE)** of the statistic.

### Important sampling distributions
1. **Sampling distribution of the mean:** mean of x̄ = μ; SE = σ/√n (with the finite population correction √[(N − n)/(N − 1)] when sampling without replacement from a finite population). If the population is normal, x̄ is normal.
2. **Central Limit Theorem:** for large samples (n ≥ 30), x̄ is approximately normal whatever the shape of the population.
3. **Sampling distribution of the variance:** (n − 1)s²/σ² follows a **chi-square** distribution with n − 1 d.f. (normal population).
4. **Student's t distribution:** t = (x̄ − μ)/(s/√n) with n − 1 d.f., for small samples with σ unknown.
5. **Sampling distribution of the proportion:** mean = p, SE = √[p(1 − p)/n], approximately normal for large n.

### Why study sampling distributions?
1. **Basis of all statistical inference:** sample statistics are the basis of all inferences about populations. Knowing their distribution lets us calculate the probability that a statistic falls in a given interval.
2. **Estimation:** confidence intervals (x̄ ± Z·SE) are built from the sampling distribution.
3. **Hypothesis testing:** we judge whether an observed sample result is "unusual" under H₀ by comparing it with its sampling distribution (e.g. Z, t, χ² tests).
4. **Measuring reliability:** the standard error measures the precision of an estimate; a smaller SE means a more reliable estimate.
5. **Deciding sample size:** the SE formula shows how large n must be for a desired precision.
6. **Managerial decisions:** *IGNOU example:* 45% of all talcum powder users prefer our brand. If a "new improved" version is tested on a random sample of 100 users and 52 prefer it, the sampling distribution of the proportion (SE = √(0.45 × 0.55/100) ≈ 0.05) shows whether the improvement is real or just chance.

### Conclusion
The sampling distribution links what we observe in a sample to what is true of the population. Without it, estimation, hypothesis testing and sample-size decisions would be impossible.

*Source: Block 3, Unit 10 – Sampling Distributions (10.1 Introduction: what is a sampling distribution, why study it; 10.2–10.6)*

---

## Q6. Write short notes on any three of the following.

### (a) Mathematical properties of the median
- **Sum of absolute deviations is minimum:** Σ|x − Median| is smaller than the sum of absolute deviations from any other value.
- It is a **positional average**, the middle value of the ordered data (the 50th percentile = Q₂ = D₅); it divides the distribution into two equal parts.
- **Not affected by extreme values** (outliers), so it suits skewed data such as income and property prices.
- Can be computed for **open-end distributions** and for qualitative (ordinal) data (e.g. ranking of intelligence).
- Can be located **graphically**, from the intersection of the "less than" and "more than" ogives.
- Empirical relationship (moderately skewed): Mode = 3 Median − 2 Mean.
- *Limitations:* not based on all observations; not suitable for further algebraic treatment (the combined median of two groups cannot be found from their medians); affected more by sampling fluctuations than the mean.
*Source: Block 1, Unit 3 – Measures of Central Tendency*

### (b) Pascal distribution
- A discrete distribution of the **number of trials n needed to obtain r successes** in independent Bernoulli trials with constant probability of success p (also called the negative binomial distribution).
- The r-th success must occur on the n-th trial, with r − 1 successes in the first n − 1 trials:
  **f(n | r, p) = ⁿ⁻¹Cᵣ₋₁ pʳ qⁿ⁻ʳ**, n = r, r + 1, …
- **Mean = r/p; Variance = rq/p².**
- *Example:* if 20% of sales calls result in an order (p = 0.2), the expected number of calls to obtain 5 orders = 5/0.2 = 25 calls.
- When r = 1 it becomes the geometric distribution. It contrasts with the binomial, where n is fixed and the number of successes is random.
*Source: Block 2, Unit 6 – Discrete Probability Distributions (Pascal distribution)*

### (c) Hypothesis testing procedure
1. **State H₀ and H₁** (e.g. H₀: μ = 500 g; H₁: μ ≠ 500 g).
2. **Choose the level of significance α** (5% or 1%); this is the probability of a Type I error.
3. **Choose the appropriate test statistic and its sampling distribution** (Z for large samples or known σ, t for small samples, χ² for variance/goodness of fit, F for variances).
4. **Determine the critical region** (one-tailed or two-tailed; e.g. ±1.96 at 5%).
5. **Collect sample data and compute the test statistic.**
6. **Decide:** reject H₀ if the statistic falls in the critical region (or p-value < α); otherwise do not reject.
7. **Draw the managerial conclusion** and consider the risk of Type I and Type II errors.
*Source: Block 3, Unit 11 – Testing of Hypotheses*

### (d) Linear regression
- **Regression** estimates the value of a dependent variable (Y) from an independent variable (X) using an average functional relationship.
- **Simple linear regression model:** Y = β₀ + β₁X + ε, where ε is a random error. The fitted line is Ŷ = a + bX.
- Parameters are estimated by **least squares** (minimising Σ(Y − Ŷ)²): b = [nΣXY − ΣXΣY]/[nΣX² − (ΣX)²], a = Ȳ − bX̄.
- **b** (regression coefficient) shows the change in Y for a one-unit change in X. The two regression lines (Y on X, X on Y) intersect at (X̄, Ȳ); r = ±√(b_yx·b_xy).
- **Goodness of fit:** coefficient of determination r²; standard error of estimate.
- Extends to multiple regression (several X's) and non-linear models that can be transformed to linear form.
- *Example:* sales forecast from advertising expenditure.
*Source: Block 4, Unit 15 – Regression*

### (e) Stratified sampling
- The population is divided into **non-overlapping, internally homogeneous groups (strata)** on the basis of a characteristic related to the study (income, region, firm size), and a **random sample is drawn from each stratum**.
- **Proportional allocation:** sample size from each stratum proportional to its size. **Disproportional (optimum) allocation:** larger samples from more variable strata.
- *Example:* to study savings habits, divide bank customers into salaried, business and retired, and sample randomly from each.
- *Merits:* more precise than simple random sampling of the same size; ensures representation of every group; allows separate analysis of each stratum; administratively convenient.
- *Demerits:* requires knowledge of strata and a frame for each; wrong stratification reduces efficiency.
*Source: Block 3, Unit 9 – Sampling Methods*

---

# Section B (Compulsory)

## Q7. Five coins are tossed 3200 times. Test the hypothesis that the coins are biased.

| No. of heads | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Frequency | 80 | 570 | 1100 | 900 | 500 | 50 |

### Step 1 – Hypotheses
- **H₀:** the coins are unbiased, i.e. the number of heads follows a binomial distribution with n = 5, p = 0.5.
- **H₁:** the coins are biased (the data do not fit this binomial distribution).

### Step 2 – Expected frequencies
P(r heads) = ⁵Cᵣ (½)⁵ = ⁵Cᵣ/32. Expected frequency = 3200 × ⁵Cᵣ/32 = 100 × ⁵Cᵣ.

| Heads (r) | ⁵Cᵣ | Expected (E) |
|---|---|---|
| 0 | 1 | 100 |
| 1 | 5 | 500 |
| 2 | 10 | 1000 |
| 3 | 10 | 1000 |
| 4 | 5 | 500 |
| 5 | 1 | 100 |
| **Total** | 32 | **3200** |

### Step 3 – Chi-square statistic

| r | O | E | O − E | (O − E)² | (O − E)²/E |
|---|---|---|---|---|---|
| 0 | 80 | 100 | −20 | 400 | 4.0 |
| 1 | 570 | 500 | 70 | 4900 | 9.8 |
| 2 | 1100 | 1000 | 100 | 10000 | 10.0 |
| 3 | 900 | 1000 | −100 | 10000 | 10.0 |
| 4 | 500 | 500 | 0 | 0 | 0.0 |
| 5 | 50 | 100 | −50 | 2500 | 25.0 |
| **Total** | 3200 | 3200 | 0 | | **χ² = 58.8** |

### Step 4 – Degrees of freedom and critical value
Number of classes k = 6. Since p = 0.5 is specified by H₀ (not estimated from the data), only one constraint (total frequency) applies:
d.f. = k − 1 = 6 − 1 = **5**. χ² critical at 5% with 5 d.f. = **11.070**.

### Step 5 – Decision
χ² calculated = 58.8 > 11.070, so **H₀ is rejected**.

### Conclusion
The observed distribution of heads differs significantly from what unbiased coins would produce. **The coins are biased.** (The observed data show too few 0, 3 and 5-head outcomes and too many 1 and 2-head outcomes compared with the fair-coin expectation; the mean number of heads is 2.41 per toss of 5 coins against 2.5 expected, suggesting a bias towards tails.)

*Note:* if p were estimated from the data, one more d.f. would be lost (d.f. = 4, critical value 9.488); the conclusion would be the same.

*Source: Block 3, Unit 12 – Chi-square Tests (Goodness of fit test); Block 2, Unit 6 – Binomial distribution*

---

## Q8. Explain the term probability theory. What are the different approaches to probability theory?

### Meaning
Business decisions are taken under **uncertainty**: will a new product succeed, will a customer default, will demand exceed supply? **Probability** is a numerical measure of the likelihood that an event will occur, on a scale from **0 (impossible) to 1 (certain)**. **Probability theory** is the body of concepts, rules and models (addition and multiplication rules, conditional probability, Bayes' theorem, probability distributions) for measuring and combining such likelihoods systematically. It is the foundation of sampling, estimation, hypothesis testing, decision theory, quality control, insurance and risk management.

### Basic terms
- **Random experiment:** an act whose outcome is uncertain (tossing a coin, inspecting an item).
- **Sample space (S):** the set of all possible outcomes.
- **Event:** a subset of the sample space.
- **Mutually exclusive events:** cannot occur together. **Collectively exhaustive events:** together cover the whole sample space. **Independent events:** the occurrence of one does not affect the probability of the other.
- **Equally likely events:** no reason to expect one rather than another.

### Approaches to probability
**1. Classical (a priori) approach**
- If an experiment has n **equally likely, mutually exclusive and exhaustive** outcomes, and m of them favour event A:
  **P(A) = m/n**
- *Example:* P(head) = 1/2; P(drawing an ace from a pack) = 4/52.
- Probability is known **before** the experiment, by logical reasoning.
- *Limitations:* applies only when outcomes are equally likely and finite; useless for most business situations (e.g. probability that a machine fails or a customer buys).

**2. Relative frequency (empirical, a posteriori) approach**
- Probability is the **limit of the relative frequency** of the event when the experiment is repeated a large number of times under identical conditions:
  **P(A) = lim (m/n) as n → ∞**
- *Example:* if 30 of the last 1,000 items produced were defective, P(defective) ≈ 0.03; insurance companies estimate the probability of death at a given age from mortality tables.
- *Limitations:* requires repeated trials under stable conditions and much past data; not applicable to unique events.

**3. Subjective (personal) approach**
- Probability is the **degree of belief** of a person in the occurrence of an event, based on experience, judgement and available information.
- *Example:* a marketing manager's estimate that a new product has a 0.6 probability of success; an investor's belief that the RBI will cut rates.
- Used for **unique, non-repeatable** decisions where data are lacking; different people may assign different probabilities.
- Bayesian decision analysis combines subjective prior probabilities with sample information.

**4. Axiomatic approach (unifying framework)**
Whatever the approach, probability must satisfy the axioms: (i) 0 ≤ P(A) ≤ 1; (ii) P(S) = 1; (iii) for mutually exclusive events, P(A ∪ B) = P(A) + P(B). All rules of probability (addition, multiplication, conditional probability, Bayes' theorem) are derived from these.

### Which approach to use?
Games of chance → classical; repetitive business processes with data (defect rates, arrivals, claims) → relative frequency; one-time strategic decisions (new product, new market) → subjective.

### Conclusion
Probability theory gives managers a rational language for uncertainty. The classical, relative-frequency and subjective approaches each suit different situations, while the axioms ensure that probabilities from any source can be combined consistently.

*Source: Block 2, Unit 5 – Basic Concepts of Probability (5.2 Basic concepts; 5.3 Different approaches to probability theory)*
