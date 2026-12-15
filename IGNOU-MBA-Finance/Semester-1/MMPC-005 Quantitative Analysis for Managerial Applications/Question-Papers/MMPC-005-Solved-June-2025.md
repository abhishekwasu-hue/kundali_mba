# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, June 2025

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** Answer any **five** questions. All questions carry equal marks (20 each). Calculators are allowed.

> All seven questions are answered. All numerical results were checked with Python.

---

## Q1. Explain the concept of random variable and probability distribution. Elucidate the usefulness of probability distribution in decision-making.

### Random variable
A **random variable** is an uncertain real-valued variable that takes different numerical values depending on the outcome of a random experiment, with a probability attached to each value.

*IGNOU example:* toss three coins and let H = number of heads. H can be 0, 1, 2 or 3, and each value has a probability, so H is a random variable.

**Types:**
- **Discrete random variable:** takes a countable number of values, e.g. number of heads, number of defective items in a lot, number of customers arriving per hour.
- **Continuous random variable:** can take any value in an interval, e.g. the weight of a "1 kg" tea pack, the life of a battery, time taken to serve a customer. Here we speak of the probability that the value lies *between* two limits, since the probability of an exact value is zero.
- A function of a random variable is also a random variable, e.g. money received = 100H + 200(3 − H).

### Probability distribution
A **probability distribution** lists all possible values of a random variable together with their probabilities. For three coins:

| H (heads) | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| P(H) | 0.125 | 0.375 | 0.375 | 0.125 |

**Properties (discrete):** 0 ≤ P(x) ≤ 1 for every x, and ΣP(x) = 1.
For a continuous variable, a **probability density function** f(x) is used, with total area under the curve equal to 1.

**Summary measures:** expected value E(X) = Σx·P(x) (the long-run average) and variance σ² = Σ(x − μ)²·P(x) (the risk or spread).

**Methods of obtaining distributions:** (i) theoretical/a-priori reasoning (coins, dice), (ii) past data (relative frequencies), (iii) subjective assessment by experts, and (iv) standard theoretical distributions: **binomial, Poisson** (discrete), **normal, exponential** (continuous).

### Usefulness in decision-making
1. **Expected value decisions:** the manager can compute the expected payoff of each alternative and choose the best one. *IGNOU example:* should you pay ₹500 to play a game where you get ₹100 per head and ₹200 per tail on three coins? E(money) = Σx·P(x) = 600(0.125) + 500(0.375) + 400(0.375) + 300(0.125) = ₹450 < ₹500, so it is not worthwhile.
2. **Measuring risk:** the variance shows how uncertain the outcome is; two projects with the same expected return can be compared by risk.
3. **Inventory and production:** the distribution of daily demand helps decide the optimum stock level (e.g. how many newspapers or perishable items to stock).
4. **Quality control:** the binomial and Poisson distributions estimate the probability of defectives and support acceptance sampling.
5. **Queuing and service:** the Poisson (arrivals) and exponential (service times) distributions help decide the number of counters at a bank or toll plaza.
6. **Finance and insurance:** return distributions for portfolios, claim distributions for premium setting, Value-at-Risk.
7. **Statistical inference:** sampling distributions (normal, t, chi-square) are the basis of estimation and hypothesis testing.
8. **Decision trees and decision theory:** probabilities of states of nature are combined with payoffs to choose the optimal act.

### Conclusion
A random variable turns uncertain outcomes into numbers, and its probability distribution describes how likely each outcome is. Together they allow managers to replace guesswork with expected values and measured risk.

*Source: Block 2, Unit 6 – Discrete Probability Distributions (6.2 Random variable and probability distribution; 6.3–6.4 expected value); Unit 7 – Continuous Probability Distributions; Unit 8 – Decision Theory*

---

## Q2. Profits of 100 companies (₹ lakh) are given below. Calculate Q₂ and D₆ and interpret these values.

| Profit (₹ lakh) | No. of companies (f) | cf |
|---|---|---|
| 20–30 | 4 | 4 |
| 30–40 | 8 | 12 |
| 40–50 | 18 | 30 |
| **50–60** | **30** | **60** ← Q₂ and D₆ class |
| 60–70 | 15 | 75 |
| 70–80 | 10 | 85 |
| 80–90 | 8 | 93 |
| 90–100 | 7 | 100 |
| **Total** | **N = 100** | |

**Formula:** Value = L + [(position − cf)/f] × h

### Q₂ (second quartile = median)
Position = 2N/4 = 50th item → class 50–60 (cf reaches 60). L = 50, cf = 30, f = 30, h = 10.

  Q₂ = 50 + [(50 − 30)/30] × 10 = 50 + 6.67 = **₹56.67 lakh**

### D₆ (sixth decile)
Position = 6N/10 = 60th item → class 50–60. L = 50, cf = 30, f = 30, h = 10.

  D₆ = 50 + [(60 − 30)/30] × 10 = 50 + 10 = **₹60.00 lakh**

### Interpretation
- **Q₂ = ₹56.67 lakh:** half of the 100 companies earn profits below ₹56.67 lakh and half earn more. It is the median profit.
- **D₆ = ₹60 lakh:** 60% of the companies earn profits up to ₹60 lakh, and 40% earn more than ₹60 lakh.
- The two values are close because the 50–60 class has the highest concentration of companies (30). This is also the modal class.

*Source: Block 1, Unit 3 – Measures of Central Tendency (Median, Quartiles, Deciles and Percentiles)*

---

## Q3. Give various reasons which make sampling a desirable, and in many cases the only, course open for making an inference about a population.

### Introduction
A **census** studies every unit of the population; **sampling** studies a part (sample) and draws inferences about the whole. In business, sampling is used far more than census, e.g. a consumer survey before a product launch, quality inspection of a batch of components, an audit of a sample of vouchers.

### Reasons for sampling (IGNOU)
1. **Time:** fewer units are studied, so results are obtained much faster. A complete survey of all consumers of a product might take so long that the launch decision would be delayed.
2. **Cost:** sampling greatly reduces the cost of data collection, processing and analysis. Contacting all employees of a large bank is feasible but too costly; a well-designed sample gives the same information at a fraction of the cost.
3. **Physical impossibility of complete enumeration (destructive testing):** when testing destroys the item (life of fluorescent tubes, bulbs or batteries, crash tests of cars, tasting food), a census would leave nothing to sell. Sampling is the only option.
4. **Practical infeasibility:** some populations are so large, scattered or changing that a census is practically impossible, e.g. all users of talcum powder in India; people move, start or stop using the product during the study.
5. **Adequate reliability:** a properly drawn sample gives sufficiently accurate results; little extra reliability is gained from a census despite much higher cost. With probability sampling, the **sampling error can be measured** and controlled by choosing the sample size.
6. **Better quality of data:** a smaller operation allows better-trained and supervised interviewers, careful follow-up of non-response and better checking, so **non-sampling errors** are lower. A census of a huge population often contains more errors.
7. **Infinite or hypothetical populations:** e.g. all future output of a machine can only be studied through samples.
8. **Greater scope:** saved resources can be used to collect more detailed information from each unit.

### Business applications
- **Manufacturing:** inspection of incoming components; acceptance sampling.
- **Marketing:** consumer surveys, test marketing, TV audience measurement.
- **Finance/audit:** sample checking of vouchers and loan files; credit-risk studies.
- **HR:** employee satisfaction surveys.

### When a census is preferred
Small populations, when every unit must be covered (e.g. Population Census, salary payment), or when very high accuracy for each unit is needed.

### Conclusion
Sampling saves time and money, is the only option when testing is destructive or the population is too large, and, when scientifically designed, gives reliable results with measurable error. That is why it is central to managerial decision-making.

*Source: Block 3, Unit 9 – Sampling Methods (9.2 Why Sampling?)*

---

## Q4. The probability that a Management Accountant's job applicant has a post-graduate degree is 0.30, that he has some work experience as a chief financial accountant is 0.70, and that he has both is 0.20. Out of 300 applicants, approximately how many would have either a post-graduate degree or some professional work experience?

Let A = applicant has a post-graduate degree, B = applicant has work experience.

P(A) = 0.30, P(B) = 0.70, P(A ∩ B) = 0.20

**Addition rule (events not mutually exclusive):**

  P(A ∪ B) = P(A) + P(B) − P(A ∩ B)
  = 0.30 + 0.70 − 0.20
  = **0.80**

**Expected number out of 300 applicants:**

  300 × 0.80 = **240 applicants**

**Interpretation:** about 240 of the 300 applicants would have a post-graduate degree or work experience (or both). The remaining 60 (20%) would have neither.

*Check:* only degree = 0.30 − 0.20 = 0.10 (30 applicants); only experience = 0.70 − 0.20 = 0.50 (150); both = 0.20 (60). Total 30 + 150 + 60 = 240. ✔

*Source: Block 2, Unit 5 – Basic Concepts of Probability (Addition rule)*

---

## Q5. What procedure do you follow while testing for difference between proportions? State the null and alternative hypotheses. What is the use of the pooled estimate of p?

### Situation
We often want to know whether two populations differ in the proportion having some attribute, e.g. whether the proportion of consumers who like our brand differs from the proportion who like a competitor's brand, or whether defect rates of two machines differ.

### Procedure (large independent samples)
**Step 1 – State hypotheses**
- **H₀: p₁ = p₂** (no difference between population proportions)
- **H₁: p₁ ≠ p₂** (two-tailed), or p₁ > p₂ / p₁ < p₂ (one-tailed), depending on the problem.

**Step 2 – Choose the significance level** α (usually 5% or 1%) and find the critical value (±1.96 for a two-tailed test at 5%; 1.645 for a one-tailed test).

**Step 3 – Compute sample proportions:** p̄₁ = x₁/n₁ and p̄₂ = x₂/n₂.

**Step 4 – Compute the pooled estimate of p** (because under H₀ the two proportions are equal):

  **p̂ = (n₁p̄₁ + n₂p̄₂)/(n₁ + n₂) = (x₁ + x₂)/(n₁ + n₂)**, and q̂ = 1 − p̂

**Step 5 – Standard error of the difference:**

  SE(p̄₁ − p̄₂) = √[p̂ q̂ (1/n₁ + 1/n₂)]

**Step 6 – Test statistic:** since samples are large, p̄₁ − p̄₂ is approximately normal:

  Z = (p̄₁ − p̄₂)/SE

**Step 7 – Decision:** reject H₀ if |Z| exceeds the critical value (or, equivalently, if p̄₁ − p̄₂ falls outside the acceptance region 0 ± 1.96·SE). Otherwise do not reject H₀.

**Step 8 – Conclusion** in business terms.

### Illustration (IGNOU example)
40 out of 85 consumers like the manager's product and 35 out of 65 like the competitor's.
p̂ = (40 + 35)/(85 + 65) = 75/150 = 0.50.
SE = √[0.5 × 0.5 × (1/85 + 1/65)] = 0.082; acceptance region = 0 ± 1.96 × 0.082 = ±0.16.
Observed difference = 40/85 − 35/65 = 0.471 − 0.538 = −0.068, which lies inside ±0.16, so H₀ is **not rejected**: there is no significant difference in preference.

### Use of the pooled estimate of p
- The SE of the difference depends on the unknown population proportions. Under H₀, **p₁ = p₂ = p**, a single common value.
- The best estimate of this common p is obtained by **combining (pooling) both samples**, because it uses all n₁ + n₂ observations instead of each sample separately.
- It therefore gives a **more reliable (lower-variance) estimate of the standard error** that is consistent with the null hypothesis being tested.
- When H₀ does not assume equality (e.g. constructing a confidence interval for p₁ − p₂), the separate estimates p̄₁ and p̄₂ are used instead.

### Conclusion
The test for the difference between proportions compares the observed difference with its standard error. Pooling both samples to estimate the common p makes the test consistent with H₀ and more efficient.

*Source: Block 3, Unit 11 – Testing of Hypotheses (Tests for difference between proportions; pooled estimate)*

---

## Q6. A company guarantees its batteries for 24 months. (i) If the average life is 33 months with S.D. 4 months, how many will have to be replaced under guarantee (normal distribution)? (ii) If annual sales are 10,000 batteries at a profit of ₹50 each and each replacement costs ₹100, find the net profit. (Area between X = 24 and X = 33 is 0.4878.)

### (i) Batteries replaced under guarantee
μ = 33 months, σ = 4 months. A battery is replaced if its life is less than 24 months.

  Z = (X − μ)/σ = (24 − 33)/4 = −9/4 = **−2.25**

Area between Z = −2.25 and the mean = 0.4878 (given).

  P(X < 24) = 0.5 − 0.4878 = **0.0122**

Proportion replaced = 1.22%.
Out of annual sales of 10,000 batteries: 10,000 × 0.0122 = **122 batteries** will have to be replaced.

```
   ░░|_______0.4878_______|
   ░░|                    |
  ---24------------------33--------
  Z=-2.25               Z=0
  ░ = 0.0122 (replaced)
```

### (ii) Net profit
- Profit on sales = 10,000 × ₹50 = ₹5,00,000
- Cost of replacements = 122 × ₹100 = ₹12,200
- **Net profit = ₹5,00,000 − ₹12,200 = ₹4,87,800**

**Interpretation:** the guarantee costs the company only about 2.4% of its profit, because the guarantee period (24 months) is more than 2 standard deviations below the average life.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Normal distribution)*

---

## Q7. Write short notes on any three of the following.

### (a) Discrete and continuous data
- **Discrete data** take only distinct, separate (countable) values, usually whole numbers, with gaps between them: number of employees, number of cars sold, number of defects. They are shown by discrete frequency distributions and bar diagrams; binomial and Poisson distributions model them.
- **Continuous data** can take any value within a range, including fractions, limited only by the precision of measurement: height, weight, time, temperature, income. They are grouped into class intervals (exclusive method) and shown by histograms, frequency polygons and ogives; the normal and exponential distributions model them.
- *Difference:* discrete data are counted; continuous data are measured. A discrete variable with very many values (e.g. demand from 1 to 1,000 units) is often treated as continuous for convenience.
*Source: Block 1, Unit 2 – Presentation of Data; Block 2, Unit 6*

### (b) Relative skewness
Skewness is the lack of symmetry of a distribution. Absolute skewness (Mean − Mode) is in original units, so **relative measures** are used for comparison:
- **Karl Pearson's coefficient:** Sk = (Mean − Mode)/σ, or 3(Mean − Median)/σ when the mode is ill-defined.
- **Bowley's coefficient:** Sk = (Q₃ + Q₁ − 2 Median)/(Q₃ − Q₁); ranges from −1 to +1; useful for open-end distributions.
- Zero = symmetric; positive = long right tail (Mean > Median > Mode, e.g. income); negative = long left tail.
*Source: Block 1, Unit 4 – Measures of Variation and Skewness (4.11)*

### (c) Cluster vs. stratum
| Basis | Stratum (stratified sampling) | Cluster (cluster sampling) |
|---|---|---|
| Formation | Population divided into groups that are **internally homogeneous** but differ from each other (e.g. income groups) | Population divided into groups, usually geographical, that are ideally **internally heterogeneous** (mini-populations), e.g. city wards, villages |
| Selection | A sample is drawn from **every** stratum | Only **some** clusters are randomly selected |
| Units studied | Sample of units within each stratum | All (or a sub-sample of) units within selected clusters |
| Purpose | Increase precision | Reduce cost; no complete list of units needed |
| Precision | Usually higher than SRS | Usually lower than SRS of the same size |
*Source: Block 3, Unit 9 – Sampling Methods*

### (d) Type I and Type II errors
In hypothesis testing, the decision may be wrong in two ways:

| Decision | H₀ true | H₀ false |
|---|---|---|
| Reject H₀ | **Type I error** (probability α) | Correct decision (power = 1 − β) |
| Do not reject H₀ | Correct decision | **Type II error** (probability β) |

- **Type I error:** rejecting a true null hypothesis. α = level of significance (e.g. 5%). *Example:* rejecting a good lot of components as defective (producer's risk).
- **Type II error:** accepting a false null hypothesis. *Example:* accepting a bad lot (consumer's risk).
- For a fixed sample size, reducing α increases β. Both can be reduced only by increasing the sample size. The relative cost of each error decides which one to control more tightly.
*Source: Block 3, Unit 11 – Testing of Hypotheses*

### (e) Least squares criterion
- In fitting a regression line Ŷ = a + bX, the vertical deviation of each actual Y from the line is the **error or residual**, e = Y − Ŷ.
- The **least squares criterion** chooses a and b so that the **sum of squared residuals, Σ(Y − a − bX)², is minimum**. Squaring prevents positive and negative errors from cancelling and penalises large errors more.
- Minimising gives the **normal equations**: ΣY = na + bΣX and ΣXY = aΣX + bΣX², so b = (nΣXY − ΣXΣY)/(nΣX² − (ΣX)²) and a = Ȳ − bX̄.
- Properties: the fitted line passes through (X̄, Ȳ) and the residuals sum to zero. It is used for trend fitting and forecasting.
*Source: Block 4, Unit 15 – Regression (Least squares criterion)*
