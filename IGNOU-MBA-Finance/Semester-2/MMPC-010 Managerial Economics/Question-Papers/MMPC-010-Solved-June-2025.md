# MMPC-010: Managerial Economics — Solved Paper, June 2025

*3 hours · 100 marks · attempt any five of eight questions · all questions carry equal marks (20 each)*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Discounting principle and present value | 2 | Theory with small sums | 3 of 9 |
| Q2 | Decision under risk; risk averse and risk seeking | 3 | Theory with small sum | 2 of 9 |
| Q3 (a) | Income as a determinant of demand | 4, 5 | Short note | 5 of 9 (demand function) |
| Q3 (b) | Tastes and preferences as determinants | 4 | Short note | 5 of 9 (demand function) |
| Q4 | Demand estimation by regression; managerial use | 6, 3 | Theory with small sum | 3 of 9 (regression) |
| Q5 | Short-run costs: TC and ATC | 8 | Theory with diagrams | 5 of 9 (short-run costs) |
| Q6 | Long-run cost functions | 9 | Theory with diagram | 3 of 9 |
| Q7 | Monopoly: features and long-run equilibrium | 11 | Theory with diagram | 2 of 9 |
| Q8 | Third-degree price discrimination | 13 | Theory with small sum | 2 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper.*

> **परीक्षेत लिहिताना:** पहिली १० मिनिटे सगळे प्रश्न वाचून पाच निवडा. प्रत्येक उत्तराला ३२ मिनिटे द्या आणि शेवटची १० मिनिटे आकृत्या व आकडे तपासा: १० + ५ × ३२ + १० = १८० मिनिटे. Q5 आणि Q6 हे खर्चाचे विषय इतर पेपरमध्येही आले आहेत, म्हणून ते आधी पाहा. छोटे गणित नीट जमत असेल तर Q1 आणि Q2 घ्या. फक्त लिखाण हवे असेल तर Q3 सोपा आहे.

## Q1. How is present value calculated under the discounting principle? Explain with the help of an example. (पुढे मिळणाऱ्या पैशाची आजची किंमत कशी काढायची) [20 marks]

> **In short:** Money received later is worth less than money today. We find its present value by dividing the future amount by (1 + i) raised to the number of years.

### Introduction

A manager often spends money today and gets it back after some years. The two amounts cannot be compared directly, because their dates are different. The discounting principle solves this problem. It brings every future amount to its value today.

### The discounting principle (पुढचा पैसा आजच्या किमतीत आणून तुलना)

The **time value of money** (आजचा रुपया उद्याच्या रुपयापेक्षा मोलाचा) means that a rupee today is worth more than a rupee tomorrow. The reason is simple: today's rupee can earn interest.

*Example:* if the interest rate is 5%, ₹100 kept in a bank becomes ₹105 after one year. So ₹105 after one year is equal to ₹100 today.

The principle says: *when a decision affects costs and revenues at future dates, convert all of them to present value before comparing them.*

- **Present value, PV** (पुढे मिळणाऱ्या पैशाची आजची किंमत): what a future amount is worth today.
- **Discount rate, i** (आजची किंमत काढण्यासाठी धरलेला व्याजदर): the return that the money could earn elsewhere.
- **Discounting** (पुढच्या रकमेतून काळाचे व्याज काढून टाकणे): the opposite of adding compound interest.

### Formulae (आधी ही सूत्रे लिहा)

| Case | Formula |
|---|---|
| One amount R after n years | PV = R ÷ (1 + i)ⁿ |
| Different amounts every year | PV = R₁ ÷ (1 + i) + R₂ ÷ (1 + i)² + … + Rₙ ÷ (1 + i)ⁿ |
| Annuity (ठरावीक काळ दरवेळी मिळणारी समान रक्कम) of A for n years | PV = A × [1 − (1 + i)⁻ⁿ] ÷ i |

*Table: Present value formulae. The part 1 ÷ (1 + i)ⁿ is called the discount factor.*

### Steps in the calculation

```mermaid
flowchart LR
    A["List future amounts"] --> B["Choose discount rate"]
    B --> C["Find discount factors"]
    C --> D["Multiply and add"]
    D --> E["Compare with cost today"]
```

*Figure: Steps in finding present value (draw this in the exam)*

### Example 1: a single amount (from the IGNOU book)

Find the present value of ₹100 when the interest rate is 5%.

| Received after | Substitution | Present value |
|---|---|---|
| 1 year | 100 ÷ 1.05 | **₹95.24** |
| 2 years | 100 ÷ (1.05)² = 100 ÷ 1.1025 | **₹90.70** |

*Check:* ₹95.24 × 1.05 = ₹100. So ₹95.24 is the most we should pay today for ₹100 after one year. Also, the longer we wait, the lower the present value.

### Example 2: an annuity (from the IGNOU book)

Find the present value of ₹100 received every year for 3 years at 10%.

| Year | Amount (₹) | Discount factor at 10% | PV (₹) |
|---|---|---|---|
| 1 | 100 | 0.9091 | 90.91 |
| 2 | 100 | 0.8264 | 82.64 |
| 3 | 100 | 0.7513 | 75.13 |
| **Total** | **300** | | **248.68** |

So ₹300 spread over three years is worth only ₹248.68 today. Home-loan instalments and pensions are common annuities.

### Example 3: should the firm buy a machine?

*(Hypothetical)* A machine costs ₹1,40,000 today. It brings net cash of ₹50,000, ₹60,000 and ₹70,000 at the end of years 1, 2 and 3. The discount rate is 10%.

| Year | Cash inflow (₹) | Discount factor | PV (₹) |
|---|---|---|---|
| 1 | 50,000 | 0.9091 | 45,455 |
| 2 | 60,000 | 0.8264 | 49,587 |
| 3 | 70,000 | 0.7513 | 52,592 |
| **Total** | **1,80,000** | | **1,47,633** |
| Less: cost today | | | 1,40,000 |
| **Net present value** | | | **+7,633** |

*Table: Present value of the machine's cash inflows (exact factors used, so the last rupee may differ)*

**Final answer:** The present value of inflows is **₹1,47,633**. This is ₹7,633 more than the cost, so the firm should buy the machine.

This gap is called **net present value (NPV)** (भविष्यातील पैशाची आजची किंमत वजा खर्च). (not in the IGNOU book — addition)

Without discounting, the gain looks like ₹40,000. That figure misleads, because it treats money of year 3 as equal to money today.

### Where managers use it

1. **Long-term investment.** They compare the cost of a plant with its future income.
2. **Loans and leases.** They compare instalments with a cash price.
3. **Value of the firm.** The value of a firm is the present value of its expected future profits.
4. **Choosing between projects.** Two projects may give the same total, but the one that pays earlier has a higher present value.

### Effect of the discount rate

If the rate is higher, the present value is lower. In Example 3, at a rate of 15% the present value of inflows is ₹1,34,873. This is less than the cost, so the machine should be rejected. The rate must be chosen with care.

### Conclusion

Present value is found by dividing each future amount by (1 + i)ⁿ and adding the results. It puts all amounts on the same date. Only then can a manager make a correct choice about long-term projects.

> **मराठीत समजून घ्या:** मित्राने विचारले, "आज ₹१०० घेतोस की वर्षानंतर ₹१००?" आपण आजचे घेऊ, कारण ते बँकेत ठेवले तर वर्षाने ₹१०५ होतात. म्हणून वर्षानंतरच्या ₹१०० ची आजची किंमत फक्त ₹९५.२४. जितके जास्त थांबायचे, तितकी आजची किंमत कमी. म्हणूनच यंत्र घेताना पुढच्या तीन वर्षांचे पैसे नुसते बेरीज करायचे नाहीत; आधी ते आजच्या किमतीत आणायचे.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आधी सूत्र, मग आकडे भरणे, मग उत्तर, हा क्रम ठेवा.
> - किमान एक तक्ता द्या: वर्ष, रक्कम, discount factor, PV.
> - गुणायचे की भागायचे यात चूक होते; PV नेहमी मूळ रकमेपेक्षा कमी यायला हवा, हे तपासा.

*📘 Source: Block 1, Unit 2 "The Firm: Stakeholders, Objectives and Decision Issues" — §2.9*

## Q2. How is decision taken under risk? Differentiate between risk averse and risk-seeking behaviour. (शक्यता माहीत असताना निर्णय कसा घ्यायचा; धोका टाळणारा आणि धोका आवडणारा) [20 marks]

> **In short:** Under risk, managers compare expected value, standard deviation and coefficient of variation. A risk averter then takes the safer option; a risk seeker takes the riskier one.

### Introduction

A manager rarely knows the future exactly. There are three possible situations:

- **Certainty:** the result of every choice is known.
- **Risk** (काय होऊ शकते आणि त्याची शक्यता किती, दोन्ही माहीत): the possible results and their probabilities are known.
- **Uncertainty** (शक्यताही सांगता न येणारी स्थिती): even the probabilities are not known.

This answer deals with risk.

### Three basic terms

1. **Strategy** (ध्येयासाठी निवडता येणारा एक मार्ग): one possible action, such as building a large plant.
2. **State of nature** (आपल्या हातात नसलेली भविष्यातील स्थिती): a future condition that the manager cannot control, such as boom or recession.
3. **Outcome:** the profit or loss from one strategy in one state of nature.

### Steps in decision-making under risk

```mermaid
flowchart LR
    A["List strategies"] --> B["List states of nature"]
    B --> C["Give probabilities"]
    C --> D["Find return and risk"]
    D --> E["Choose by risk attitude"]
```

*Figure: Decision under risk (draw this in the exam)*

### Tools for measuring return and risk (फायदा आणि धोका मोजण्याची तीन मापे)

| Tool | Formula | What it shows |
|---|---|---|
| Expected value, μ (शक्यता धरून काढलेला सरासरी फायदा) | Σ P × X | Average return |
| Standard deviation, σ (निकाल सरासरीपासून साधारण किती दूर) | √Σ P(X − μ)² | Total risk |
| Coefficient of variation, v (मिळणाऱ्या प्रत्येक रुपयामागे धोका किती) | σ ÷ μ | Risk per rupee of return |

*Table: P is probability and X is outcome*

### Example (from the IGNOU book)

A firm can choose one of two investments. Each costs ₹100 and lasts five years. The profit depends on inflation.

| State of nature | Probability | Investment I (₹) | Investment II (₹) |
|---|---|---|---|
| No inflation | 0.20 | 100 | 150 |
| Moderate inflation | 0.50 | 200 | 200 |
| Rapid inflation | 0.30 | 400 | 250 |

| Step | Investment I | Investment II |
|---|---|---|
| 1. Expected value | 20 + 100 + 120 = **240** | 30 + 100 + 75 = **205** |
| 2. Σ P(X − μ)² | 3,920 + 800 + 7,680 = 12,400 | 605 + 12.5 + 607.5 = 1,225 |
| 3. Standard deviation | √12,400 = **111.36** | √1,225 = **35** |
| 4. Coefficient of variation | 111.36 ÷ 240 = **0.46** | 35 ÷ 205 = **0.17** |

*Table: Return and risk of the two investments*

**Final answer:** Investment I gives a higher return (₹240 against ₹205), but it is much riskier (0.46 against 0.17). The figures alone do not decide. The manager's attitude towards risk decides.

### Decision tree (पर्याय आणि शक्यता फांद्यांनी दाखवणारी आकृती)

When several decisions come one after another, a **decision tree** is useful. It shows each choice and each possible event as a branch. The probability of a final result is found by multiplying the probabilities along its branches. For example, 0.7 × 0.3 = 0.21.

### Risk-averse behaviour (धोका टाळणारा स्वभाव)

A **risk averter** does not like risk. If two investments give the same expected return, he chooses the **less risky** one. He accepts more risk only if the extra return is high enough.

*Example:* an older person saving for retirement will prefer Investment II. He cannot afford a big loss.

### Risk-seeking behaviour (जास्त धोका आवडणारा स्वभाव)

A **risk seeker** likes the chance of a high gain. If two investments give the same expected return, he chooses the **riskier** one.

*Example:* a young entrepreneur may prefer Investment I. He wants the chance of ₹400 and has time to recover from a loss.

There is also a **risk-neutral** person (धोक्याने फरक न पडणारा). He looks only at the expected value and does not care about risk.

### Difference between risk-averse and risk-seeking behaviour

| Basis | Risk averse | Risk seeking |
|---|---|---|
| Attitude | Dislikes risk | Likes risk |
| Same return, different risk | Chooses the safer option | Chooses the riskier option |
| Main aim | Protect the money | Win a high gain |
| Extra return for extra risk | Demands it | May accept risk without it |
| Choice in the example | Investment II | Investment I |
| Typical action | Bank deposit, insurance | Lottery ticket, very new business |
| Typical person | Person near retirement | Young, adventurous investor |

*Table: Risk-averse and risk-seeking behaviour*

The same person can show both types of behaviour. He may buy insurance for his house and also buy a lottery ticket. So we should not put people in fixed boxes.

### Conclusion

A decision under risk has two parts. First, the manager measures return and risk with probabilities. Then he chooses according to his attitude. A risk averter gives up some return for safety, while a risk seeker accepts more risk for a chance of high gain.

> **मराठीत समजून घ्या:** शेतकऱ्याला डाळिंब किंवा सोयाबीन लावायचे आहे. डाळिंबात चांगल्या वर्षी खूप पैसा, पण रोग आला तर मोठे नुकसान. सोयाबीनमध्ये पैसा कमी, पण तो बराच स्थिर. पाऊस कसा पडेल याची शक्यता धरून दोन्हींचे सरासरी उत्पन्न काढता येते. तरी शेवटचा निर्णय स्वभावावर ठरतो: कर्ज डोक्यावर असलेला सोयाबीन निवडतो, तर धाडसी शेतकरी डाळिंब लावतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - μ, σ आणि v ही तिन्ही सूत्रे आणि पुस्तकातील दोन गुंतवणुकींचा तक्ता द्या.
> - Investment II चा σ ३५ आहे. पुस्तकात एका ठिकाणी 0.35 छापले आहे, ती छपाईची चूक आहे.
> - Risk आणि uncertainty यांतील फरक एका वाक्यात लिहा; शक्यता माहीत असेल तरच risk.

*📘 Source: Block 1, Unit 3 "Basic Concepts and Techniques" — §3.10–3.11*

## Q3. Write short notes on the following: (a) Income as a determinant of demand (b) Tastes and Preferences as determinants of demand (लोकांचे उत्पन्न किंवा आवड बदलली की मागणी कशी बदलते) [20 marks]

> **In short:** A rise in income raises demand for normal goods and lowers it for inferior goods. A change in taste also moves the whole demand curve.

Demand depends on many things: price, income, tastes, prices of related goods and advertising. A change in the good's own price moves us **along** the demand curve. A change in income or taste **shifts the whole curve** (भाव तोच, तरी मागणी वेगळी). So both are called **shifters**.

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Quantity" [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    y-axis "Price (₹)" 0 --> 120
    line "D old demand" [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 0]
    line "D1 new demand" [120, 110, 100, 90, 80, 70, 60, 50, 40, 30, 20]
```

*Figure: Income or taste changes in favour of the product; at the same price of ₹60, buyers now want 60 units and not 40 (draw this in the exam)*

### (a) Income as a determinant of demand (खिशात पैसा वाढला की खरेदी कशी बदलते)

#### Meaning

Income gives people the power to buy. When income changes, people buy more or less at the same price. So almost every demand function includes some measure of income.

#### Two types of goods

1. **Normal goods** (उत्पन्न वाढले की जास्त घेतल्या जाणाऱ्या वस्तू). Demand rises when income rises. Most goods are normal goods: clothes, milk, phones. The curve shifts to the right.
2. **Inferior goods** (उत्पन्न वाढले की कमी घेतल्या जाणाऱ्या वस्तू). Demand falls when income rises, because people move to something better. An example is coarse, low-grade rice. The curve shifts to the left.

#### Measuring the effect

**Income elasticity of demand** (उत्पन्न १% वाढले की मागणी किती टक्के बदलते) = % change in quantity ÷ % change in income

| Income elasticity | Type of good | Example |
|---|---|---|
| More than 1 | Luxury (चैनीची वस्तू) | Foreign holiday, big car |
| Between 0 and 1 | Necessity (रोजच्या गरजेची वस्तू) | Basic food |
| Less than 0 | Inferior good | Low-grade rice |

*Table: Income elasticity and type of good*

**Example (from the IGNOU book).** A firm sells 2,00,000 units a year. Income is expected to rise by 4.5%, and the income elasticity is 1.2.

Rise in sales = 1.2 × 4.5% = 5.4%. So next year's sales = 2,00,000 × 1.054 = **2,10,800 units**.

#### Use for managers

- Managers watch the growth of **GDP** (देशात एका वर्षात तयार झालेल्या सर्व वस्तू-सेवांची किंमत), because people's income moves closely with it.
- In a boom, demand for luxury goods grows faster than income. In a slowdown these goods suffer first.
- Sellers of necessities gain less in a boom, but they are safer in a recession.

### (b) Tastes and Preferences as determinants of demand (लोकांची आवड बदलली की मागणी बदलते)

#### Meaning

**Tastes and preferences** (काय जास्त आवडते) are people's likes and dislikes. Two people with the same income may buy different things. When a product becomes more popular, its demand curve shifts to the right. When people turn away from it, the curve shifts to the left.

#### What shapes our tastes

1. **Lifestyle and family size.** In the USA, buyers liked big cars in the 1950s and 1960s. From the 1970s many moved to small, fuel-saving cars. So demand for small cars shifted to the right.
2. **Social awareness.** Demand for cigarettes fell as social attitudes changed. In India, the book notes, awareness of noise and air pollution has reduced the demand for firecrackers at Diwali.
3. **Peer groups** (मित्र, सहकारी, शेजारी यांचा गट). Friends, classmates and neighbours influence what we wear, eat and watch.
4. **Advertising.** It is the main tool with which a business can change tastes.

#### Two types of advertising

| Type | What it does | Example |
|---|---|---|
| Informational (माहिती देणारी) | Gives facts such as price, features and place of sale | Newspaper advertisement of a sale |
| Transformational (प्रतिमा तयार करणारी) | Links the product with happy or famous people | Cricketer drinking a cold drink on TV |

*Table: Two types of advertising*

One advertisement seldom changes a person's taste. Repeated advertising can.

#### The difficulty

Tastes are the **hardest determinant to measure**. We cannot easily list everything that shapes them or give them a number. So analysts often use advertising spending as a rough measure.

**Example** *(hypothetical)*. A snack maker in Pune sees that young people ask for healthy food. It starts a jowar snack and explains its benefits in advertisements. Sales rise from 10,000 to 14,000 packets a month at the same price. This rise came from taste, not from a lower price.

### Conclusion

Income decides how much people *can* buy. Taste decides what they *want* to buy. Both shift the demand curve. So a manager must follow income growth and changing tastes, and must adjust the product and advertising in time.

> **मराठीत समजून घ्या:** पगार वाढला की घरात पनीर, चांगले कपडे आणि सहलीचा खर्च वाढतो; पण हलक्या तांदळाची खरेदी कमी होते. हा उत्पन्नाचा परिणाम. दुसरीकडे पगार तोच असला तरी आवड बदलते: आरोग्याचा विचार करून लोक पुन्हा ज्वारी-बाजरी घेऊ लागतात. हा आवडीचा परिणाम. दोन्ही वेळा वस्तूचा भाव बदललेला नसतो, तरी मागणी बदलते; म्हणून पूर्ण रेषाच सरकते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन्ही टिपांना सारखी जागा द्या; एकच आकृती दोन्हींना चालते.
> - (a) मध्ये normal आणि inferior goods, (b) मध्ये informational आणि transformational advertising नक्की लिहा.
> - उत्पन्न किंवा आवड बदलल्यावर "रेषेवर सरकतो" असे लिहू नका; पूर्ण रेषा सरकते.

*📘 Source: Block 2, Unit 4 "Demand Concepts and Analysis" — §4.5, §4.7–4.8; Unit 5 "Demand Elasticity" — §5.7*

## Q4. Describe the estimation of demand using regression analysis. Explain how is regression analysis used for managerial decision-making. (जुन्या विक्रीच्या आकड्यांतून मागणीचे सूत्र काढणे व ते वापरणे) [20 marks]

> **In short:** Regression fits the best line through past data and gives a demand equation. Managers use this equation for pricing, forecasting and advertising decisions.

### Introduction

A manager knows that sales fall when price rises. But he also needs a number: by how much? **Regression analysis** (आकड्यांतून दोन गोष्टींचे सूत्र काढणे) answers this from past data. It finds the relation between two kinds of variables:

- **Dependent variable** (ज्याचे कारण शोधायचे ती गोष्ट): quantity demanded, Q.
- **Independent variables** (बदल घडवणारी कारणे): price, income, competitor's price and advertising.

### Steps in estimating demand (मागणीचे सूत्र काढण्याच्या पायऱ्या)

```mermaid
flowchart LR
    A["Identify variables"] --> B["Collect data"]
    B --> C["Choose the form"]
    C --> D["Estimate by OLS"]
    D --> E["Test the equation"]
    E --> F["Use in decisions"]
```

*Figure: Demand estimation by regression (draw this in the exam)*

1. **Identify the variables.** List everything that may affect demand. For a costly item such as a car, loan interest is also important.
2. **Collect data.** The firm's own price and sales are in its records. Income and population are in government statistics. A rival's advertising budget is secret, so it may have to be left out.
3. **Choose the form of the equation.**
    - *Linear:* Q = a + bP + cA. Here b and c show the change in Q for a one-unit change in price or advertising.
    - *Power:* Q = a·Pᵇ·Aᶜ. Here b and c are directly the elasticities.
4. **Estimate the equation.** The usual method is **ordinary least squares, OLS** (चुकांच्या वर्गांची बेरीज सर्वात कमी असलेली रेषा).
5. **Test the equation.** R² and the t-test are used, as shown below.

For Q = a + bP the formulae are:

**b = Σ(P − P̄)(Q − Q̄) ÷ Σ(P − P̄)²** and **a = Q̄ − bP̄**

### Example

*(Hypothetical)* Six outlets of a dosa chain in Pune charge different prices. Average price P̄ = 85 and average sales Q̄ = 160 plates a day.

| Outlet | P (₹) | Q | P − P̄ | Q − Q̄ | (P − P̄)² | (P − P̄)(Q − Q̄) |
|---|---|---|---|---|---|---|
| 1 | 60 | 195 | −25 | 35 | 625 | −875 |
| 2 | 70 | 185 | −15 | 25 | 225 | −375 |
| 3 | 80 | 175 | −5 | 15 | 25 | −75 |
| 4 | 90 | 150 | 5 | −10 | 25 | −50 |
| 5 | 100 | 140 | 15 | −20 | 225 | −300 |
| 6 | 110 | 115 | 25 | −45 | 625 | −1,125 |
| **Total** | 510 | 960 | 0 | 0 | **1,750** | **−2,800** |

| Step | Substitution | Answer |
|---|---|---|
| 1. Slope b | −2,800 ÷ 1,750 | −1.6 |
| 2. Intercept a | 160 − (−1.6 × 85) | 296 |
| 3. Demand equation | | **Q = 296 − 1.6P** |
| 4. Forecast at ₹95 | 296 − (1.6 × 95) | 144 plates |
| 5. Elasticity at the average | −1.6 × 85 ÷ 160 | −0.85 (inelastic) |

**Final answer:** **Q = 296 − 1.6P**. If the price rises by ₹1, each outlet sells about 1.6 plates less a day.

### The regression line

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Price of a dosa (₹)" [60, 70, 80, 90, 100, 110]
    y-axis "Plates per day" 100 --> 210
    line "Actual sales" [195, 185, 175, 150, 140, 115]
    line "Regression line" [200, 184, 168, 152, 136, 120]
```

*Figure: Actual sales and the regression line; the line passes close to all the points (draw this in the exam)*

### Testing the equation (सूत्रावर किती विश्वास ठेवायचा)

- **R²** (सूत्र किती टक्के बदल समजावते) lies between 0 and 1. In our example R² = 4,480 ÷ 4,600 = 0.974. So price explains about 97% of the variation in sales.
- **t-test** (परिणाम खरा की योगायोग याची चाचणी): t = b ÷ standard error of b. As a rough rule, a value of 2 or more, ignoring the sign, means the result is reliable. Here t is about −12.2, so price really affects sales.
- **Sign:** b should be negative for price. If it is not, the data or the variables may be wrong.

### Use in managerial decision-making (हे सूत्र कोणत्या निर्णयांना उपयोगी)

1. **Pricing.** The equation gives elasticity. In the example demand is inelastic at ₹85, so a small price rise will increase revenue. Near ₹95, elasticity is about 1, so a further rise will not help.
2. **Sales forecasting.** The manager puts a planned price in the equation and gets expected sales. Raw material and staff can then be planned.
3. **Advertising.** Suppose sales S = 100 + 5A, both in ₹ crore (book example). Each ₹1 crore of advertising then adds ₹5 crore of sales. With A = 30, S = 100 + 150 = ₹250 crore.
4. **Knowing the main causes.** The t-test shows which factors really matter. In the book's Big Sky Foods case, sales depend on own price, income and the competitor's price. R² is 0.898.
5. **Cost decisions.** The same method can estimate a cost function. The slope then shows marginal cost.

### Limitations

- The result cannot be better than the data.
- It assumes that the past relation will continue.
- A relation in the figures does not prove that one thing causes the other.
- Tastes and expectations are hard to put into numbers.

### Conclusion

Regression turns past sales figures into a clear demand equation. The equation must be tested before use. After that, it helps the manager to fix prices, forecast sales and plan advertising with facts instead of guesses.

> **मराठीत समजून घ्या:** चहाची टपरी चालवणारा गेल्या काही महिन्यांचे भाव आणि विक्री वहीत लिहून ठेवतो. तो पाहतो की भाव एक रुपयाने वाढवला की रोज साधारण पाच कप कमी जातात. हे नाते आलेखावर बिंदू टाकून आणि त्यांच्या मधून सर्वात जवळची रेषा काढून नेमके सांगता येते. मग नवा भाव ठरवण्याआधीच किती विक्री होईल याचा अंदाज मिळतो. हेच regression.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - प्रश्नाचे दोन भाग आहेत: सूत्र कसे काढायचे आणि ते निर्णयांत कसे वापरायचे. दुसरा भाग विसरू नका.
> - Q = a + bP, OLS, R² आणि t-test ही चारही नावे लिहा.
> - किंमतीचा b उणे (−) आला पाहिजे; चिन्ह चुकले तर पूर्ण अर्थ उलटा होतो.

*📘 Source: Block 2, Unit 6 "Demand Estimation and Forecasting" — §6.2–6.3, §6.7; Block 1, Unit 3 "Basic Concepts and Techniques" — §3.7–3.9*

## Q5. Explain the following in short run using diagrams: (a) TC = TFC + TVC (b) ATC = AFC + AVC (कारखाना तोच असताना एकूण खर्च आणि एका नगाचा खर्च कसा बनतो) [20 marks]

> **In short:** In the short run, total cost is fixed cost plus variable cost. Dividing each part by output gives ATC, AFC and AVC per unit.

### Introduction

The **short run** (कारखान्याचा आकार बदलता येत नाही इतका कमी काळ) is a period in which at least one input is fixed. The plant and machines stay the same. Labour and raw material can be changed. So the firm has two kinds of cost: fixed and variable.

### Data used in both diagrams (एकाच तक्त्यातून दोन्ही आकृत्या)

*Example (hypothetical):* A jaggery unit near Kolhapur has a fixed cost of ₹60,000 a day. Q is the number of batches a day. All figures in the table are in **₹ hundred**, so 600 means ₹60,000.

| Q | TFC | TVC | TC | AFC | AVC | ATC |
|---|---|---|---|---|---|---|
| 0 | 600 | 0 | 600 | – | – | – |
| 2 | 600 | 360 | 960 | 300 | 180 | 480 |
| 4 | 600 | 580 | 1,180 | 150 | 145 | 295 |
| 5 | 600 | 700 | 1,300 | 120 | **140** | 260 |
| 6 | 600 | 840 | 1,440 | 100 | **140** | 240 |
| 8 | 600 | 1,240 | 1,840 | 75 | 155 | **230** |
| 10 | 600 | 1,900 | 2,500 | 60 | 190 | 250 |

*Table: Short-run costs of the jaggery unit; bold figures are the lowest*

### (a) TC = TFC + TVC (एकूण खर्च = न बदलणारा + बदलणारा)

1. **Total fixed cost, TFC** (यंत्रे, जागा यांचा न बदलणारा खर्च). It is the same at every output, even at zero. Examples are rent, insurance and the salary of permanent staff. Its curve is a flat line.
2. **Total variable cost, TVC** (मजुरी, कच्चा माल यांचा बदलणारा खर्च). It is zero at zero output and rises with output. Examples are sugarcane, fuel and daily wages.
3. **Total cost, TC.** It is the sum of the two.

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Output Q (batches)" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "Cost (₹ hundred)" 0 --> 2600
    line "TC" [600, 800, 960, 1080, 1180, 1300, 1440, 1620, 1840, 2120, 2500]
    line "TVC" [0, 200, 360, 480, 580, 700, 840, 1020, 1240, 1520, 1900]
    line "TFC" [600, 600, 600, 600, 600, 600, 600, 600, 600, 600, 600]
```

*Figure 1: TC, TVC and TFC curves (draw this in the exam)*

**How to read Figure 1**

- TFC is flat at 600.
- TVC starts from the origin. At first it rises slowly, because each new worker adds more output. Later it rises fast because of **diminishing returns** (त्याच यंत्रांवर मजूर वाढवत गेले की प्रत्येकाची भर कमी होणे).
- TC has the same shape as TVC. But it starts from 600, not from zero.
- The vertical gap between TC and TVC is the same everywhere. It equals TFC.

*Working at Q = 6:* TC = 600 + 840 = **1,440**, that is ₹1,44,000.

### (b) ATC = AFC + AVC (एका नगाचा पूर्ण खर्च = स्थिर भाग + बदलता भाग)

Divide every part of TC = TFC + TVC by output Q:

**TC ÷ Q = TFC ÷ Q + TVC ÷ Q, so ATC = AFC + AVC**

1. **Average fixed cost, AFC** (एका नगावर पडणारा स्थिर खर्च). The same fixed cost is shared by more units. So AFC falls all the time, but it never becomes zero.
2. **Average variable cost, AVC** (एका नगाची मजुरी आणि कच्चा माल). It first falls and then rises. So it is U-shaped.
3. **Average total cost, ATC** (एका नगाचा संपूर्ण खर्च). It is also U-shaped, and it always lies above AVC.

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Output Q (batches)" [2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "Cost per batch (₹ hundred)" 0 --> 500
    line "ATC" [480, 360, 295, 260, 240, 231.43, 230, 235.56, 250]
    line "AVC" [180, 160, 145, 140, 140, 145.71, 155, 168.89, 190]
    line "AFC" [300, 200, 150, 120, 100, 85.71, 75, 66.67, 60]
    line "MC" [160, 120, 100, 120, 140, 180, 220, 280, 380]
```

*Figure 2: ATC, AVC, AFC and MC curves (draw this in the exam)*

**How to read Figure 2**

- The gap between ATC and AVC is AFC. It becomes smaller as output rises.
- AVC is lowest at 5 to 6 batches. ATC is lowest later, at 8 batches. Between these two points, falling AFC is stronger than rising AVC.
- **Marginal cost, MC** (आणखी एक नग बनवण्याचा जादा खर्च) cuts AVC and ATC at their lowest points. When MC is below the average, the average falls. When MC is above it, the average rises.

*Working at Q = 6:* AFC = 600 ÷ 6 = 100; AVC = 840 ÷ 6 = 140; ATC = 100 + 140 = **240**. *Check:* 1,440 ÷ 6 = 240.

### Why is the ATC curve U-shaped?

At low output, fixed cost per unit is very high. As output rises, it is spread over more units, so ATC falls. After some point the plant becomes crowded. Workers wait for machines, and variable cost per unit rises quickly. Then ATC also rises.

### Comparison of the two relations

| Basis | (a) Total costs | (b) Average costs |
|---|---|---|
| Tells | Cost of the whole output | Cost of one unit |
| Fixed part | Flat line | Falls continuously |
| Variable part | Rises from the origin | U-shaped |
| Gap between the upper two curves | Constant (= TFC) | Narrows (= AFC) |
| Main use | Budget and break-even | Price and best output |

*Table: Total and average cost relations*

### Use for managers

1. The lowest point of ATC shows the best output for the present plant: 8 batches here.
2. A firm should not produce in the short run if the price is below the lowest AVC. It would not recover even its variable cost.
3. Using the plant more fully lowers AFC. So firms try to avoid idle machines.

### Conclusion

TC and ATC tell the same story in two ways. One shows the cost of all units and the other shows the cost of one unit. By separating fixed and variable parts, a manager can plan output and price correctly.

> **मराठीत समजून घ्या:** लग्नाचा हॉल ₹५०,००० ला घेतला आणि प्रत्येक ताट ₹२०० ला पडते. हॉलचे भाडे पाहुणे कितीही आले तरी तेवढेच; जेवणाचा खर्च पाहुण्यांबरोबर वाढतो. दोन्हींची बेरीज म्हणजे एकूण खर्च. पाहुणे १०० असतील तर प्रत्येकावर भाड्याचे ₹५०० पडतात, २५० असतील तर फक्त ₹२००. पण फार गर्दी झाली की जादा वाढपी लागतात आणि ताटाचा खर्च वाढू लागतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन स्वतंत्र आकृत्या काढा: एकूण खर्चाची एक आणि सरासरी खर्चाची दुसरी.
> - TC रेषा TFC च्या उंचीपासून सुरू करा; शून्यापासून सुरू करणे ही नेहमीची चूक आहे.
> - AVC चा तळ आधी आणि ATC चा तळ नंतर येतो; MC दोन्ही तळांतून जाते, हे आकृतीत दिसले पाहिजे.

*📘 Source: Block 3, Unit 8 "Short Run Cost Analysis" — §8.7–8.9*

## Q6. Explain long-run cost functions. (कारखान्याचा आकारही बदलता येतो तेव्हा खर्च कसा वागतो) [20 marks]

> **In short:** In the long run every input can change. The long-run average cost curve shows the lowest cost per unit for each output, using the best plant size.

### Introduction

In the **long run** (कारखाना, यंत्रे, माणसे सगळे बदलता येण्याइतका काळ), a firm can change all its inputs. It can build a bigger plant or move to a smaller one. So there are **no fixed costs** in the long run. A **long-run cost function** shows the lowest cost of producing each level of output when the firm is free to choose its plant.

The long run is a **planning horizon** (पुढची योजना आखण्याचा काळ). A firm plans in the long run, but it always works in the short run with the plant it has.

### Three long-run costs

| Cost | Meaning | Formula |
|---|---|---|
| LTC (सगळी साधने बदलता येताना एकूण खर्च) | Total cost with the best plant | LAC × Q |
| LAC (सर्वात योग्य कारखान्यात एका नगाचा खर्च) | Lowest cost per unit | LTC ÷ Q |
| LMC (सगळे बदलता येताना पुढच्या नगाचा जादा खर्च) | Extra cost of one more unit | ΔLTC ÷ ΔQ |

*Table: Long-run cost concepts*

### How the LAC curve is derived (प्रत्येक उत्पादनाला सर्वात स्वस्त कारखाना निवडणे)

*Example (hypothetical):* A cement company can build a small, medium or large grinding unit. Each has its own **short-run average cost (SAC)** curve. Output is in lakh tonnes a year. Costs are in ₹ hundred a tonne.

| Output Q | SAC small | SAC medium | SAC large | Cheapest plant |
|---|---|---|---|---|
| 3 | **33** | 51 | 105 | Small |
| 4 | **30** | 36 | 78 | Small |
| 5 | 33 | **27** | 57 | Medium |
| 6 | 42 | **24** | 42 | Medium (lowest of all) |
| 7 | 57 | **27** | 33 | Medium |
| 8 | 78 | 36 | **30** | Large |
| 9 | 105 | 51 | **33** | Large |

*Table: The firm picks the plant with the lowest average cost*

1. For each output, the firm chooses the plant with the lowest SAC.
2. These lowest points joined together form the LAC curve.
3. With only three plants, the curve is wavy.
4. With many possible plant sizes, it becomes one smooth curve. It touches each SAC curve at one point.

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Output Q (lakh tonnes a year)" [3, 4, 5, 6, 7, 8, 9]
    y-axis "Average cost (₹ hundred)" 0 --> 110
    line "SAC small" [33, 30, 33, 42, 57, 78, 105]
    line "SAC medium" [51, 36, 27, 24, 27, 36, 51]
    line "SAC large" [105, 78, 57, 42, 33, 30, 33]
    line "LAC" [33, 28, 25, 24, 25, 28, 33]
```

*Figure: The smooth LAC curve touches the SAC curves from below (draw this in the exam)*

So LAC is called the **envelope curve** (सगळ्या कारखान्यांच्या रेषांना खालून कवेत घेणारी रेषा). It is also called the **planning curve**, because it helps to choose the plant size.

At the lowest point of LAC, four costs are equal: **SAC = SMC = LAC = LMC**. Here SMC is short-run marginal cost. In our example this is at 6 lakh tonnes, in the medium plant.

### Why is LAC U-shaped? (आधी खर्च घटतो, मग का वाढतो)

```mermaid
flowchart LR
    A["Economies of scale: LAC falls"] --> B["Optimum plant: LAC lowest"]
    B --> C["Diseconomies: LAC rises"]
```

*Figure: Three stages of the LAC curve (draw this in the exam)*

1. **Economies of scale** (जास्त उत्पादनामुळे प्रति नग खर्च कमी होणे). LAC falls at first. The firm can use specialised workers and better machines. It also buys material in bulk at a discount.
2. **Optimum plant size** (नग सर्वात स्वस्त पडणारा कारखान्याचा आकार). LAC is at its lowest. All savings of size have been used.
3. **Diseconomies of scale** (फार मोठे झाल्याने प्रति नग खर्च वाढणे). LAC rises after this. Control becomes difficult, information moves slowly and decisions are delayed.

Note one difference. The short-run curve is U-shaped because of diminishing returns. The long-run curve is U-shaped because of economies and diseconomies of scale.

### Cost-output elasticity (उत्पादन १% वाढले की एकूण खर्च किती % वाढतो)

**Ec = LMC ÷ LAC**

| Value | Meaning | LAC |
|---|---|---|
| Ec < 1 | Economies of scale | Falling |
| Ec = 1 | Optimum size | Lowest |
| Ec > 1 | Diseconomies of scale | Rising |

Take the smooth curve in the figure: LTC = 60Q − 12Q² + Q³.

- Then LAC = 60 − 12Q + Q² and LMC = 60 − 24Q + 3Q².
- At Q = 4: LAC = 28, LMC = 12, so Ec = 12 ÷ 28 = 0.43. The firm should grow.
- At Q = 6: LAC = 24 and LMC = 24, so Ec = 1. This is the best size.

### Uses for managers

1. **Choosing the plant size.** Suppose the demand is expected to stay at 8 lakh tonnes. The large plant costs 30 and the medium plant 36. So the firm should plan the large plant. It will save ₹600 on each tonne.
2. **Expansion.** If Ec is below 1, growth will reduce the cost per unit.
3. **Pricing.** In the long run, the price must cover LAC. Otherwise the firm must close or change.
4. **Mergers.** If joining two firms lowers LAC, a merger may be useful.

### Conclusion

Long-run cost functions show the cheapest way to produce each output when nothing is fixed. The LAC curve is an envelope of short-run curves. It tells a manager how big the plant should be, and warns that a very large size can also be costly.

> **मराठीत समजून घ्या:** खानावळ सुरू करताना लहान, मध्यम की मोठे स्वयंपाकघर घ्यायचे हे आधी ठरवता येते. रोज ५० ताटे असतील तर लहान स्वयंपाकघर स्वस्त पडते, ३०० ताटांना मोठे. प्रत्येक गरजेला सर्वात स्वस्त पर्याय निवडून जी रेषा मिळते ती LAC. पण एकदा स्वयंपाकघर बांधले की रोजचे काम त्यातच करावे लागते. आणि फार मोठे झाले तर देखरेख अवघड होऊन ताटाचा खर्च पुन्हा वाढतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - तीन SAC रेषा आणि त्यांना खालून स्पर्श करणारी LAC रेषा काढा; envelope curve हे नाव लिहा.
> - "No fixed cost in the long run" हे वाक्य नक्की लिहा.
> - LAC चा U आकार economies व diseconomies of scale मुळे येतो; diminishing returns मुळे नाही.

*📘 Source: Block 3, Unit 9 "Long Run Cost Analysis" — §9.2–9.3*

## Q7. Explain the characteristics of Monopoly. How is equilibrium price and output determined under monopoly in the long run? (एकच विक्रेता असताना किती माल बनतो आणि काय भाव ठरतो) [20 marks]

> **In short:** A monopoly has one seller, no close substitute and blocked entry. In the long run it produces where MR = LMC and can keep extra profit.

### Introduction

**Monopoly** (एकाच विक्रेत्याचा बाजार) is a market in which one firm controls the whole supply of a product, and that product has no close substitute. The firm and the industry are the same. It is the opposite of **perfect competition** (असंख्य विक्रेते, एकसारखा माल).

### Characteristics of monopoly (एकट्या विक्रेत्याचा बाजार कसा ओळखायचा)

1. **Single seller.** Only one firm supplies the product.
2. **No close substitutes** (जवळचा पर्याय नसणे). Buyers cannot easily move to another product.
3. **Entry is blocked or very difficult.** Patents, a government licence, control of a raw material, or the very high cost of starting keep others out.
4. **Downward-sloping demand curve.** The firm faces the demand of the whole market. To sell more, it must cut the price.
5. **Price maker** (स्वतःचा भाव स्वतः ठरवणारा). The firm can fix the price or the output, but not both. If it fixes a high price, buyers decide how much they will take.
6. **MR is below price.** To sell one more unit, the firm must lower the price of all units. So marginal revenue is less than the price.
7. **Extra profit can continue.** New firms cannot enter and take it away.

*Example:* Indian Railways is the only operator of long-distance passenger trains on the national network. Its power is limited, because buses and airlines compete on some routes, and the government controls its fares.

### Long-run equilibrium: the two rules (किती माल आणि काय भाव, दोन पायऱ्या)

A common mistake is to think that a monopolist can charge any price. It charges only the price that gives the highest profit.

```mermaid
flowchart LR
    A["Choose plant size"] --> B["Output where MR = LMC"]
    B --> C["Price from demand curve"]
    C --> D["Check price covers LAC"]
```

*Figure: Steps to long-run equilibrium (draw this in the exam)*

1. **Output rule:** produce where **MR = LMC** (शेवटच्या नगाचा पैसा = त्याचा खर्च), and LMC cuts MR from below.
2. **Price rule:** go up from that output to the demand curve and read the price.

In the long run the firm can change its plant. So it uses the plant that gives the lowest cost for the chosen output. If the price does not cover LAC, it will leave the market.

### Example with figures

*(Hypothetical)* Demand is P = 65 − 5Q. Long-run total cost is LTC = 60Q − 12Q² + Q³. Q is in thousand units and P is in ₹ a unit.

| Step | Working | Answer |
|---|---|---|
| 1. Marginal revenue | TR = 65Q − 5Q² | MR = 65 − 10Q |
| 2. Long-run marginal cost | From LTC | LMC = 60 − 24Q + 3Q² |
| 3. MR = LMC | 3Q² − 14Q − 5 = 0, so (3Q + 1)(Q − 5) = 0 | **Q = 5** (thousand units) |
| 4. Price | 65 − 5 × 5 | **₹40** |
| 5. LAC at Q = 5 | 60 − 60 + 25 | ₹25 |
| 6. Profit | (40 − 25) × 5 thousand | **₹75,000** |

*Check:* at Q = 5, MR = 65 − 50 = 15 and LMC = 60 − 120 + 75 = 15.

```mermaid
%%{init: {"xyChart": {"height": 340}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b,#c792ea"}}}}%%
xychart-beta
    x-axis "Output Q (thousand units)" [1, 2, 3, 4, 5, 6, 7, 8]
    y-axis "₹ per unit" -20 --> 65
    line "AR = demand" [60, 55, 50, 45, 40, 35, 30, 25]
    line "MR" [55, 45, 35, 25, 15, 5, -5, -15]
    line "LMC" [39, 24, 15, 12, 15, 24, 39, 60]
    line "LAC" [49, 40, 33, 28, 25, 24, 25, 28]
```

*Figure: MR meets LMC at Q = 5; the price on the demand curve is ₹40 and LAC is ₹25 (draw this in the exam)*

**Final answer:** Long-run output is **5,000 units**, price is **₹40** and profit is **₹75,000**.

In your diagram, shade the box between ₹40 and ₹25, from 0 to 5 on the Q-axis. This is the **supernormal profit** (सामान्य नफ्यापेक्षा जास्तीचा नफा).

### Features of this equilibrium

1. **Profit stays in the long run.** In perfect competition new firms enter and remove extra profit. In monopoly they cannot enter.
2. **Price is above marginal cost.** Here ₹40 is more than ₹15. In perfect competition, price equals marginal cost.
3. **The plant may not be of the best size.** LAC is lowest at Q = 6, that is ₹24. The monopolist stops at 5, because more output would reduce its profit.
4. **Less output and a higher price.** Buyers get fewer goods and pay more than under competition. This loss to society is called **deadweight loss** (कमी उत्पादनामुळे कोणालाच न मिळणारा फायदा).

### How strong is the monopoly? (मक्तेदाराची ताकद किती)

The **Lerner index** measures monopoly power: **(P − MC) ÷ P = 1 ÷ e**, where e is the price elasticity of demand. In our example it is (40 − 15) ÷ 40 = 0.625. If buyers have few choices, e is small and the power is high. So the government often controls the prices of essential goods and services.

### Conclusion

A monopolist is a price maker, but demand still limits it. It chooses the output where MR = LMC and reads the price from the demand curve. Because entry is blocked, it can earn extra profit even in the long run.

> **मराठीत समजून घ्या:** डोंगरावरच्या गावात एकच किराणा दुकान आहे. दुकानदाराला वाटेल तो भाव लावता येतो का? भाव फार वाढवला तर लोक कमी घेतात किंवा आठवड्याच्या बाजाराची वाट पाहतात. म्हणून तो असा भाव ठेवतो की एकूण नफा सर्वात जास्त राहील. तिथे दुसरे दुकान निघणे अवघड असल्याने त्याचा जादा नफा वर्षानुवर्षे टिकतो. स्पर्धा असती तर हा नफा नव्या दुकानांमुळे संपला असता.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - AR, MR, LMC आणि LAC या चारही रेषा काढा आणि नफ्याची चौकट रंगवा.
> - भाव MR = LMC च्या बिंदूवर वाचू नका; तिथून वर मागणी रेषेपर्यंत जाऊन वाचा. हीच नेहमीची चूक आहे.
> - प्रश्नात "long run" आहे, म्हणून LAC, LMC वापरा आणि नफा का टिकतो ते सांगा.

*📘 Source: Block 4, Unit 11 "Pricing Under Perfect Competition and Pure Monopoly" — §11.5–11.7*

## Q8. Explain third degree price discrimination giving real life examples. (एकच सेवा, पण ग्राहकांच्या गटानुसार वेगळा भाव) [20 marks]

> **In short:** The seller divides buyers into groups and charges each group a different price. The group that reacts less to price pays more.

### Introduction

**Price discrimination** (एकच वस्तू, पण गिऱ्हाइकानुसार वेगळा भाव) means charging different prices for the same product when the cost is not different. It has three forms:

| Degree | Basis of the different price | Example |
|---|---|---|
| First | Each buyer's highest price | Auction of an art object |
| Second | Quantity bought | Electricity slabs |
| **Third** | **Type of buyer** | **Student and adult tickets** |

*Table: Three degrees of price discrimination*

### Meaning of third-degree price discrimination

The firm divides its market into two or more groups. Each group pays a different price. All buyers inside one group pay the same price. It is also called **market segmentation** (गिऱ्हाइकांचे गट पाडून वेगळा भाव लावणे). It is the form we see most often in daily life.

### Conditions needed (हे जमण्यासाठी काय असावे लागते)

1. **Some monopoly power** (भाव ठरवण्याची थोडी तरी ताकद). In perfect competition, buyers would simply go to a cheaper seller.
2. **Groups with different elasticity.** Some buyers must be more sensitive to price than others.
3. **Groups can be identified** at a reasonable cost, for example by an ID card, age or time of travel.
4. **No resale.** A low-price buyer must not be able to sell to a high-price buyer. Such trade is called **arbitrage** (स्वस्तात घेऊन महाग गटाला विकणे).

### How the prices are fixed (कोणत्या गटाला किती भाव)

The firm sells in each group until **MR₁ = MR₂ = MC**. Since MR = P(1 − 1/e), the result is simple:

- High elasticity (भावाला जास्त प्रतिसाद देणारा गट): **low price**.
- Low elasticity (गरज असल्याने भाव पाहत नाही असा गट): **high price**.

**Example** *(hypothetical)*. A Mumbai multiplex sells weekday tickets to adults and students. Extra cost per ticket is ₹20. Q is in tens of tickets.

| Step | Adults | Students |
|---|---|---|
| 1. Demand | P = 100 − Q | P = 60 − Q |
| 2. MR | 100 − 2Q | 60 − 2Q |
| 3. MR = MC = 20 | Q = 40 | Q = 20 |
| 4. Price | 100 − 40 = **₹60** | 60 − 20 = **₹40** |
| 5. Elasticity (P ÷ Q) | 60 ÷ 40 = 1.5 | 40 ÷ 20 = 2.0 |
| 6. Profit (₹) | 40 × 400 tickets = 16,000 | 20 × 200 tickets = 4,000 |

| Policy | Price | Tickets | Profit (₹) |
|---|---|---|---|
| Two prices | ₹60 and ₹40 | 600 | **20,000** |
| One price for all | ₹50 | 600 | 18,000 |

*Table: Two prices earn ₹2,000 more than one price, before fixed cost*

**Final answer:** Adults pay **₹60** and students pay **₹40**. Students get the lower price because their demand is more elastic.

### Real-life examples

```mermaid
flowchart TD
    A["Groups are made by"] --> B["Age or status"]
    A --> C["Purpose of use"]
    A --> D["Time of use"]
    A --> E["Nationality"]
```

*Figure: Ways of dividing the market (draw this in the exam)*

1. **Business and leisure air travellers.** A business traveller must travel, and the employer pays. So demand is inelastic and the fare is high. A student or tourist can change plans, so he gets a cheaper fare if he books early.
2. **Student and senior citizen fares.** Bus companies give concession passes to students. Many airlines have lower fares for senior citizens. Proof of age or an ID card is checked.
3. **Electricity.** Homes usually pay a lower rate than shops. The meter connection shows the type of user.
4. **Delhi Metro (book's example).** A Dwarka–Saket ticket costs ₹45 in the morning rush hour and ₹40 after it. In the rush hour, office-goers must travel, so demand is inelastic. This is also called **peak-load pricing** (गर्दीच्या वेळी जास्त भाव).
5. **Cinema.** Weekday morning shows cost less than weekend evening shows.
6. **Monuments.** At the Taj Mahal, foreign tourists pay a much higher entry fee than Indians. (not in the IGNOU book — addition)

### Dangers for the seller

1. **Arbitrage.** A student may resell a cheap ticket. So sellers check passports at the airport gate and print photos on rail passes.
2. **Entry of a rival.** A new firm may offer one middle price and take away the high-price buyers. So this policy works only where entry is difficult.

### Is it good or bad?

It can help weaker groups. Without it, a student may not be able to afford the ticket at all. It also fills empty seats. But high-price buyers may feel cheated, and part of their benefit goes to the seller.

### Conclusion

Third-degree price discrimination charges different groups different prices for the same service. It works when groups have different elasticity and resale is not possible. The simple rule is: the more sensitive the group, the lower its price.

> **मराठीत समजून घ्या:** एसटीत विद्यार्थ्यांना सवलतीचा पास मिळतो, पण तीच बस, तेच अंतर असूनही नोकरदार पूर्ण भाडे देतो. विद्यार्थ्याला भाडे जास्त झाले तर तो सायकलने जाईल किंवा प्रवास टाळेल; नोकरदाराला कामावर जावेच लागते. म्हणून भावाकडे जास्त पाहणाऱ्या गटाला कमी भाव आणि गरज असलेल्या गटाला जास्त भाव. विद्यार्थ्याने पास दुसऱ्याला विकू नये म्हणून त्यावर फोटो असतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फक्त third degree बद्दल सविस्तर लिहा; पहिल्या दोन प्रकारांना एक छोटा तक्ता पुरे.
> - प्रत्येक उदाहरणात गट कोणते आणि कोणाची मागणी कमी लवचिक ते सांगा; नुसती यादी देऊ नका.
> - नियम उलटा लिहू नका: जास्त elasticity म्हणजे कमी भाव.

*📘 Source: Block 4, Unit 13 "Pricing Strategies" — §13.3–13.4*
