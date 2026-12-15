# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, December 2022

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:**
- Section A has six questions, each carrying 15 marks. Attempt any **four**.
- Section B is **compulsory** and carries 40 marks. Attempt both questions (20 marks each).
- Use of calculator is permissible.

> All numerical answers were checked with Python.

---

# Section A

## Q1. "The arithmetic mean is the most commonly used and readily understood measure of central tendency." Do you agree? Comment. Also explain the mathematical properties of the arithmetic mean.

### Meaning
The **arithmetic mean (AM)** is the sum of all observations divided by their number:
- Individual series: x̄ = Σx/n
- Discrete/continuous series: x̄ = Σfx/N (x = value or class mid-point); short-cut: x̄ = A + (Σfd/N) × h

### Comment: yes, with qualifications
**Why it is the most commonly used and readily understood:**
1. **Simple to understand and easy to calculate;** the idea of "average" is familiar to everyone (average marks, average sales per day, per capita income).
2. **Based on all observations,** so it uses the full information in the data.
3. **Rigidly defined:** a single, definite value; different people get the same answer.
4. **Capable of further algebraic treatment:** combined means, standard deviation, correlation, regression and hypothesis tests are all built on the mean.
5. **Least affected by sampling fluctuations:** the means of different samples vary less than their medians or modes, which makes it the best estimator of the population mean.
6. Does not require data to be arranged in order.

**But it is not always the best average:**
- **Affected by extreme values:** the average income of 9 clerks and one CEO is misleading; the median is better.
- Cannot be computed for open-end classes without assumptions, and cannot be located graphically.
- Not suitable for qualitative data (intelligence, honesty) or for averaging rates and ratios (where the harmonic or geometric mean is appropriate).
- It may be a value that does not exist in the data (e.g. 2.3 children per family).

So the statement is broadly correct: the AM is the most widely used average, but the choice should depend on the nature of the data and the purpose.

### Mathematical properties of the arithmetic mean
1. **Sum of deviations from the mean is zero:** Σ(x − x̄) = 0. *E.g.* values 4, 6, 8 (mean 6): deviations −2, 0, +2 sum to 0.
2. **Sum of squared deviations from the mean is minimum:** Σ(x − x̄)² is less than Σ(x − A)² for any other value A. This is the basis of the standard deviation and the least-squares method.
3. **Combined mean:** if two groups have sizes n₁, n₂ and means x̄₁, x̄₂, then x̄₁₂ = (n₁x̄₁ + n₂x̄₂)/(n₁ + n₂). *E.g.* 40 workers averaging ₹20,000 and 60 averaging ₹25,000: combined mean = (8,00,000 + 15,00,000)/100 = ₹23,000.
4. **Change of origin and scale:** if every value is increased or decreased by a constant k, the mean changes by k; if every value is multiplied or divided by k, the mean is multiplied or divided by k. This justifies the assumed-mean and step-deviation methods.
5. **Σx = n x̄:** the total can be obtained from the mean and n, which helps find missing values or correct wrongly recorded items.

### Conclusion
The arithmetic mean is the most popular average because it is simple, uses all data and lends itself to further statistical analysis. However, for skewed data or data with extreme values, the median or mode may represent the data better.

*Source: Block 1, Unit 3 – Measures of Central Tendency (Arithmetic mean: properties, merits and limitations)*

---

## Q2. The total burning time of a light bulb is exponential with a mean time between failures of 1000 hours. What is the probability that a bulb will burn more than 1000 hours? (e = 2.718)

### Exponential distribution
f(t) = λe^(−λt), t ≥ 0; mean = 1/λ; **P(T > t) = e^(−λt)**.

### Solution
Mean = 1/λ = 1000 hours ⇒ λ = 0.001 per hour.

  P(T > 1000) = e^(−0.001 × 1000) = e^(−1) = 1/e = 1/2.718 = **0.368**

**Answer:** the probability that a bulb burns for more than 1000 hours is about **0.368 (36.8%)**.

**Interpretation:** only about 37% of bulbs outlast the mean life, because the exponential distribution is positively skewed (many early failures, a few very long lives). The distribution is memoryless: a bulb that has already burned 500 hours still has a 36.8% chance of burning a further 1000 hours.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Exponential distribution)*

---

## Q3. Calculate the standard deviation of the following distribution.

Step-deviation method with A = 32.5, h = 5, d = (m − 32.5)/5:

| Age | Mid-point (m) | f | d | fd | fd² |
|---|---|---|---|---|---|
| 20–25 | 22.5 | 170 | −2 | −340 | 680 |
| 25–30 | 27.5 | 110 | −1 | −110 | 110 |
| 30–35 | 32.5 | 80 | 0 | 0 | 0 |
| 35–40 | 37.5 | 45 | 1 | 45 | 45 |
| 40–45 | 42.5 | 40 | 2 | 80 | 160 |
| 45–50 | 47.5 | 35 | 3 | 105 | 315 |
| **Total** | | **N = 480** | | **Σfd = −220** | **Σfd² = 1310** |

**Mean:** x̄ = 32.5 + (−220/480) × 5 = 32.5 − 2.29 = **30.21 years**

**Standard deviation:**

  σ = h × √[Σfd²/N − (Σfd/N)²]
  = 5 × √[1310/480 − (−220/480)²]
  = 5 × √[2.7292 − 0.2101]
  = 5 × √2.5191
  = 5 × 1.5872
  **σ = 7.94 years**

(Variance = 62.98; coefficient of variation = 7.94/30.21 × 100 = 26.3%.)

**Interpretation:** the average age of the 480 persons is about 30.2 years, with a typical deviation of about 7.9 years; most persons are in the younger age groups.

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (Standard deviation)*

---

## Q4. What do you understand by "correlation coefficient"? Discuss the different types of association between variables.

### Correlation
**Correlation** is the statistical tool for studying the degree and direction of the relationship (association) between two variables, e.g. advertising and sales, price and demand, income and consumption. A **scatter diagram** gives a first visual idea of the relationship.

### Correlation coefficient
**Karl Pearson's product-moment correlation coefficient:**

  r = [(1/n)Σ(X − X̄)(Y − Ȳ)]/(σₓσᵧ) = Cov(X, Y)/(σₓσᵧ) = Σxy/√(Σx²·Σy²) (x, y = deviations from means)

**Properties and interpretation:**
- r is a **pure number** (no units) lying between **−1 and +1**.
- r > 0: positive (direct) correlation: both variables move in the same direction.
- r < 0: negative (inverse) correlation: one increases as the other decreases.
- r = 0: no linear association.
- |r| near 1: strong; near 0: weak. As a rough guide, |r| > 0.7 is high, 0.3–0.7 moderate, < 0.3 low.
- Independent of change of origin and scale; r = ±√(b_yx × b_xy).
- **r² (coefficient of determination)** = proportion of variance in Y explained by X.
- The significance of r can be tested with t = r√(n − 2)/√(1 − r²).

### Types of association between variables
1. **Perfect positive correlation (r = +1):** all points lie on a rising straight line (e.g. total cost and quantity at a constant unit price).
2. **High/moderate positive correlation (0 < r < 1):** points cluster around a rising line (advertising and sales; income and expenditure; height and weight).
3. **Perfect negative correlation (r = −1):** all points lie on a falling straight line.
4. **High/moderate negative correlation (−1 < r < 0):** points cluster around a falling line (price and quantity demanded; vehicle age and resale value).
5. **No correlation (r ≈ 0):** points are scattered randomly (shoe size and intelligence).
6. **Non-linear (curvilinear) association:** a definite relationship exists, but not along a straight line (e.g. fertiliser use and crop yield rise and then fall). Here r may be close to 0 even though the variables are strongly related, so the scatter diagram should always be examined.

**Other classifications:**
- **Simple, partial and multiple correlation:** two variables; two variables with others held constant; one variable with several others together.
- **Linear and non-linear correlation.**
- **Rank correlation** for qualitative data (Spearman).
- **Auto-correlation:** correlation of a variable with its own past values (time series).

### Caution: correlation is not causation
A high r does not prove that X causes Y. Both may be influenced by a third factor, or the association may be pure chance (**spurious or nonsense correlation**, e.g. ice-cream sales and drowning deaths, both driven by summer heat).

### Conclusion
The correlation coefficient summarises the strength and direction of a linear relationship in a single number. Together with the scatter diagram, it shows whether variables are positively, negatively, non-linearly or not related, a first step towards regression and forecasting.

*Source: Block 4, Unit 14 – Correlation (14.1 Scatter diagram; 14.2 The correlation coefficient; types of association)*

---

## Q5. Explain the "chi-square distribution". Explain how you would use it in testing independence of categorised data and testing the goodness of fit.

### Chi-square distribution
- If Z₁, Z₂, …, Zᵥ are independent standard normal variables, then **χ² = Z₁² + Z₂² + … + Zᵥ²** follows a **chi-square distribution with ν degrees of freedom**.
- Also, for samples from a normal population, (n − 1)s²/σ² follows χ² with (n − 1) d.f.
- **Properties:** takes only non-negative values (0 to ∞); positively skewed, becoming more symmetrical as d.f. increase (approaches normal for large d.f.); **mean = ν, variance = 2ν**; a separate curve for each d.f.; the sum of independent χ² variables is also χ² (additive property).
- **Uses:** (i) testing a hypothesis about a population variance; (ii) **goodness of fit**; (iii) **independence of attributes** (contingency tables); (iv) homogeneity of several populations.

### The χ² test statistic (for frequencies)

  **χ² = Σ[(O − E)²/E]**

O = observed frequency, E = expected frequency under H₀. The test is **right-tailed**: a large χ² means large discrepancies between observed and expected, so H₀ is rejected if χ² calculated > χ² critical.

**Conditions:** random sample; observations independent; total frequency reasonably large (≥ 50); each expected frequency at least 5 (otherwise pool adjacent classes); data must be frequencies, not percentages.

### (A) Test of independence (contingency tables)
*Purpose:* to test whether two categorical attributes are associated, e.g. whether brand preference depends on age group, or whether a defect rate depends on the shift.

**Steps:**
1. **H₀:** the two attributes are independent; **H₁:** they are associated.
2. Arrange data in an r × c contingency table of observed frequencies.
3. **Expected frequency** for each cell: E = (Row total × Column total)/Grand total.
4. Compute χ² = Σ(O − E)²/E over all cells.
5. **d.f. = (r − 1)(c − 1).**
6. Compare with the table value at α; reject H₀ if χ² calculated > χ² table.

*Example:* 200 customers classified by gender (2) and preferred payment mode (UPI, card, cash: 3). d.f. = (2 − 1)(3 − 1) = 2; critical χ² at 5% = 5.991. If calculated χ² = 8.2 > 5.991, payment preference is associated with gender. (For 2 × 2 tables with small expected frequencies, Yates' correction is applied.)

### (B) Goodness-of-fit test
*Purpose:* to test whether observed frequencies fit a hypothesised theoretical distribution (uniform, binomial, Poisson, normal), e.g. whether customer arrivals follow a Poisson distribution, or whether coins are unbiased.

**Steps:**
1. **H₀:** the data follow the specified distribution; **H₁:** they do not.
2. Compute the expected frequency of each class from the hypothesised distribution: E = N × P(class).
3. Pool classes with E < 5.
4. Compute χ² = Σ(O − E)²/E.
5. **d.f. = k − 1 − m**, where k = number of classes (after pooling) and m = number of parameters estimated from the sample (e.g. m = 1 for the Poisson mean, 2 for the normal mean and S.D.).
6. Reject H₀ if χ² calculated > χ² table.

*Example:* five coins tossed 3200 times; expected frequencies under p = ½ are 100, 500, 1000, 1000, 500, 100. If the observed frequencies give χ² = 58.8 with 5 d.f. (critical 11.07), the coins are judged biased.

### Conclusion
The chi-square distribution is the basis of the most widely used tests for categorical data. The independence test tells managers whether two attributes are related, and the goodness-of-fit test checks whether a theoretical model describes real data adequately.

*Source: Block 3, Unit 12 – Chi-square Tests (Chi-square distribution; test of independence; goodness-of-fit test)*

---

## Q6. Write short notes on any three of the following.

### (a) Guidelines for choosing the classes
1. **Number of classes** neither too small nor too large; preferably **5 to 15**, fewer for small data sets and more for large ones.
2. **Simple class widths** such as 5, 10, 25 (avoid 3, 7, 19).
3. **Equal class widths** as far as possible; unequal widths only where the range is very wide (e.g. income).
4. **Starting point** at 0, 5, 10 or multiples (if the minimum is 3 and width 10, start with 0–10, not 3–13).
5. **Width** determined from the range and number of classes: (max − min)/no. of classes, rounded to a convenient figure (e.g. (5,900 − 1,100)/5 = 960 → 1,000).
6. Classes should be mutually exclusive and exhaustive; avoid open-end classes; prefer the exclusive method for continuous data.
*Source: Block 1, Unit 2 – Presentation of Data (2.7 Guidelines for choosing the classes)*

### (b) Poisson distribution
- A discrete distribution for the **number of occurrences of an event in a fixed interval** of time, space or area, when events occur randomly and independently at a constant average rate (a **Poisson process**).
- **P(X = x) = e^(−m) mˣ/x!**, x = 0, 1, 2, …, where m (or λt) = mean number of occurrences.
- **Mean = Variance = m.**
- It is a limiting case of the binomial when n is large and p small (np = m, a rough rule n ≥ 20 and p ≤ 0.05).
- *Examples:* number of customers arriving at a bank counter per 10 minutes; number of defects per metre of cloth; number of accidents per month; number of calls to a call centre per minute.
- *Example:* if an average of 2 calls arrive per minute, P(no call in a minute) = e⁻² = 0.135.
*Source: Block 2, Unit 6 – Discrete Probability Distributions (Poisson process and distribution)*

### (c) Two-tailed test
- Used when H₁ is **non-directional**: H₁: μ ≠ μ₀. The critical region is split equally between both tails.
- At 5%: **Z = ±1.96** (2.5% in each tail); at 1%: ±2.58. Reject H₀ if |Z| > critical value.
- *Example:* a machine should fill 1-litre bottles. Both over-filling (cost) and under-filling (customer complaints) matter, so H₀: μ = 1000 ml vs H₁: μ ≠ 1000 ml is tested two-tailed.
- In a **one-tailed** test (H₁: μ > μ₀ or μ < μ₀), the whole α is in one tail (Z = 1.645 at 5%).
*Source: Block 3, Unit 11 – Testing of Hypotheses*

### (d) Type I and Type II errors

| Decision | H₀ true | H₀ false |
|---|---|---|
| Reject H₀ | **Type I error** (α) | Correct (power = 1 − β) |
| Accept H₀ | Correct | **Type II error** (β) |

- **Type I:** rejecting a true H₀; probability α = level of significance; *e.g.* rejecting a good lot (producer's risk).
- **Type II:** accepting a false H₀; probability β; *e.g.* accepting a defective lot (consumer's risk).
- For a fixed sample size, reducing α increases β; increasing the sample size reduces both. The relative costs of the two errors guide the choice of α.
*Source: Block 3, Unit 11 – Testing of Hypotheses (Type I and Type II errors)*

### (e) Rank correlation
- **Spearman's rank correlation coefficient** measures the association between two sets of **ranks**:
  **rₛ = 1 − 6Σd²/[n(n² − 1)]**, d = difference between paired ranks.
- Range −1 to +1, interpreted like r.
- Used for **qualitative characteristics** that cannot be measured but can be ranked (beauty, honesty, preference for teaching methods, judges' rankings in a competition), or when data are not normal.
- **Tied ranks:** give the average rank and add a correction factor (m³ − m)/12 to Σd² for each tie.
- *Example:* two universities' rankings of seven teaching methods give Σd² = 28, so rₛ = 1 − 168/336 = 0.5 (moderate agreement).
- Simple to compute and not affected by extreme values, but less precise than Pearson's r for quantitative data.
*Source: Block 4, Unit 14 – Correlation (Rank correlation)*

---

# Section B (Compulsory)

## Q7. Calculate the coefficient of correlation from the following data.

| X | Y | X² | Y² | XY |
|---|---|---|---|---|
| 9 | 15 | 81 | 225 | 135 |
| 8 | 16 | 64 | 256 | 128 |
| 7 | 14 | 49 | 196 | 98 |
| 6 | 13 | 36 | 169 | 78 |
| 5 | 11 | 25 | 121 | 55 |
| 4 | 12 | 16 | 144 | 48 |
| 3 | 10 | 9 | 100 | 30 |
| 2 | 8 | 4 | 64 | 16 |
| 1 | 9 | 1 | 81 | 9 |
| **ΣX = 45** | **ΣY = 108** | **ΣX² = 285** | **ΣY² = 1356** | **ΣXY = 597** |

n = 9; X̄ = 5; Ȳ = 12.

  r = [nΣXY − ΣXΣY]/√{[nΣX² − (ΣX)²][nΣY² − (ΣY)²]}
  = [9(597) − 45(108)]/√{[9(285) − 45²][9(1356) − 108²]}
  = [5,373 − 4,860]/√{[2,565 − 2,025][12,204 − 11,664]}
  = 513/√(540 × 540)
  = 513/540
  **r = 0.95**

**Check (deviation method):** x = X − 5, y = Y − 12:

| x | 4 | 3 | 2 | 1 | 0 | −1 | −2 | −3 | −4 |
|---|---|---|---|---|---|---|---|---|---|
| y | 3 | 4 | 2 | 1 | −1 | 0 | −2 | −4 | −3 |
| xy | 12 | 12 | 4 | 1 | 0 | 0 | 4 | 12 | 12 |

Σxy = 57, Σx² = 60, Σy² = 60 ⇒ r = 57/√(60 × 60) = 57/60 = **0.95** ✔

### Interpretation
- r = 0.95 indicates a **very high positive correlation** between X and Y: higher values of X are associated with higher values of Y.
- r² = 0.9025, so about **90% of the variation in Y** is associated with the variation in X.
- The relationship is close to linear, so a regression line of Y on X (b = Σxy/Σx² = 57/60 = 0.95; Ŷ = 12 + 0.95(X − 5) = 7.25 + 0.95X) would give reliable estimates.
- Significance: t = r√(n − 2)/√(1 − r²) = 0.95 × √7/√0.0975 = 8.05, far above the 5% critical value of 2.365 for 7 d.f., so the correlation is statistically significant.

*Source: Block 4, Unit 14 – Correlation (Karl Pearson's coefficient)*

---

## Q8. Explain the concept of the Bernoulli process along with the binomial distribution in detail.

### Bernoulli process
An uncertain experiment repeated several times is a **Bernoulli process** if it has three properties (IGNOU):
1. **Only two mutually exclusive and collectively exhaustive outcomes** in each trial, usually called "success" and "failure".
2. **Constant probability:** in repeated trials the probability of success (p) and failure (q = 1 − p) remains the same.
3. **Independence:** the outcome of one trial does not affect another.

**Examples:**
- Tossing a coin (head/tail, p = ½ each toss).
- Testing items from a stabilised production process (defective/non-defective, with a constant defect rate).
- Sales calls (order/no order), loan applications (default/no default), quiz questions answered by guessing (correct/incorrect).

**Random variables arising from a Bernoulli process:**
- The **number of successes in a fixed number of trials** → binomial distribution.
- The **number of trials needed to obtain a fixed number of successes** → Pascal distribution (geometric when r = 1).

### Binomial distribution
If n independent Bernoulli trials are performed, each with probability of success p, the probability of exactly r successes is:

  **P(r) = ⁿCᵣ pʳ qⁿ⁻ʳ**, r = 0, 1, 2, …, n

where ⁿCᵣ = n!/[r!(n − r)!] counts the ways in which r successes can be arranged among n trials. The terms are the successive terms of the binomial expansion (q + p)ⁿ, hence the name, and they sum to 1.

**Parameters:** n and p.

**Properties:**
- **Mean = np; Variance = npq; S.D. = √(npq).** Variance < mean (since q < 1).
- **Shape:** symmetrical when p = 0.5; positively skewed when p < 0.5; negatively skewed when p > 0.5. Skewness decreases as n increases.
- **Mode:** the integer value(s) near (n + 1)p.
- **Approximations:** for large n with np ≥ 5 and nq ≥ 5, the binomial is approximated by the **normal distribution** (mean np, S.D. √npq, with a continuity correction); for large n and very small p, by the **Poisson** with m = np.
- **Fitting a binomial distribution** to observed data: estimate p from the sample mean (p = x̄/n), compute expected frequencies N × P(r), and test goodness of fit with χ².

### Worked example
The failure rate in an examination is 40%, so the pass probability is p = 0.6. For 6 candidates, the probability that at least 4 pass:
- P(4) = ⁶C₄(0.6)⁴(0.4)² = 0.3110; P(5) = ⁶C₅(0.6)⁵(0.4) = 0.1866; P(6) = (0.6)⁶ = 0.0467.
- P(X ≥ 4) = **0.5443**. Mean = np = 3.6 passes; variance = npq = 1.44.

### Business applications
1. **Quality control and acceptance sampling:** probability that a sample contains more than c defectives, so the lot is accepted or rejected.
2. **Marketing:** probability that at least k of n contacted customers buy; proportion of respondents preferring a brand.
3. **Finance and credit:** number of defaults in a loan portfolio when each borrower defaults independently with probability p.
4. **HR:** number of employees likely to leave in a year; number of candidates likely to accept an offer (used in over-offering).
5. **Reliability:** probability that at least k of n components work.

### Limitations
The assumptions of constant p and independence may not hold (e.g. defects that occur in clusters, or sampling without replacement from a small lot, where the hypergeometric distribution is appropriate).

### Conclusion
The Bernoulli process describes repeated two-outcome trials with constant probability and independence, and the binomial distribution gives the probability of any number of successes in such trials. Together they form one of the most widely used models in quality control, marketing and risk analysis.

*Source: Block 2, Unit 6 – Discrete Probability Distributions (Bernoulli process; Binomial distribution and its properties)*
