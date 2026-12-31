# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, December 2024

*3 hours · 100 marks · Section A: any four of six (15 marks each) · Section B: both questions compulsory (20 marks each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Decision theory and its key issues | U8 | Theory | 4 of 10 (key issues 2 of 10) |
| 2 | Standard deviation of grouped data | U4 | Numerical | 3 of 10 |
| 3 | Regression of sales on advertising | U15 | Numerical | 7 of 10 (this sum 2 of 10) |
| 4 | Non-probability sampling | U9 | Theory | 2 of 10 |
| 5 | Time series and decomposition | U16 | Theory | 4 of 10 (same statement 2 of 10) |
| 6 (a) | Skewness | U4 | Short note | 4 of 10 |
| 6 (b) | Binomial distribution | U6 | Short note | 4 of 10 |
| 6 (c) | Type I error | U11 | Short note | 3 of 10 |
| 6 (d) | Correlation coefficient | U14 | Short note | 6 of 10 |
| 6 (e) | Cluster sampling | U9 | Short note | 3 of 10 |
| 7 (Section B) | Normal approximation to the binomial | U7 | Numerical | 6 of 10 (this sum 1 of 10) |
| 8 (Section B) | Diagrams and graphs of a frequency distribution | U2 | Theory | 2 of 10 |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** Q7 आणि Q8 सक्तीचे आहेत, म्हणून त्यांसाठी ७० मिनिटे आधीच बाजूला ठेवा. विभाग A मध्ये Q2 आणि Q3 ही सरळ सूत्राची गणिते आहेत; ती येत असतील तर नक्की घ्या. उरलेले दोन प्रश्न Q1, Q4, Q5, Q6 यांतून निवडा. वेळ: प्रश्न निवडणे ५ मिनिटे, १५ गुणांची चार उत्तरे × २५ = १०० मिनिटे, २० गुणांची दोन उत्तरे × ३५ = ७० मिनिटे, तपासणी ५ मिनिटे; एकूण १८० मिनिटे.

## Q1. "Different issues arise while analysing decision problems under uncertain conditions of outcomes." Explain the concept of decision theory and certain key issues involved in decision theory. (भविष्य अनिश्चित असताना निर्णय कसा घ्यायचा, कोणते प्रश्न येतात) [15 marks]

> **In short:** Decision theory gives methods for choosing an action when results are uncertain. Its key issues are single or sequential decisions, the criterion, attitude to risk and unknown probabilities.

### Introduction

A manager often has to choose before he knows what will happen. A shopkeeper orders stock before he knows the demand. Decision theory gives a clear method for such choices.

### Concept of decision theory (निर्णय सिद्धांत म्हणजे काय)

A decision problem exists when there are at least two courses of action, and each leads to some result. The result also depends on outcomes that we cannot control.

- **Under certainty** (निकाल नक्की माहीत असताना): the outcome of every action is known. We simply choose the best result.
- **Under uncertainty** (निकाल नक्की माहीत नसताना): many outcomes are possible. Their probabilities may be known or unknown.

**Decision theory** is the body of methods used for decisions under uncertainty. Every such problem has these parts:

| Part | Meaning | Example: ordering cakes for a day |
|---|---|---|
| Acts | Actions open to us (आपल्यासमोरचे पर्याय) | Order 20, 30 or 40 cakes |
| Outcomes | Events outside our control (आपल्या हातात नसलेली परिस्थिती) | Low, medium or high demand |
| Probabilities | Chance of each outcome | 0.3, 0.5, 0.2 |
| Payoffs | Money result of an act under an outcome (हातात येणारा नफा किंवा तोटा) | Profit in ₹ |
| Criterion | Rule used to choose | Highest expected profit |

*Table: Parts of a decision problem (figures are hypothetical)*

### Key issues in decision theory (निर्णयाआधी सोडवायचे चार प्रश्न)

```mermaid
flowchart TD
    A["Key issues"] --> B["Single or sequential?"]
    A --> C["Which criterion?"]
    A --> D["Attitude to risk?"]
    A --> E["Probabilities unknown?"]
```

*Figure: Four key issues in decision theory (draw this in the exam)*

1. **Single-stage or sequential decision.** Some decisions stand alone, such as how many newspapers to order today. Others form a chain, such as test marketing first and national launch later.
    - Single-stage problems with many demand values are solved by *marginal analysis* (आणखी एक नग घेतल्याने फायदा की तोटा ते पाहणे).
    - Chains of decisions are solved by a *decision tree* (टप्प्यांच्या निर्णयांचा फांद्यांसारखा नकाशा). We start at the right end and work back to the first decision.
2. **Choice of criterion.** The usual rule is the highest **expected monetary value, EMV** (प्रत्येक निकालाचा पैसा गुणिले शक्यता, यांची बेरीज). EMV = Σ (payoff × probability).
3. **Attitude to risk.** EMV looks only at the long-run average. It ignores the fear of a big loss. *Preference theory* replaces money by the person's own preference values, so that fear enters the calculation.
4. **Unknown probabilities.** EMV cannot be used without probabilities. We may take all outcomes as equally likely, but this is not always sensible. So other criteria are used:
    - *Maximin* chooses the best of the worst results (pessimist).
    - *Maximax* chooses the best of the best results (optimist).
    - *Hurwicz* takes a weighted average of the best and worst results.
    - *Minimax regret* keeps the largest regret (नंतर होणारी हळहळ) as small as possible.

### Example (EMV सांगते एक, धोका सांगतो दुसरे)

This example from the book shows issues 2 and 3 together.

| Project | Possible results | EMV working | EMV |
|---|---|---|---|
| A | ₹20,000 profit (0.99) or ₹1,00,000 loss (0.01) | 19,800 − 1,000 | **₹18,800** |
| B | ₹6,000 (0.5) or ₹18,000 (0.5) | 3,000 + 9,000 | ₹12,000 |

EMV says choose A. But a small trader who cannot survive a loss of ₹1,00,000 may choose B. Both choices are sensible for the person who makes them.

### Conclusion

Decision theory replaces guesswork by a clear method. The manager first settles the four issues: type of decision, criterion, risk and probabilities. The right method then follows from the answers.

> **मराठीत समजून घ्या:** शेतकऱ्याला कापूस लावायचा की सोयाबीन हे पेरणीच्या वेळीच ठरवावे लागते, पण पाऊस आणि बाजारभाव त्याच्या हातात नसतात. पावसाची शक्यता माहीत असेल तर प्रत्येक पिकाचा सरासरी अपेक्षित नफा काढता येतो. पण ज्याच्यावर कर्ज आहे तो मोठ्या तोट्याच्या भीतीने कमी नफ्याचे सुरक्षित पीक निवडेल. शक्यताच माहीत नसेल तर स्वभावाप्रमाणे सावध किंवा धाडसी निकष लागतो. हेच या सिद्धांताचे मुख्य प्रश्न आहेत.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी certainty आणि uncertainty यांतला फरक लिहा. (२) चार मुद्द्यांची आकृती काढा आणि प्रत्येक मुद्द्यासमोर त्याची पद्धत लिहा. (३) प्रकल्प A आणि B यांचे छोटे गणित द्या; A चे EMV ₹18,800 आहे (पुस्तकात ₹18,000 असे चुकून छापले आहे).

*📘 Source: Block 2, Unit 8 "Decision Theory" — §8.1–8.6*

## Q2. Calculate the standard deviation from the following data: age and number of workers. (५०० कामगारांची वये सरासरीपासून किती पसरली आहेत) [15 marks]

**Data (as given in the paper):**

| Age | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 | 45–50 | 50–55 |
|---|---|---|---|---|---|---|---|
| No. of workers | 170 | 110 | 80 | 45 | 40 | 30 | 25 |

> **In short:** By the step-deviation method, the mean age is 31.15 years and the standard deviation is 9.02 years.

### Introduction

The **standard deviation (σ)** (आकडे सरासरीपासून साधारण किती दूर पसरले) is the square root of the average squared distance from the mean. The data are in classes, so the mid-point (गटाच्या बरोबर मधला आकडा) stands for every worker in the class.

### Formulae used (आधी ही सूत्रे लिहा)

| No. | Formula |
|---|---|
| 1 | d = (X − A) ÷ i |
| 2 | Mean = A + (Σfd ÷ N) × i |
| 3 | σ = √[Σfd² ÷ N − (Σfd ÷ N)²] × i |

Here X = mid-point, A = assumed mean (सोयीसाठी मानलेली सरासरी) = 37.5, i = class width = 5, f = frequency and N = Σf. This is the short-cut or step-deviation method.

```mermaid
flowchart LR
    A["Mid-points X"] --> B["Find d"]
    B --> C["fd and fd²"]
    C --> D["Totals"]
    D --> E["Apply formula"]
```

*Figure: Order of working (draw this in the exam)*

### Step 1: Working table (सर्व बेरजा देणारा तक्ता)

| Age | Mid-point X | f | d = (X − 37.5) ÷ 5 | fd | fd² |
|---|---|---|---|---|---|
| 20–25 | 22.5 | 170 | −3 | −510 | 1,530 |
| 25–30 | 27.5 | 110 | −2 | −220 | 440 |
| 30–35 | 32.5 | 80 | −1 | −80 | 80 |
| 35–40 | 37.5 | 45 | 0 | 0 | 0 |
| 40–45 | 42.5 | 40 | +1 | +40 | 40 |
| 45–50 | 47.5 | 30 | +2 | +60 | 120 |
| 50–55 | 52.5 | 25 | +3 | +75 | 225 |
| **Total** | | **500** | | **−635** | **2,435** |

*Table: fd² is found as fd × d, for example −510 × −3 = 1,530*

### Step 2: Calculation (सूत्रात आकडे भरणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Mean | A + (Σfd ÷ N) × i | 37.5 + (−635 ÷ 500) × 5 = 37.5 − 6.35 | **31.15 years** |
| 2. First term | Σfd² ÷ N | 2,435 ÷ 500 | 4.87 |
| 3. Second term | (Σfd ÷ N)² | (−1.27)² | 1.6129 |
| 4. Difference | Step 2 − Step 3 | 4.87 − 1.6129 | 3.2571 |
| 5. Square root | √3.2571 | | 1.8047 |
| 6. Standard deviation | √(difference) × i | 1.8047 × 5 | **9.02 years** |

**Final answer:** Standard deviation = **9.02 years** (mean age = 31.15 years).

### Check (उत्तर बरोबर आहे का ते पाहणे)

- Total of f = 170 + 110 + 80 + 45 + 40 + 30 + 25 = 500 ✔
- Variance (सरासरीपासूनच्या अंतरांच्या वर्गांची सरासरी) = 3.2571 × 25 = 81.43, and √81.43 = 9.02 ✔

### What the answer means (या आकड्याचा अर्थ काय)

1. The average worker is about 31 years old. Ages usually differ from this average by about 9 years.
2. Coefficient of variation (फैलाव सरासरीच्या किती टक्के) = 9.024 ÷ 31.15 × 100 = **28.97%**. This figure is used to compare two groups.
3. More than half the workers (280 of 500) are below 30. A few older workers pull the mean up, so the data have positive skewness (उजवीकडे लांब शेपूट).

*Example (hypothetical):* Another factory has the same mean age of 31.15 years but a standard deviation of only 4 years. Its workers are of nearly the same age. Many of them will retire together, so its human resource manager must plan replacements early.

### Conclusion

The standard deviation is 9.02 years. This is a wide spread around a mean of 31.15 years. The mean alone would hide the fact that the factory has both very young and much older workers.

> **मराठीत समजून घ्या:** वर्गात दोन मित्रांची सरासरी सारखी असू शकते, पण एकाचे गुण दरवेळी सारखे तर दुसऱ्याचे कधी खूप जास्त, कधी खूप कमी असतात. हा फरक सरासरी दाखवत नाही, प्रमाणित विचलन दाखवते. इथे कामगारांचे सरासरी वय सुमारे ३१ वर्षे आहे. प्रत्येकाचे वय या सरासरीपासून साधारण ९ वर्षे कमी किंवा जास्त आहे. अंतरांचा वर्ग करतात, म्हणजे उणे आणि अधिक अंतरे एकमेकांना रद्द करत नाहीत. शेवटी वर्गमूळ घेतले की उत्तर पुन्हा वर्षांत येते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) fd² म्हणजे f × d², (fd)² नव्हे; ही चूक टाळा. (२) शेवटी वर्ग रुंदीने, म्हणजे 5 ने गुणायला विसरू नका. (३) सूत्र, तक्ता, पायऱ्या आणि "वर्षे" हे एकक लिहून उत्तराखाली रेघ मारा.

*📘 Source: Block 1, Unit 4 "Measures of Variation and Skewness" — §4.8–4.9*

## Q3. In trying to evaluate the effectiveness of its ad. campaign, a firm compiled the following information. Calculate the regression equation of sales on ad. expenditure. (जाहिरात खर्चावरून विक्रीचा अंदाज देणारे सूत्र काढणे) [15 marks]

**Data (as given in the paper):**

| Year | 1968 | 1969 | 1970 | 1971 | 1972 | 1973 | 1974 | 1975 |
|---|---|---|---|---|---|---|---|---|
| Ad. expenditure (₹ '000) | 12 | 15 | 15 | 23 | 24 | 38 | 42 | 48 |
| Sales (₹ lakh) | 5.0 | 5.6 | 5.8 | 7.0 | 7.2 | 8.8 | 9.2 | 9.5 |

> **In short:** The regression equation is Y = 3.871 + 0.125 X. Each extra ₹1,000 of advertising goes with about ₹12,500 more sales.

### Introduction

**Regression** (एकावरून दुसऱ्याचा अंदाज काढणारे सूत्र) fits an equation that estimates one variable from another. Here sales (Y) depend on advertising (X). So we need the line of Y on X. We use the method of **least squares** (चुकांच्या वर्गांची बेरीज सर्वात कमी ठेवणारी रेषा निवडणे).

### Formulae used (आधी ही सूत्रे लिहा)

| No. | Formula |
|---|---|
| 1 | Equation: Y = a + bX |
| 2 | b = [nΣXY − ΣX × ΣY] ÷ [nΣX² − (ΣX)²] |
| 3 | a = Ȳ − bX̄ |

Here b is the slope (X एकाने वाढला तर Y किती वाढतो) and a is the intercept (X शून्य असताना Y). n is the number of pairs.

### Step 1: Working table (चार स्तंभ आणि त्यांच्या बेरजा)

| Year | X | Y | X² | XY |
|---|---|---|---|---|
| 1968 | 12 | 5.0 | 144 | 60.0 |
| 1969 | 15 | 5.6 | 225 | 84.0 |
| 1970 | 15 | 5.8 | 225 | 87.0 |
| 1971 | 23 | 7.0 | 529 | 161.0 |
| 1972 | 24 | 7.2 | 576 | 172.8 |
| 1973 | 38 | 8.8 | 1,444 | 334.4 |
| 1974 | 42 | 9.2 | 1,764 | 386.4 |
| 1975 | 48 | 9.5 | 2,304 | 456.0 |
| **Total** | **217** | **58.1** | **7,211** | **1,741.6** |

### Step 2: Calculation (b आणि a काढणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Means | ΣX ÷ n and ΣY ÷ n | 217 ÷ 8 and 58.1 ÷ 8 | 27.125 and 7.2625 |
| 2. Top part of b | nΣXY − ΣX × ΣY | 8 × 1,741.6 − 217 × 58.1 = 13,932.8 − 12,607.7 | 1,325.1 |
| 3. Bottom part of b | nΣX² − (ΣX)² | 8 × 7,211 − 217² = 57,688 − 47,089 | 10,599 |
| 4. Slope b | Step 2 ÷ Step 3 | 1,325.1 ÷ 10,599 | **0.12502** |
| 5. Intercept a | Ȳ − bX̄ | 7.2625 − 0.12502 × 27.125 = 7.2625 − 3.3912 | **3.871** |

**Final answer:** Y = **3.871 + 0.125 X**, where Y is sales in ₹ lakh and X is ad. expenditure in ₹ '000.

*Check:* The first normal equation is ΣY = na + bΣX. So 8 × 3.871 + 217 × 0.12502 = 30.97 + 27.13 = 58.1 ✔

### Scatter of the data (ठिपके रेषेच्या किती जवळ आहेत)

```mermaid
quadrantChart
    title Sales against ad expenditure
    x-axis "Low ad spend" --> "High ad spend"
    y-axis "Low sales" --> "High sales"
    1: [0.24, 0.50]
    2: [0.30, 0.55]
    3: [0.31, 0.59]
    4: [0.46, 0.70]
    5: [0.49, 0.73]
    6: [0.76, 0.88]
    7: [0.84, 0.92]
    8: [0.95, 0.95]
```

*Figure: The eight years, numbered 1 to 8; the points rise together (in the exam, draw the points and pass the line through them)*

### What the equation tells the firm (जाहिरात उपयोगी पडली का)

1. **Effect of advertising.** For every extra ₹1,000 spent, sales are higher by ₹0.125 lakh, which is ₹12,500.
2. **Base sales.** With no advertising, the line gives sales of about ₹3.87 lakh.
3. **Quality of fit.** For these data r = 0.988 and r² = 0.976. So the line explains about 98% of the variation in sales.
4. **Example of use.** If the firm spends ₹30,000 (X = 30), estimated sales = 3.871 + 0.12502 × 30 = **₹7.62 lakh**.
5. **Caution.** Growth is slower at the top end: from X = 42 to 48, sales rise by only 0.3. The line is safe only inside the range 12 to 48. A strong relation also does not prove that advertising alone caused the sales.

### Conclusion

The regression equation of sales on advertising is Y = 3.871 + 0.125 X. The relation is positive and very strong, so the campaign appears effective. The firm can use the line to set its budget, but within the range of the data.

> **मराठीत समजून घ्या:** शेतकरी अनेक वर्षांची नोंद ठेवतो: किती खत घातले आणि किती पीक आले. या नोंदींतून त्याला कळते की एक गोणी खत जास्त घातले तर पीक साधारण किती वाढते. इथे खताच्या जागी जाहिरात खर्च आणि पिकाच्या जागी विक्री आहे. सर्व ठिपक्यांच्या सर्वात जवळून जाणारी सरळ रेषा म्हणजे प्रतीपगमन रेषा. खत जितके जास्त तितके पीक कायम वाढत नाही, तसेच जाहिरातीचेही असते; म्हणून दिलेल्या आकड्यांच्या पलीकडचा अंदाज जपून करावा.

<!-- -->

> **परीक्षेत लिहिताना:** (१) "sales on ad. expenditure" म्हणजे Y = विक्री आणि X = जाहिरात; उलट घेऊ नका. (२) तक्त्यात चारही बेरजा दाखवा: 217, 58.1, 7,211, 1,741.6. (३) शेवटी समीकरणासोबत एकके (₹ लाख, ₹ हजार) आणि एका ओळीत अर्थ लिहा.

*📘 Source: Block 4, Unit 15 "Regression" — §15.1–15.2*

## Q4. What do you understand by non-probability sampling methods? Explain the various types of non-probability sampling. (सोडत न काढता माणसाने नमुना निवडण्याच्या पद्धती) [15 marks]

> **In short:** In non-probability sampling, a person's convenience or judgment decides who is selected. Its types are convenience sampling and purposive sampling, which includes judgment and quota sampling.

### Introduction

A sample is a small part of the population (अभ्यासासाठीचा संपूर्ण समूह) that we study to learn about the whole. The sample can be chosen in two ways: by chance or by a person. The second way is non-probability sampling.

### Meaning of non-probability sampling (कोण निवडला जाईल हे माणूस ठरवतो)

In **non-probability sampling**, some members of the population have no chance, or an unknown chance, of being selected. The investigator picks people by his own judgment or convenience. So bias (एकांगीपणा) can enter, and the size of the error **cannot be measured**.

| Point | Probability sampling | Non-probability sampling |
|---|---|---|
| Who decides | Chance alone | A person |
| Chance of selection | Known and not zero | Unknown, may be zero |
| Sampling frame (सर्वांची यादी) | Usually needed | Not needed |
| Error | Can be measured | Cannot be measured |
| Cost and time | Higher | Lower |

*Table: The two families of sampling (draw this in the exam)*

### Why it is still used (चूक मोजता येत नसूनही का वापरतात)

1. A complete list of the population is often not available, or is costly to prepare.
2. Sometimes we want ideas, extreme cases or problems, not an estimate for the whole population.
3. The strict rules of probability sampling take more time and money.
4. In the field, selected people may refuse or may not be at home. Then even a planned probability sample turns into a non-probability one.

### Types of non-probability sampling (माणसाने निवडण्याचे प्रकार)

```mermaid
flowchart TD
    A["Non-probability sampling"] --> B["Convenience"]
    A --> C["Purposive"]
    C --> D["Judgment"]
    C --> E["Quota"]
```

*Figure: Types of non-probability sampling (draw this in the exam)*

#### 1. Convenience sampling (सहज भेटतील त्यांनाच विचारणे)

The choice is left fully to the convenience of the interviewer. There is no restriction on who may enter the sample.

- *Example:* To study the demand for a drink, the interviewer stands near a few shops and talks to whoever comes.
- *Merit:* It has the lowest cost of selection and data collection.
- *Limit:* The bias can be heavy, and nobody can say how heavy.

#### 2. Purposive sampling (ठरावीक हेतूने कोणाला घ्यायचे ते ठरवणे)

Here some restriction is placed on who can be included. It has two forms.

**(a) Judgment sampling** (विषय जाणणाऱ्याने माणसे निवडणे). An expert who knows the population chooses the sample.

- *Example:* A sales manager picks ten experienced dealers to discuss a new credit policy.
- *Merit:* It is useful for rare events, extreme positions and a wide range of views.
- *Limit:* The result is only as good as the expert's judgment.

**(b) Quota sampling** (प्रत्येक गटातून किती घ्यायचे ते आधी ठरवणे). The sample is made to look like the population in some known ways, such as income or age. A quota is fixed for each group. The interviewer then fills each quota as he likes.

*Example (hypothetical):* 400 households are to be interviewed in Nagpur.

| Income group | Share in population | Working | Quota |
|---|---|---|---|
| High | 20% | 400 × 0.20 | 80 |
| Middle | 30% | 400 × 0.30 | 120 |
| Low | 50% | 400 × 0.50 | 200 |
| **Total** | **100%** | | **400** |

- *Merit:* It reduces bias and is popular in market research.
- *Limit:* It looks like stratified sampling, but the final choice is the interviewer's and not chance. With many criteria, it is hard to find people who fit every group.

Many textbooks also list *snowball sampling*, where one respondent leads us to the next (not in the IGNOU book — addition).

### Conclusion

Non-probability sampling is quick, cheap and practical. It suits early studies and market research. But its error cannot be measured, so important decisions should rest on a probability sample.

> **मराठीत समजून घ्या:** समजा आठवडी बाजारात लोकांचे मत घ्यायचे आहे. जो समोर येईल त्याला विचारले, तर ती सोयीची निवड. गावाची माहिती असलेल्या सरपंचाने "या दहा जणांना भेटा" असे सांगितले, तर ती जाणकाराची निवड. आधीच ठरवले की वीस महिला, वीस पुरुष आणि दहा दुकानदार घ्यायचे, तर ती कोटा पद्धत. तिन्ही पद्धतींत शेवटी माणूसच निवड करतो, सोडत काढत नाही. म्हणून काम स्वस्तात होते, पण उत्तरात किती चूक असेल ते सांगता येत नाही.

<!-- -->

> **परीक्षेत लिहिताना:** (१) व्याख्येत "chance unknown" आणि "error cannot be measured" हे दोन शब्दसमूह नक्की लिहा. (२) प्रकारांचे झाड काढा; judgment आणि quota हे purposive चे प्रकार आहेत. (३) quota साठी टक्केवारीचा छोटा तक्ता द्या आणि stratified पेक्षा फरक एका ओळीत लिहा.

*📘 Source: Block 3, Unit 9 "Sampling Methods" — §9.3, §9.5*

## Q5. "Time series analysis is one of the most powerful methods in use, especially for short-term forecasting purposes." Comment on the statement. Also, explain in brief the decomposition method. (जुन्या आकड्यांतील ठेवण ओळखून पुढचा अंदाज कसा काढायचा) [15 marks]

> **In short:** The statement is correct, because past patterns usually continue for a short time. Decomposition separates trend, season, cycle and randomness, and forecasts as trend multiplied by seasonal index.

### Introduction

A **time series** (ठरावीक अंतराने नोंदलेले आकडे) is a set of values of one variable recorded at equal intervals of time. Monthly sales and quarterly production are examples. Time series analysis finds the pattern in these past values and carries it forward.

### Comment on the statement (विधान का बरोबर आहे)

The statement is **justified** for the short term. The reasons are:

1. **It needs only past data of the same variable.** We need not find and forecast the causes, such as income or competitors' prices.
2. **It separates the patterns.** Trend, season and cycle are found one by one, and randomness is removed.
3. **Patterns are stable for a short time.** The festival season of next year will be much like this year's. So a forecast for the next few months is usually good.
4. **It offers many methods.** These include moving averages, exponential smoothing (ताज्या आकड्यांना जास्त महत्त्व देणारी सरासरी), decomposition and Box-Jenkins models.
5. **It can be repeated by computer.** This is useful for production planning and stock control of many items.

**Limits:** It assumes that the past pattern will continue. It does not explain why sales change. It fails when there is a war, a flood or a new technology. For long-term decisions past data is scarce, so expert methods such as Delphi are better.

### The decomposition method (आकड्यांतील चार घटक वेगळे काढणे)

The observed value X is taken as the product of four components:

**X = T × S × C × R**

- **T** = trend, the long-term rise or fall.
- **S** = seasonal variation (दरवर्षी त्याच काळात होणारा बदल).
- **C** = cyclical variation (तेजी-मंदीमुळे अनेक वर्षांची लाट).
- **R** = random variation (आधी सांगता न येणारे अचानक बदल).

```mermaid
flowchart LR
    A["Moving average M = T × C"] --> B["Ratio X ÷ M = S × R"]
    B --> C["Seasonal index S"]
    C --> D["Deseasonalise X ÷ S"]
    D --> E["Fit trend T"]
    E --> F["Forecast T × S"]
```

*Figure: Steps of the decomposition method (draw this in the exam)*

1. **Moving average.** Take a centred moving average over one full season: 4 quarters or 12 months. Highs and lows cancel. Only trend and cycle remain.
2. **Ratio to moving average.** Divide each actual value by its moving average. This leaves season and randomness.
3. **Seasonal index** (त्या तिमाहीचा सरासरीपेक्षा वर-खाली आकडा). Average the ratios of the same quarter over many years. This removes randomness. Adjust the indices so that their average is 1.
4. **Deseasonalise.** Divide each actual value by its seasonal index.
5. **Trend.** Fit a least squares line to the deseasonalised values.
6. **Cycle.** Deseasonalised value ÷ trend shows the cycle. It is judged by the manager.
7. **Forecast.** Multiply the future trend value by the seasonal index.

### Example (पुस्तकातील तिमाही विक्रीचा अंदाज)

A firm making farm equipment has the trend line T = 6.287 + 0.0419 X, in ₹ lakh. For the second and third quarters of the next year, X is 23 and 25.

| Quarter | Trend | Seasonal index | Forecast = T × S |
|---|---|---|---|
| Q II | 7.251 | 1.010 | **₹7.32 lakh** |
| Q III | 7.334 | 1.157 | **₹8.49 lakh** |

The third quarter is normally about 16% above average, so its forecast is higher.

### Conclusion

Time series analysis is truly powerful for short-term forecasting, because it uses the firm's own past data and stable patterns. Decomposition makes these patterns visible. For the long term it must be supported by expert judgment.

> **मराठीत समजून घ्या:** मिठाईच्या दुकानाची जुनी वही पाहिली तर तीन गोष्टी दिसतात. दरवर्षी थोडी वाढ आहे, दिवाळीत विक्री उसळते, आणि मंदीच्या वर्षी कमी होते. याशिवाय कधी पावसामुळे दुकान बंद राहते, तो अचानक बदल. हे चार भाग वेगळे केले की पुढच्या दिवाळीचा अंदाज सोपा होतो: वाढीप्रमाणे येणारी विक्री काढायची आणि दिवाळीच्या आकड्याने गुणायचे. पुढच्या काही महिन्यांसाठी हा अंदाज चांगला चालतो, पण दहा वर्षांनंतरचा सांगता येत नाही.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी स्पष्ट लिहा की विधान बरोबर आहे, मग कारणे आणि मर्यादा द्या. (२) X = T × S × C × R हे सूत्र आणि पायऱ्यांची साखळी काढा. (३) M मध्ये T × C राहतात आणि X ÷ M मध्ये S × R राहतात; हे उलट लिहू नका.

*📘 Source: Block 4, Unit 16 "Time Series Analysis" — §16.1–16.3; Unit 13 "Business Forecasting" — §13.3*

## Q6. Write short notes on any three of the following: (a) Skewness (b) Binomial Distribution (c) Type 1 error (d) The Correlation Coefficient (e) Cluster Sampling (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [15 marks]

> **In short:** These notes cover the shape of data, a count of successes, a wrong rejection, the strength of a relation, and sampling by whole groups.

*All five notes are given here. In the exam write any three (5 marks each, about 8 minutes each).*

### (a) Skewness (आकड्यांचे शेपूट कोणत्या बाजूला लांब आहे)

**Skewness** means lack of symmetry in a distribution. Its direction is judged from the longer tail.

| Type | Longer tail | Order of averages | Example |
|---|---|---|---|
| Symmetrical | Both equal | Mean = Median = Mode | Heights of adults |
| Positive | Right side | Mean > Median > Mode | Incomes |
| Negative | Left side | Mean < Median < Mode | Marks in an easy test |

It is measured by a coefficient, so that two distributions can be compared:

- **Karl Pearson:** Sk = (Mean − Mode) ÷ σ, or 3 (Mean − Median) ÷ σ when the mode is not clear.
- **Bowley:** Sk = (Q3 + Q1 − 2 Median) ÷ (Q3 − Q1). It suits open-end classes.

*Example:* Mean = 38.2, Mode = 36 and σ = 13.78. Sk = 2.2 ÷ 13.78 = **+0.16**, a slight positive skewness.

### (b) Binomial distribution (ठरलेल्या प्रयत्नांत किती यश मिळेल)

The **binomial distribution** gives the probability of r successes in n trials.

**P(r) = ⁿCᵣ × pʳ × qⁿ⁻ʳ**, where p = chance of success in one trial and q = 1 − p.

It applies to a Bernoulli process:

1. Each trial has only two results, such as good or defective.
2. p stays the same in every trial.
3. The trials are independent (एकाचा दुसऱ्यावर परिणाम नाही).
4. The number of trials n is fixed.

**Mean = np; Variance = npq.** The curve is symmetrical when p = 0.5.

*Example:* 10% of items are defective. In a sample of 5, the probability of exactly 2 defectives = ⁵C₂ × 0.1² × 0.9³ = 10 × 0.01 × 0.729 = **0.0729**. It is used in quality control.

### (c) Type I error (खरे असलेले H₀ नाकारणे)

A test uses a sample, so its decision can be wrong. A **Type I error** is made when we reject the null hypothesis H₀ (नाकारता येते का ते तपासायची जुनी समजूत) although it is **true**.

| Decision | H₀ true | H₀ false |
|---|---|---|
| Reject H₀ | **Type I error (α)** | Correct |
| Accept H₀ | Correct | Type II error (β) |

- Its probability is **α, the level of significance** (सार्थकता पातळी). It is fixed before the test, usually at 5% or 1%.
- For a fixed sample size, a smaller α gives a larger β. A bigger sample reduces both.
- It is treated as the more serious error, so α is kept low.

*Example:* H₀ says "the new supplier is no better". The manager rejects it and changes the supplier, but the new castings are in fact no better. The firm loses money.

### (d) The correlation coefficient (नात्याची ताकद एका आकड्यात मोजणे)

Karl Pearson's **correlation coefficient r** measures the strength and direction of a straight-line relation between two variables.

**r = [nΣXY − ΣXΣY] ÷ √{[nΣX² − (ΣX)²] × [nΣY² − (ΣY)²]}**

1. r always lies between −1 and +1. The sign shows the direction.
2. r has no unit. It does not change with a change of origin or scale.
3. r² shows the share of variation in one variable that the other explains.
4. r = 0 means no straight-line relation. A curved relation may still exist.
5. A high r does not prove cause and effect.

*Example:* For the advertising and sales data of Q3, r = **0.988**. This is a very strong positive relation.

### (e) Cluster sampling (काही गट सोडतीने निवडून त्यांतील सर्वांना तपासणे)

The population is divided into many groups called **clusters**. A few clusters are chosen at random. Then **every member** of each chosen cluster is studied.

```mermaid
flowchart LR
    A["Divide into clusters"] --> B["Pick few at random"]
    B --> C["Study everyone in them"]
```

*Figure: Cluster sampling (draw this in the exam)*

- *Example:* A colony has 11 blocks. Two blocks are picked at random and all families in them are surveyed. When clusters are places, it is called area sampling.
- *Merits:* There is less travel. A list is needed only for the chosen clusters.
- *Limit:* Members of one cluster tend to be alike. So for the same sample size it is less precise than simple random sampling.
- A good cluster is mixed inside, like a small population. A stratum is similar inside, and every stratum is sampled.

### Conclusion

Each note needs a definition, a formula or table, and one small example. Together these ideas help a manager to describe data, measure chance and learn from samples.

> **मराठीत समजून घ्या:** गावातील बहुतेकांचे उत्पन्न कमी आणि काहींचे खूप जास्त असते; हा झुकाव म्हणजे वैषम्य. दहा बियाणी पेरली तर किती उगवतील हे द्विपद वितरण सांगते. प्रामाणिक माणसाचे कर्ज चुकून नाकारले तर ती पहिल्या प्रकारची चूक. पाऊस आणि पीक किती एकत्र वाढतात हे सहसंबंध गुणांक सांगतो. आणि सर्व गावांऐवजी सोडतीने चार गावे निवडून त्यांतील प्रत्येक घर पाहणे म्हणजे समूह नमुना.

<!-- -->

> **परीक्षेत लिहिताना:** (१) तीनच टिपा लिहा; प्रत्येकी ८ ते १० ओळी पुरेशा आहेत. (२) प्रत्येक टिपेत व्याख्या, सूत्र किंवा छोटा तक्ता आणि एक उदाहरण असू द्या. (३) आकडे असलेल्या टिपा (skewness, binomial, correlation) लवकर लिहून होतात.

*📘 Source: Block 1, Unit 4 — §4.10–4.11; Block 2, Unit 6 — §6.5; Block 3, Unit 9 — §9.4; Block 3, Unit 11 — §11.2; Block 4, Unit 14 — §14.2*

## Q7. What is the probability (using normal approximation to binomial distribution) that sheer guess work yields from 25 to 30 correct answers for 80 problems about which the student has no knowledge? (फक्त अंदाजाने २५ ते ३० उत्तरे बरोबर येण्याची शक्यता) [20 marks]

**The case (as given in the paper):** A multiple choice quiz has 200 questions, each with 4 possible answers, out of which only one is correct. The student has no knowledge about 80 of the 200 problems. (Tabulated Z value at 2.58 = 0.4951 and tabulated Z value at 1.29 = 0.4015.)

> **In short:** Mean = 20 and σ = 3.873. The two Z values are 1.29 and 2.58, so the required probability is 0.4951 − 0.4015 = 0.0936, or about 9.4%.

### Introduction

Each guess is either right or wrong, so the number of right answers follows a binomial distribution (ठरलेल्या प्रयत्नांत किती यश मिळेल). With 80 trials the binomial formula is very long to use. So we use a **normal curve** (सरासरीभोवती घंटेसारखा वक्र) in its place.

### Given data (पेपरमध्ये दिलेली माहिती)

| Item | Value | Reason |
|---|---|---|
| n | 80 | Only the 80 guessed questions matter, not all 200 |
| p | 1/4 = 0.25 | One correct answer out of four |
| q | 1 − 0.25 = 0.75 | Chance of a wrong guess |
| Required | P(25 ≤ X ≤ 30) | X = number of correct guesses |

### Can we use the normal curve? (घंटाकृती वक्र चालेल का ते तपासणे)

The usual check is that np and nq are both above 5. Here np = 80 × 0.25 = 20 and nq = 80 × 0.75 = 60. Both are well above 5, so the normal approximation (मोठ्या n साठी द्विपदाऐवजी सोपा घंटाकृती वक्र) can be used.

### Formulae used (आधी ही सूत्रे लिहा)

| No. | Formula |
|---|---|
| 1 | Mean μ = np |
| 2 | Standard deviation σ = √(npq) |
| 3 | Z (X सरासरीपासून किती प्रमाणित विचलन दूर आहे) = (X − μ) ÷ σ |
| 4 | Both values on the same side of the mean: P = larger area − smaller area |

### Working (पायरी-पायरीने आकडेमोड)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Mean | np | 80 × 0.25 | **20** |
| 2. Standard deviation | √(npq) | √(80 × 0.25 × 0.75) = √15 | **3.873** |
| 3. Z₁ for X = 25 | (X − μ) ÷ σ | (25 − 20) ÷ 3.873 | **1.29** |
| 4. Z₂ for X = 30 | (X − μ) ÷ σ | (30 − 20) ÷ 3.873 | **2.58** |
| 5. Area from mean to Z₁ | Given | Z = 1.29 | 0.4015 |
| 6. Area from mean to Z₂ | Given | Z = 2.58 | 0.4951 |
| 7. Required probability | Area Z₂ − Area Z₁ | 0.4951 − 0.4015 | **0.0936** |

```mermaid
xychart-beta
    x-axis "Number of correct answers" 5 --> 35
    y-axis "Height of curve" 0 --> 100
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 41.3, 34.7, 28.6, 23.2, 18.6, 14.6, 11.3, 8.5, 6.4, 4.7, 3.4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    line [0.1, 0.1, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2, 1.7, 2.4, 3.4, 4.7, 6.4, 8.5, 11.3, 14.6, 18.6, 23.2, 28.6, 34.7, 41.3, 48.4, 55.7, 63.2, 70.4, 77.1, 83.1, 88.1, 91.9, 94.2, 95.0, 94.2, 91.9, 88.1, 83.1, 77.1, 70.4, 63.2, 55.7, 48.4, 41.3, 34.7, 28.6, 23.2, 18.6, 14.6, 11.3, 8.5, 6.4, 4.7, 3.4, 2.4, 1.7, 1.2, 0.8, 0.5, 0.3, 0.2, 0.1, 0.1, 0.1]
```

*Figure: Normal curve with mean 20; the shaded part is from 25 to 30 (draw this in the exam and write Z = 1.29 and Z = 2.58 below the axis)*

**Final answer:** The probability of 25 to 30 correct answers by guessing alone is **0.0936, about 9.4%**.

### Why do we subtract? (बेरीज नव्हे, वजाबाकी का)

The table gives the area from the **mean** to Z. Both 25 and 30 lie to the right of the mean 20. The area up to 30 already contains the area up to 25. So we remove the smaller area from the larger one. We add the two areas only when the values are on opposite sides of the mean.

### A finer answer with continuity correction (०.५ ची दुरुस्ती केली तर)

The binomial counts whole numbers, but the normal curve is smooth. So 0.5 can be added on each side: 24.5 to 30.5.

| Item | Working | Value |
|---|---|---|
| Z₁ | (24.5 − 20) ÷ 3.873 | 1.16 → area 0.3770 |
| Z₂ | (30.5 − 20) ÷ 3.873 | 2.71 → area 0.4966 |
| Probability | 0.4966 − 0.3770 | **0.1196** |

This is close to the exact binomial value, 0.1193. But the paper gives the areas for 1.29 and 2.58. So the expected answer is **0.0936**. Mention the correction in one line only.

### What the answer means (या उत्तराचा अर्थ)

- A student who guesses 80 answers should expect about 20 correct ones.
- Getting 25 to 30 by pure luck happens in only about 9 cases out of 100.
- *Example (hypothetical):* If 1,000 students guess in this way, about 1,000 × 0.0936 = 94 of them will score 25 to 30 on these questions.
- This is one reason why some examinations use negative marking.

### Conclusion

The binomial problem becomes easy when it is changed into a normal one with mean 20 and σ 3.873. The required probability is 0.0936. So guesswork is a poor plan for an examination.

> **मराठीत समजून घ्या:** प्रत्येक प्रश्नाला चार पर्याय आहेत. चिठ्ठी टाकून उत्तर निवडले तर चारपैकी एकदा बरोबर येईल. म्हणून ८० प्रश्नांत सरासरी २० उत्तरे बरोबर येतील. कधी १८, कधी २३ येतील; पण २० पासून जितके दूर जावे तितकी शक्यता कमी होते. घंटेच्या आकाराचा वक्र हेच दाखवतो: मधे उंच आणि कडेला उतरता. २५ ते ३० हा भाग उजव्या उतारावर आहे, म्हणून त्याचे क्षेत्रफळ छोटे, सुमारे ९ टक्के आहे.

<!-- -->

> **परीक्षेत लिहिताना:** (१) n = 80 घ्या, 200 नाही; प्रश्नातील ही फसवी जागा आहे. (२) √15 = 3.873 दाखवा आणि दोन्ही Z लिहा. (३) दोन्ही आकडे सरासरीच्या एकाच बाजूला आहेत, म्हणून क्षेत्रफळे वजा करा. (४) घंटाकृती वक्र काढून २५ ते ३० मधला भाग रंगवा.

*📘 Source: Block 2, Unit 7 "Continuous Probability Distributions" — §7.3; Unit 6 "Discrete Probability Distributions" — §6.5*

## Q8. Explain the various diagrams and graphs that can be used for charting a frequency distribution. (वारंवारता तक्त्याची चित्रे काढण्याच्या पद्धती) [20 marks]

> **In short:** A frequency distribution can be charted as a bar diagram, histogram, frequency polygon with frequency curve, or ogive. Each one shows a different side of the same data.

### Introduction

A **frequency distribution** (प्रत्येक गटात किती आकडे ते दाखवणारा तक्ता) puts data into classes. But a table takes time to read. A chart shows at one look where the values gather and how they spread. IGNOU explains four popular methods.

```mermaid
flowchart TD
    A["Charting of data"] --> B["Bar diagram"]
    A --> C["Histogram"]
    A --> D["Frequency polygon and curve"]
    A --> E["Ogive"]
```

*Figure: Four ways of charting a frequency distribution (draw this in the exam)*

### Data used in this answer (एकाच माहितीवर सर्व आलेख)

The same data from the book are used for every graph: yearly sales of 100 companies.

| Sales (₹ lakh) | Mid-point | Companies (f) | Less-than c.f. | More-than c.f. |
|---|---|---|---|---|
| 5–10 | 7.5 | 5 | 5 | 100 |
| 10–15 | 12.5 | 12 | 17 | 95 |
| 15–20 | 17.5 | 13 | 30 | 83 |
| 20–25 | 22.5 | 20 | 50 | 70 |
| 25–30 | 27.5 | 18 | 68 | 50 |
| 30–35 | 32.5 | 15 | 83 | 32 |
| 35–40 | 37.5 | 10 | 93 | 17 |
| 40–45 | 42.5 | 7 | 100 | 7 |

*Table: c.f. = cumulative frequency (वरून खाली वाढत जाणारी बेरीज)*

### 1. Bar diagram (वेगवेगळ्या खांबांची उंची तुलणे)

A **bar diagram** shows each category or year as a thick bar. The length of the bar shows the value.

- All bars have the same width and equal gaps between them.
- Only the length matters, so it is called a one-dimensional diagram.
- Bars may be vertical or horizontal. The value is usually written on top.
- *Use:* separate categories, years or whole-number data.
- *Example:* number of employees in each department, or sales of each year.

### 2. Histogram (चिकटलेल्या खांबांचे क्षेत्रफळ म्हणजे आकड्यांची संख्या)

A **histogram** is a set of rectangles that touch each other. It is drawn for continuous classes. Class limits go on the X-axis and frequencies on the Y-axis.

- The **area** of each rectangle shows the frequency of the class.
- When class widths are equal, the height is simply the frequency.
- When widths are unequal, heights must be adjusted: Adjusted frequency = (f ÷ class width) × smallest class width. For example, a class 20–40 with f = 24 beside classes of width 10 gets a height of 24 ÷ 20 × 10 = 12.
- The tallest rectangle shows the modal class (सर्वात जास्त आकडे असलेला गट). Here it is 20–25.

| Point | Histogram | Bar diagram |
|---|---|---|
| Bars | Touch each other | Stand apart |
| Width | May differ | Always the same |
| What shows the value | Area | Length only |
| Used for | Continuous classes | Separate categories or years |

*Table: Histogram and bar diagram compared*

### 3. Frequency polygon and frequency curve (खांबांचे मध्यबिंदू जोडून काढलेली आकृती)

A **frequency polygon** is made by joining the mid-points of the tops of the histogram rectangles with straight lines. To close the figure, one empty class is taken at each end, and the line is brought down to the X-axis.

```mermaid
xychart-beta
    x-axis "Sales (₹ lakh)" 2.5 --> 47.5
    y-axis "Number of companies" 0 --> 22
    bar [0, 0, 0, 5, 5, 5, 5, 5, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 20, 20, 20, 20, 20, 18, 18, 18, 18, 18, 15, 15, 15, 15, 15, 10, 10, 10, 10, 10, 7, 7, 7, 7, 7, 0, 0, 0]
    line [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.4, 7.8, 9.2, 10.6, 12.0, 12.2, 12.4, 12.6, 12.8, 13.0, 14.4, 15.8, 17.2, 18.6, 20.0, 19.6, 19.2, 18.8, 18.4, 18.0, 17.4, 16.8, 16.2, 15.6, 15.0, 14.0, 13.0, 12.0, 11.0, 10.0, 9.4, 8.8, 8.2, 7.6, 7.0, 5.6, 4.2, 2.8, 1.4, 0.0]
```

*Figure: Histogram (bars) with the frequency polygon (line) for the sales of 100 companies (draw this in the exam)*

- It can also be drawn without a histogram, by plotting each mid-point against its frequency.
- *Use:* two or more distributions can be compared on one graph, because lines do not hide each other.
- If the polygon is made smooth by a free-hand line, we get a **frequency curve**. It shows the general shape: symmetrical or skewed (एका बाजूला झुकलेला).

### 4. Ogive or cumulative frequency curve (चालू बेरजेचा चढता किंवा उतरता आलेख)

An **ogive** is the graph of cumulative frequencies. It has two kinds.

- **Less-than ogive:** plot the *upper* limit of each class against the less-than c.f. The curve rises.
- **More-than ogive:** plot the *lower* limit of each class against the more-than c.f. The curve falls.

```mermaid
xychart-beta
    x-axis "Sales (₹ lakh)" 5 --> 45
    y-axis "Cumulative number of companies" 0 --> 100
    line [0, 5, 17, 30, 50, 68, 83, 93, 100]
    line [100, 95, 83, 70, 50, 32, 17, 7, 0]
```

*Figure: The rising less-than ogive and the falling more-than ogive cross at ₹25 lakh (draw this in the exam)*

The two curves cross at the **median** (क्रमाने लावल्यावर बरोबर मधला आकडा). Here they cross at ₹25 lakh, where each shows 50 companies. Quartiles can also be read from an ogive. It also answers questions such as "How many companies sell less than ₹15 lakh?" The answer is 17.

### Which chart to use (कोणता आलेख कधी काढायचा)

| Need of the manager | Best chart |
|---|---|
| Compare years or departments | Bar diagram |
| See the shape of grouped data | Histogram |
| Compare two distributions | Frequency polygon |
| Find median or "how many below" | Ogive |

A pie chart is also common for showing shares of a total (not in the IGNOU book — addition).

### Conclusion

Charts turn a dull table into a clear picture. The bar diagram compares, the histogram and polygon show the shape, and the ogive gives the median and other positions. A chart gives approximate values, so it should support the table and not replace it.

> **मराठीत समजून घ्या:** दूध संकलन केंद्रात शंभर शेतकरी रोज वेगवेगळे दूध घालतात. वहीतील शंभर आकडे वाचून काही कळत नाही. पण गट पाडून खांब काढले की बहुतेक शेतकरी कोणत्या गटात आहेत ते लगेच दिसते; हा आयतालेख. खांबांच्या माथ्यांचे मध्य जोडले की बहुभुज. "दहा लिटरपेक्षा कमी घालणारे किती?" असे विचारले तर चालू बेरजेचा वक्र, म्हणजे ओजाइव्ह, उत्तर देतो. माहिती तीच असते, फक्त चित्र बदलले की वेगळी गोष्ट दिसते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) एकच छोटा तक्ता घेऊन त्यावर आयतालेख, बहुभुज आणि दोन्ही ओजाइव्ह काढा; प्रश्न आलेखांचा असल्याने आकृत्या आवश्यक आहेत. (२) less-than साठी वरची मर्यादा, more-than साठी खालची मर्यादा घ्या. (३) histogram चे खांब चिकटलेले आणि bar diagram चे वेगळे काढा; अक्षांना नावे द्या.

*📘 Source: Block 1, Unit 2 "Presentation of Data" — §2.8–2.9*
