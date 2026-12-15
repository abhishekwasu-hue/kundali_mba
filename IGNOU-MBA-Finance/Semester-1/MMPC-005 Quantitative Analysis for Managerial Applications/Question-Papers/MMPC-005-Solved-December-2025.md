# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, December 2025

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)

**Note:**
- (i) Section A has six questions, each carrying 15 marks. Attempt any **four**.
- (ii) Section B is **compulsory** and carries 40 marks (two questions, 20 marks each).
- (iii) Use of calculator is permissible.

> All numerical answers below were checked with Python.

---

# Section A

## Q1. What do you understand by time series? What are the four major components in a time series analysis? Is the relationship between these four components multiplicative or additive, or could it be either? Give the equations of the relationship.

### Meaning
A **time series** is a set of observations of a variable recorded at successive, usually equal, intervals of time, e.g. monthly sales of two-wheelers, quarterly GDP, the daily closing value of the NIFTY, or yearly rainfall. **Time series analysis** tries to identify and isolate the systematic patterns in past data so that they can be projected into the future for forecasting.

### Four components
1. **Trend (T):** the long-term, smooth upward or downward movement over many years, e.g. the steady growth in demand for mobile data in India. A trend may be linear (constant rate of change), parabolic (varying rate), exponential (constant percentage rate) or S-shaped (slow start, rapid growth, saturation).
2. **Seasonal variation (S):** regular, periodic fluctuations that repeat within a year, caused by weather, festivals and customs, e.g. higher sales of umbrellas in the monsoon or of consumer durables around Diwali.
3. **Cyclical variation (C):** wave-like ups and downs lasting more than a year, linked to business cycles of prosperity, recession, depression and recovery.
4. **Random / irregular variation (R):** unpredictable, erratic movements caused by chance events such as floods, strikes, pandemics or sudden policy changes. These cannot be forecast.

(IGNOU also notes that the patterns usually met are horizontal, trend, seasonal and cyclical, with randomness superimposed.)

### Relationship between the components
**(a) Multiplicative model** (assumed in the IGNOU unit as the usual case):

  **Xₜ = Tₜ × Sₜ × Cₜ × Rₜ**

Here T is in original units and S, C and R are indices or ratios (e.g. S = 1.20 means 20% above the trend in that season). Seasonal swings grow in proportion to the level of the series, which is common in economic data.

**(b) Additive model:**

  **Xₜ = Tₜ + Sₜ + Cₜ + Rₜ**

All components are in original units, and seasonal swings are of constant absolute size irrespective of the level. IGNOU notes that additive models are not commonly met in practice.

**Could it be either?** Yes. The model depends on the nature of the data. If the seasonal amplitude grows with the trend, use the multiplicative form; if it stays constant, use the additive form. Mixed forms such as Xₜ = Tₜ × Sₜ × Cₜ + Rₜ are also possible.

### Use in decomposition
A moving average of L periods (L = length of the season) removes seasonality and most randomness: **Mₜ = Tₜ × Cₜ**. Then Xₜ / Mₜ = Sₜ × Rₜ gives seasonal indices; a fitted trend line separates T from C; and the forecast is obtained by recombining the projected trend with the seasonal and cyclical factors.

### Conclusion
Time series analysis breaks past data into trend, seasonal, cyclical and random parts, usually through a multiplicative model, so that managers can forecast sales, production and inventory more accurately.

*Source: Block 4, Unit 16 – Time Series Analysis (16.2 Decomposition Methods)*

---

## Q2. What is a frequency distribution? What are the general guidelines for forming a frequency distribution with particular reference to the choice of class intervals and number of classes?

### Meaning
A **frequency distribution** is a table that arranges raw data into classes (groups) and shows the number of observations (frequency) falling in each class. It condenses a large mass of data into a compact form that reveals its pattern, e.g. the wages of 500 workers grouped as ₹10,000–15,000, ₹15,000–20,000, and so on.

**Types:** discrete (ungrouped) frequency distributions for discrete variables (number of children per family), and continuous (grouped) distributions for continuous variables (height, income). Cumulative ("less than" and "more than") distributions are derived from them.

### Key terms
- **Class limits:** the lowest and highest values of a class (lower and upper limits).
- **Class interval / width:** the difference between the upper and lower limits.
- **Class mid-point:** (lower limit + upper limit) / 2.
- **Exclusive method:** the upper limit of one class is the lower limit of the next (10–20, 20–30); the upper limit is excluded. Suitable for continuous data.
- **Inclusive method:** both limits are included (10–19, 20–29). For calculations it is converted into exclusive form by adjusting the limits by half the gap (9.5–19.5, …).
- **Open-end classes:** "below 10" or "60 and above"; to be avoided where possible.

### Guidelines for choosing classes (IGNOU)
1. **Number of classes:** neither too small (detail is lost) nor too large (no condensation). Preferably **between 5 and 15**. Fewer classes for few observations, more classes for many observations. (Sturges' rule, k ≈ 1 + 3.322 log₁₀N, is a useful guide.)
2. **Simple widths:** class widths should be convenient numbers such as 5, 10 or 25; avoid 3, 7 or 19.
3. **Equal widths:** classes should preferably be of equal width so that frequencies are comparable. Unequal classes may be used when the data have a very wide range, e.g. income distributions.
4. **Starting point:** the first class should begin at 0, 5, 10 or a multiple of these. If the minimum value is 3 and the width is 10, the first class should be 0–10, not 3–13.
5. **Width from range:** class interval ≈ (maximum − minimum) / number of classes. For example, if incomes of 20 employees range from ₹1,100 to ₹5,900 and 5 classes are wanted, (5900 − 1100)/5 = 960, so a width of ₹1,000 is used.
6. **Other good practices:** classes must be **mutually exclusive and exhaustive** (every value falls in exactly one class); prefer the exclusive method for continuous data; avoid open-end classes; ensure observations are concentrated near class mid-points; use tally marks to count frequencies.

### Steps
Find the range → decide the number of classes → fix the width → set the class limits → tally the observations → total the frequencies and check against N.

### Conclusion
A carefully formed frequency distribution, with a suitable number of classes and simple, equal class widths, is the basis for graphs (histogram, ogive) and for calculating averages and dispersion.

*Source: Block 1, Unit 2 – Presentation of Data (2.5–2.6 Construction of frequency distributions; 2.7 Guidelines for Choosing the Classes)*

---

## Q3. Seven methods of imparting business education were ranked by MBA students of two universities as follows. Calculate the rank correlation coefficient and interpret the results.

| Method | Rank by Univ. A (R₁) | Rank by Univ. B (R₂) | d = R₁ − R₂ | d² |
|---|---|---|---|---|
| I | 2 | 1 | 1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | 3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | 2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| **Total** | | | **0** | **Σd² = 28** |

**Spearman's rank correlation coefficient** (no tied ranks):

  rₛ = 1 − 6Σd² / [n(n² − 1)]
  = 1 − (6 × 28) / [7 × (49 − 1)]
  = 1 − 168 / 336
  = 1 − 0.5
  **rₛ = 0.50**

### Interpretation
- rₛ = +0.5 indicates a **moderate positive correlation** between the rankings of the two universities.
- The students of the two universities broadly agree on which teaching methods are more and less effective (e.g. method VII is ranked 6th by both, and methods I and II are near the top in both), but the agreement is far from perfect (method III is ranked 5th by A and 2nd by B; method V is 4th by A and 7th by B).
- Since rₛ lies between −1 and +1, a value of 0.5 means similarity of preference, not identical preference. With only 7 pairs, this degree of correlation is not strong enough to say the two groups have the same opinion.

**Note:** Spearman's method is suitable here because the data are qualitative (preferences) and only ranks are available.

*Source: Block 4, Unit 14 – Correlation (Rank correlation)*

---

## Q4. Find the median and the 3rd quartile for the following distribution.

| Class | f | Cumulative frequency (cf) |
|---|---|---|
| 50–60 | 1 | 1 |
| 60–70 | 4 | 5 |
| 70–80 | 5 | 10 |
| 80–90 | 3 | 13 |
| 90–100 | 5 | 18 |
| **100–110** | **6** | **24** ← median class |
| 110–120 | 4 | 28 |
| **120–130** | **6** | **34** ← Q₃ class |
| 130–140 | 4 | 38 |
| 140–150 | 4 | 42 |
| 150–160 | 2 | 44 |
| **Total** | **N = 44** | |

**Formula:** Value = L + [(position − cf) / f] × h, where L is the lower limit of the class, cf the cumulative frequency of the preceding class, f the frequency of the class and h the class width.

### Median
Position = N/2 = 44/2 = **22nd** item. The cf first reaches 22 in class **100–110** (cf = 24).
L = 100, cf = 18, f = 6, h = 10.

  Median = 100 + [(22 − 18)/6] × 10 = 100 + 6.67 = **106.67**

### Third quartile (Q₃)
Position = 3N/4 = 3 × 44/4 = **33rd** item. The cf first reaches 33 in class **120–130** (cf = 34).
L = 120, cf = 28, f = 6, h = 10.

  Q₃ = 120 + [(33 − 28)/6] × 10 = 120 + 8.33 = **128.33**

**Interpretation:** half of the observations are below 106.67, and 75% of the observations are below 128.33.

*Source: Block 1, Unit 3 – Measures of Central Tendency (Median, Quartiles)*

---

## Q5. The customer accounts of a departmental store have an average balance of ₹120 and a standard deviation of ₹40. Assuming the balances are normally distributed, what proportion of the accounts is over ₹150? (Area between the mean and the calculated value = 0.2734.)

**Given:** μ = 120, σ = 40, X = 150. Balances ~ Normal.

**Step 1 – standardise:**
  Z = (X − μ)/σ = (150 − 120)/40 = 30/40 = **0.75**

**Step 2 – area:** the area between Z = 0 and Z = 0.75 is 0.2734 (given).
The total area to the right of the mean is 0.5.

  P(X > 150) = P(Z > 0.75) = 0.5 − 0.2734 = **0.2266**

```
              ___
            /     \
          /    |0.2734\ ░░  ← shaded tail = 0.2266
   ______/_____|______|░░░\______
              120    150
              Z=0   Z=0.75
```

**Answer:** about **22.66%** of the customer accounts have a balance of more than ₹150. (If the store has, say, 1,000 accounts, about 227 of them would exceed ₹150.)

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Normal distribution, use of normal tables)*

---

## Q6. Write short notes on any three of the following.

### (a) Precautions in the use of secondary data
Secondary data are data already collected by someone else for another purpose (Census, RBI bulletins, CMIE databases, company annual reports, published research). Before using them, the investigator must check:
1. **Suitability:** do the definitions, units, coverage and period match the present enquiry? (e.g. "household income" defined differently in two surveys).
2. **Adequacy:** are the data sufficient in coverage and detail? Data for one state cannot represent all of India.
3. **Reliability:** who collected them, by what method, and with what bias? Was the sample adequate? Government and reputed agencies are generally more reliable.
4. **Accuracy and timeliness:** are the data free from errors and recent enough? Old price data may be misleading after inflation.
5. **Comparability:** have methods or base years changed (e.g. a change in the CPI base year)?

Bowley's caution: secondary data should not be accepted at face value; they should be scrutinised and edited before use.
*Source: Block 1, Unit 1 – Collection of Data*

### (b) Relative skewness
Skewness means lack of symmetry in a distribution. Absolute skewness (Mean − Mode) is in original units and cannot be used to compare distributions, so **relative measures (coefficients of skewness)** are used:
- **Karl Pearson's coefficient:** Sk = (Mean − Mode)/σ, or, when the mode is ill-defined, Sk = 3(Mean − Median)/σ. It usually lies between −3 and +3 (practically ±1).
- **Bowley's coefficient** (based on quartiles, suitable for open-end classes): Sk = (Q₃ + Q₁ − 2 Median)/(Q₃ − Q₁), lying between −1 and +1.
- Interpretation: 0 = symmetrical; positive = longer right tail (Mean > Median > Mode), e.g. income distributions; negative = longer left tail.
*Source: Block 1, Unit 4 – Measures of Variation and Skewness (4.11 Relative Skewness)*

### (c) Cluster sampling
A probability sampling method in which the population is divided into **groups (clusters)**, usually by geography, a **random sample of clusters** is selected, and then **all units** (or a sample of units) within the chosen clusters are studied.
- *Example:* to survey households in a city, randomly select 20 wards (clusters) and survey every household in those wards.
- **Merits:** no complete list of individual units is needed, only a list of clusters; cheaper and faster, as fieldwork is concentrated.
- **Demerits:** less precise than simple random sampling of the same size, because units within a cluster tend to be similar.
- It differs from stratified sampling: strata are internally homogeneous and units are drawn from every stratum, while clusters should ideally be internally heterogeneous, and only some clusters are drawn. Multi-stage sampling is an extension.
*Source: Block 3, Unit 9 – Sampling Methods*

### (d) Mode
The **mode** is the value that occurs most frequently in a distribution, i.e. the point of maximum concentration.
- For discrete data, it is the value with the highest frequency.
- For grouped data: **Mode = L + [(f₁ − f₀)/(2f₁ − f₀ − f₂)] × h**, where f₁ is the frequency of the modal class and f₀, f₂ are the frequencies of the preceding and succeeding classes.
- Empirical relation for moderately skewed data: Mode ≈ 3 Median − 2 Mean.
- **Merits:** easy to understand, not affected by extreme values, can be located graphically (histogram), useful for qualitative data (most popular shirt size, the commonest brand).
- **Demerits:** may be ill-defined or there may be more than one mode (bimodal), not based on all observations, not suitable for further algebraic treatment.
*Source: Block 1, Unit 3 – Measures of Central Tendency*

### (e) Two-tailed tests
In a **two-tailed test**, the alternative hypothesis is non-directional, H₁: μ ≠ μ₀, so the rejection region is split equally between **both tails** of the sampling distribution.
- At α = 5%, each tail has 2.5%, and the critical values are **Z = ±1.96** (±2.58 at 1%).
- Reject H₀ if |Z calculated| > 1.96.
- *Example:* a machine is set to fill 500 g packets. Over-filling and under-filling are both undesirable, so H₀: μ = 500 vs H₁: μ ≠ 500 is tested two-tailed.
- A **one-tailed test** (H₁: μ > μ₀ or μ < μ₀) puts the whole α in one tail (critical Z = 1.645 at 5%) and is used when only one direction matters.
*Source: Block 3, Unit 11 – Testing of Hypotheses*

---

# Section B (Compulsory)

## Q7. Why is forecasting so important in business? Identify applications of forecasting for (a) long-term decisions, (b) medium-term decisions and (c) short-term decisions.

### Meaning and importance
**Forecasting** is the scientific estimation of future values (demand, sales, prices, costs) using past data and a well-defined model. IGNOU distinguishes it from **prediction**, which is a subjective estimate based on an individual's hunch. Forecasting is objective and repeatable, although judgement is often added.

**Why it is important:**
1. **Basis of planning:** every plan (production, finance, manpower, marketing) starts with a demand forecast.
2. **Long lead times:** a factory takes 1–5 years to build, so it is designed for demand that will exist years later; a wrong forecast causes idle capacity or shortages.
3. **Managing uncertainty:** the future depends on competitors, technology, government policy, weather and consumer tastes. Forecasting reduces, though it cannot remove, this uncertainty.
4. **Resource allocation:** it guides investment, purchase of raw materials, recruitment and borrowing.
5. **Cost control:** it avoids excess inventory and stock-outs, overtime and idle time.
6. **Pricing, distribution and promotion:** it helps design pricing policies, plan distribution and time sales promotions (e.g. umbrella makers planning for the monsoon).
7. **Control:** comparing forecasts with actuals (forecast control) shows deviations early.

### Applications by planning horizon
**(a) Long-term decisions (several years)**
- *Decisions:* plant expansion or a new plant, new product introduction, entry into new markets, new technology, mergers, long-term capital budgeting and financing, location decisions.
- *Characteristics:* little quantitative data or history; uncertainty is high.
- *Methods:* **technological forecasting**, **Delphi technique** (anonymous expert opinion in rounds until consensus), opinion polls and surveys, scenario building, growth curves, cross-impact analysis.
- *Example:* an automobile company estimating demand for electric vehicles in 2032 to decide on a battery plant.

**(b) Medium-term decisions (roughly a few months to two years)**
- *Decisions:* aggregate production planning for the next year, manpower requirements and recruitment, inventory policy, annual budgets, sales targets, capacity utilisation, contracts with suppliers.
- *Methods:* regression on historical data, causal/econometric models (sales related to income, price and advertising), time series decomposition (trend × seasonal), surveys of buyers' intentions.
- *Example:* an FMCG firm forecasting next year's quarterly demand to fix production levels and plan seasonal workers before the festive season.

**(c) Short-term decisions (days to a few months)**
- *Decisions:* daily or weekly production scheduling, job assignment, purchase orders and inventory replenishment, cash-flow management, staffing shifts, logistics and dispatch.
- *Methods:* simple, weighted and **moving averages**, **exponential smoothing**, short-term time series (Box-Jenkins) models.
- *Example:* a dairy forecasting tomorrow's milk demand in each zone to schedule processing and distribution; a bank branch forecasting cash withdrawals before a long weekend.

### Choosing a method
The choice depends on the time horizon, availability of data, the pattern of the data, accuracy required, cost, and the ease of understanding. Forecasts should be monitored (tracking signal, forecast errors) and revised.

### Conclusion
Forecasting turns past data and expert judgement into estimates of the future. Long-term forecasts guide strategic decisions, medium-term forecasts guide tactical planning, and short-term forecasts guide day-to-day operations. Good forecasting therefore directly improves profitability and competitiveness.

*Source: Block 4, Unit 13 – Business Forecasting (13.1 Introduction, 13.2 Long-term, 13.3 Medium and short-term decisions, 13.4 Choice of method)*

---

## Q8. A marketing manager wants to know if a display at the point of purchase helps increase sales. Unless there is strong evidence to the contrary, he believes such displays do not affect sales. Shops without display: n₁ = 70, mean = ₹6,000, S.D. = ₹1,004. Shops with display: n₂ = 36, mean = ₹6,500, S.D. = ₹1,200. What should he conclude at the 5% level? (Tabulated value = 1.645.)

### Step 1 – Hypotheses
Let μ₁ = mean weekly sales without display, μ₂ = mean weekly sales with display.
- **H₀: μ₂ ≤ μ₁** (display does not increase sales; the manager's prior belief)
- **H₁: μ₂ > μ₁** (display increases sales)

This is a **right-tailed (one-tailed) test**, consistent with the given critical value 1.645.

### Step 2 – Test statistic
Both samples are large (n ≥ 30), so the **Z-test for the difference of two means** is used, with sample S.D.s as estimates of the population S.D.s.

  Standard error = √(s₁²/n₁ + s₂²/n₂)
  = √(1004²/70 + 1200²/36)
  = √(1,008,016/70 + 1,440,000/36)
  = √(14,400.23 + 40,000)
  = √54,400.23
  = **233.24**

  Z = (x̄₂ − x̄₁)/SE = (6,500 − 6,000)/233.24 = 500/233.24 = **2.14**

### Step 3 – Decision rule
At α = 0.05 (right tail), Z critical = **1.645**. Reject H₀ if Z calculated > 1.645.

### Step 4 – Decision
Z calculated = 2.14 > 1.645, so **H₀ is rejected**.

### Conclusion
There is significant evidence at the 5% level that **point-of-purchase displays increase weekly sales**. The difference of ₹500 in average sales is too large to be explained by sampling fluctuation alone. The manager should consider using displays, after comparing the extra sales margin with the cost of the displays.

*(Even with a two-tailed test at 5%, |Z| = 2.14 > 1.96, so the conclusion would be the same.)*

### Assumptions
Independent random samples; large samples, so the sampling distribution of the difference of means is approximately normal (central limit theorem); other factors (location, season) are comparable for both groups of shops.

*Source: Block 3, Unit 11 – Testing of Hypotheses (Test for difference between two population means, large samples); Unit 10 – Sampling Distributions*
