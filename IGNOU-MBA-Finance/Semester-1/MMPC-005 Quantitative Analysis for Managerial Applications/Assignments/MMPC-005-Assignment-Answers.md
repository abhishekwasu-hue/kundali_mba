# MMPC-005: Quantitative Analysis for Managerial Applications – Assignment Answers

| | |
|---|---|
| **Course Code** | MMPC-005 |
| **Course Title** | Quantitative Analysis for Managerial Applications |
| **Assignment Code** | MMPC-005/TMA/JULY/2026 |
| **Session** | July 2026 and January 2027 Semesters |
| **Coverage** | All Blocks |
| **Last date** | 31 October 2026 (July 2026 semester); 30 April 2027 (January 2027 semester) |
| **Maximum Marks** | 100. The assignment does not print the marks; the usual IGNOU pattern of 5 questions × 20 marks is assumed. |

> Note for the student: these are model answers. Before you submit, rewrite them by hand in your own words, as IGNOU requires handwritten assignments. Show every step of the numerical answers.

---

## Q1. Distinguish between primary and secondary data. Discuss various methods of collecting primary data. Indicate the situation in which each of these methods should be used.

### Introduction
Every business decision needs facts, and facts expressed in numbers are called **data**. A statistical study is only as good as the data behind it, so choosing the right way to collect data is a basic step in decision-making. Depending on who collected the data and for what purpose, IGNOU classifies data as **primary** or **secondary**.

### Primary vs. Secondary Data

| Basis | Primary Data | Secondary Data |
|---|---|---|
| Meaning | Collected for the first time by the investigator, or under his control and supervision, for the study in hand | Collected earlier by someone else, for some other purpose, and only used by the investigator |
| Originality | Original, first-hand | Second-hand; already compiled or published |
| Cost and time | Expensive and time-consuming | Cheap and quickly available |
| Suitability | Exactly fits the purpose of the enquiry | May not fit the purpose, definitions or time period |
| Reliability | Generally more reliable, because the investigator controls the method | Must be checked for suitability, reliability and adequacy before use |
| Sources | Observation, personal interview, mail questionnaire, telephone | Published sources (CSO, NSSO, Census, RBI bulletins, *Economic Times*, UN, IMF, World Bank) and unpublished internal records (payroll, cash book, stock registers) |
| Form | Raw; needs editing and classification | Usually already classified and tabulated |

The difference is **only one of degree**. Data that is primary for the agency that collected it becomes secondary when someone else uses it. For example, Census of India figures are primary for the Registrar General but secondary for a company that uses them to estimate market size.

### Methods of Collecting Primary Data
Primary data is collected by either the **observation method** or the **questionnaire method**. The questionnaire method can be carried out through personal interviews, by mail, or by telephone.

**1. Observation method**
- The investigator asks no questions. He watches the phenomenon and records what happens, either himself or with mechanical or electronic devices such as traffic counters, CCTV and footfall sensors.
- *Merits:* records actual behaviour, not what people say they do, and does not depend on the respondent's willingness.
- *Limitations:* accurate data can be hard to obtain, the observer may tire or make errors, and it cannot capture opinions, motives or income.
- **When to use:** when behaviour can be seen, for example counting customers entering a retail store, studying how shoppers move through a supermarket, a time-and-motion study on a shop floor, or vehicle counts at a toll plaza.

**2. Questionnaire method: personal interview**
- The interviewer meets the respondent face to face and records the answers.
- *Merits:* the information is accurate and reliable, because the interviewer can clear up doubts, probe and cross-check.
- *Limitations:* costly and slow when there are many respondents spread over a wide area, and the interviewer's own bias can creep in.
- **When to use:** when the area is small, the questions are complex or detailed, respondents may be illiterate, or high accuracy is needed. Examples are a rural household survey or a study of employee job satisfaction in one plant.

**3. Questionnaire method: mail questionnaire**
- A list of questions is mailed (today also e-mailed or sent as an online form) and the respondents fill it in and return it. Questionnaires can also be attached to products or inserted in newspapers.
- *Merits:* cheap, and covers a very large, widely spread area. Respondents can answer at leisure.
- *Limitations:* works only with literate respondents, response rates are low, and doubts cannot be clarified.
- **When to use:** when the field of enquiry is vast, the respondents are educated, and time is available. An example is a nationwide survey of chartered accountants or of a bank's customers.

**4. Questionnaire method: telephone interview**
- The investigator asks the questions over the telephone.
- *Merits:* less expensive and very fast.
- *Limitations:* reaches only people who have phones, and only a few short questions can be asked.
- **When to use:** for quick, short surveys such as a post-purchase satisfaction call by a car dealer, a quick opinion check, or follow-ups with existing customers.

**Survey design steps (questionnaire method):** designing the questionnaire (covering letter, few questions, simple and unambiguous wording, avoiding sensitive questions, logical order) → pre-testing it on a small group → editing the filled questionnaires for **completeness, consistency, accuracy and homogeneity**.

### Choosing the Method – Summary

| Situation | Suitable method |
|---|---|
| Behaviour can be watched; respondents unwilling or unable to answer | Observation |
| Small area, complex questions, illiterate respondents, accuracy critical | Personal interview |
| Large, scattered, literate population; low budget | Mail or online questionnaire |
| Few short questions, speed needed, respondents have phones | Telephone |

### Conclusion
Primary data is tailor-made but costly. Secondary data is cheap but must be checked for suitability, reliability and adequacy. A manager usually starts with secondary data and collects primary data only when the secondary data falls short. The method of primary collection is then chosen by weighing the nature of the information, the type and spread of respondents, the time available and the budget.

*Source: Block 1, Unit 1 – Collection of Data (Sections 1.2, 1.3, 1.4, 1.6, 1.7)*

---

## Q2. A seller of printed advertisements estimates that 56% of all adults usually open all the mail they receive. In a random sample of 1000 adults, what is the probability that the number who usually open all their mail will be (a) less than 541, (b) 570 or more?

### Concept
Let X be the number of adults (out of n = 1000) who open all their mail. X follows a **Binomial distribution** with n = 1000 and p = 0.56. Calculating binomial probabilities for n = 1000 directly is impractical. Since n is large and p is close to 0.5, the **Normal distribution is a good approximation to the Binomial**, with

- Mean μ = np
- Standard deviation σ = √(npq)

Because X is discrete (whole numbers) while the normal curve is continuous, we apply the **continuity correction** (± 0.5), as illustrated in the IGNOU unit.

### Step 1: Parameters

| Item | Calculation | Value |
|---|---|---|
| n | given | 1000 |
| p | given | 0.56 |
| q = 1 − p | 1 − 0.56 | 0.44 |
| μ = np | 1000 × 0.56 | **560** |
| σ² = npq | 1000 × 0.56 × 0.44 | 246.4 |
| σ = √npq | √246.4 | **15.70** |

### (a) P(X < 541)
"Less than 541" means X ≤ 540. With the continuity correction, we take the area to the left of **540.5**.

Z = (540.5 − 560) / 15.70 = −19.5 / 15.70 = **−1.24**

From the normal table, the area between Z = 0 and Z = 1.24 is 0.3925.

P(X < 541) = P(Z < −1.24) = 0.5 − 0.3925 = **0.1075**

**Answer (a): about 0.1075, i.e. a 10.75% chance.**

### (b) P(X ≥ 570)
"570 or more" includes 570. With the continuity correction, we take the area to the right of **569.5**.

Z = (569.5 − 560) / 15.70 = 9.5 / 15.70 = **0.61**

From the normal table, the area between Z = 0 and Z = 0.61 is 0.2291.

P(X ≥ 570) = P(Z ≥ 0.61) = 0.5 − 0.2291 = **0.2709**

**Answer (b): about 0.2709, i.e. a 27.09% chance.**

### Summary

| Event | Corrected limit | Z | Table area (0 to Z) | Probability |
|---|---|---|---|---|
| X < 541 | 540.5 | −1.24 | 0.3925 | **0.1075** |
| X ≥ 570 | 569.5 | +0.61 | 0.2291 | **0.2709** |

*Note:* if the continuity correction is ignored, Z = (541 − 560)/15.70 = −1.21, giving a probability of 0.1131, and Z = (570 − 560)/15.70 = 0.64, giving 0.2611. The corrected values above are more accurate and are the ones to present.

### Interpretation
If 56% is still the true rate, there is only about a 1-in-9 chance that fewer than 541 of 1000 adults open all their mail, and about a 27% chance that 570 or more do so. If the advertiser actually observed fewer than 541, that would be some evidence that the 56% rate has fallen.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Normal as an Approximation to Binomial); Block 2, Unit 6 – Discrete Probability Distributions (Binomial)*

---

## Q3. List the various reasons that make sampling so attractive in drawing conclusions about the population. Also explain the major difference between probability and non-probability sampling.

### Introduction
A **population** is the whole group of elements about which we want to draw conclusions. A **sample** is the part of it that we actually study. We can study every element (**census** or complete enumeration) or only a sample. In business, sampling is used far more often. Examples include inspecting a few components from a lot, surveying some consumers before launching a product, and testing a few tubes for life.

### Reasons Why Sampling Is Attractive
1. **Less time:** fewer elements are studied, so results come much faster. A census of all talcum-powder users in India would take so long that the product-launch decision would be delayed.
2. **Lower cost:** sampling sharply reduces the cost of the study, and a better sample design (for example, cluster sampling) reduces it further. Contacting every employee of a large bank may be possible but too costly.
3. **Physical impossibility of a census:** where testing destroys the item (life of a fluorescent tube, tensile strength of steel, crash-testing a car), a census would leave nothing to sell. Sampling is the only option.
4. **Practical infeasibility of a census:** populations keep changing. Consumers move, stop using a product or start using it, so a complete enumeration is not practically possible even if it is possible in theory.
5. **Enough reliability:** a well-designed sample gives results accurate enough for decisions. A census would add little reliability at a large extra cost. With probability sampling, the **likely error can even be measured**.
6. **Better quality of data:** a smaller operation allows better-trained interviewers, closer supervision, better follow-up of non-response and better analysis. A huge census is more prone to careless or false data from enumerators.

Other practical advantages are wider scope for detailed information on each unit, and quicker results for time-bound decisions such as election exit polls or TV ratings (BARC panels).

### Probability vs. Non-probability Sampling

| Basis | Probability (random) sampling | Non-probability sampling |
|---|---|---|
| Selection | Governed by **chance alone**, through a pre-defined random procedure | Based on the **judgment or convenience** of the investigator or expert |
| Chance of inclusion | Every element has a **known, non-zero** probability of selection | Some elements may have zero or unknown probability |
| Sampling frame | Requires a complete list (frame) of the population | No frame needed |
| Bias | Free from selection bias | Personal bias can enter |
| Measuring error | Sampling error **can be quantified**; confidence intervals can be built | Error **cannot be quantified** |
| Statistical inference | Valid generalisation to the population | Only indicative; weak generalisation |
| Cost and time | More rigorous, costly and time-consuming | Cheap, quick, easy |
| Sample decided | At the start, by the design | Often evolves as the study proceeds |
| Methods | Simple random, systematic, stratified, cluster, multi-stage | Convenience, judgment (purposive), quota |
| Typical use | Government surveys (NSSO), quality-control inspection, audit sampling | Pilot studies, dealer problem surveys, studying extreme cases, quick market feedback |

**Example:** to estimate average household spending on beverages in a colony, picking households from the society register using random numbers is **probability sampling**. Interviewing whoever comes to the nearby market is **convenience (non-probability) sampling**.

Selecting samples "at random" in the loose sense, meaning at the interviewer's discretion, is **not** random sampling. It belongs to the non-probability category.

### Conclusion
Sampling saves time and money, is sometimes the only possible way, and often gives better-quality data than a census. When scientific inference with a measurable error is needed, probability sampling should be used. Non-probability methods are suitable when a frame is not available, the budget is tight, or the aim is only to explore.

*Source: Block 3, Unit 9 – Sampling Methods (Sections 9.2, 9.3, 9.4, 9.5); Block 1, Unit 1 – Collection of Data (Section 1.9 Census and Sample)*

---

## Q4. Construct a 95% confidence interval for the difference of means (μ₁ − μ₂) of years of experience of males and females in sales management.

| | Males (1) | Females (2) |
|---|---|---|
| Sample size n | 80 | 70 |
| Mean years x̄ | 21.7 | 18.5 |
| Std. dev. s | 9.3 | 4.8 |

### Concept
For two **independent large samples** (n₁, n₂ > 30), the Central Limit Theorem says that (x̄₁ − x̄₂) is approximately normally distributed with mean (μ₁ − μ₂) and standard error

SE(x̄₁ − x̄₂) = √(σ₁²/n₁ + σ₂²/n₂)

Because the samples are large, the sample standard deviations s₁ and s₂ can be used in place of σ₁ and σ₂. The 95% confidence interval is

**(x̄₁ − x̄₂) ± 1.96 × SE**

### Step 1: Difference of sample means
x̄₁ − x̄₂ = 21.7 − 18.5 = **3.2 years**

### Step 2: Standard error

| Term | Calculation | Value |
|---|---|---|
| s₁²/n₁ | 9.3² / 80 = 86.49 / 80 | 1.0811 |
| s₂²/n₂ | 4.8² / 70 = 23.04 / 70 | 0.3291 |
| Sum | 1.0811 + 0.3291 | 1.4103 |
| SE | √1.4103 | **1.1876** |

### Step 3: Margin of error
Z for 95% confidence = 1.96

Margin = 1.96 × 1.1876 = **2.3277**

### Step 4: Confidence interval
- Lower limit = 3.2 − 2.3277 = **0.872**
- Upper limit = 3.2 + 2.3277 = **5.528**

**95% CI for (μ₁ − μ₂) = (0.87 years, 5.53 years)**

### Interpretation
We are 95% confident that, in the industry as a whole, male sales managers have on average between **0.87 and 5.53 more years** of sales experience than female sales managers. Since the whole interval lies above zero (it does not contain 0), the difference in mean experience is **statistically significant at the 5% level**. For the turnover study, this suggests that women in sales management are, on average, newer to the profession. HR may need to look at retention and mentoring support for them.

*Source: Block 3, Unit 10 – Sampling Distributions (Section 10.3 Central Limit Theorem, 10.7 Interval Estimation); Block 3, Unit 11 – Testing of Hypotheses (Section 11.6 Sampling distribution of the difference between sample means)*

---

## Q5. Write short notes on any three of the following
(All four are answered below; the student may choose any three.)

### (a) Decision Tree Approach
- **Meaning:** a graphic method for analysing **sequential decision problems** under uncertainty. In these problems the decisions taken later depend on decisions and chance outcomes that come earlier.
- **Need:** some sequences are built in (period-by-period production of refrigerators with uncertain demand). Others can be engineered to gather information before the final decision, for example test marketing before a national launch, or a seismic test before drilling for oil.
- **Notation:** a **square (□)** marks a decision point from which the alternative actions branch out. A **circle (○)** marks a chance (uncertainty) point from which the possible outcomes branch out, each with its **probability** and **pay-off** written alongside.
- **Steps:** (1) structure the problem and draw the tree from left to right; (2) assign probabilities (revised with Bayes' theorem where test information is used) and pay-offs to the end points; (3) **roll back** from right to left, taking the **expected monetary value (EMV)** at every chance node and choosing the **best EMV** at every decision node, pruning the other branches; (4) the path that remains is the optimal strategy.
- **Illustration (IGNOU oil-drilling example):** the decision maker must choose whether to carry out a ₹5,000 seismic test and then whether to drill. Chance nodes cover the test result and oil/no oil, and the rollback shows whether the test is worth its cost.
- **Merits:** makes complex problems visual, shows the value of extra information, and helps communication. **Limitation:** the tree grows very large as stages increase, and EMV ignores the decision maker's attitude to risk (handled by preference/utility theory).

*Source: Block 2, Unit 8 – Decision Theory (Section 8.4)*

### (b) Non-Probability Sampling Methods
- In these methods some elements have **no known non-zero chance** of being selected. Selection depends on convenience or judgment, so bias may enter and **sampling error cannot be measured**.
- **Why used:** no sampling frame is available, the aim is exploratory (for example, understanding dealer problems), cost and time are limited, or a planned random sample has in practice become non-random because of refusals.
- **Types:**
  1. **Convenience sampling:** the interviewer picks whoever is easiest to reach, such as shoppers at a mall. Lowest cost, but highest risk of bias.
  2. **Purposive sampling:** some restriction is placed on who may be included.
     - **Judgment sampling:** experts choose the members believed to be representative or informative. Useful for rare events, extreme views or a wide cross-section of opinion.
     - **Quota sampling:** the sample is made to match the population on defined characteristics. For example, if 20% of the population is high-income, 30% middle-income and 50% low-income, the sample keeps the same proportions, but the interviewer chooses the individuals within each quota.
- Snowball sampling, where existing respondents refer new ones, is also used in practice.

*Source: Block 3, Unit 9 – Sampling Methods (Section 9.5)*

### (c) Central Limit Theorem (CLT)
- **Statement:** if x₁, x₂, …, xₙ are independent random variables with the same distribution, mean μ and standard deviation σ, then as n → ∞ the distribution of the standardised sample mean **Z = (x̄ − μ)/(σ/√n)** tends to the **standard normal distribution**.
- **Practical meaning:** for a sufficiently large sample (**n > 30** is generally treated as large), x̄ is approximately normal with **mean μ** and **standard error σ/√n**, whatever the shape of the population.
- **When needed:** when the population distribution is unknown or non-normal. If the population itself is normal, x̄ is normal for any n.
- **Importance:** it is the basis of large-sample confidence intervals and Z-tests for means and proportions, of the normal approximation to the binomial, and of quality-control charts. It also explains why larger samples give more precise estimates, since the standard error falls with √n.
- **Example:** daily sales of a store may be highly skewed, yet the average of 36 randomly chosen days will be close to normally distributed around the true mean.

*Source: Block 3, Unit 10 – Sampling Distributions (Section 10.3)*

### (d) The Correlation Coefficient
- **Meaning:** a measure of the **degree (strength) and direction of linear association** between two variables X and Y, both treated as random variables.
- **Karl Pearson's formula:** r = Σ(X − X̄)(Y − Ȳ) / (n σₓ σᵧ) = Σxy / √(Σx² · Σy²), where x and y are deviations from the means. The numerator divided by n is the **covariance**.
- **Properties:** r is a pure number (no units) and lies between **−1 and +1**. It is unaffected by change of origin and scale. r = +1 means perfect positive correlation, r = −1 perfect negative, and r = 0 no linear relation.
- **Interpretation:** a positive r means both variables move in the same direction (advertising and sales). A negative r means they move in opposite directions (price and quantity demanded). In the IGNOU example, advertising and sales gave r = 0.976, a very high positive association.
- **Significance test:** t = r√(n − 2)/√(1 − r²) with (n − 2) degrees of freedom tests H₀: ρ = 0.
- **Rank correlation (Spearman):** rₛ = 1 − 6Σd²/[n(n² − 1)] is used when the data are ranks.
- **Caution:** correlation does not prove causation, and r measures only *linear* association.

*Source: Block 4, Unit 14 – Correlation (Sections 14.2, 14.3, 14.4)*
