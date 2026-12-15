# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, June 2026

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)

**Note:** Section A has six questions of 15 marks each; attempt any four. Section B is compulsory (40 marks); attempt both questions. Calculators are allowed.

> All six Section-A questions are solved below so the student can choose. Numerical working has been checked.

---

# SECTION A

## Q1. Discuss the validity of the statement: "A secondary source is not as reliable as a primary source". Also discuss the various sources of secondary data. Point out the precautions to be taken while using such data.

### Introduction
**Primary data** is collected by the investigator himself, or under his supervision, for the study in hand. **Secondary data** was collected by someone else for some other purpose and is now being reused. The difference is only one of degree: data that is primary for one person is secondary for another.

### Validity of the statement
The statement is **broadly valid but not absolute**.

*Why secondary data is often less reliable:*
- It was collected for a **different purpose**, so its definitions, coverage and units may not match the present enquiry.
- The user has **no control** over how it was collected. Bias, an inadequate sample, wrong definitions and computational errors may be hidden in it.
- It may be **outdated** or relate to a different period or region.
- Published figures may have been **summarised or adjusted**, so the detail needed may be lost.

*Why the statement is not always true:*
- Secondary data from reputed agencies such as the Census of India, NSSO/NSO, RBI and CSO is collected by trained staff using rigorous sampling, and is often **more reliable** than a small, hurried primary survey by an individual.
- **Internal records** such as payroll, cash book and stock registers are authentic and cheap.
- A badly designed primary questionnaire can produce worse data than a good secondary source.

So reliability depends on **who collected the data, how, and for what purpose**, not merely on whether it is primary or secondary.

### Sources of secondary data
**A. Published sources**
- *National:* Central Statistical Organisation (CSO/NSO), National Sample Survey Organisation (NSSO), Office of the Registrar General and Census Commissioner, Labour Bureau, RBI publications, FICCI, ICAR, and financial newspapers (*The Economic Times*, *Financial Express*).
- *International:* UNO, WHO, ILO, IMF, World Bank.
- Others: reports of committees and commissions, trade associations, research journals, company annual reports.

**B. Unpublished sources**
- Internal records of government, semi-government and private organisations, such as employee payroll, raw-material records, cash receipts and the cash book, and records kept by research scholars and trade bodies. They are authentic and cheap, but access to them is often difficult.

### Precautions in using secondary data
Secondary data should never be accepted at face value. Check:
1. **Suitability:** do the purpose, scope, definitions and units of the original enquiry match the present one? For example, "income" may mean family or individual income, monthly or annual.
2. **Reliability:** was the collecting agency unbiased and competent, was the sample representative, and was the data properly analysed?
3. **Adequacy:** does the data cover the full area, period and detail required, or only part of it?
Other checks: the time period and its comparability, the accuracy level, and changes in definitions over time (for example, a change in the CPI base year).

### Conclusion
Secondary data is not unreliable in itself. It becomes unreliable when used without checking. The investigator should use it only after being satisfied on suitability, reliability and adequacy, and should switch to primary data when these tests fail.

*Source: Block 1, Unit 1 – Collection of Data (Sections 1.2, 1.7, 1.8)*

---

## Q2. What do you understand by measuring variability? Discuss the importance of measuring variability for managerial decision-making.

### Meaning
An average gives a single representative value, but it cannot describe a data set on its own. **Variability (dispersion)** measures the **spread or scatter of individual values around the central value**. IGNOU's example shows this:

| Firm A daily sales (₹) | Firm B | Firm C |
|---|---|---|
| 5000 | 5050 | 4900 |
| 5000 | 5025 | 3100 |
| 5000 | 4950 | 2200 |
| 5000 | 4835 | 1800 |
| 5000 | 5140 | 13000 |
| **Mean 5000** | **Mean 5000** | **Mean 5000** |

All three firms have the same mean, yet Firm A has no variation, Firm B has little and Firm C has a great deal. Measuring variability brings out this difference.

### Measures of variation
- **Absolute measures** (in the units of the data): Range, Quartile Deviation (semi-interquartile range), Mean (Average) Deviation, Standard Deviation.
- **Relative measures** (unit-free, for comparison): coefficient of range, coefficient of QD, coefficient of MD, and **Coefficient of Variation (CV = σ/x̄ × 100)**.

A good measure of variation should be rigidly defined, easy to understand and compute, based on all observations, capable of further algebraic treatment, and little affected by sampling fluctuations or extreme values. The standard deviation meets most of these, which is why it is the most widely used.

### Importance for managerial decision-making
1. **Reliability of the average:** a small dispersion means the average represents the data well. A large one warns the manager not to rely on the mean alone. Planning production on the mean demand is safe for Firm A but risky for Firm C.
2. **Control of variation:** finding the nature and causes of variation helps control it. In quality control, the spread of a machine's output decides whether the process is in control (control charts use ±3σ limits).
3. **Comparison of distributions:** CV allows comparison of consistency, for example between two salesmen, two plants or two mutual funds with different average returns. The lower the CV, the more consistent.
4. **Risk measurement in finance:** the standard deviation of returns is the basic measure of risk. Portfolio selection, the Sharpe ratio and capital budgeting under risk all use it.
5. **Basis for advanced analysis:** sampling, estimation, hypothesis testing, correlation and regression all rely on measures of variability. Statistical inference is essentially a problem of measuring variability.
6. **Inventory and service planning:** safety stock depends on the variability of demand and lead time. Staffing a bank counter depends on how much customer arrivals vary.
7. **Wage and income policy:** dispersion of wages or incomes shows inequality and guides HR and government policy.

### Conclusion
Central tendency tells *where* the data is centred. Variability tells *how far it can be trusted* and *how much risk there is*. Managers therefore always look at the mean and the dispersion together.

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (Sections 4.1–4.4, 4.8, 4.9)*

---

## Q3. The means of two large samples of sizes 1000 and 2000 are 67.5 and 68.0 respectively. Test the equality of the means of the two samples, each with a standard deviation of 2.5. (Tabulated value of the test statistic at the required level = 1.96.)

### Given
n₁ = 1000, x̄₁ = 67.5, σ₁ = 2.5
n₂ = 2000, x̄₂ = 68.0, σ₂ = 2.5
Level of significance 5% (two-tailed), Z(table) = 1.96

### Step 1: Hypotheses
- H₀: μ₁ = μ₂ (no significant difference between the means)
- H₁: μ₁ ≠ μ₂ (two-tailed)

### Step 2: Standard error of the difference
SE(x̄₁ − x̄₂) = √(σ₁²/n₁ + σ₂²/n₂)

| Term | Calculation | Value |
|---|---|---|
| σ₁²/n₁ | 6.25 / 1000 | 0.006250 |
| σ₂²/n₂ | 6.25 / 2000 | 0.003125 |
| Sum | | 0.009375 |
| SE | √0.009375 | **0.0968** |

### Step 3: Test statistic
Z = (x̄₁ − x̄₂) / SE = (67.5 − 68.0) / 0.0968 = −0.5 / 0.0968 = **−5.16**

|Z| = 5.16

### Step 4: Decision
|Z| calculated (5.16) > Z tabulated (1.96), so **H₀ is rejected** at the 5% level.

### Conclusion
The difference between the two sample means (0.5) is more than five times its standard error, so it is too large to be explained by sampling fluctuation. The two samples **cannot be regarded as drawn from populations with the same mean**. The means differ significantly.

*Source: Block 3, Unit 11 – Testing of Hypotheses (Section 11.6 Testing for Difference between Means – large independent samples)*

---

## Q4. A card is drawn from a pack of 52. What is the probability that it is a diamond or a jack?

### Concept – Addition rule for events that are not mutually exclusive
P(A or B) = P(A) + P(B) − P(A and B)

The events are not mutually exclusive, because the **jack of diamonds** is both a diamond and a jack.

### Working
Let A = card is a diamond and B = card is a jack.

| Event | Favourable cases | Probability |
|---|---|---|
| A (diamond) | 13 | 13/52 |
| B (jack) | 4 | 4/52 |
| A and B (jack of diamonds) | 1 | 1/52 |

P(A ∪ B) = 13/52 + 4/52 − 1/52 = 16/52 = **4/13 ≈ 0.3077**

**Answer: the probability that the card is a diamond or a jack is 4/13 (about 30.8%).**

Check: the favourable cards are the 13 diamonds plus the 3 non-diamond jacks = 16 cards.

*Source: Block 2, Unit 5 – Basic Concepts of Probability (Section 5.4 Calculating probabilities – addition rule)*

---

## Q5. Assume the mean height of soldiers to be 68.22 inches with a variance of 10.8 (sq.) inches. How many soldiers in a regiment of 1000 would you expect to be over 6 ft tall? Assume a normal distribution. (The area between the mean and the calculated value is 0.3749.)

### Given
μ = 68.22 inches, σ² = 10.8, so σ = √10.8 = **3.286 inches**
6 ft = 72 inches, N = 1000

### Step 1: Standardise
Z = (X − μ)/σ = (72 − 68.22)/3.286 = 3.78/3.286 = **1.15**

### Step 2: Area
Area between the mean (Z = 0) and Z = 1.15 = 0.3749 (given)

P(X > 72) = P(Z > 1.15) = 0.5 − 0.3749 = **0.1251**

### Step 3: Expected number
Expected soldiers over 6 ft = 1000 × 0.1251 = **125.1 ≈ 125 soldiers**

**Answer: about 125 soldiers in the regiment are expected to be taller than 6 feet.**

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Section 7.3 Normal Distribution – probability calculation)*

---

## Q6. Write short notes on any three of the following
(All five are given.)

### (a) Types of classification of data
**Classification** is the process of arranging data into groups according to their similarities and dissimilarities, much as letters are sorted in a post office. Its objectives are to condense data, bring out salient features, make comparison easier and prepare data for tabulation. The common types are:
1. **Geographical:** by area or region, e.g. state-wise wheat production.
2. **Chronological:** by time of occurrence, e.g. a company's sales for 1982-83 to 1987-88.
3. **Qualitative:** by attributes that cannot be measured. This can be *simple/dichotomous* (employed vs. unemployed) or *manifold* (education: primary, middle, higher secondary, university).
4. **Quantitative:** by measurable magnitude, e.g. employees by monthly salary. It may be **discrete** (number of machines) or **continuous** (age, weight), and it forms the basis of the **frequency distribution**.

*Source: Block 1, Unit 2 – Presentation of Data (Sections 2.2–2.4)*

### (b) Bayes' Theorem
- A theorem for **revising prior probabilities in the light of new information**, giving **posterior probabilities**.
- If A and B are mutually exclusive and collectively exhaustive events and C is an observed event, then
  **P(A|C) = P(C|A)·P(A) / [P(C|A)·P(A) + P(C|B)·P(B)]**
- **IGNOU illustration:** a machine is set correctly with P(A) = 0.6 and incorrectly with P(B) = 0.4. A correct set-up gives 10% defectives and an incorrect one 60%. If the first unit produced is defective:
  P(C) = 0.6 × 0.1 + 0.4 × 0.6 = 0.06 + 0.24 = 0.30
  P(A|C) = 0.06/0.30 = **0.20** and P(B|C) = 0.24/0.30 = **0.80**.
  One defective unit lowers the probability of a correct set-up from 0.6 to 0.2.
- **Uses:** decision trees with test information (seismic test, test marketing), quality control, credit scoring, medical diagnosis.

*Source: Block 2, Unit 5 – Basic Concepts of Probability (Section 5.5)*

### (c) Systematic Sampling
- A probability sampling method in which **one element is picked after every fixed interval** k = N/n (the inverse of the sampling ratio). Only the **first element is chosen at random** from the first k units; the rest follow automatically.
- *Example:* N = 100 and n = 10 give k = 10. If the random start is 7, the sample is 7, 17, 27, …, 97.
- **Merits:** very easy to carry out and widely used. If the frame groups similar elements together, it gives an almost proportional stratified sample and is more efficient than simple random sampling.
- **Limitations:** serious bias if the frame has a **periodicity** matching the interval. For example, a 1/7 ratio on daily bank data always picks the same weekday, and in buildings with 12 identical flats each, a 1/12 ratio always picks the same type of flat. If the frame is ranked, the starting point affects the result, which can be reduced by using multiple random starts.

*Source: Block 3, Unit 9 – Sampling Methods (Section 9.4)*

### (d) Chi-square distribution
- If Z is a standard normal variable, Z² has a chi-square (χ²) distribution with 1 degree of freedom. The sum of independent χ² variables is also χ², with degrees of freedom added.
- It has a **single parameter, the degrees of freedom (v)**. It takes only non-negative values and is **positively skewed**, becoming more symmetric as v increases. **Mean = v** and **variance = 2v**.
- (n − 1)s²/σ² follows χ² with (n − 1) d.f. when sampling from a normal population.
- **Uses:** (i) testing a population variance; (ii) testing equality of several proportions; (iii) **goodness-of-fit** tests (is the data binomial, Poisson or normal?); (iv) testing **independence of attributes** in contingency tables. The test statistic is χ² = Σ(O − E)²/E.

*Source: Block 3, Unit 12 – Chi-square Tests (Section 12.1); Unit 10 (Section 10.4)*

### (e) Opinion polls
- A subjective forecasting method used to learn about **consumer tastes, response to a new product, popularity of a leader, or likely election results**.
- Two things matter most: the **information sought** and the **target population**.
- They are conducted through personal interviews, circulated questionnaires, group meetings, and conferences, seminars or symposia. The choice depends on the population, the type of information and the budget.
- Questions should be unambiguous, preferably with one-word or multiple-choice answers, so that the results can be summarised (e.g. 80% opinion A, 10% B, 5% C, 5% no opinion).
- In business, **sales-force opinion** (aggregating area salesmen's estimates) and expert opinion on R&D are forms of opinion polls.
- **Advantage:** a well-designed poll pools many views and reduces the bias of a single person's judgment, so it is useful for long-term decisions. **Limitation:** quality depends on sample design and honest responses.

*Source: Block 4, Unit 13 – Business Forecasting (Section 13.2)*

---

# SECTION B

## Q7. What is correlation? Mention its properties. Explain the implication of positive and negative correlation. Show, by means of scatter diagrams, the presence of perfect positive, perfect negative and zero correlation.

### Meaning
**Correlation** is the statistical technique that measures the **degree and direction of the relationship (association) between two variables**, where both variables vary naturally and neither is controlled by the investigator. Examples are advertising and sales, height and weight, and IQ and marks. The measure used is **Karl Pearson's coefficient of correlation (r)**:

r = Σ(X − X̄)(Y − Ȳ) / (n·σₓ·σᵧ) = Σxy / √(Σx²·Σy²)

The numerator divided by n is the **covariance** of X and Y.

### Properties of the correlation coefficient
1. **Range:** −1 ≤ r ≤ +1.
2. **Pure number:** r has no units, so variables measured in different units can be compared.
3. **Independent of change of origin and scale:** subtracting a constant from X or Y, or dividing by a positive constant, does not change r. This is why the short-cut method with assumed means and step deviations gives the same r.
4. **Symmetric:** rₓᵧ = rᵧₓ.
5. **Geometric mean of the regression coefficients:** r = ±√(bᵧₓ·bₓᵧ), with the same sign as the regression coefficients.
6. **r² (coefficient of determination)** gives the proportion of variation in one variable explained by the other.
7. **Measures only linear relationship:** r = 0 means no *linear* relation. A curvilinear relation may still exist.
8. **Correlation is not causation:** a high r may be due to chance or to a third common factor.
9. Its significance can be tested by t = r√(n − 2)/√(1 − r²) with (n − 2) d.f.

### Implications of positive and negative correlation
- **Positive (direct) correlation (0 < r ≤ +1):** both variables move in the **same direction**. As X rises, Y tends to rise; as X falls, Y tends to fall. Examples are advertisement expenditure and sales (IGNOU example r = 0.976), income and consumption, and fertiliser use and crop yield. *Managerial implication:* increasing the controllable variable (advertising) can be expected to raise the outcome (sales).
- **Negative (inverse) correlation (−1 ≤ r < 0):** the variables move in **opposite directions**. Examples are price and quantity demanded, machine age and output, and interest rates and bond prices. *Implication:* raising X will tend to lower Y, for example a price increase reduces volume.
- **Degree:** |r| near 1 means a strong relationship, |r| around 0.5 a moderate one, and |r| near 0 a weak or no linear relationship.
- **Zero correlation (r = 0):** no linear association; changes in X tell us nothing about Y.

### Scatter diagrams

```
 (i) Perfect positive (r = +1)   (ii) Perfect negative (r = -1)   (iii) Zero correlation (r = 0)

 Y |              *              Y | *                            Y |   *     *    *
   |           *                   |    *                           | *    *     *
   |        *                      |       *                        |    *    *     *
   |     *                         |          *                     |  *    *    *  *
   |  *                            |             *                  |     *    *   *
   +-------------------- X         +-------------------- X          +-------------------- X
  All points lie on a straight    All points lie on a straight     Points scattered with no
  line rising upward to the       line falling downward to the     trend; no line fits them.
  right.                          right.
```

- **Perfect positive:** all points lie exactly on a straight line with positive slope.
- **Perfect negative:** all points lie exactly on a straight line with negative slope.
- **Zero:** points are scattered at random with no upward or downward pattern.
- Between these extremes, the closer the points cluster around a line, the higher |r| is. High positive r gives a narrow upward band, low positive r a wide upward band.

### Conclusion
Correlation tells a manager *whether* and *how strongly* two variables move together. It is the first step before regression, which then estimates the actual relationship for forecasting.

*Source: Block 4, Unit 14 – Correlation (Sections 14.1, 14.2, 14.3); Unit 15 – Regression*

---

## Q8. In trying to evaluate the effectiveness of its advertisement campaign, a firm compiled the following information. Calculate the regression equation of sales on advertisement expenditure. Estimate the probable sales when advertisement expenditure is ₹60 thousand.

| Year | Ad. expenditure X (₹ '000) | Sales Y (₹ lakh) |
|---|---|---|
| 2015 | 12 | 5.0 |
| 2016 | 15 | 5.6 |
| 2017 | 15 | 5.8 |
| 2018 | 23 | 7.0 |
| 2019 | 24 | 7.2 |
| 2020 | 38 | 8.8 |
| 2021 | 42 | 9.2 |
| 2022 | 48 | 9.5 |

### Concept
The regression equation of **Y on X** (sales depends on advertising) by the **least-squares method** is

**Y = a + bX**, where

b = bᵧₓ = Σxy/Σx² (deviations from the means) = [nΣXY − ΣXΣY]/[nΣX² − (ΣX)²]
a = Ȳ − bX̄

### Step 1: Calculation table

| X | Y | X² | XY |
|---|---|---|---|
| 12 | 5.0 | 144 | 60.0 |
| 15 | 5.6 | 225 | 84.0 |
| 15 | 5.8 | 225 | 87.0 |
| 23 | 7.0 | 529 | 161.0 |
| 24 | 7.2 | 576 | 172.8 |
| 38 | 8.8 | 1444 | 334.4 |
| 42 | 9.2 | 1764 | 386.4 |
| 48 | 9.5 | 2304 | 456.0 |
| **ΣX = 217** | **ΣY = 58.1** | **ΣX² = 7211** | **ΣXY = 1741.6** |

n = 8

X̄ = 217/8 = **27.125**    Ȳ = 58.1/8 = **7.2625**

### Step 2: Regression coefficient b
Numerator = nΣXY − ΣXΣY = 8 × 1741.6 − 217 × 58.1 = 13,932.8 − 12,607.7 = **1,325.1**

Denominator = nΣX² − (ΣX)² = 8 × 7211 − 217² = 57,688 − 47,089 = **10,599**

b = 1,325.1 / 10,599 = **0.1250**

(Check by deviations: Σxy = 165.6375 and Σx² = 1324.875, so b = 165.6375/1324.875 = 0.1250.)

### Step 3: Intercept a
a = Ȳ − bX̄ = 7.2625 − 0.1250 × 27.125 = 7.2625 − 3.3913 = **3.8713**

### Step 4: Regression equation of sales on advertisement expenditure
**Ŷ = 3.871 + 0.125 X**

(Y in ₹ lakh, X in ₹ thousand.)

**Interpretation:** each additional ₹1,000 of advertising is associated with about ₹0.125 lakh (₹12,500) of additional sales. With no advertising, the base sales level would be about ₹3.87 lakh.

### Step 5: Estimate for X = 60 (₹60 thousand)
Ŷ = 3.871 + 0.125 × 60 = 3.871 + 7.501 = **₹11.37 lakh (approx.)**

**Answer: probable sales ≈ ₹11.37 lakh when advertisement expenditure is ₹60,000.**

### Comments
- The correlation between X and Y is very high, r = Σxy/√(Σx²Σy²) = 165.6375/√(1324.875 × 21.2188) ≈ **0.988**, so the linear fit is very good.
- X = 60 lies outside the observed range (12–48). The estimate is an **extrapolation** and should be used with caution, because diminishing returns to advertising are likely, as the flattening of sales between 38 and 48 already hints.

*Source: Block 4, Unit 15 – Regression (Sections 15.2 Fitting a straight line, 15.4 Example of calculations); Unit 14 – Correlation*
