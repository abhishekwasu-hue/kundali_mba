# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, June 2025

*3 hours · 100 marks · attempt any five of seven questions · all questions carry equal marks (20 each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Random variable and probability distribution | U6 | Theory | 1 of 10 |
| 2 | Q₂ and D₆ of grouped data | U3 | Numerical | 3 of 10 |
| 3 | Reasons for sampling | U9 | Theory | 2 of 10 |
| 4 | Addition rule of probability | U5 | Numerical | 2 of 10 |
| 5 | Test for difference between proportions | U11 | Theory with formula | 1 of 10 |
| 6 | Battery guarantee, normal distribution | U7 | Numerical | 6 of 10 (this sum 2 of 10) |
| 7 (a) | Discrete and continuous data | U2 | Short note | 1 of 10 |
| 7 (b) | Relative skewness | U4 | Short note | 4 of 10 |
| 7 (c) | Cluster vs. stratum | U9 | Short note | 3 of 10 |
| 7 (d) | Type I and Type II errors | U11 | Short note | 3 of 10 |
| 7 (e) | Least square criterion | U15 | Short note | 2 of 10 |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** या पेपरमध्ये दोन विभाग नाहीत; सातपैकी कोणतेही पाच प्रश्न सोडवायचे. Q2, Q4 आणि Q6 ही तीन छोटी गणिते आहेत; सूत्रे येत असतील तर ती आधी घ्या. त्यानंतर Q3 आणि Q7 सोपे आहेत; Q1 किंवा Q5 नीट येत असेल तर बदलून घ्या. वेळ: प्रश्न निवडणे ५ मिनिटे, पाच उत्तरे × ३५ मिनिटे = १७५ मिनिटे; एकूण १८० मिनिटे. गणित लवकर झाले तर उरलेला वेळ तपासणीला ठेवा.

## Q1. Explain the concept of random variable and probability distribution. Elucidate the usefulness of probability distribution in decision-making. (अनिश्चित संख्या, तिच्या शक्यतांची यादी आणि निर्णयातील उपयोग) [20 marks]

> **In short:** A random variable is an uncertain number. Its probability distribution lists every value with its chance. Managers use it to find the expected result and the risk of each choice.

### Introduction

Tomorrow's demand, next month's sales and the number of defective items are not known in advance. But we can often say how likely each value is. Random variable and probability distribution are the two tools for this.

### Random variable (योगायोगावर किंमत अवलंबून असलेली संख्या)

A **random variable** is a quantity whose value depends on an uncertain outcome. A probability can be attached to each of its values.

*Example from the book:* Toss three coins. Let H = number of heads. H can be 0, 1, 2 or 3, and we cannot say in advance which. So H is a random variable.

| Type | Meaning | Examples |
|---|---|---|
| Discrete (सुट्या, मोजता येणाऱ्या किमती घेणारी) | Takes separate values such as 0, 1, 2 | Number of heads, defective items, customers |
| Continuous (मधले कोणतेही मूल्य घेणारी) | Takes any value in a range | Weight of a tea pack, life of a battery |

*Table: Two types of random variable*

A function of a random variable is also a random variable. If you get ₹100 for each head, the money you receive is one too.

### Probability distribution (प्रत्येक शक्य किंमत आणि तिची शक्यता)

A **probability distribution** is the list of all values of a random variable with their probabilities. For three coins there are 8 equally likely results.

| H (heads) | Outcomes | f(H) = P(H) | F(H) = running total |
|---|---|---|---|
| 0 | TTT | 1/8 = 0.125 | 0.125 |
| 1 | HTT, THT, TTH | 3/8 = 0.375 | 0.500 |
| 2 | HHT, HTH, THH | 3/8 = 0.375 | 0.875 |
| 3 | HHH | 1/8 = 0.125 | 1.000 |
| **Total** | 8 | **1.000** | |

*Table: Probability distribution of heads in three tosses (draw this in the exam)*

- **Two rules:** every probability is zero or more, and all probabilities add to 1.
- **f(x)** is the *probability mass function* (नेमक्या प्रत्येक किमतीची शक्यता). **F(x)** is the *cumulative distribution function* (इतके किंवा त्यापेक्षा कमी, याची शक्यता).
- For a **continuous** variable we use a curve. The area under the curve between two values is the probability, and the total area is 1.

**How do we get the probabilities?** There are three ways:

1. Use a standard formula, such as the binomial, Poisson or normal distribution.
2. Use past data as relative frequencies (एकूणातील वाटा).
3. Use the judgment of an expert, when there is no past data.

### Two summary measures (निर्णयासाठी लागणारे दोन आकडे)

| Measure | Formula | What it tells |
|---|---|---|
| Expected value, E(X) | Σ x × f(x) | Average result in the long run (दीर्घकालीन सरासरी) |
| Variance | Σ (x − μ)² × f(x) | How much results vary, that is, the risk (धोका) |

Standard deviation is the square root of variance. For the three coins, E(H) = 1.5 and variance = 0.75.

### Usefulness in decision-making (व्यवस्थापकाला याचा काय उपयोग)

```mermaid
flowchart LR
    A["List outcomes"] --> B["Attach probabilities"]
    B --> C["Expected value"]
    C --> D["Check the risk"]
    D --> E["Choose best act"]
```

*Figure: From distribution to decision (draw this in the exam)*

1. **Choosing the best alternative.** The manager finds the expected value of each choice and takes the best one.
2. **Measuring risk.** Two projects may have the same expected profit. The one with the smaller standard deviation is safer.
3. **Deciding stock.** The distribution of demand shows how many units to order. The newspaper seller in the book gets the highest expected profit of ₹15.78 by ordering 33 copies.
4. **Quality control.** The binomial distribution gives the chance of finding 0, 1 or 2 defectives in a sample.
5. **Service planning.** The Poisson distribution (ठरावीक काळात घटना किती वेळा घडेल) helps to decide how many counters a bank needs.
6. **Life of products.** The normal and exponential distributions help to fix the guarantee period.
7. **Base for testing.** Estimates and tests from samples all rest on probability distributions.

### Example (खेळ खेळावा की नको)

A friend tosses three coins. He pays ₹100 per head and ₹200 per tail, but asks for ₹500 first. Should you play?

| Heads | Money received x (₹) | f(x) | x × f(x) |
|---|---|---|---|
| 0 | 600 | 0.125 | 75.0 |
| 1 | 500 | 0.375 | 187.5 |
| 2 | 400 | 0.375 | 150.0 |
| 3 | 300 | 0.125 | 37.5 |
| **Total** | | **1.000** | **450.0** |

The expected receipt is **₹450**, which is less than ₹500. So on average you lose ₹50 in each game. The decision is: do not play.

### Conclusion

A random variable turns an uncertain result into a number. Its probability distribution shows how likely each number is. With expected value and risk in hand, a manager can compare choices calmly and does not depend on guesswork.

> **मराठीत समजून घ्या:** वडापावच्या गाडीवर रोज किती वडे खपतील हे सकाळी माहीत नसते. ही अनिश्चित संख्या म्हणजे यादृच्छिक चल. महिनाभराची नोंद पाहिली तर कळते की १०० वडे खपण्याची शक्यता किती, १५० ची किती. ही शक्यतांची यादी म्हणजे संभाव्यता वितरण. त्यावरून तो किती वडे तयार केले तर सरासरी सर्वात जास्त नफा होईल हे ठरवतो. फार कमी केले तर गिऱ्हाईक परत जाते, फार जास्त केले तर माल वाया जातो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) तीन नाण्यांचा तक्ता नक्की काढा आणि शक्यतांची बेरीज 1 दाखवा. (२) discrete आणि continuous यांतला फरक एका ओळीत द्या. (३) उपयोगाच्या भागात किमान एक आकडेमोड (E(X) = ₹450) दाखवा; फक्त मुद्द्यांची यादी देऊ नका.

*📘 Source: Block 2, Unit 6 "Discrete Probability Distributions" — §6.2–6.5; Unit 7 "Continuous Probability Distributions" — §7.2, §7.4*

## Q2. Consider the following grouped data which relate to the profits of 100 companies. Calculate Q2 and D6 and interpret these values. (५०% आणि ६०% कंपन्या कोणत्या नफ्यापर्यंत आहेत) [20 marks]

**Data (as given in the paper):**

| Profit (₹ lakh) | 20–30 | 30–40 | 40–50 | 50–60 | 60–70 | 70–80 | 80–90 | 90–100 |
|---|---|---|---|---|---|---|---|---|
| No. of companies | 4 | 8 | 18 | 30 | 15 | 10 | 8 | 7 |

> **In short:** Q₂ = ₹56.67 lakh and D₆ = ₹60 lakh. Half the companies earn up to ₹56.67 lakh, and 60% earn up to ₹60 lakh.

### Introduction

Quantiles are values that divide arranged data into equal parts. This question asks for two of them, Q₂ and D₆.

| Measure | Divides data into | Meaning of the asked value |
|---|---|---|
| Quartiles Q₁, Q₂, Q₃ (चार समान भाग करणारे आकडे) | 4 parts | 50% of items lie below **Q₂**. It is the median. |
| Deciles D₁ to D₉ (दहा समान भाग करणारे आकडे) | 10 parts | 60% of items lie below **D₆** |

### Formulae used (आधी ही सूत्रे लिहा)

| Measure | Position | Formula |
|---|---|---|
| Q₂ | 2N ÷ 4 = N ÷ 2 | L + [(N/2 − pcf) ÷ f] × i |
| D₆ | 6N ÷ 10 | L + [(6N/10 − pcf) ÷ f] × i |

- L = lower limit of the class in which the position falls
- pcf = cumulative frequency (वरून खाली वाढत जाणारी बेरीज) of the class before it
- f = frequency of that class, i = class width, N = total frequency

```mermaid
flowchart LR
    A["Find c.f."] --> B["Find position"]
    B --> C["Locate class"]
    C --> D["Note L, pcf, f, i"]
    D --> E["Apply formula"]
```

*Figure: Order of working for any quantile (draw this in the exam)*

### Step 1: Cumulative frequency table (चालू बेरजेचा तक्ता)

| Profit (₹ lakh) | f | c.f. | Remark |
|---|---|---|---|
| 20–30 | 4 | 4 | |
| 30–40 | 8 | 12 | |
| 40–50 | 18 | 30 | pcf for both |
| **50–60** | **30** | **60** | **Class of Q₂ and D₆** |
| 60–70 | 15 | 75 | |
| 70–80 | 10 | 85 | |
| 80–90 | 8 | 93 | |
| 90–100 | 7 | 100 | |
| **Total** | **100** | | |

### Step 2: Calculation of Q₂ (मधल्या कंपनीचा नफा)

| Step | Working | Result |
|---|---|---|
| 1. Position | 2 × 100 ÷ 4 | 50th company |
| 2. Class | c.f. first reaches 50 in this class | 50–60 |
| 3. Values | L, pcf, f, i | 50, 30, 30, 10 |
| 4. Formula | 50 + [(50 − 30) ÷ 30] × 10 | 50 + 6.67 |
| 5. Answer | | **Q₂ = ₹56.67 lakh** |

### Step 3: Calculation of D₆ (साठाव्या कंपनीचा नफा)

| Step | Working | Result |
|---|---|---|
| 1. Position | 6 × 100 ÷ 10 | 60th company |
| 2. Class | c.f. reaches exactly 60 in this class | 50–60 |
| 3. Values | L, pcf, f, i | 50, 30, 30, 10 |
| 4. Formula | 50 + [(60 − 30) ÷ 30] × 10 | 50 + 10 |
| 5. Answer | | **D₆ = ₹60 lakh** |

*Check:* The c.f. at the end of the class 50–60 is exactly 60. So the 60th company must lie at the upper limit, 60 ✔

**Final answer:** Q₂ = **₹56.67 lakh** and D₆ = **₹60 lakh**.

### Interpretation (या आकड्यांचा अर्थ)

1. **Q₂ = ₹56.67 lakh.** Half of the 100 companies (50) earn up to ₹56.67 lakh. The other half earn more. So this is the profit of a typical company.
2. **D₆ = ₹60 lakh.** 60% of the companies (60) earn up to ₹60 lakh. The remaining 40% (40 companies) earn more.
3. **The two values are close.** They differ by only ₹3.33 lakh, though 10 companies lie between them. The reason is that 30 companies are crowded in the class 50–60.
4. **Not disturbed by extremes.** Both are positional values (रांगेतील जागेवरून ठरणारे आकडे). Even if the richest company doubled its profit, Q₂ and D₆ would not change.

### Finding them from a graph (आलेखावरून काढायचे असेल तर)

Draw the less-than ogive: plot each upper limit against its c.f. Mark 50 on the Y-axis, go across to the curve, and drop a line to the X-axis. It meets the axis near 56.67. Do the same from 60 to get D₆ = 60.

*Example (hypothetical):* A bank wants to give a special loan scheme to companies in the top 40% by profit. D₆ gives the cut-off directly. Only companies earning more than ₹60 lakh qualify.

### Conclusion

Q₂ shows the middle of the group and D₆ shows the point that 60% of companies do not cross. Together they tell a manager where a given company stands among all 100. They are better than the mean when a few companies have very high profits.

> **मराठीत समजून घ्या:** शंभर मुलांना उंचीनुसार रांगेत उभे करा. पन्नासाव्या मुलाची उंची म्हणजे मध्यगा, म्हणजेच दुसरे चतुर्थक. साठाव्या मुलाची उंची म्हणजे सहावे दशमक. इथे मुलांऐवजी कंपन्या आणि उंचीऐवजी नफा आहे. प्रत्येक कंपनीचा नेमका नफा माहीत नाही, फक्त गट माहीत आहे. म्हणून त्या गटात कंपन्या समान पसरल्या आहेत असे मानून सूत्राने नेमकी जागा काढतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी c.f. चा स्तंभ भरा; शेवटची बेरीज 100 यायला हवी. (२) pcf म्हणजे आधीच्या वर्गाची बेरीज 30, चालू वर्गाची 60 नव्हे. (३) प्रश्नात अर्थही विचारला आहे, म्हणून "50% कंपन्या" आणि "60% कंपन्या" अशी दोन स्पष्ट वाक्ये लिहा.

*📘 Source: Block 1, Unit 3 "Measures of Central Tendency" — §3.7–3.10*

## Q3. Give various reasons which make sampling a desirable, and in many cases, the only course open for making an inference about a population. (सगळ्यांऐवजी थोडेच का तपासायचे, आणि कधी तोच एकमेव मार्ग असतो) [20 marks]

> **In short:** Sampling is desirable because it saves time and money and gives reliable, better-quality data. It is the only course when testing destroys the item or a full count is not practical.

### Introduction

A **population** (अभ्यासासाठीचा संपूर्ण समूह) is the whole group we want to know about. A **sample** (त्यातून निवडलेला छोटा भाग) is a small part of it. We study the sample and then draw a conclusion about the population. This is called making an *inference* (थोड्यांवरून सगळ्यांबद्दल निष्कर्ष).

| Point | Census | Sample survey |
|---|---|---|
| Units studied | Every unit | A part only |
| Time and cost | High | Low |
| Error due to choosing a part | None | Present, but can be measured in probability sampling |
| Mistakes in field work | More likely in a huge count | Fewer, with trained staff |
| Destructive testing | Impossible | Possible |

*Table: Census and sampling compared (draw this in the exam)*

### Two groups of reasons (सहा कारणे, दोन गटांत)

```mermaid
flowchart TD
    A["Why sampling?"] --> B["Desirable"]
    A --> C["Only course open"]
    B --> D["Time, cost"]
    B --> E["Reliability, quality"]
    C --> F["Item destroyed in test"]
    C --> G["Full count not practical"]
```

*Figure: Reasons for sampling (draw this in the exam)*

### When sampling is desirable (जेव्हा नमुना घेणे जास्त फायद्याचे)

1. **It saves time.** Fewer units are studied, so results come quickly. A company launching a new talcum powder cannot wait months for a count of all users. A late answer may be of no use.
2. **It saves cost.** Meeting 250 employees costs much less than meeting 30,000. A good sample design reduces the cost further.
3. **It gives enough reliability.** A well-designed sample gives results nearly as accurate as a census. A census needs much extra money but adds very little reliability. In probability sampling (निवड फक्त सोडतीने) the possible error can also be measured.
4. **It gives better quality of data.** A census needs a very large staff, often with little training. A sample survey needs only a few interviewers. They can be trained and supervised well, and missing answers can be followed up. So the data have fewer mistakes.

### When sampling is the only course open (जेव्हा दुसरा मार्गच नसतो)

5. **Destructive testing** (तपासणीतच वस्तू नष्ट होणारी चाचणी). To know the life of a tube light, it must be burnt till it fuses. If every tube is tested, nothing is left to sell. The same is true of crackers, matchsticks and the strength of a cement block. So a census is physically impossible.
6. **A full count is not practical.** In theory we can meet every user of a product. In practice people move house. Some stop using the product just before the study and some start after it. So the list is never complete, and a true census cannot be done.

### Use in business (व्यवसायात कुठे वापरतात)

| Area | What is sampled | Inference about |
|---|---|---|
| Production | 50 bulbs from a day's output | Average life of all bulbs |
| Marketing | 500 households | Demand in the whole city |
| Audit | 100 vouchers | Correctness of all vouchers |
| Human resources | 200 employees | Satisfaction of all staff |

*Table: Uses of sampling (figures are hypothetical)*

### Example (एक छोटे उदाहरण)

*Example (hypothetical):* A factory makes 20,000 bulbs a day. It tests 100 bulbs till they fuse, and their average life is 1,000 hours. The other 19,900 bulbs are still good for sale. From the 100 bulbs, the manager can estimate the average life of the full lot. Testing all the bulbs would give an exact answer, but no product.

### A caution: when a census is better (कधी सगळेच तपासावे लागते)

- The population is very small.
- Each unit is very important, such as aircraft parts or large loan accounts.
- Information is needed for every member, such as the salary of each employee for the payroll.

A sample also helps only when it is chosen properly. A biased sample (एकांगी नमुना) gives a wrong inference, even if it is large.

### Conclusion

Sampling is desirable because it is faster, cheaper and often better in quality than a census. In destructive testing and in very large, changing populations, it is the only course open. So most business inferences rest on a carefully chosen sample.

> **मराठीत समजून घ्या:** भात शिजला का हे पाहण्यासाठी आपण दोन शिते दाबून पाहतो, पूर्ण पातेले रिकामे करत नाही. डॉक्टरही थोडेच रक्त घेतात. फटाक्यांच्या कारखान्यात प्रत्येक फटाका वाजवून पाहिला तर विकायला काहीच उरणार नाही; तिथे नमुना हाच एकमेव मार्ग आहे. पण शिते पातेल्याच्या फक्त वरच्या थरातून घेतली तर अंदाज चुकू शकतो. तसेच नमुना एका बाजूचा नसावा, सगळीकडून निवडलेला असावा.

<!-- -->

> **परीक्षेत लिहिताना:** (१) प्रश्नात दोन भाग आहेत: "desirable" आणि "only course open"; कारणे या दोन गटांत लिहा. (२) destructive testing चे उदाहरण नक्की द्या. (३) census आणि sample यांचा तुलनात्मक तक्ता काढा आणि census कधी चांगली हे दोन ओळींत लिहा.

*📘 Source: Block 3, Unit 9 "Sampling Methods" — §9.1–9.2*

## Q4. If the probability is 0.30 that a job applicant has a post-graduate degree, 0.70 that he had some work experience and 0.20 that he has both, out of 300 applicants, approximately what number would have either? (पदवी किंवा अनुभव असलेले अर्जदार किती) [20 marks]

**The case (as given in the paper):** The probability is 0.30 that a Management Accountant's job applicant has a post-graduate degree, 0.70 that he had some work experience as a chief financial accountant and 0.20 that he has both. Out of 300 applicants approximately, what number would have either a post-graduate degree or some professional work experience?

> **In short:** By the addition rule, P(degree or experience) = 0.30 + 0.70 − 0.20 = 0.80. So about 240 of the 300 applicants have at least one of the two.

### Introduction

**Probability** (एखादी गोष्ट घडण्याची शक्यता) is a number from 0 to 1. The question asks for the chance of one event **or** another. So we use the **addition rule** (हे किंवा ते घडण्याची शक्यता काढण्याचा नियम).

### Given data (पेपरमध्ये दिलेली माहिती)

Let D = the applicant has a post-graduate degree, and E = the applicant has work experience.

| Item | Symbol | Value |
|---|---|---|
| Degree | P(D) | 0.30 |
| Experience | P(E) | 0.70 |
| Both degree and experience | P(D and E) | 0.20 |
| Number of applicants | N | 300 |

### Which form of the rule? (सूत्राचे कोणते रूप घ्यायचे)

| Type of events | Meaning | Rule |
|---|---|---|
| Mutually exclusive | Cannot happen together (दोन्ही एकदम घडत नाहीत) | P(A or B) = P(A) + P(B) |
| Not mutually exclusive | Can happen together | P(A or B) = P(A) + P(B) − P(A and B) |

Here some applicants have both. So the events are **not** mutually exclusive, and the second form is needed.

### Working (पायरी-पायरीने आकडेमोड)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Probability of either | P(D) + P(E) − P(D and E) | 0.30 + 0.70 − 0.20 | **0.80** |
| 2. Expected number | N × probability | 300 × 0.80 | **240** |
| 3. Neither of the two | N × (1 − 0.80) | 300 × 0.20 | 60 |

**Final answer:** About **240 applicants** out of 300 would have a post-graduate degree or work experience (or both).

### Venn diagram and check (वर्तुळांच्या आकृतीने ताळा)

In the exam, draw a rectangle for all 300 applicants. Inside it draw two circles that overlap, one for D and one for E. Write these numbers in the four parts:

| Part of the diagram | Probability | Applicants |
|---|---|---|
| Degree only | 0.30 − 0.20 = 0.10 | 30 |
| Both (overlap) | 0.20 | 60 |
| Experience only | 0.70 − 0.20 = 0.50 | 150 |
| **Inside the circles** | **0.80** | **240** |
| Neither (outside the circles) | 1 − 0.80 = 0.20 | 60 |
| **Total** | **1.00** | **300** |

*Check:* 30 + 60 + 150 = 240, and 240 + 60 = 300 ✔

```mermaid
pie
    "Degree only" : 30
    "Both" : 60
    "Experience only" : 150
    "Neither" : 60
```

*Figure: The 300 applicants in four groups (in the exam, draw the Venn diagram instead)*

### Why do we subtract 0.20? (दोनदा मोजलेला भाग वजा करणे)

- P(D) = 0.30 already includes the people who have both.
- P(E) = 0.70 also includes the same people.
- So adding 0.30 and 0.70 counts them twice. We subtract them once.
- Without the subtraction the answer would be 1.00, or all 300 applicants. This is wrong, because 60 applicants have neither.

### Are degree and experience independent? (एकाचा दुसऱ्यावर परिणाम आहे का)

Two events are independent when P(D and E) = P(D) × P(E). Here 0.30 × 0.70 = 0.21, but the given value is 0.20. So they are not exactly independent. That is why we must use the given 0.20 and not calculate 0.21 ourselves.

### Use for the manager (या उत्तराचा उपयोग)

1. The selection team knows that about 240 forms will pass the first check.
2. If each interview takes 15 minutes, 240 interviews need 60 hours. So the panel can be planned early.
3. If the firm wants **both** qualities, only 300 × 0.20 = 60 applicants qualify. One word, "or" or "and", changes the number greatly.

*Example (hypothetical):* In a shop, 40% of buyers purchase tea, 50% purchase biscuits and 25% purchase both. The share buying tea or biscuits is 0.40 + 0.50 − 0.25 = 0.65, or 65%.

### Conclusion

The addition rule gives a probability of 0.80, so about 240 applicants have at least one of the two qualities. The key step is to subtract the overlap once. The answer is an expected number, so the actual count may differ a little.

> **मराठीत समजून घ्या:** वर्गात तीस मुलांना कबड्डी आवडते आणि सत्तर मुलांना क्रिकेट, पण वीस मुलांना दोन्ही आवडतात. दोन्ही याद्या जोडल्या तर त्या वीस मुलांची नावे दोनदा येतात. म्हणून ती एकदा वजा करायची: तीस अधिक सत्तर वजा वीस, म्हणजे ऐंशी मुले. इथे कबड्डीच्या जागी पदवी आणि क्रिकेटच्या जागी अनुभव आहे. शंभरात ऐंशी, तर तीनशे अर्जदारांत दोनशे चाळीस.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी D आणि E म्हणजे काय ते लिहा. (२) सूत्र, आकडे आणि 0.80 दाखवा; 0.80 वर थांबू नका, प्रश्नात संख्या विचारली आहे, म्हणून 240 लिहा. (३) दोन वर्तुळांची आकृती काढून 30, 60, 150 आणि बाहेर 60 लिहा.

*📘 Source: Block 2, Unit 5 "Basic Concepts of Probability" — §5.4*

## Q5. What procedure do you follow while testing for difference between proportions? State the null and alternative hypotheses. What is the use of the pooled estimate of p? (दोन गटांच्या टक्केवारीत खरा फरक आहे का हे तपासण्याच्या पायऱ्या) [20 marks]

> **In short:** We compare two sample proportions by a z test in five steps. H₀ says the two proportions are equal, so both samples are pooled to estimate one common p for the standard error.

### Introduction

A manager often compares two percentages. Is our brand liked by a larger share of consumers than the rival brand? Is the share of defective items different on two machines? Two samples will almost always differ a little by chance. The test tells us whether the difference is **real** or only due to sampling.

### Null and alternative hypotheses (जुनी समजूत आणि नवा दावा)

Let p₁ and p₂ be the true proportions (खरी टक्केवारी) in the two populations.

| Hypothesis | Statement | Meaning |
|---|---|---|
| Null, H₀ (नाकारता येते का ते तपासायची जुनी समजूत) | p₁ = p₂ | There is no difference |
| Alternative, H₁, two-tailed | p₁ ≠ p₂ | There is some difference |
| Alternative, H₁, right-tailed | p₁ > p₂ | The first is larger |
| Alternative, H₁, left-tailed | p₁ < p₂ | The first is smaller |

*Table: H₀ with the three possible forms of H₁ (only one H₁ is used in a test)*

### Procedure (चाचणीच्या पाच पायऱ्या)

```mermaid
flowchart LR
    A["State H₀ and H₁"] --> B["Choose z statistic"]
    B --> C["Fix level α"]
    C --> D["Find critical z"]
    D --> E["Compute z and decide"]
```

*Figure: Five steps of the test (draw this in the exam)*

**Step 1. State H₀ and H₁.** The sign in H₁ decides whether the test is one-tailed or two-tailed.

**Step 2. Choose the test statistic.** Both samples are large and independent (एकमेकांशी संबंध नसलेले). So the difference between sample proportions is nearly normal, and we use **z**. Each sample must be chosen at random, and one must not influence the other.

**Step 3. Fix the level of significance α** (चुकून खरे H₀ नाकारण्याचा किती धोका चालेल). It is usually 5% or 1%.

**Step 4. Find the critical region** (आकडा इथे आला तर H₀ नाकारायचे).

| α | Two-tailed z | One-tailed z |
|---|---|---|
| 5% | ±1.96 | 1.645 |
| 1% | ±2.576 | 2.326 |

**Step 5. Compute z, compare and decide.**

| Part | Formula |
|---|---|
| Sample proportions | p̂₁ = x₁ ÷ n₁ and p̂₂ = x₂ ÷ n₂ |
| Pooled estimate | p̄ = (x₁ + x₂) ÷ (n₁ + n₂) |
| Standard error (नमुन्याचे उत्तर साधारण किती हलते) | SE = √[p̄ (1 − p̄)(1/n₁ + 1/n₂)] |
| Test statistic | z = (p̂₁ − p̂₂) ÷ SE |

Here x₁ and x₂ are the numbers having the quality, and n₁ and n₂ are the sample sizes. If z falls in the critical region, reject H₀. Otherwise accept H₀. Then write the conclusion in business words.

### Example (पुस्तकातील उदाहरण)

40 out of 85 consumers like our product. 35 out of 65 consumers like the competing brand. Is there a difference at 5%?

| Step | Working | Result |
|---|---|---|
| Hypotheses | H₀: p₁ = p₂; H₁: p₁ ≠ p₂ | Two-tailed |
| Proportions | 40 ÷ 85 and 35 ÷ 65 | 0.4706 and 0.5385 |
| Pooled p̄ | (40 + 35) ÷ (85 + 65) = 75 ÷ 150 | **0.50** |
| Standard error | √[0.5 × 0.5 × (1/85 + 1/65)] | 0.0824 |
| z | (0.4706 − 0.5385) ÷ 0.0824 | **−0.82** |
| Compare | 0.82 is less than 1.96 | Acceptance region |

**Answer:** H₀ is accepted. There is no significant difference in the liking for the two brands.

### Use of the pooled estimate of p (दोन्ही नमुने एकत्र करून एकच टक्केवारी का काढायची)

1. **The true p is unknown.** The standard error depends on it, so we must estimate it from the samples.
2. **It agrees with H₀.** H₀ says p₁ = p₂ = p. So there is only one common p, and one estimate is enough.
3. **It is more reliable.** It uses all n₁ + n₂ observations. A larger sample gives a better estimate. In the example it rests on 150 people, not on 85 or 65.
4. **It is a weighted average.** p̄ = (n₁p̂₁ + n₂p̂₂) ÷ (n₁ + n₂). So the bigger sample gets more weight.

If H₀ does not claim equality, for example when we want a confidence interval for p₁ − p₂, the two separate values p̂₁ and p̂₂ are used (not in the IGNOU book — addition).

### Conclusion

The test for difference between proportions compares the observed difference with its standard error. The pooled estimate gives this standard error correctly, because it treats the two populations as one, exactly as H₀ claims. The result saves a manager from acting on a chance difference.

> **मराठीत समजून घ्या:** दोन गावांत विचारले: आमचा चहा आवडतो का? एका गावात शंभरात ४७ जण हो म्हणाले, दुसऱ्यात ५४. हा फरक खरा आहे की फक्त योगायोग? आधी मानायचे की दोन्ही गावांची आवड सारखीच आहे. तसे असेल तर दोन्ही गावांची उत्तरे एकत्र करून एकच टक्केवारी काढणे योग्य, कारण जास्त माणसांचे मत जास्त भरवशाचे असते. त्यावरून योगायोगाने किती फरक पडू शकतो ते काढतो आणि प्रत्यक्ष फरक त्यापेक्षा खूप मोठा आहे का ते पाहतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) प्रश्नाचे तीन भाग आहेत: पायऱ्या, H₀ व H₁, आणि pooled p चा उपयोग; तिन्हींना वेगळे शीर्षक द्या. (२) H₀ मध्ये नेहमी "=" असते, H₁ मध्ये नाही. (३) pooled p = (x₁ + x₂) ÷ (n₁ + n₂) हे सूत्र लिहा; दोन टक्केवारींची साधी सरासरी घेऊ नका.

*📘 Source: Block 3, Unit 11 "Testing of Hypotheses" — §11.2–11.3, §11.7*

## Q6. A company that manufactures batteries guarantees them a life of 24 months. Find (i) how many will have to be replaced under guarantee and (ii) the net profit. (हमी काळात खराब होणाऱ्या बॅटऱ्या आणि त्यानंतरचा नफा) [20 marks]

**The case (as given in the paper):** A company that manufactures batteries guarantees them a life of 24 months.

- (i) If the average life has been found in tests to be 33 months and a S.D. of 4 months, how many will have to be replaced under guarantee if a normal distribution is assumed for battery lifetimes?
- (ii) If annual sales are 10,000 batteries at a profit of ₹50 each and each replacement costs the company ₹100, find the net profit. (Given Z value corresponding to area between X = 24 and X = 33 is 0.4878.)

> **In short:** Z = −2.25, so 1.22% of batteries fail within 24 months. Out of 10,000 batteries, 122 are replaced, and the net profit is ₹4,87,800.

### Introduction

The life of a battery is a continuous variable. It follows the **normal distribution** (सरासरीभोवती घंटेसारखा वक्र). A battery is replaced only if its life is **less than 24 months**. So we need the area to the left of 24.

### Given data (पेपरमध्ये दिलेली माहिती)

| Item | Symbol | Value |
|---|---|---|
| Average life | μ | 33 months |
| Standard deviation | σ | 4 months |
| Guarantee period | X | 24 months |
| Area between 24 and 33 | | 0.4878 |
| Annual sales | N | 10,000 batteries |
| Profit per battery | | ₹50 |
| Cost of each replacement | | ₹100 |

### Formulae used (आधी ही सूत्रे लिहा)

| No. | Formula |
|---|---|
| 1 | Z (X सरासरीपासून किती प्रमाणित विचलन दूर आहे) = (X − μ) ÷ σ |
| 2 | P(X below 24) = 0.5 − area between 24 and the mean |
| 3 | Number replaced = Annual sales × P |
| 4 | Net profit = Profit on sales − Replacement cost |

### (i) Batteries to be replaced (हमी संपण्याआधी बंद पडणाऱ्या बॅटऱ्या)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Z value | (X − μ) ÷ σ | (24 − 33) ÷ 4 = −9 ÷ 4 | **−2.25** |
| 2. Area, 24 to 33 | Given | Z = −2.25 to 0 | 0.4878 |
| 3. Area below 24 | 0.5 − area | 0.5000 − 0.4878 | **0.0122** |
| 4. Percentage replaced | P × 100 | 0.0122 × 100 | 1.22% |
| 5. Number replaced | N × P | 10,000 × 0.0122 | **122 batteries** |

```mermaid
xychart-beta
    x-axis "Battery life in months" 18 --> 48
    y-axis "Height of curve" 0 --> 100
    bar [0.1, 0.1, 0.2, 0.3, 0.5, 0.7, 1.1, 1.5, 2.2, 3.0, 4.2, 5.7, 7.6, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    line [0.1, 0.1, 0.2, 0.3, 0.5, 0.7, 1.1, 1.5, 2.2, 3.0, 4.2, 5.7, 7.6, 9.9, 12.9, 16.4, 20.5, 25.4, 30.8, 36.9, 43.5, 50.5, 57.6, 64.8, 71.7, 78.1, 83.8, 88.5, 92.1, 94.3, 95.0, 94.3, 92.1, 88.5, 83.8, 78.1, 71.7, 64.8, 57.6, 50.5, 43.5, 36.9, 30.8, 25.4, 20.5, 16.4, 12.9, 9.9, 7.6, 5.7, 4.2, 3.0, 2.2, 1.5, 1.1, 0.7, 0.5, 0.3, 0.2, 0.1, 0.1]
```

*Figure: Normal curve with mean 33; the very small shaded tail on the left of 24 is the share replaced, 0.0122 (draw this in the exam)*

The paper does not give a number of batteries in part (i). So the general answer is 1.22% of the batteries sold. With the yearly sales of part (ii), it becomes 122 batteries.

### (ii) Net profit (बदलून देण्याचा खर्च वजा जाता नफा)

| Particulars | Working | Amount (₹) |
|---|---|---|
| Profit on sales | 10,000 × 50 | 5,00,000 |
| Less: Replacement cost | 122 × 100 | (12,200) |
| **Net profit** | 5,00,000 − 12,200 | **4,87,800** |

**Final answer:** (i) About **122 batteries** (1.22%) will be replaced. (ii) Net profit = **₹4,87,800**.

### Why do we subtract from 0.5? (०.५ मधून वजा का करायचे)

- The total area under the curve is 1. Half of it (0.5) lies on each side of the mean.
- The given area 0.4878 is the part between 24 and 33. These batteries last longer than the guarantee.
- What is left on the far left, 0.5 − 0.4878, is the share that fails early.

### What the answer tells the manager (हमीबद्दल काय निर्णय घ्यावा)

1. The guarantee costs only ₹12,200, which is **2.44%** of the profit on sales. It is cheap and gives confidence to buyers.
2. The cost per battery sold is 12,200 ÷ 10,000 = ₹1.22.
3. The guarantee is cheap because 24 months is 2.25 standard deviations below the average life.
4. *Example:* If the guarantee is raised to 29 months, Z = (29 − 33) ÷ 4 = −1. The area below it is 0.5 − 0.3413 = 0.1587. Then 1,587 batteries would be replaced at a cost of ₹1,58,700. The net profit would fall to ₹3,41,300.

So a small increase in the guarantee period can raise the cost very sharply.

### Conclusion

Only about 1.22% of the batteries fail before 24 months. After replacing 122 batteries, the company still earns ₹4,87,800. The normal curve helps the company to choose a guarantee that is attractive to buyers and also safe for its profit.

> **मराठीत समजून घ्या:** चप्पल विकणारा सांगतो, सहा महिन्यांत तुटली तर बदलून देऊ. त्याला माहीत असते की बहुतेक चपला वर्षभर टिकतात, म्हणून फार थोड्या परत येतात. बॅटरीचेही तसेच आहे. सरासरी आयुष्य ३३ महिने आणि हमी २४ महिने. म्हणून दहा हजारांत फक्त १२२ बॅटऱ्या लवकर बंद पडतात. त्या बदलून देण्याचा खर्च विक्रीच्या नफ्यातून वजा केला की खरा नफा कळतो. हमी फार लांबवली तर परत येणाऱ्या बॅटऱ्या झपाट्याने वाढतात.

<!-- -->

> **परीक्षेत लिहिताना:** (१) Z ऋण येतो, −2.25; क्षेत्रफळ मात्र नेहमी धनच असते. (२) 0.4878 हे उत्तर नाही; 0.5 मधून वजा करून 0.0122 काढा. (३) घंटाकृती वक्रात डावीकडचे छोटे टोक रंगवा. (४) निव्वळ नफा ₹4,87,800 छोट्या विवरणपत्रात दाखवा.

*📘 Source: Block 2, Unit 7 "Continuous Probability Distributions" — §7.3–7.4*

## Q7. Write short notes on any three of the following: (a) Discrete and Continuous data (b) Relative skewness (c) Cluster vs. Stratum (d) Type 1 and Type II errors (e) Least square criterion (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [20 marks]

> **In short:** These notes cover two kinds of data, the measure of lopsidedness, two kinds of groups in sampling, two wrong decisions in testing, and the rule for the best line.

*All five notes are given here. In the exam write any three (about 11 minutes each).*

### (a) Discrete and continuous data (मोजून मिळणारे आणि मापून मिळणारे आकडे)

Quantitative data (मोजता येणारी माहिती) are of two kinds.

| Point | Discrete data | Continuous data |
|---|---|---|
| How obtained | By counting | By measuring |
| Values | Whole numbers with gaps | Any value, also fractions |
| Examples | Employees, machines, children | Weight, distance, time |
| Table | Each value listed separately | Class intervals such as 10–20 |
| Usual chart | Bar diagram | Histogram, polygon, ogive |
| Distributions | Binomial, Poisson | Normal, exponential |

- A family can have 2 or 3 children, but not 2.5. So this is discrete.
- A milk packet may weigh 500 g or 500.3 g. So this is continuous.
- A discrete variable with very many values, such as demand from 1 to 1,000, may be treated as continuous for convenience.

*Example:* A shop records 45 bills in a day (discrete) and an average waiting time of 3.6 minutes (continuous).

### (b) Relative skewness (झुकाव किती आहे ते एका आकड्यात सांगणे)

**Skewness** means lack of symmetry (एका बाजूला लांब शेपूट). Absolute skewness is Mean − Mode. It carries the unit of the data, such as rupees or kilograms. So two series cannot be compared by it. A **relative** measure, called the coefficient of skewness, has no unit.

| Point | Karl Pearson | Bowley |
|---|---|---|
| Formula | (Mean − Mode) ÷ σ | (Q₃ + Q₁ − 2 Median) ÷ (Q₃ − Q₁) |
| If mode is not clear | 3 (Mean − Median) ÷ σ | Not needed |
| Based on | All values | Middle 50% only |
| Usual range | −1 to +1 (median form −3 to +3) | −1 to +1 |
| Best for | Closed classes | Open-end classes |

*Reading:* Zero means symmetry. Plus means a longer right tail. Minus means a longer left tail.

*Example:* Q₁ = 60, Median = 70 and Q₃ = 78. Bowley's coefficient = (78 + 60 − 140) ÷ 18 = −2 ÷ 18 = **−0.11**. This is a slight negative skewness.

### (c) Cluster vs. stratum (मिश्र गट आणि सारख्यांचा गट)

Both are groups made from the population, but for opposite purposes.

| Point | Stratum | Cluster |
|---|---|---|
| Inside the group | Members are alike | Members are mixed, like a small population |
| Between groups | Very different | Similar to each other |
| Basis | A variable linked to the study, such as income | Convenience, often an area |
| Number of groups | Few | Many |
| Groups used | Every stratum | Only a few, picked at random |
| Inside a chosen group | A random sample is taken | Every member is studied |
| Main gain | Better precision | Lower cost |

*Example:* To study spending in a city, we may divide families into high, middle and low income and sample each group. These are strata. Or we may pick 5 wards at random and visit every family there. These are clusters.

### (d) Type I and Type II errors (खरे नाकारणे आणि खोटे स्वीकारणे)

A test of hypothesis uses a sample, so the decision can go wrong in two ways.

| Decision | H₀ is true | H₀ is false |
|---|---|---|
| Reject H₀ | **Type I error** (α) | Correct (1 − β, the power) |
| Accept H₀ | Correct (1 − α) | **Type II error** (β) |

*Table: Four possible results of a test (draw this in the exam)*

- **Type I error:** a true H₀ is rejected. Its probability α is the level of significance (सार्थकता पातळी), fixed in advance.
- **Type II error:** a false H₀ is accepted. Its probability is β.
- For a fixed sample size, a smaller α gives a larger β. A bigger sample reduces both.
- Type I error is treated as more serious, so α is kept low, at 5% or 1%.

*Example:* In a court, H₀ is "the accused is innocent". Punishing an innocent person is a Type I error. Freeing a guilty person is a Type II error.

### (e) Least square criterion (सर्वात कमी चुकीची रेषा निवडण्याचा नियम)

We want a line Y = b₀ + b₁X that fits the data best. For each point, the **error** (प्रत्यक्ष आकडा आणि रेषेवरचा आकडा यांतील फरक) is actual Y − estimated Y. The least square criterion chooses b₀ and b₁ so that the **sum of squared errors is the smallest**:

**S = Σ (Y − b₀ − b₁X)² is minimum**

Errors are squared so that plus and minus errors do not cancel. This gives two *normal equations*:

- ΣY = n b₀ + b₁ ΣX
- ΣXY = b₀ ΣX + b₁ ΣX²

**Why it is preferred:** it is simple, the equations are easy to solve, and it easily gives measures of fit. Another criterion is to minimise the sum of absolute errors, called the mean absolute deviation (MAD).

*Example:* X = 1, 2, 3 and Y = 2, 4, 5. Here n = 3, ΣX = 6, ΣY = 11, ΣXY = 25 and ΣX² = 14. So b₁ = (3 × 25 − 6 × 11) ÷ (3 × 14 − 36) = 9 ÷ 6 = **1.5**. Then b₀ = 11/3 − 1.5 × 2 = **0.67**. The line is Y = 0.67 + 1.5X.

### Conclusion

Each note needs a definition, a small table or formula, and one example. Three of the five notes compare two things, so a two-column table is the quickest way to write them.

> **मराठीत समजून घ्या:** घरातील माणसे मोजतो, त्यांचे वजन मापतो; हा खंडित आणि सलग आकड्यांतला फरक. गावात एखादाच खूप श्रीमंत असला की सरासरी वर ओढली जाते, हा झुकाव. गावातील प्रत्येक वाडीत सगळ्या प्रकारची माणसे असतात, म्हणून वाडी हा समूह; पण शेतकरी, मजूर, नोकरदार असे सारख्यांचे गट म्हणजे स्तर. निर्दोषाला शिक्षा ही पहिली चूक आणि गुन्हेगाराला सोडणे ही दुसरी चूक.

<!-- -->

> **परीक्षेत लिहिताना:** (१) तीनच टिपा लिहा; (c) आणि (d) तक्त्यामुळे लवकर होतात. (२) (c) मध्ये उलट लिहू नका: stratum आतून सारखा, cluster आतून मिश्र. (३) (d) मध्ये α आणि β कोणत्या चुकीचे ते तक्त्यात दाखवा. (४) (e) मध्ये S = Σ(Y − b₀ − b₁X)² आणि दोन normal equations लिहा.

*📘 Source: Block 1, Unit 2 — §2.4; Block 1, Unit 4 — §4.10–4.11; Block 3, Unit 9 — §9.4; Block 3, Unit 11 — §11.2; Block 4, Unit 15 — §15.2*
