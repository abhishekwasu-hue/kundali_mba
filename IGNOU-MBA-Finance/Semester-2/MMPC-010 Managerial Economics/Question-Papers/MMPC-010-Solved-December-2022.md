# MMPC-010: Managerial Economics — Solved Paper, December 2022

*3 hours · 100 marks · attempt any five of eight questions · all questions carry equal marks (20 each) · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Derivatives and partial derivatives (optimisation) | 3 | Theory with small sums | 2 of 9 |
| Q2 | Regression analysis and its use in decisions | 3, 6 | Theory | 3 of 9 |
| Q3 | Variables in the demand function | 4 | Theory | 5 of 9 |
| Q4 | Production function with one variable input | 7 | Theory with table | 6 of 9 (any production function question) |
| Q5 | Break-even output and chart | 8 | Theory with small sum | 2 of 9 |
| Q6 | Long-run cost functions | 9 | Theory | 5 of 9 (with economies of scale) |
| Q7 | Estimation and functional forms of the cost function | 9 | Theory | 1 of 9 |
| Q8 | Monopoly: characteristics and equilibrium | 11 | Theory with small sum | 2 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे पेपर वाचून पाच प्रश्न निवडा. मग पाच उत्तरे × ३२ मिनिटे = १६० मिनिटे, आणि शेवटी १० मिनिटे आकृत्या व नावे तपासा; एकूण १८० मिनिटे. Q3, Q4 आणि Q6 हे विषय इतर पेपरमध्ये जास्त वेळा आले आहेत, म्हणून ते आधी पाहा. Q5 आणि Q8 मध्ये आकृती व छोटे गणित असल्याने उत्तर नेमके लिहिता येते. Q1 फक्त गणिताची सवय असेल तरच निवडा.

## Q1. Describe derivatives and partial derivatives as optimising techniques used in Managerial Economics. (एका नगाच्या बदलाचा परिणाम मोजून सर्वोत्तम उत्पादन कसे शोधायचे) [20 marks]

> **In short:** A derivative measures the marginal effect of a small change. Setting derivatives equal to zero finds the output that gives maximum profit or minimum cost.

### Introduction

A manager wants the highest profit or the lowest cost. **Optimisation** (उपलब्ध पर्यायांतून सर्वोत्तम निवडणे) means choosing the best among the available options. Every such problem has three parts:

1. **Decision variable:** what the manager can choose, such as output.
2. **Objective function** (जास्तीत जास्त किंवा कमीत कमी करायची गोष्ट): what he wants to maximise or minimise, such as profit.
3. **Feasible set:** the choices that are really possible.

Derivatives are the main tool for solving this problem, because they measure *marginal* change.

### Derivative: meaning and use (आणखी एका नगाने किती फरक पडतो)

The **derivative** (एका नगाच्या बदलाने होणारा बदल) dY/dX is the slope of a function. It shows how much Y changes when X changes by a very small amount. In economics, slope means **marginal** (आणखी एका नगामुळे होणारा बदल).

| Function | Derivative | Meaning |
|---|---|---|
| Revenue R = R(Q) | dR/dQ | Marginal revenue, MR (आणखी एक नग विकल्याने वाढणारे उत्पन्न) |
| Cost C = C(Q) | dC/dQ | Marginal cost, MC (आणखी एक नग बनवण्याचा खर्च) |
| Demand Q = Q(P) | dQ/dP | Change in demand when price changes |

*Table: Derivatives used by a manager*

The most used rules are:

- **Constant rule:** if y = k, then dy/dx = 0.
- **Power rule:** if y = axⁿ, then dy/dx = n·a·xⁿ⁻¹. For example, 3x² becomes 6x.
- **Sum rule:** differentiate each term separately and add.

### Conditions for the best value (सर्वोच्च बिंदू ओळखण्याच्या दोन कसोट्या)

| Condition | Maximum | Minimum |
|---|---|---|
| First order (equilibrium condition) | dy/dx = 0 | dy/dx = 0 |
| Second order (stability condition) | d²y/dx² is negative | d²y/dx² is positive |

*Table: Two tests of optimisation*

When profit is rising, its derivative is positive, so the firm should increase output. When profit is falling, the derivative is negative, so the firm should reduce output. At the top, the derivative is zero. But the first condition alone is not enough. The slope is zero at the top of a hill and also at the bottom of a valley. The **second-order condition** (टेकडीचे टोक की खड्ड्याचा तळ हे सांगणारी कसोटी) tells which one it is.

### Example 1: profit maximisation with a derivative (book)

Demand is P = 45 − 0.5Q and average cost is AC = Q² − 8Q + 57 + 2/Q.

| Step | Working | Result |
|---|---|---|
| 1. TR = P × Q | (45 − 0.5Q) × Q | 45Q − 0.5Q² |
| 2. TC = AC × Q | (Q² − 8Q + 57 + 2/Q) × Q | Q³ − 8Q² + 57Q + 2 |
| 3. Profit = TR − TC | Subtract | −Q³ + 7.5Q² − 12Q − 2 |
| 4. First derivative = 0 | −3Q² + 15Q − 12 = 0 | Q = 1 or Q = 4 |
| 5. Second derivative | −6Q + 15 | +9 at Q = 1; −9 at Q = 4 |
| 6. Decision | Negative means maximum | **Q = 4, price ₹43, profit ₹6** |

```mermaid
%%{init: {"xyChart": {"width": 700, "height": 330}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b"}}}}%%
xychart-beta
    x-axis "Output Q" [0, 1, 2, 3, 4, 5, 6]
    y-axis "Profit (₹)" -20 --> 10
    line [-2, -7.5, -4, 2.5, 6, 0.5, -20]
```

*Figure: The slope of the profit curve is zero at Q = 1 (lowest point) and at Q = 4 (highest point) (draw this in the exam)*

### Partial derivative: meaning and use (अनेक कारणांपैकी एकाचाच परिणाम मोजणे)

Most business results depend on many variables. Demand depends on price, income and advertising together. A **partial derivative** (बाकी सगळे स्थिर ठेवून एकाचाच परिणाम) shows the effect of one variable while all others stay constant. It is written ∂Z/∂x. While finding it, treat the other variables as constants.

*Example (book):* Z = 4x² + 3xy + 5y².

- ∂Z/∂x = 8x + 3y (y is treated as constant).
- ∂Z/∂y = 3x + 10y (x is treated as constant).

**To optimise,** set *all* first partial derivatives equal to zero and solve the equations together.

### Example 2: two products (book)

Profit from products x and y is π = 64x − 2x² + 4xy − 4y² + 32y − 14.

| Step | Working | Result |
|---|---|---|
| 1. ∂π/∂x = 0 | 64 − 4x + 4y = 0 | x = 16 + y |
| 2. ∂π/∂y = 0 | 4x − 8y + 32 = 0 | Put x = 16 + y in it |
| 3. Solve | 96 − 4y = 0 | **y = 24, x = 40** |
| 4. Profit | Put x = 40 and y = 24 in π | **₹1,650** |

### Where managers use these techniques

1. **Best output:** produce where MR = MC.
2. **Lowest average cost:** set the derivative of AC equal to zero.
3. **Product mix:** find the best output of two or more products together.
4. **Limited budget:** the **Lagrange multiplier** method (अट सूत्रातच मिसळून उत्तर काढणे) also uses partial derivatives. It is needed when there is a constraint.

### Conclusion

A derivative gives the marginal effect of one variable, and a partial derivative does the same when there are many variables. Together with the second-order test, they turn the rule "MR = MC" into an exact answer. The answer is only as good as the demand and cost equations used.

> **मराठीत समजून घ्या:** टेकडी चढताना चढ संपून सपाट जागा आली की आपण टोकावर पोचलो असे समजते. नफ्याचेही तसेच असते. उत्पादन वाढवताना नफ्यात होणारा बदल शून्य झाला की थांबायचे. पण खड्ड्याच्या तळालाही जमीन सपाट असते, म्हणून दुसरी कसोटी लावून खात्री करतात. दोन वस्तू बनवणारा कारखाना एका वस्तूचे उत्पादन स्थिर धरून दुसरीचा परिणाम पाहतो; हेच आंशिक अवकलज.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन्ही अटींचा तक्ता काढा: पहिली शून्य, दुसरी ऋण असेल तर कमाल.
> - फक्त Q = 1 किंवा 4 लिहून थांबू नका; दुसऱ्या कसोटीने Q = 4 निवडा.
> - आंशिक अवकलजाचे वेगळे उदाहरण द्या; प्रश्नात दोन्ही तंत्रे विचारली आहेत.

*📘 Source: Block 1, Unit 3 "Basic Concepts and Techniques" — §3.4–3.6*

## Q2. Briefly explain regression analysis. Describe how the regression analysis is used for managerial decisions. (जुन्या आकड्यांतून सूत्र काढून निर्णय कसा घ्यायचा) [20 marks]

> **In short:** Regression analysis uses past data to find an equation linking a result with its causes. Managers use it for forecasting, pricing, advertising and cost decisions.

### Introduction

A manager may know that sales fall when price rises. But he needs to know *how much* they fall. Regression analysis gives this answer in numbers.

### Meaning of regression analysis (आकड्यांतून दोन गोष्टींचे नाते सूत्रात मांडणे)

**Regression analysis** is a statistical method that finds the relation between two kinds of variables:

- **Dependent variable** (ज्याचे कारण शोधायचे तो परिणाम): the result to be explained, such as sales or total cost.
- **Explanatory variable** (परिणाम घडवणारे संभाव्य कारण): the likely cause, such as price, income, advertising or output.

The simple linear equation is **Y = a + bX**.

- **a (intercept)** is the value of Y when X is zero. In a cost equation it is the fixed cost.
- **b (slope)** is the change in Y when X rises by one unit. In a cost equation it is the marginal cost.

With many causes we use multiple regression, for example Q = a + bP + cA, where P is price and A is advertising.

### Steps in regression analysis (सूत्र काढण्याचा क्रम)

```mermaid
flowchart TD
    A["1. Choose variables"] --> B["2. Collect data"]
    B --> C["3. Choose equation form"]
    C --> D["4. Estimate by OLS"]
    D --> E["5. Test the equation"]
    E --> F["6. Use in decisions"]
```

*Figure: Steps in regression analysis (draw this in the exam)*

1. **Choose variables.** Decide which causes may affect the result.
2. **Collect data.** Own price and own sales are easy to get. Rivals' plans are secret.
3. **Choose the form.** A linear form is simple. In the power form, the coefficients directly give elasticities.
4. **Estimate.** **Ordinary least squares** (चुकांच्या वर्गांची बेरीज सर्वात कमी असलेली रेषा काढणे), or OLS, fits the line that is closest to all the points.
5. **Test.** **R²** (सूत्र एकूण बदलापैकी किती भाग समजावते) shows how well the line fits. The **t-test** (परिणाम खरा की योगायोग हे तपासणे) shows whether a coefficient is reliable.
6. **Use.** Put new values in the equation to predict the result.

The formulas are b = Σ(X − X̄)(Y − Ȳ) ÷ Σ(X − X̄)² and a = Ȳ − bX̄.

### Example: a dosa chain in Pune *(hypothetical)*

Six outlets charge different prices. The average price is ₹85 and average sales are 160 plates a day.

| Price P (₹) | 60 | 70 | 80 | 90 | 100 | 110 |
|---|---|---|---|---|---|---|
| Plates sold Q | 195 | 185 | 175 | 150 | 140 | 115 |

| Step | Working | Answer |
|---|---|---|
| Slope b | −2,800 ÷ 1,750 | −1.6 |
| Intercept a | 160 − (−1.6 × 85) | 296 |
| Equation | Q = a + bP | **Q = 296 − 1.6P** |
| Forecast at ₹95 | 296 − 1.6 × 95 | **144 plates a day** |
| Elasticity at average | −1.6 × 85 ÷ 160 | −0.85 (inelastic) |

*Table: Regression result and its reading*

Each ₹1 rise in price cuts sales by about 1.6 plates a day. The negative sign of b agrees with the law of demand, so the result makes economic sense.

### Use of regression in managerial decisions (व्यवस्थापकाला याचा उपयोग कुठे होतो)

1. **Demand forecasting.** Future values of price, income and advertising are put in the equation. The sales figure helps to plan output, stock, staff and finance.
2. **Pricing.** The equation gives price elasticity. If demand is **inelastic** (भाव वाढला तरी खप फारसा न घटणारी), a price rise increases revenue. In the example, a small rise from ₹85 would raise revenue.
3. **Advertising budget.** In the book's equation S = 100 + 5A (₹ crore), each extra ₹1 crore of advertising adds ₹5 crore of sales. The manager can compare this gain with the cost.
4. **Study of rivals.** The coefficient of a rival's price shows how strongly his price change affects our sales.
5. **Cost control.** Past cost and output data give fixed cost and marginal cost. In the book's example, cost = 87.08 + 12.21X. So one more unit costs about ₹12.21.
6. **Output and plant size.** An estimated cost equation shows the output at which average cost is lowest. This helps before building a new plant.

### Cautions

Regression results must be read with care, for these reasons:

- Old data may not fit the future if tastes or technology change.
- A relation in the data does not always prove a cause.
- The data must be correct and enough in number.
- If an important variable is left out, the result can mislead.

### Conclusion

Regression analysis turns past records into a clear equation. It helps managers replace guesswork with measured estimates. But the equation must be tested, and it must be used together with business judgement.

> **मराठीत समजून घ्या:** आइस्क्रीम विकणारा दुकानदार रोजचे तापमान आणि विक्री वहीत लिहितो. काही महिन्यांनी त्याला दिसते की तापमान एक अंशाने वाढले की साधारण दहा कप जास्त खपतात. आता उद्याचे तापमान कळले की किती माल मागवायचा हे तो ठरवू शकतो. प्रतिगमन म्हणजे असेच जुन्या नोंदींमधून नाते शोधणे. फरक एवढाच की तेथे अंदाजाऐवजी गणिताने सूत्र काढतात आणि ते किती विश्वासू आहे हेही तपासतात.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - Y = a + bX लिहून a आणि b चा अर्थ नक्की सांगा.
> - सहा पायऱ्यांची आकृती आणि एक छोटे उदाहरण द्या.
> - "Used for managerial decisions" हा प्रश्नाचा दुसरा भाग आहे. किमान पाच उपयोग लिहा; नुसते सूत्र पुरेसे नाही.

*📘 Source: Block 1, Unit 3 "Basic Concepts and Techniques" — §3.7–3.9; Block 2, Unit 6 "Demand Estimation and Forecasting" — §6.2–6.3*

## Q3. Identify the variables included in demand function and explain its impact on demand. (मागणी कोणत्या गोष्टींवर ठरते आणि प्रत्येकीचा परिणाम काय) [20 marks]

> **In short:** Demand depends on own price, related prices, income, tastes, advertising, credit, interest, expectations and number of buyers. Each one raises or lowers demand in a known direction.

### Introduction

**Demand** (इच्छा, पैसा आणि तयारी यांसह घेतलेले प्रमाण) means the quantity that buyers are willing and able to buy in a given period. Price is not the only cause. A firm must know all the causes before it can plan sales.

### The demand function (मागणी व तिच्या सर्व कारणांचे सूत्र)

A **demand function** lists the variables that affect demand and shows the direction of each effect. The book writes it as:

**Qd = f (Po, Pc, Ps, Yd, T, A, CR, R, E, N, O)**

```mermaid
flowchart TD
    D["Demand for our product"] --> P["Prices: own, related"]
    D --> Y["Disposable income"]
    D --> T["Tastes, advertising"]
    D --> C["Credit, interest rate"]
    D --> E["Expectations"]
    D --> N["Number of buyers"]
    D --> O["Other: season, weather"]
```

*Figure: Variables in the demand function (draw this in the exam)*

### Variables and their impact (प्रत्येक गोष्ट वाढली तर मागणीचे काय होते)

| Variable | If it rises, our demand | Example |
|---|---|---|
| Po: own price (आपल्या वस्तूचा भाव) | Falls | Onions become costly, people buy less |
| Pc: price of complements (सोबत वापरायच्या वस्तूचा भाव) | Falls | Petrol price rises, demand for big cars falls |
| Ps: price of substitutes (जागी चालणाऱ्या वस्तूचा भाव) | Rises | Tea becomes costly, some people buy coffee |
| Yd: disposable income (कर भरून हातात उरणारे उत्पन्न) | Rises for normal goods, falls for inferior goods | Pay rises, more people buy branded clothes |
| T: tastes in favour of the product | Rises | People choose smart TVs over ordinary TVs |
| A: advertising | Rises with own ads, falls with rivals' ads | A cola firm advertises before summer |
| CR: availability of credit (कर्ज किती सहज मिळते) | Rises | Easy EMI sells more refrigerators |
| R: rate of interest (कर्ज किती महाग) | Falls | Costly home loans reduce demand for flats |
| E: expected future price | Rises now | People buy early if a price rise is expected |
| N: number of buyers | Rises | More children, more demand for toys |
| O: other factors | Depends | Umbrellas in the monsoon, ice cream in summer |

*Table: Eleven variables of the demand function*

### Explanation of the main variables

1. **Own price.** Price and quantity move in opposite directions. This is the **law of demand** (भाव वाढला की मागणी घटते, कमी झाला की वाढते). It works through two effects. A lower price makes our money buy more, and buyers also shift from costlier goods.
2. **Prices of related goods.** **Substitutes** are used in place of each other, like tea and coffee. **Complements** are used together, like cars and petrol.
3. **Income.** The book uses disposable income, because tax is paid before people can spend. For **inferior goods** (उत्पन्न वाढले की कमी घेतल्या जाणाऱ्या वस्तू), such as low-quality rice, demand falls when income rises.
4. **Tastes and advertising.** Tastes change slowly. In India, demand for bajra fell as people moved to rice and wheat. Advertising is the firm's main tool to change tastes.
5. **Credit and interest.** These matter most for **consumer durables** (अनेक वर्षे चालणाऱ्या घरगुती वस्तू) such as cars. Car makers now offer their own finance schemes to influence these variables.
6. **Expectations.** If buyers expect a higher price, they buy earlier. The book's example is the rush to buy cigarettes before the Union Budget. Fear of job loss reduces demand.
7. **Number of buyers.** It depends on population, age and place. More old people means more demand for medicines.

### Movement and shift: how the impact looks on the curve (वक्रावर सरकणे की पूर्ण वक्र सरकणे)

| Basis | Change in quantity demanded | Change in demand |
|---|---|---|
| Cause | Own price only | Any other variable |
| On the graph | Movement along the same curve | The whole curve shifts |
| Direction | Down the curve if price falls | Right for increase, left for decrease |

*Table: Two kinds of change in demand*

### Example

A scooter dealer in Satara *(hypothetical)* sells 60 scooters a month at ₹90,000. The price rises to ₹95,000 and sales fall to 54. This is a movement along the curve. Later farm incomes rise, loans become cheaper and Diwali comes. Now he sells 75 scooters at ₹95,000. The whole curve has shifted to the right.

### Use for the manager

Own price, advertising and credit offers are partly in the firm's control. Income, tastes, rivals' prices and population are not. So the manager should *decide* the first group and *forecast* the second group.

### Conclusion

The demand function brings all the causes of demand together in one equation. Own price moves buyers along the curve, while every other variable shifts the curve. A manager who knows the direction and size of each effect can plan price, output and advertising better.

> **मराठीत समजून घ्या:** दुचाकीच्या दुकानाचे उदाहरण घ्या. गाडीचा भाव, पेट्रोलचा दर, बसचे भाडे, लोकांचे पगार, बँकेचा व्याजदर, दसरा-दिवाळीचा मुहूर्त आणि गावातील तरुणांची संख्या, हे सगळे विक्रीवर परिणाम करतात. भाव बदलला तर आपण त्याच मागणी रेषेवर वर-खाली सरकतो. पण पगार किंवा सण अशी दुसरी गोष्ट बदलली तर पूर्ण रेषाच उजवीकडे किंवा डावीकडे सरकते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सुरुवातीला फलन चिन्हांत लिहा: Qd = f (Po, Pc, Ps, Yd, T, A, CR, R, E, N, O).
> - प्रत्येक घटकापुढे परिणामाची दिशा आणि एक भारतीय उदाहरण लिहा.
> - नेहमीची चूक: भावामुळे होणाऱ्या बदलाला "shift" म्हणणे. भावामुळे फक्त वक्रावर हालचाल होते.

*📘 Source: Block 2, Unit 4 "Demand Concepts and Analysis" — §4.2–4.10*

## Q4. Briefly explain production function with one variable input. (यंत्रे तीच ठेवून मजूर वाढवले तर उत्पादन कसे बदलते) [20 marks]

> **In short:** When only labour changes and capital is fixed, output first rises fast, then slowly, and finally falls. The firm should work in Stage II.

### Introduction

A **production function** (दिलेल्या साधनांतून मिळणारे जास्तीत जास्त उत्पादन) shows the maximum output that can be made from given inputs. With one variable input it is a **short-run** function (निदान एक साधन बदलता न येणाऱ्या काळाचे). Machines and building are fixed, and only labour changes. It is written Q = f(L), with K constant.

### Three product concepts (एकूण, प्रति मजूर आणि नव्या मजुराची भर)

1. **Total product (TP)** is the total output of all workers.
2. **Average product (AP)** is output per worker: AP = TP ÷ L.
3. **Marginal product (MP)** (आणखी एका मजुरामुळे वाढलेले उत्पादन) is the output added by one more worker: MP = ΔTP ÷ ΔL.

### Illustration with a table

A chappal workshop in Kolhapur *(hypothetical)* has two stitching machines. The owner adds workers one by one.

| Workers | TP (pairs a day) | MP | AP | Stage |
|---|---|---|---|---|
| 1 | 8 | 8 | 8.00 | I |
| 2 | 22 | 14 | 11.00 | I |
| 3 | 39 | 17 (highest) | 13.00 | I |
| 4 | 52 | 13 | 13.00 (highest) | End of I |
| 5 | 60 | 8 | 12.00 | II |
| 6 | 64 | 4 | 10.67 | II |
| 7 | 64 (highest) | 0 | 9.14 | End of II |
| 8 | 60 | −4 | 7.50 | III |

*Table: TP, MP and AP when only labour changes*

```mermaid
%%{init: {"xyChart": {"width": 700, "height": 330}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b"}}}}%%
xychart-beta
    x-axis "Workers (L)" [1, 2, 3, 4, 5, 6, 7, 8]
    y-axis "Pairs per worker" -5 --> 20
    line [8, 14, 17, 13, 8, 4, 0, -4]
    line [8, 11, 13, 13, 12, 10.67, 9.14, 7.5]
```

*Figure: Blue line = MP, orange line = AP. MP cuts AP at the top of AP, at 4 workers. Draw the TP curve above it, with its peak at 7 workers (draw this in the exam)*

### How TP, MP and AP are related

- MP first rises, because workers can divide the work and use the machines fully. It is highest at the third worker.
- When MP is positive, TP rises. When MP is zero, TP is at its highest. When MP is negative, TP falls.
- When MP is above AP, AP rises. When MP is below AP, AP falls.
- So MP cuts AP at the highest point of AP.

### Law of diminishing marginal returns (प्रत्येक नव्या मजुराची भर कमी कमी होत जाणे)

If we keep adding a variable input to a fixed input, its marginal product must fall after some point. In the table, MP falls after the third worker. The reason is simple. The machines do not increase, so each new worker gets less machine time.

The law has two conditions:

1. Technology does not change.
2. At least one input is fixed. If all inputs change together, we study returns to scale instead.

Farming gives another example. The first dose of fertiliser raises the crop a lot. The next doses add less and less. Too many doses can even harm the crop.

### Three stages of production (मजूर कमी, योग्य आणि जास्त)

| Stage | Range | What happens | Should the firm stop here? |
|---|---|---|---|
| I | Up to the highest AP | MP is above AP, AP rises | No, more workers raise AP |
| II | From the highest AP to MP = 0 | MP is positive but below AP, TP still rises | **Yes** |
| III | After MP = 0 | MP is negative, TP falls | No, there are too many workers |

*Table: Three stages of production*

### How many workers to hire? (मजूर ठेवणे कुठे थांबवायचे)

Inside Stage II, the exact number depends on the wage. The firm compares the wage with the **value of marginal product** (शेवटच्या मजुराने वाढवलेल्या मालाची किंमत): VMP = Price × MP. It stops where **VMP = wage**.

*Example:* The price is ₹50 a pair and the wage is ₹400 a day.

| Worker | MP | VMP = 50 × MP | Decision at a wage of ₹400 |
|---|---|---|---|
| 4th | 13 | ₹650 | Hire |
| 5th | 8 | ₹400 | Hire; VMP = wage |
| 6th | 4 | ₹200 | Do not hire |

So the best number is **5 workers**, which is inside Stage II.

### Importance for managers

- It helps to decide how many workers to use with the present plant.
- It warns against overcrowding of machines or land.
- It explains cost. When MP falls, marginal cost rises, because MC = wage ÷ MP.
- It shows when a bigger plant is needed.

### Conclusion

With one variable input, output cannot grow for ever, because the fixed input becomes a limit. A sensible firm works in Stage II. It hires workers until the value added by the last worker equals the wage.

> **मराठीत समजून घ्या:** एका एकर शेतात भांगलणीसाठी दोन मजूर लावले तर काम पटकन होते. चार लावले तर कामाची वाटणी होऊन आणखी चांगले होते. पण वीस मजूर लावले तर ते एकमेकांना अडथळा करतात. जमीन तेवढीच असते, म्हणून ठरावीक संख्येनंतर प्रत्येक नव्या मजुराची भर कमी होते. त्याची भर त्याच्या मजुरीएवढी झाली की नवीन मजूर ठेवणे थांबवायचे.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - TP, AP, MP चा तक्ता आणि त्याखाली वक्र काढा; तीन टप्प्यांच्या उभ्या रेषा दाखवा.
> - MP हा AP ला त्याच्या सर्वोच्च बिंदूवर छेदतो, हे आकृतीत नीट दिसले पाहिजे.
> - Stage II का योग्य, याचे कारण लिहा. Isoquant येथे लिहू नका; ते दोन बदलत्या साधनांसाठी असते.

*📘 Source: Block 3, Unit 7 "Production Function" — §7.2–7.3*

## Q5. How is Break-even output determined? Explain with the help of break-even chart. (किती नग विकले की ना नफा ना तोटा होतो) [20 marks]

> **In short:** Break-even output is the output where total revenue equals total cost. It is found by dividing fixed cost by price minus average variable cost.

### Introduction

Before starting a business, an owner asks, "How much must I sell so that I do not lose money?" The **break-even point** (ना नफा ना तोटा होणारी विक्रीची पातळी), or BEP, gives the answer. Below it the firm makes a loss. Above it the firm makes a profit. Break-even analysis is a short-run tool, because some cost is fixed. It can be done in two ways: by a formula and by a chart.

### Determining break-even output by formula

We assume that price (P) and average variable cost (AVC) do not change with output.

- **Fixed cost (TFC)** (उत्पादन कमी-जास्त झाले तरी तेवढाच राहणारा खर्च): rent, permanent staff.
- **Variable cost (TVC)** (उत्पादनाबरोबर वाढणारा खर्च): raw material, daily wages.

At break-even: TR = TC, so P × Q = TFC + AVC × Q. Therefore:

**Break-even output = TFC ÷ (P − AVC)**

Here (P − AVC) is the **profit contribution** (एका नगाच्या किमतीतून बदलता खर्च वजा जाता उरणारी रक्कम) per unit. It first pays the fixed cost. After that it becomes profit.

*Book's example:* TFC = ₹500, P = ₹5 and AVC = ₹4. Break-even output = 500 ÷ (5 − 4) = **500 units**. If the firm sells only 200 units, contribution is ₹200 and the loss is ₹300.

The formula shows three things:

- Higher fixed cost raises the break-even output.
- A higher price lowers it.
- Higher variable cost per unit raises it.

### Example: a masala unit in Nashik *(hypothetical)*

Fixed cost is ₹1,20,000 a month. The price is ₹200 a kg and AVC is ₹140 a kg.

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Contribution per kg | P − AVC | 200 − 140 | ₹60 |
| 2. Break-even output | TFC ÷ (P − AVC) | 1,20,000 ÷ 60 | **2,000 kg** |
| 3. Break-even sales | P × break-even output | 200 × 2,000 | **₹4,00,000** |
| 4. Output for a profit of ₹60,000 | (TFC + target profit) ÷ (P − AVC) | 1,80,000 ÷ 60 | 3,000 kg |

### Break-even chart (विक्री व खर्चाच्या रेषा कुठे मिळतात ते चित्र)

A **break-even chart** shows total revenue and total cost at different levels of output on one graph. The table below gives the figures for the masala unit.

| Output (kg) | TR (₹) | TFC (₹) | TC (₹) | Profit or loss (₹) |
|---|---|---|---|---|
| 0 | 0 | 1,20,000 | 1,20,000 | (1,20,000) |
| 1,000 | 2,00,000 | 1,20,000 | 2,60,000 | (60,000) |
| **2,000** | **4,00,000** | 1,20,000 | **4,00,000** | **0 (BEP)** |
| 3,000 | 6,00,000 | 1,20,000 | 5,40,000 | 60,000 |
| 4,000 | 8,00,000 | 1,20,000 | 6,80,000 | 1,20,000 |

*Table: Figures for the chart*

```mermaid
%%{init: {"xyChart": {"width": 700, "height": 330}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b"}}}}%%
xychart-beta
    x-axis "Output (kg)" ["0", "1,000", "2,000 (BEP)", "3,000", "4,000"]
    y-axis "₹ thousand" 0 --> 800
    line [0, 200, 400, 600, 800]
    line [120, 260, 400, 540, 680]
    line [120, 120, 120, 120, 120]
```

*Figure: Break-even chart. Blue = TR, orange = TC, green = TFC. TR and TC cross at 2,000 kg (draw this in the exam)*

**How to draw it:**

1. Show output on the X-axis and rupees on the Y-axis.
2. Draw TFC as a flat line at ₹1,20,000.
3. Draw TC from the same point on the Y-axis. It slopes upward by ₹140 for each kg.
4. Draw TR from the origin. It slopes upward by ₹200 for each kg.
5. Mark the crossing point as BEP. Drop a line to the X-axis to read 2,000 kg.
6. The gap to the left of BEP is the **loss area**. The gap to the right is the **profit area**.

The chart shows the profit or loss at any output. At 3,000 kg, TR is ₹6,00,000 and TC is ₹5,40,000, so the gap of ₹60,000 is profit. As output grows beyond BEP, this gap becomes wider.

### Uses of break-even analysis

- It shows the minimum sales needed to survive.
- It shows the sales needed for a target profit.
- It shows the effect of a change. If the masala price falls to ₹180, contribution becomes ₹40 and BEP rises to 3,000 kg.
- It shows the **margin of safety** (तोटा सुरू होण्याआधी विक्री किती घटू शकते). At 3,000 kg it is 1,000 kg. *(not in the IGNOU book — addition)*

### Limitations

1. It assumes a constant price. In fact, a firm may have to cut its price to sell more.
2. It assumes a constant AVC, but wages and material prices can change.
3. If these figures are hard to predict, the chart can mislead the manager.

### Conclusion

Break-even output is found where TR meets TC, or by the formula TFC ÷ (P − AVC). The chart shows the loss and profit areas at one look. It is a simple planning tool, but its assumptions must be checked before use.

> **मराठीत समजून घ्या:** वडापावच्या गाडीचे महिन्याचे भाडे ठरलेले असते. प्रत्येक वडापावच्या किमतीतून पाव, बटाटा आणि तेल यांचा खर्च वजा केला की काही रुपये उरतात. हे उरलेले रुपये आधी भाडे भरून काढतात. ज्या दिवशी भाडे पूर्ण निघते तोपर्यंतची विक्री म्हणजे ना नफा ना तोटा. त्यानंतरच्या प्रत्येक वडापावाचे उरलेले पैसे हा खरा नफा असतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आकृतीत TR शून्यापासून आणि TC ही TFC च्या उंचीपासून सुरू करा; ही सर्वांत नेहमीची चूक आहे.
> - TR, TC, TFC, BEP, loss area आणि profit area अशी सहा नावे लिहा.
> - सूत्र कसे आले ते दोन ओळींत दाखवा आणि एक छोटे गणित सोडवा.

*📘 Source: Block 3, Unit 8 "Short Run Cost Analysis" — §8.7, §8.10*

## Q6. Explain long-run cost functions. (कारखान्याचा आकारही बदलता येतो तेव्हा खर्च कसा ठरतो) [20 marks]

> **In short:** In the long run every cost is variable. The LAC curve shows the lowest cost per unit at each output when the firm can choose any plant size.

### Introduction

In the **long run** (सगळी साधने बदलता येतील इतका काळ) a firm can change everything, even its plant. So there is **no fixed cost**. The question is not "How much should this plant produce?" but "What size of plant should we build?"

### Three long-run cost concepts

| Cost | Formula | Meaning |
|---|---|---|
| Long-run total cost (LTC) | LAC × Q | Lowest total cost of each output |
| Long-run average cost (LAC) (कारखाना बदलता आला तर नगाचा सर्वात कमी खर्च) | LTC ÷ Q | Lowest cost per unit |
| Long-run marginal cost (LMC) (सगळे बदलता येताना पुढच्या नगाचा जादा खर्च) | ΔLTC ÷ ΔQ | Cost of one more unit |

*Table: Long-run costs*

The long run is a **planning horizon** (पुढची योजना आखण्याचा काळ). The firm *plans* in the long run but *works* in the short run with the plant it has built. So LAC is also called the **planning curve**.

### How the LAC curve is derived (प्रत्येक उत्पादनाला सर्वात स्वस्त कारखाना निवडणे)

Each plant size has its own short-run average cost curve, SAC. For each output, the firm picks the plant with the lowest SAC. The lowest points joined together make the LAC.

*Example (hypothetical):* A cement company can build a small, medium or large unit.

| Output (lakh tonnes) | SAC small | SAC medium | SAC large | LAC (₹ hundred per tonne) | Best plant |
|---|---|---|---|---|---|
| 2 | 42 | 72 | 138 | 42 | Small |
| 4 | 30 | 36 | 78 | 30 | Small |
| 5 | 33 | 27 | 57 | 27 | Medium |
| 6 | 42 | 24 | 42 | **24 (lowest)** | **Medium** |
| 7 | 57 | 27 | 33 | 27 | Medium |
| 8 | 78 | 36 | 30 | 30 | Large |
| 9 | 105 | 51 | 33 | 33 | Large |

*Table: LAC is the lowest SAC at each output*

```mermaid
%%{init: {"xyChart": {"width": 700, "height": 330}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b"}}}}%%
xychart-beta
    x-axis "Output (lakh tonnes)" [2, 3, 4, 5, 6, 7, 8, 9]
    y-axis "Average cost (₹ hundred)" 0 --> 110
    line [42, 33, 30, 33, 42, 57, 78, 105]
    line [72, 51, 36, 27, 24, 27, 36, 51]
    line [138, 105, 78, 57, 42, 33, 30, 33]
```

*Figure: Blue, orange and green lines = SAC of small, medium and large plants. The lowest edge of the three curves is the LAC (draw this in the exam)*

LAC wraps around the SAC curves from below. So it is called the **envelope curve** (सगळ्या कारखान्यांच्या रेषांना खालून कवेत घेणारी रेषा). With only three plants it is wavy. With many plant sizes it becomes a smooth U-shaped curve that touches each SAC at one point.

### Optimum plant size (नग सर्वात स्वस्त पडणारा कारखान्याचा आकार)

LMC cuts LAC at its lowest point. At this one point, **SAC = SMC = LAC = LMC**. This plant is the optimum plant. In the example it is the medium plant at 6 lakh tonnes.

*Planning use:* Suppose the firm now makes Q* at a cost of C₂ per unit, and a better plant would cost only C₁. If demand will last, it should build that plant. Its profit rises by (C₂ − C₁) × Q*.

### Why is LAC U-shaped? (मोठे झाल्याने खर्च आधी घटतो, मग वाढतो)

1. **LAC falls: economies of scale** (जास्त उत्पादनामुळे प्रति नग खर्च कमी होणे). Workers specialise, big machines are fully used, material is bought in bulk, and advertising is spread over more units.
2. **LAC is lowest: optimum size.** All economies have been used.
3. **LAC rises: diseconomies of scale** (फार मोठे झाल्याने प्रति नग खर्च वाढणे). Control becomes difficult, messages travel slowly and workers lose motivation.

The law of diminishing returns does *not* explain this U-shape, because no input is fixed.

**Cost-output elasticity** measures the effect: Ec = LMC ÷ LAC. If Ec is less than 1, there are economies of scale. If Ec is more than 1, there are diseconomies.

In many real studies the LAC is **L-shaped** (आधी घटून मग सपाट होणारी रेषा). V. K. Gupta (1968) studied 29 Indian industries and found an L-shape in 18 of them.

### Uses for managers

A long-run cost study answers investment questions. It helps the firm in these ways:

- To choose the plant size before investing.
- To decide whether to expand or build a second plant.
- To compare the present cost with the best possible cost.

### Conclusion

Long-run cost functions show the cheapest way to make each output when plant size can change. The LAC is the envelope of all SAC curves, and its lowest point gives the optimum plant. So it guides investment decisions, not daily production.

> **मराठीत समजून घ्या:** खानावळ सुरू करताना आपण कागदावर तीन आकार आखतो: दहा, तीस किंवा शंभर माणसांची. रोज किती ग्राहक येणार यावरून कोणती जागा प्रति थाळी सर्वात स्वस्त पडेल ते ठरवतो. एकदा जागा घेतली की मग रोजचे काम त्याच जागेत करावे लागते. जागा थोडी मोठी घेतली तर फायदा होतो, पण फार मोठी झाली की देखरेख अवघड होऊन प्रत्येक थाळीचा खर्च पुन्हा वाढतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - तीन-चार SAC आणि त्यांना खालून स्पर्श करणारी LAC काढा; LMC तिला सर्वात खालच्या बिंदूवर छेदते.
> - दीर्घकाळात स्थिर खर्च नसतो हे पहिल्या ओळीतच लिहा.
> - U आकाराचे कारण economies आणि diseconomies of scale आहे. येथे diminishing returns लिहिणे ही नेहमीची चूक आहे.

*📘 Source: Block 3, Unit 9 "Long Run Cost Analysis" — §9.2–9.3, §9.8*

## Q7. Explain different approaches of estimation of cost function. Discuss the functional forms of cost function. (कंपनीच्या खर्चाचे सूत्र काढण्याच्या तीन पद्धती व तीन रूपे) [20 marks]

> **In short:** A cost function can be estimated by the accounting, engineering or econometric method. Its form may be linear, quadratic or cubic, and each form gives different AC and MC curves.

### Introduction

A **cost function** (खर्च आणि त्याची कारणे जोडणारे सूत्र) shows how cost depends on its causes. The book writes it as C = f (S, O, P, T, E). These are plant size, output, input prices, technology and managerial efficiency. To use it, the firm must *estimate* it from real information.

### Approaches to estimation (सूत्र काढण्याच्या तीन पद्धती)

```mermaid
flowchart TD
    A["Estimation of cost function"] --> B["Accounting: cost records"]
    A --> C["Engineering: input measurement"]
    A --> D["Econometric: regression on data"]
```

*Figure: Three approaches to cost estimation (draw this in the exam)*

**1. Accounting method** (हिशोबाच्या नोंदींवरून खर्च वेगळे काढणे)

- Cost accountants divide total cost into fixed, variable and **semi-variable** cost (थोडा ठरलेला, थोडा वापरानुसार बदलणारा).
- Each part is estimated from records and experience. TC, AC and MC are then found by simple arithmetic.
- *Merit:* it uses records that the firm already has.
- *Limitation:* it needs detailed records over a long period and at many output levels.

**2. Engineering method** (अभियंत्यांच्या मोजमापावरून सर्वात कमी खर्च काढणे)

- Engineers find the least quantity of each input needed for each output.
- Each quantity is multiplied by its price. The total gives the cost.
- It assumes that technology and input prices do not change, so it suits the short run.
- *Merit:* it is useful when past data is poor.
- *Limitation:* it needs expert engineers and careful study of every process.

**3. Econometric method** (जुन्या आकडेवारीवर संख्याशास्त्र वापरून सूत्र काढणे)

- This is the most widely used method. Past cost and output data are fitted by regression.
- **Time-series data** (एकाच कंपनीचे अनेक महिन्यांचे आकडे) of one firm gives a short-run cost function, if its capacity did not change.
- **Cross-section data** (एकाच वेळचे अनेक कंपन्यांचे आकडे) of firms of different sizes gives a long-run cost function.
- *Steps:* identify the causes of cost, choose the functional form and estimate it by regression.

| Basis | Accounting | Engineering | Econometric |
|---|---|---|---|
| Based on | Cost records | Physical input study | Statistical data |
| Best for | One firm | One firm, short run | Industry or national level |
| Main need | Long, detailed records | Engineering knowledge | Good data and correct form |

*Table: Three methods compared*

The three methods are not rivals. They support one another. The choice depends on purpose, time and expense.

### Functional forms of the cost function (सूत्राचे रूप बदलले की वक्राचा आकार बदलतो)

| Form | TC | AC | MC |
|---|---|---|---|
| Linear | a + bQ | a/Q + b | b |
| Quadratic | a + bQ + cQ² | a/Q + b + cQ | b + 2cQ |
| Cubic | a + bQ + cQ² + dQ³ | a/Q + b + cQ + dQ² | b + 2cQ + 3dQ² |

*Table: Three forms of the total cost function; "a" is the fixed cost*

1. **Linear form.** MC is constant. AC keeps falling and comes close to MC. Many real short-run studies found this form.
2. **Quadratic form.** MC rises in a straight line. AC is U-shaped.
3. **Cubic form.** Both AC and MC are U-shaped. TC first rises slowly and then fast. Only this form matches the textbook cost curves fully.

*Example of a cubic form:* C = 1,262 + Q − 0.03Q² + 0.005Q³. At Q = 30, C = 1,262 + 30 − 27 + 135 = **₹1,400**.

### Example: using an estimated function (book)

A chemical firm estimates TC = 1016 − 3.36Q + 0.021Q². The market price is ₹5.50 a unit. Should it build a new plant?

| Step | Working | Answer |
|---|---|---|
| 1. AC | TC ÷ Q | 1016/Q − 3.36 + 0.021Q |
| 2. Lowest AC | −1016/Q² + 0.021 = 0 | Q ≈ 220 |
| 3. AC at 220 | 4.618 − 3.36 + 4.620 | ₹5.88 |
| 4. Decision | ₹5.88 is more than ₹5.50 | **Do not build** |

### Problems in estimation

1. Cost and output figures must belong to the same period.
2. The data must cover a wide range of outputs.
3. Accounting data leaves out **implicit costs** (स्वतःची साधने वापरल्याने गमावलेले उत्पन्न).
4. In a firm with many products, common cost is hard to divide.
5. Old costs must be **deflated** (भाववाढीचा परिणाम काढून टाकणे) before comparison.
6. A wrong functional form gives wrong results.

### Conclusion

Accounting and engineering methods suit a single firm, while the econometric method suits wider studies. The form of the equation decides the shape of the AC and MC curves. A well-estimated function helps in decisions on output, plant size and price.

> **मराठीत समजून घ्या:** लग्नाच्या जेवणाचा खर्च तीन प्रकारे काढता येतो. एक, मागच्या लग्नांच्या वहीवरून. दोन, आचाऱ्याला विचारून: एका ताटाला किती तांदूळ, किती तेल, आणि त्यांचे आजचे दर. तीन, गावातील अनेक लग्नांचे आकडे गोळा करून त्यातून सूत्र बनवून. कंपनीही हिशोबनीस, अभियंता आणि संख्याशास्त्र यांच्या मदतीने याच तीन मार्गांनी खर्चाचे सूत्र काढते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - प्रश्नाचे दोन भाग आहेत: तीन पद्धती आणि तीन रूपे. दोघांना साधारण समान जागा द्या.
> - रूपांच्या तक्त्यात TC, AC आणि MC तिन्ही लिहा.
> - Quadratic मध्ये MC सरळ रेषेत वाढतो आणि cubic मध्ये U आकाराचा असतो; येथे गोंधळ करू नका.

*📘 Source: Block 3, Unit 9 "Long Run Cost Analysis" — §9.6–9.8*

## Q8. Explain the characteristics of monopoly. How is equilibrium output and price determined under monopoly? (एकटाच विक्रेता किती माल बनवतो आणि काय भाव लावतो) [20 marks]

> **In short:** Monopoly means one seller, no close substitute and blocked entry. The monopolist produces where MR equals MC and charges the price shown by the demand curve.

### Introduction

**Monopoly** (एकच विक्रेता, जवळचा पर्याय नाही असा बाजार) is a market in which one firm controls the whole supply of a product. The product has no close substitute. It is the opposite of perfect competition. Railway service in India is a familiar example.

### Characteristics of monopoly (एकट्या विक्रेत्याचा बाजार कसा ओळखायचा)

1. **Single seller.** One firm supplies the whole market. So the firm and the industry are the same. The firm's demand curve is the demand curve of the whole market.
2. **No close substitutes.** The buyer has no similar product to turn to. Both conditions are needed for real power over price.
3. **Barriers to entry** (नवीन कंपनीला येण्यापासून रोखणारे अडथळे). New firms cannot enter easily. The reasons may be a patent, a government licence, control of raw material or very large capital.
4. **Price maker** (स्वतःचा भाव स्वतः ठरवणारा). The firm can raise price by reducing output. But it cannot fix both price and quantity.
5. **Downward-sloping demand curve.** To sell more, the firm must lower its price. So **marginal revenue** (आणखी एक नग विकल्याने वाढणारे उत्पन्न) is always less than price.
6. **Long-run supernormal profit** (सामान्य नफ्यापेक्षा जास्तीचा नफा). Entry is blocked, so rivals cannot take this profit away.

### Equilibrium output and price (नफा सर्वात जास्त कुठे होतो)

A monopolist cannot charge *any* price. A very high price would drive buyers away. It chooses the price that gives the highest profit, in two steps:

```mermaid
flowchart TD
    A["Find Q where MR = MC"] --> B["Go up to demand curve"]
    B --> C["Read price P"]
    C --> D["Compare P with AC"]
    D --> E["Profit = (P − AC) × Q"]
```

*Figure: Steps to find monopoly price and profit*

- **Condition 1:** MR = MC.
- **Condition 2:** MC must cut MR **from below**.

Why does this rule work? If MR is more than MC, one more unit adds to profit, so the firm should produce more. If MR is less than MC, the last unit reduces profit, so the firm should produce less. Profit is highest where the two are equal.

At this output, price is higher than both MR and MC. The price is read from the demand curve, because it shows what buyers will pay for that quantity.

### Example *(hypothetical)*

Demand is P = 100 − 2Q and total cost is TC = 200 + 10Q + Q². Q is in thousand units.

| Step | Working | Answer |
|---|---|---|
| 1. MR | TR = 100Q − 2Q² | MR = 100 − 4Q |
| 2. MC | From TC | MC = 10 + 2Q |
| 3. MR = MC | 100 − 4Q = 10 + 2Q | **Q = 15 thousand** |
| 4. Price | 100 − 2 × 15 | **P = ₹70** |
| 5. TR | 70 × 15 | ₹1,050 thousand |
| 6. TC | 200 + 150 + 225 | ₹575 thousand |
| 7. Profit | 1,050 − 575 | **₹475 thousand (₹4,75,000)** |

```mermaid
%%{init: {"xyChart": {"width": 700, "height": 330}, "themeVariables": {"xyChart": {"plotColorPalette": "#5fa8ff,#ffb454,#7bd88f,#ff6b8b"}}}}%%
xychart-beta
    x-axis "Output (thousand units)" [5, 10, 15, 20, 25]
    y-axis "Price and cost (₹)" 0 --> 100
    line [90, 80, 70, 60, 50]
    line [80, 60, 40, 20, 0]
    line [20, 30, 40, 50, 60]
    line [55, 40, 38.33, 40, 43]
```

*Figure: Blue = demand (AR), orange = MR, green = MC, red = AC. MR = MC at 15; the price ₹70 is read from the demand curve (draw this in the exam)*

The profit is the rectangle between price (₹70) and AC (₹38.33), over 15 thousand units. *Check:* at 14 or 16 thousand units, profit is ₹472 thousand, which is less than ₹475 thousand.

### Short run and long run

- **Short run:** plant size is fixed. The firm may earn a supernormal profit. It can also make a loss if demand is weak. It continues only if price covers AVC.
- **Long run:** the firm can change its plant size. It produces where MR = LMC. Entry barriers protect it, so supernormal profit can continue.

### Monopoly compared with competition

| Basis | Monopoly | Perfect competition (same figures) |
|---|---|---|
| Rule | MR = MC | P = MC |
| Output | 15 thousand | 22.5 thousand |
| Price | ₹70 | ₹55 |

*Table: Monopoly gives less output at a higher price*

**Monopoly power** is measured by the Lerner index (भावातला किती भाग सीमांत खर्चाच्या वर आहे): (P − MC) ÷ P = (70 − 40) ÷ 70 = 0.43. The less elastic the demand, the greater this power. So governments often control the prices of services such as railways and electricity.

### Conclusion

A monopolist is a single seller protected by entry barriers. It finds output where MR = MC and reads the price from the demand curve. Compared with competition, buyers pay more and get less, so such markets often need regulation.

> **मराठीत समजून घ्या:** गावात एकच पिठाची गिरणी आहे. गिरणीवाला दळणाचा दर स्वतः ठरवतो. पण दर खूप वाढवला तर लोक कमी दळण आणतात किंवा शेजारच्या गावी जातात. म्हणून तो असा दर शोधतो ज्यात एकूण नफा सर्वात जास्त होईल. मक्तेदार हवा तो भाव लावू शकतो हा गैरसमज आहे; मागणी त्यालाही मर्यादा घालते. फक्त दुसरा गिरणीवाला येऊ शकत नसल्याने त्याचा जादा नफा टिकतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आकृतीत MR ही रेषा AR च्या खाली काढा. MR = MC वरून उभी रेषा वर नेऊन भाव AR वर वाचा.
> - भाव MR = MC च्या बिंदूवर वाचणे ही नेहमीची चूक आहे.
> - वैशिष्ट्ये आणि समतोल असे दोन्ही भाग लिहा; नफ्याचा चौकोन रेघांनी भरा.

*📘 Source: Block 4, Unit 11 "Pricing Under Perfect Competition and Pure Monopoly" — §11.5–11.7*
