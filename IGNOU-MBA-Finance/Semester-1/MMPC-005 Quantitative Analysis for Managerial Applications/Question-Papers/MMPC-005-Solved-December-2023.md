# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, December 2023

**Time:** 3 Hours | **Maximum Marks:** 100

**Note:**
- (i) There are seven questions in total. Answer any **five**.
- (ii) All questions carry equal marks (20 each).
- (iii) Calculators are allowed.

> All seven questions are answered. All numerical answers were checked with Python.

---

## Q1. What do you understand by sampling? What are the various reasons that make sampling so attractive in drawing conclusions about the population?

### Meaning of sampling
- A **population (universe)** is the entire group of units about which we want information, e.g. all consumers of a brand of talcum powder in India, all electric bulbs produced in a month.
- A **sample** is a part of the population selected for study.
- **Sampling** is the process of selecting the sample and using the sample results (statistics) to draw inferences about the population (parameters).
- A **census** (complete enumeration) studies every unit.
- *Example:* a company tests 200 bulbs out of a lot of 20,000 to estimate the average life of the lot.

### Reasons that make sampling attractive (IGNOU)
1. **Less time:** fewer units are studied, so results are available quickly. For a product-launch decision, waiting for a complete survey of all consumers would be unacceptable.
2. **Lower cost:** sampling cuts the cost of collection, processing and analysis substantially; a better sample design reduces cost further. Contacting every employee of a large bank is feasible but too costly.
3. **Physical impossibility of complete enumeration:** when the item is **destroyed in testing** (life of fluorescent tubes, bursting strength of tyres, crash tests), a census would leave nothing to sell.
4. **Practical infeasibility:** a census of all users of talcum powder in India is theoretically possible but practically infeasible: consumers move, start or stop using the product during the study.
5. **Enough reliability:** a well-designed sample provides adequate accuracy; little extra reliability is gained from a census despite much higher cost. In probability sampling the **sampling error can be measured**.
6. **Better quality of data:** in a smaller operation there can be better interviewing, better training and supervision of enumerators and better treatment of missing data, so non-sampling errors are lower than in a huge census.
7. **Infinite or hypothetical populations** (e.g. all future output of a machine) can only be studied through samples.
8. **Wider scope:** resources saved can be used to collect more detailed information.

### Applications
Quality inspection of components (manufacturing), consumer surveys and TV ratings (marketing), audit sampling of vouchers (finance), employee opinion surveys (HR), exit polls (politics).

### When a census is preferable
Small populations, when information on every unit is essential (e.g. payroll, Population Census), or when very high accuracy is needed for each unit.

### Conclusion
Sampling is faster, cheaper, often the only possible method, and, when scientifically designed, sufficiently accurate with a measurable margin of error. That is why it is the usual basis for managerial decisions.

*Source: Block 3, Unit 9 – Sampling Methods (9.1 Introduction; 9.2 Why Sampling?)*

---

## Q2. Calculate the median from the following data.

The classes are given in descending order; they are first arranged in ascending order:

| Age | No. of persons (f) | cf |
|---|---|---|
| 20–25 | 14 | 14 |
| 25–30 | 28 | 42 |
| 30–35 | 33 | 75 |
| **35–40** | **30** | **105** ← median class |
| 40–45 | 20 | 125 |
| 45–50 | 15 | 140 |
| 50–55 | 13 | 153 |
| 55–60 | 7 | 160 |
| **Total** | **N = 160** | |

**Median position** = N/2 = 160/2 = **80th** person. The cf first reaches 80 in class **35–40**.
L = 35, cf (preceding) = 75, f = 30, h = 5.

  Median = L + [(N/2 − cf)/f] × h
  = 35 + [(80 − 75)/30] × 5
  = 35 + 0.833
  **= 35.83 years**

**Interpretation:** half of the 160 persons are younger than about 35.8 years and half are older.

*Source: Block 1, Unit 3 – Measures of Central Tendency (Median for grouped data)*

---

## Q3. The average life of a bulb (exponentially distributed) is 110 hours. Calculate the probability that the bulb will work for at most 25 hours. (e^−0.23 = 0.7945)

### Exponential distribution
If T ~ Exponential with mean 1/λ: f(t) = λe^(−λt), t ≥ 0; **P(T ≤ t) = 1 − e^(−λt)**; P(T > t) = e^(−λt).

### Solution
Mean = 1/λ = 110 hours ⇒ λ = 1/110 per hour.

  λt = 25/110 = 0.227 ≈ **0.23**

  P(T ≤ 25) = 1 − e^(−0.23) = 1 − 0.7945 = **0.2055**

**Answer:** the probability that the bulb works for at most 25 hours is about **0.2055 (≈ 20.6%)**.

(Using the unrounded exponent 0.2273, e^(−0.2273) = 0.7967 and the probability is 0.203; the small difference is due to rounding the exponent to 0.23 as in the given value.)

**Interpretation:** about one bulb in five fails within the first 25 hours, even though the average life is 110 hours, which reflects the strong positive skewness of the exponential distribution.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Exponential distribution)*

---

## Q4. Explain the various criteria that are helpful in taking decisions when the probabilities of occurrence of outcomes are not known.

### Introduction
In decision theory, a decision maker chooses among **acts (alternatives)** whose payoffs depend on uncertain **outcomes (states of nature)**. When probabilities are known, the **Expected Monetary Value (EMV)** or expected utility criterion is used. When it is **not possible to make any probability assessment** (e.g. a completely new product or a new market), EMV and preference criteria fail. IGNOU describes four criteria for such situations.

### Illustration (payoff matrix, ₹)
| Action | O₁ | O₂ | O₃ | O₄ |
|---|---|---|---|---|
| A₁ | 10 | 15 | 25 | 20 |
| A₂ | 30 | 20 | 45 | 15 |
| A₃ | 25 | 40 | 55 | 10 |

### 1. Criterion of pessimism (Maximin, Wald)
Assume the **worst payoff** will occur for whatever act is chosen; choose the act whose minimum payoff is the largest.
- Minimum payoffs: A₁ = 10, A₂ = 15, A₃ = 10 → **choose A₂** (maximin = 15).
- Suits a conservative decision maker who cannot afford a loss.

### 2. Criterion of optimism (Maximax and Hurwicz)
- *Maximax:* assume the best will happen; choose the act with the highest maximum payoff. Maximum payoffs: 25, 45, 55 → **A₃**.
- *Hurwicz (coefficient of optimism α, 0 ≤ α ≤ 1):* weighted payoff = α × (maximum) + (1 − α) × (minimum); choose the highest. With α = 0.6: A₁ = 0.6(25) + 0.4(10) = 19; A₂ = 0.6(45) + 0.4(15) = 33; A₃ = 0.6(55) + 0.4(10) = 37 → **A₃**. α = 0 gives maximin and α = 1 gives maximax.

### 3. Criterion of regret (Minimax regret, Savage)
- **Regret (opportunity loss)** = best payoff for that outcome − payoff actually obtained.
- Column maxima: 30, 40, 55, 20.

| Action | O₁ | O₂ | O₃ | O₄ | Maximum regret |
|---|---|---|---|---|---|
| A₁ | 20 | 25 | 30 | 0 | 30 |
| A₂ | 0 | 20 | 10 | 5 | 20 |
| A₃ | 5 | 0 | 0 | 10 | **10** |

- Choose the act with the **minimum of the maximum regrets** → **A₃**.
- *IGNOU example:* two investments under "depression / no depression" with payoffs (−10, 40) and (−6, 20) give regrets (4, 0) and (0, 20); minimax regret chooses alternative 1.

### 4. Subjectivists' criterion (Laplace, equal likelihood)
Assume all outcomes are **equally probable** and choose the act with the highest average (EMV).
A₁ = 70/4 = 17.5; A₂ = 110/4 = 27.5; A₃ = 130/4 = 32.5 → **A₃**.

### Comparison
| Criterion | Attitude | Choice in example |
|---|---|---|
| Maximin | Pessimistic, risk-averse | A₂ |
| Maximax | Optimistic | A₃ |
| Hurwicz (α = 0.6) | Balanced | A₃ |
| Minimax regret | Avoid missing opportunities | A₃ |
| Laplace | Neutral, equal probabilities | A₃ |

### Conclusion
No single criterion is "correct"; the choice is subjective and depends on the decision maker's temperament and situation. Each criterion has its own rationale, and applying several of them shows how robust a decision is.

*Source: Block 2, Unit 8 – Decision Theory (8.6 Other approaches: criteria when probabilities are not known)*

---

## Q5. The observations 14, 19, 17, 20, 25 constitute a random sample from an unknown population. Estimate the mean and standard deviation of the population.

### Point estimate of the mean
  x̄ = Σx/n = (14 + 19 + 17 + 20 + 25)/5 = 95/5 = **19**

### Point estimate of the standard deviation
The unbiased estimator of population variance uses divisor (n − 1):

| x | x − x̄ | (x − x̄)² |
|---|---|---|
| 14 | −5 | 25 |
| 19 | 0 | 0 |
| 17 | −2 | 4 |
| 20 | 1 | 1 |
| 25 | 6 | 36 |
| **Σ = 95** | **0** | **66** |

  s² = Σ(x − x̄)²/(n − 1) = 66/4 = **16.5**
  s = √16.5 = **4.06**

**Estimates:** population mean μ̂ = **19**; population standard deviation σ̂ = **4.06**.

**Why n − 1?** The sample mean is used in place of the unknown μ, which makes deviations slightly smaller on average. Dividing by n − 1 (degrees of freedom) corrects this and makes s² an **unbiased estimator** of σ². (Dividing by n would give 3.63, which underestimates σ.)

*Source: Block 3, Unit 10 – Sampling Distributions (Estimation; sampling distribution of the variance)*

---

## Q6. Seven methods of imparting business education were ranked by MBA students of two universities. Calculate the rank correlation coefficient.

| Method | Rank A (R₁) | Rank B (R₂) | d | d² |
|---|---|---|---|---|
| I | 2 | 1 | 1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | 3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | 2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| **Total** | | | **0** | **28** |

  rₛ = 1 − 6Σd²/[n(n² − 1)] = 1 − (6 × 28)/(7 × 48) = 1 − 168/336 = **0.5**

**Interpretation:** a **moderate positive** rank correlation. The students of the two universities agree to a fair extent on the relative effectiveness of the teaching methods, but their rankings differ noticeably for methods III and V.

*Source: Block 4, Unit 14 – Correlation (Spearman's rank correlation)*

---

## Q7. Write short notes on any three of the following.

### (a) Histogram
- A graph of a **continuous (grouped) frequency distribution** made of **adjacent rectangles** (no gaps).
- Class boundaries on the X-axis; frequencies on the Y-axis. The **area** of each rectangle is proportional to the class frequency, so the total area represents the total frequency.
- With **unequal class widths**, heights must be adjusted (frequency density = f/width).
- Inclusive classes are first converted to exclusive (true) boundaries.
- Uses: shows the shape of the distribution (symmetry, skewness, modality); the **mode** can be located graphically by joining the top corners of the tallest bar to the adjacent bars; a **frequency polygon** is obtained by joining the mid-points of the tops of the rectangles.
- Differs from a bar diagram, where bars have gaps, represent discrete categories, and only height matters.
*Source: Block 1, Unit 2 – Presentation of Data (2.9 Charting of data)*

### (b) Pascal distribution
- Gives the probability that **n trials** are needed to obtain **r successes**, with probability of success p in each independent trial.
- The last (n-th) trial must be a success, with r − 1 successes in the previous n − 1 trials:
  **f(n | r, p) = ⁿ⁻¹Cᵣ₋₁ pʳ qⁿ⁻ʳ**, n = r, r + 1, r + 2, …
- **Mean = r/p; Variance = rq/p².**
- *Example:* a salesperson converts 25% of calls. Expected calls for 4 sales = 4/0.25 = 16.
- Binomial: fixed trials, random successes; Pascal: fixed successes, random trials.
*Source: Block 2, Unit 6 – Discrete Probability Distributions*

### (c) Central Limit Theorem
- If random samples of size n are drawn from **any population** with mean μ and finite standard deviation σ, then as n becomes large the **sampling distribution of the sample mean x̄ approaches the normal distribution** with mean μ and standard error σ/√n, **whatever the shape of the population**.
- In practice n ≥ 30 is usually enough; if the population itself is normal, x̄ is exactly normal for any n.
- **Importance:** it justifies using the normal (Z) distribution for confidence intervals and hypothesis tests about means and proportions in large samples, even when the population is skewed (e.g. incomes, claim amounts). It also explains why many real-world measurements (sums of many small effects) are approximately normal.
*Source: Block 3, Unit 10 – Sampling Distributions (10.3 Central Limit Theorem)*

### (d) Variety of regression models
The least-squares principle used for a straight line applies to many other models (IGNOU):
- **Seasonal (cyclic) model:** Fₜ = a + u cos(2πt/N) + v sin(2πt/N), for seasonal items such as woollens or desert coolers.
- **Seasonal model with trend:** Fₜ = a + bt + u cos(2πt/N) + v sin(2πt/N).
- **Multiple regression:** Y = β₀ + β₁X₁ + … + βₖXₖ + ε, e.g. tyre demand related to petrol sales three months ago, new vehicle registrations six months ago and current vehicle production.
- **Polynomial (second-order) models:** Y = β₀ + β₁X + β₂X² + ε.
- **Multiplicative models:** Y = aX₁ᵇX₂ᶜX₃ᵈε; taking logarithms makes them linear (ln Y = ln a + b ln X₁ + …). Such models are **intrinsically linear**; others are intrinsically non-linear and need iterative estimation.
- "Linear" refers to linearity in the **parameters**, not in the variables.
*Source: Block 4, Unit 15 – Regression (15.5 Variety of regression models)*

### (e) Box-Jenkins model for time series
- A sophisticated methodology (Box and Jenkins, 1976) for building stochastic models of time series and forecasting.
- A series is **stationary** (fluctuates about a constant mean) or **non-stationary**; non-stationary series are made stationary by **differencing**.
- **Autoregressive AR(p):** the current value is a linear combination of p previous values plus a random shock.
- **Moving average MA(q):** the current value depends on the current and q previous random shocks.
- **ARMA(p, q):** both terms combined (in practice p, q ≤ 2); **ARIMA(p, d, q)** for non-stationary series, with d the degree of differencing.
- **Iterative methodology:** postulate a general class of models → identify a tentative model (using autocorrelations and partial autocorrelations) → estimate parameters → diagnostic checking of residuals → if adequate, use it for forecasting; otherwise repeat.
- Highly accurate for short-term forecasts, but needs long data series (50+ observations) and expertise.
*Source: Block 4, Unit 16 – Time Series Analysis (16.5 Outline of Box-Jenkins models)*
