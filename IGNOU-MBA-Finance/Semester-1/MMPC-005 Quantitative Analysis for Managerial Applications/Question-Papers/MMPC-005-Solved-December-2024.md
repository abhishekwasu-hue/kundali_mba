# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, December 2024

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:**
- (i) Section A has six questions, each carrying 15 marks. Attempt any **four**.
- (ii) Section B is **compulsory** and carries 40 marks. Attempt both questions (20 marks each).
- (iii) Use of calculator is permissible.

> All numerical answers were checked with Python.

---

# Section A

## Q1. "Different issues arise while analysing decision problems under uncertain conditions of outcomes." Explain the concept of decision theory and certain key issues involved in decision theory.

### Concept of decision theory
A decision problem exists when a decision maker has **alternative courses of action (acts)**, each leading to **consequences (payoffs)** that depend on **outcomes (states of nature)** beyond the decision maker's control. Decision problems are classified by the information available on outcomes:
- **Decision-making under certainty:** the outcome of each act is known (e.g. choosing the cheaper of two fixed-price suppliers).
- **Decision-making under uncertainty (risk):** outcomes are probabilistic, with probabilities **known or unknown**.

The body of methods developed to analyse decisions under uncertain outcomes is called **decision theory**. Its elements are: acts (A₁, A₂ …), states of nature (S₁, S₂ …), probabilities of the states, a payoff (or loss) table, and a decision criterion.

### Key issues in decision theory (IGNOU)
**1. Single-stage vs. sequential decisions**
- Some decisions are independent, one-time choices (**single-stage**), e.g. how many newspapers a vendor should stock today given uncertain demand.
- Others are part of a **sequence** over time, where today's decision and its outcome affect tomorrow's options (**sequential**), e.g. whether to test-market a product, then whether to launch nationally, then whether to expand capacity. In real life almost all decisions are linked, which makes the problem combinatorial; sensible assumptions reduce the number of stages.
- *Methods:* **Marginal analysis** for single-stage problems with many demand values (stock up to the point where the probability of selling the marginal unit ≥ ML/(MP + ML)); the **decision tree approach** for sequential problems (fold back from the end, computing expected values at chance nodes and choosing the best branch at decision nodes).

**2. Choice of the decision criterion**
- The usual criterion is **Expected Monetary Value (EMV)**: Σ(payoff × probability); choose the act with the highest EMV.
- *Problem 1 – attitude to risk:* EMV ignores the decision maker's attitude towards risk. *IGNOU example:* Project A gives ₹20,000 profit with probability 0.99 and a ₹1,00,000 loss with 0.01 (EMV = ₹18,800); Project B gives ₹6,000 or ₹18,000 with 50-50 chance (EMV = ₹12,000). EMV favours A, but a risk-averse person who cannot afford to lose ₹1 lakh rationally chooses B. **Preference (utility) theory** solves this by converting money into utility and maximising expected utility.
- *Problem 2 – unknown probabilities:* EMV needs probabilities. When they are unknown, assigning equal probabilities (Laplace) is not always rational, so **other criteria** are used: **maximin** (pessimistic: best of the worst payoffs), **maximax** (optimistic), **Hurwicz** (weighted optimism coefficient α), and **minimax regret** (Savage: minimise the maximum opportunity loss).

**3. Value of information:** additional information (market survey, test) reduces uncertainty. The expected value of perfect information (EVPI) = expected payoff with perfect information − maximum EMV, which is the upper limit on what to pay for information.

### Illustration
A retailer must decide how many festive gift hampers to order (acts) when demand may be low, medium or high (states). With known probabilities he can use EMV or marginal analysis. If the decision is part of a sequence (order now, re-order mid-season), a decision tree is suitable. If he is very risk-averse, utility should be used; and if he has no idea of probabilities, maximin or minimax regret can guide him.

### Conclusion
Decision theory provides a structured way to choose among alternatives under uncertainty. Its key issues are the nature of the decision (single-stage or sequential) and the choice of criterion (EMV, utility, or non-probabilistic criteria), which together determine the method of analysis.

*Source: Block 2, Unit 8 – Decision Theory (8.1 Introduction, 8.2 Certain key issues, 8.3 Marginal analysis, 8.4 Decision tree, 8.5 Preference theory, 8.6 Other approaches)*

---

## Q2. Calculate the standard deviation from the following data.

Using the **step-deviation method** with assumed mean A = 37.5 and class width h = 5, d = (m − 37.5)/5:

| Age | Mid-point (m) | f | d | fd | fd² |
|---|---|---|---|---|---|
| 20–25 | 22.5 | 170 | −3 | −510 | 1530 |
| 25–30 | 27.5 | 110 | −2 | −220 | 440 |
| 30–35 | 32.5 | 80 | −1 | −80 | 80 |
| 35–40 | 37.5 | 45 | 0 | 0 | 0 |
| 40–45 | 42.5 | 40 | 1 | 40 | 40 |
| 45–50 | 47.5 | 30 | 2 | 60 | 120 |
| 50–55 | 52.5 | 25 | 3 | 75 | 225 |
| **Total** | | **N = 500** | | **Σfd = −635** | **Σfd² = 2435** |

**Mean:** x̄ = A + (Σfd/N) × h = 37.5 + (−635/500) × 5 = 37.5 − 6.35 = **31.15 years**

**Standard deviation:**

  σ = h × √[Σfd²/N − (Σfd/N)²]
  = 5 × √[2435/500 − (−635/500)²]
  = 5 × √[4.87 − 1.6129]
  = 5 × √3.2571
  = 5 × 1.8047
  **σ = 9.02 years**

(Variance = 81.43.) Coefficient of variation = 9.02/31.15 × 100 = 28.97%.

**Interpretation:** the average age of the 500 workers is about 31 years, and ages typically deviate from this average by about 9 years. The workforce is concentrated in the younger age groups (positively skewed).

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (Standard deviation, step-deviation method)*

---

## Q3. Evaluate the effectiveness of an advertising campaign. Calculate the regression equation of sales on advertisement expenditure.

| Year | X (Ad. exp., ₹'000) | Y (Sales, ₹ lakh) | X² | XY |
|---|---|---|---|---|
| 1968 | 12 | 5.0 | 144 | 60.0 |
| 1969 | 15 | 5.6 | 225 | 84.0 |
| 1970 | 15 | 5.8 | 225 | 87.0 |
| 1971 | 23 | 7.0 | 529 | 161.0 |
| 1972 | 24 | 7.2 | 576 | 172.8 |
| 1973 | 38 | 8.8 | 1444 | 334.4 |
| 1974 | 42 | 9.2 | 1764 | 386.4 |
| 1975 | 48 | 9.5 | 2304 | 456.0 |
| **Total** | **217** | **58.1** | **7211** | **1741.6** |

n = 8; X̄ = 217/8 = 27.125; Ȳ = 58.1/8 = 7.2625

**Slope (regression coefficient of Y on X):**

  b = [nΣXY − ΣXΣY]/[nΣX² − (ΣX)²]
  = [8(1741.6) − 217(58.1)]/[8(7211) − 217²]
  = [13,932.8 − 12,607.7]/[57,688 − 47,089]
  = 1,325.1/10,599
  **b = 0.1250**

**Intercept:** a = Ȳ − bX̄ = 7.2625 − 0.1250 × 27.125 = **3.8713**

### Regression equation of sales on ad expenditure
  **Ŷ = 3.871 + 0.125 X** (Y in ₹ lakh, X in ₹'000)

**Interpretation:**
- Every additional ₹1,000 spent on advertising is associated with an increase of about ₹0.125 lakh (₹12,500) in sales.
- With zero advertising, sales would be about ₹3.87 lakh (the base level).
- *Example forecast:* if ad expenditure is ₹60,000 (X = 60), Ŷ = 3.871 + 0.125 × 60 = ₹11.37 lakh.
- The correlation is very high (r ≈ 0.99), so the campaign appears effective, although the data show diminishing growth at higher spending levels and other factors (time trend, prices) may also be at work.

*Source: Block 4, Unit 15 – Regression (Least squares method)*

---

## Q4. What do you understand by non-probability sampling methods? Explain the various types of non-probability sampling.

### Meaning
In **probability sampling**, every unit has a known, non-zero chance of selection, and selection is by a random mechanism. In **non-probability sampling**, units are selected on the basis of the **judgement or convenience** of the researcher or interviewer; the probability of selecting any unit is unknown. As a result the sample may be biased, and the **sampling error cannot be measured** statistically.

### Why it is used
- It is cheaper, quicker and simpler; no sampling frame is required.
- Exploratory research, pilot studies and pre-testing of questionnaires.
- When a list of the population is not available.
- When studying rare cases or expert opinion.
- Probability samples often turn into non-probability samples in practice (interviewers choose units at site; non-response).

### Types (IGNOU)
**1. Convenience sampling**
The choice of sample is left completely to the **convenience of the interviewer**: whoever is easily available is interviewed.
- *Example:* to study demand for non-aerated beverages, an interviewer visits a few retail shops and interviews the shoppers present.
- *Merits:* lowest cost and quickest. *Demerits:* excessive bias from known or unknown sources; errors cannot be quantified.

**2. Purposive sampling** (restrictions are placed on who can be included)

**(a) Judgement sampling:** experts who know the population select the sample they consider representative or most informative.
- *Example:* selecting a few "typical" dealers in each region to assess a new scheme; selecting leading economists for a forecast survey.
- *Useful* for studying rare events, extreme positions, or a wide cross-section of views. *Risk:* depends entirely on the expert's judgement.

**(b) Quota sampling:** the sample is made to resemble the population on certain characteristics by fixing **quotas**, but units within each quota are chosen by the interviewer (not randomly).
- *Example:* if 20% of the population is high-income, 30% middle and 50% low, a sample of 200 includes 40, 60 and 100 respondents from these groups. Quotas can also be set by family size, age, gender, region.
- *Merit:* reduces bias, widely used in market and opinion research. *Demerit:* selection within quotas is still non-random; with many criteria it becomes difficult to find respondents who fit all combinations (then overall relative frequencies are matched).

**3. Snowball (referral) sampling** (a common additional type): initial respondents refer others with the same characteristics, e.g. users of a rare medical device or members of an informal network.

### Comparison with probability sampling
| Probability | Non-probability |
|---|---|
| Random selection; known chance | Judgement/convenience; unknown chance |
| Sampling error measurable; results generalisable | Error not measurable; may be biased |
| Needs a sampling frame; costly | No frame needed; cheap and quick |

### Conclusion
Non-probability methods are practical and economical, especially in exploratory marketing research. However, conclusions drawn from them should be treated with caution, because their representativeness and error cannot be assessed statistically.

*Source: Block 3, Unit 9 – Sampling Methods (9.3 Types of sampling: non-probability sampling)*

---

## Q5. "Time series analysis is one of the most powerful methods in use, especially for short-term forecasting purposes." Comment on the statement. Also explain in brief the decomposition method.

### Comment on the statement
A **time series** is a set of observations of a variable at successive points of time (monthly sales, daily demand, quarterly profits). Time series analysis assumes that the **pattern of the past will continue into the near future** and projects it forward.

**Why it is powerful, especially for the short term:**
1. **Uses only past data of the variable itself;** no need to identify and forecast the causal factors (income, prices, competition), which is difficult and costly.
2. **Systematically identifies patterns:** horizontal, trend, seasonal and cyclical, with randomness superimposed, and separates them.
3. **Short-term stability:** over the next few weeks or months, the underlying structure (trend, seasonality) rarely changes, so projections are accurate. Over the long term, structural changes (new technology, policy shifts) can make past patterns irrelevant.
4. **Many techniques:** moving averages, exponential smoothing, decomposition, and statistically rigorous **Box-Jenkins (ARIMA) models** based on autocorrelations.
5. **Economical and easy to automate:** forecasts for thousands of items (e.g. inventory SKUs in a retail chain) can be produced routinely by computer.
6. **Many short-term decisions depend on it:** production scheduling, inventory replenishment, staffing and cash planning.

**Limitations:** it cannot explain *why* changes occur; it cannot foresee turning points or sudden shocks (pandemics, policy changes); it needs sufficiently long, consistent data. For long-term decisions, judgemental methods (Delphi, technological forecasting) and causal models are more appropriate.

### Decomposition method
Business time series are assumed to consist of four components: **Trend (T), Seasonality (S), Cycle (C) and Randomness (R)**, usually combined multiplicatively:

  **Xₜ = Tₜ × Sₜ × Cₜ × Rₜ** (additive alternative: Xₜ = Tₜ + Sₜ + Cₜ + Rₜ)

**Steps:**
1. **Remove seasonality and randomness:** compute a centred moving average of L periods (L = 4 for quarterly, 12 for monthly data). Since high and low seasons offset each other, **Mₜ = Tₜ × Cₜ**.
2. **Seasonal indices:** divide the actual values by the moving average: Xₜ/Mₜ = Sₜ × Rₜ. Average these ratios for each season (month or quarter) over several years to remove randomness, and adjust them so that they average to 1 (or 100). This gives the **seasonal index** for each season.
3. **Trend:** fit a trend curve to the moving averages (or deseasonalised data), usually by least squares: linear (constant change), parabolic, exponential (constant percentage change) or S-curve.
4. **Cycle:** Cₜ = Mₜ/Tₜ; examine the ratios for wave-like patterns over several years.
5. **Forecast:** project the trend to the future period and multiply by the seasonal index (and cyclical factor, if it can be estimated): **Forecast = Tₜ × Sₜ (× Cₜ)**.

*Example:* if the trend value of an umbrella maker's sales for July next year is 10,000 units and the July seasonal index is 1.6, the forecast is 16,000 units.

### Conclusion
The statement is justified. Time series analysis, and decomposition in particular, gives accurate, economical short-term forecasts by isolating stable patterns in past data, though it should be complemented by judgement and causal models for long-term or turbulent conditions.

*Source: Block 4, Unit 16 – Time Series Analysis (16.1 Introduction, 16.2 Decomposition methods); Unit 13 – Business Forecasting*

---

## Q6. Write short notes on any three of the following.

### (a) Skewness
**Skewness** means lack of symmetry in a frequency distribution.
- **Symmetrical:** Mean = Median = Mode; the two tails are mirror images (normal curve).
- **Positively skewed:** long tail to the right; Mean > Median > Mode (e.g. income distribution: a few very high earners).
- **Negatively skewed:** long tail to the left; Mean < Median < Mode (e.g. marks in an easy exam).
- **Measures:** Karl Pearson's coefficient Sk = (Mean − Mode)/σ or 3(Mean − Median)/σ; Bowley's coefficient Sk = (Q₃ + Q₁ − 2Md)/(Q₃ − Q₁).
- **Tests of skewness:** mean, median and mode are not equal; quartiles are not equidistant from the median; the curve is not bell-shaped.
- Skewness differs from dispersion (spread) and kurtosis (peakedness).
*Source: Block 1, Unit 4*

### (b) Binomial distribution
A discrete distribution giving the probability of **r successes in n independent trials**, each with the same probability of success p (failure q = 1 − p).
- **P(r) = ⁿCᵣ pʳ qⁿ⁻ʳ**, r = 0, 1, …, n
- **Conditions (Bernoulli process):** fixed number of trials; only two outcomes per trial; constant p; independent trials.
- **Mean = np; Variance = npq;** SD = √(npq).
- Symmetric when p = 0.5; skewed otherwise. For large n it can be approximated by the normal distribution (np and nq ≥ 5); for large n and small p, by the Poisson.
- *Example:* if 10% of items are defective, the probability of exactly 2 defectives in a sample of 5 = ⁵C₂(0.1)²(0.9)³ = 0.0729. Used in quality control, market research (proportion of buyers) and acceptance sampling.
*Source: Block 2, Unit 6 – Discrete Probability Distributions*

### (c) Type I error
- A **Type I error** is rejecting the null hypothesis H₀ when it is actually **true**.
- Its probability is **α, the level of significance** (e.g. 5%), which is fixed by the researcher before the test.
- *Example:* H₀: "the batch meets the quality standard." Rejecting a good batch is a Type I error (the **producer's risk**).
- A **Type II error** (probability β) is accepting a false H₀ (the consumer's risk). For a fixed sample size, lowering α increases β; increasing the sample size reduces both.
- α should be set low when the cost of a Type I error is high (e.g. wrongly withdrawing a safe drug).
*Source: Block 3, Unit 11 – Testing of Hypotheses*

### (d) The correlation coefficient
- Karl Pearson's coefficient of correlation **r** measures the **degree and direction of linear relationship** between two variables:
  **r = Cov(X,Y)/(σₓσᵧ) = [nΣXY − ΣXΣY]/√{[nΣX² − (ΣX)²][nΣY² − (ΣY)²]}**
- Range **−1 ≤ r ≤ +1**: +1 perfect positive, −1 perfect negative, 0 no linear relationship.
- Independent of change of origin and scale; it is the geometric mean of the two regression coefficients (r² = b_yx × b_xy).
- **r² (coefficient of determination)** shows the proportion of variation in Y explained by X.
- *Cautions:* correlation does not prove causation (spurious correlation); it measures only linear relationships; it is affected by extreme values.
- *Example:* advertising and sales usually show a high positive r.
*Source: Block 4, Unit 14 – Correlation*

### (e) Cluster sampling
The population is divided into **groups (clusters)**, usually geographical (villages, city blocks, branches). A **random sample of clusters** is selected and all (or a sample of) the units in the selected clusters are studied.
- *Example:* to study household savings in a district, randomly choose 15 villages and survey every household in them.
- *Merits:* no list of all individual units needed; lower travel and field costs; administratively convenient.
- *Demerits:* less precise than simple random sampling of the same size, because units within a cluster tend to be alike; clusters should ideally be internally heterogeneous.
- It extends to **multi-stage sampling** (districts → villages → households).
*Source: Block 3, Unit 9 – Sampling Methods*

---

# Section B (Compulsory)

## Q7. A multiple-choice quiz has 200 questions, each with 4 possible answers, of which only one is correct. Using the normal approximation to the binomial, what is the probability that sheer guesswork yields from 25 to 30 correct answers for the 80 problems about which the student has no knowledge? (Z = 2.58 → 0.4951; Z = 1.29 → 0.4015.)

### Step 1 – Identify the binomial distribution
For the 80 questions the student guesses:
- n = 80 trials; probability of a correct guess p = 1/4 = 0.25; q = 0.75.
- X = number of correct answers ~ Binomial(80, 0.25).

### Step 2 – Mean and standard deviation
  μ = np = 80 × 0.25 = **20**
  σ = √(npq) = √(80 × 0.25 × 0.75) = √15 = **3.873**

Since np = 20 and nq = 60 are both well above 5, the **normal approximation** is valid.

### Step 3 – Standardise (as intended by the given table values)
  Z₁ = (25 − 20)/3.873 = **1.29**
  Z₂ = (30 − 20)/3.873 = **2.58**

### Step 4 – Probability
  P(25 ≤ X ≤ 30) = P(1.29 ≤ Z ≤ 2.58)
  = Area(0 to 2.58) − Area(0 to 1.29)
  = 0.4951 − 0.4015
  **= 0.0936**

```
        mean=20
          |       ░░░░░░
  ________|______|░░░░░░|____
         Z=0   1.29    2.58
      shaded area = 0.0936
```

**Answer:** the probability that pure guessing gives between 25 and 30 correct answers out of 80 is about **0.094 (9.4%)**.

### Note on continuity correction
Since a discrete distribution is being approximated by a continuous one, a more accurate approximation uses the limits 24.5 and 30.5:
Z₁ = (24.5 − 20)/3.873 = 1.16 and Z₂ = (30.5 − 20)/3.873 = 2.71.
P = 0.4966 − 0.3770 = **0.1196** (the exact binomial probability is 0.1193). In the exam, the answer expected from the given table values is 0.0936; mentioning the continuity correction earns credit for understanding.

**Interpretation:** a student who knows nothing about 80 questions is expected to get about 20 right by chance; getting 25–30 right by guessing alone is fairly unlikely (roughly a 1-in-10 chance).

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Normal approximation to the binomial); Unit 6 – Binomial distribution*

---

## Q8. Explain the various diagrams and graphs that can be used for charting a frequency distribution.

### Introduction
After data are organised into a frequency distribution, they are presented visually so that patterns (concentration, spread, skewness) can be grasped at a glance. Diagrams and graphs are attractive, easy to understand, facilitate comparison and help locate averages such as the mode and median. IGNOU discusses four main methods: **bar diagram, histogram, frequency polygon and ogive**; frequency curves and pie charts are related devices.

### 1. Bar diagram
- Bars of **equal width** with equal gaps between them; the **height (length)** of each bar is proportional to the frequency. Bars may be vertical or horizontal.
- Used for **discrete data or qualitative attributes** (e.g. number of employees in each department, sales by region).
- Variants: simple, sub-divided (component), multiple (grouped) and percentage bars.
- *Example:* sales of a company in five regions shown as five bars.

### 2. Histogram
- The most common graph for a **continuous (grouped) frequency distribution**.
- Class intervals are marked on the X-axis and frequencies on the Y-axis; **adjacent rectangles** (no gaps) are drawn on each class.
- The **area** of each rectangle is proportional to the frequency. If class intervals are unequal, frequencies must be adjusted (frequency density = f/width) before drawing.
- Inclusive classes are first converted into exclusive classes.
- Uses: shows the shape of the distribution; the **mode** can be located graphically by drawing crossing lines from the tallest bar to the adjoining bars.

### 3. Frequency polygon
- Obtained by joining the **mid-points of the tops** of the histogram rectangles by straight lines, or by plotting frequencies against class mid-points directly.
- The polygon is closed by extending it to the mid-points of the imaginary classes at each end (with zero frequency), so its area equals that of the histogram.
- Advantage: **several distributions can be compared** on the same graph (e.g. marks of two sections).

### 4. Frequency curve
- A smooth free-hand curve drawn through the points of the polygon, showing the general shape: symmetrical (bell-shaped), positively or negatively skewed, J-shaped, U-shaped, bimodal.

### 5. Ogive (cumulative frequency curve)
- Cumulative frequencies are plotted against class boundaries:
  - **"Less than" ogive:** cumulative frequencies plotted against **upper** limits; a rising curve.
  - **"More than" ogive:** plotted against **lower** limits; a falling curve.
- The **median** is the X-value where the two ogives intersect (or where the less-than ogive reaches N/2). **Quartiles, deciles and percentiles** can also be read off.
- *Example:* number of workers earning less than ₹15,000, ₹20,000, ₹25,000, …

### 6. Other diagrams
- **Pie chart:** a circle divided into sectors proportional to the share of each category (angle = f/N × 360°); good for showing composition (e.g. the share of each product in total sales).
- **Line graph / time-series graph:** for data over time.
- **Stem-and-leaf display and box plot:** show distribution and quartiles compactly.

### General rules for good charts
A clear title, labelled axes with units, a suitable scale (the Y-axis normally starts at zero), a legend/key, source of data, neatness and simplicity.

### Limitations
Graphs give only approximate values, can be misleading if scales are manipulated, and cannot show too many details. They supplement, not replace, tables.

### Conclusion
Bar diagrams suit discrete and categorical data, histograms and frequency polygons show the shape of continuous distributions, and ogives help find the median and other partition values. Together they make the analysis of frequency distributions simple and visual.

*Source: Block 1, Unit 2 – Presentation of Data (2.8 Cumulative and Relative Frequencies; 2.9 Charting of Data)*
