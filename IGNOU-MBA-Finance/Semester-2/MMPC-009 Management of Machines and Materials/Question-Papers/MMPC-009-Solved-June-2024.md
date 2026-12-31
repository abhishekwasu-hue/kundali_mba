# MMPC-009: Management of Machines and Materials — Solved Paper, June 2024

*3 hours · 100 marks · attempt any five of seven questions · all questions carry equal marks (20 each) · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Intermittent flow process and its characteristics | U2 | Theory | 1 of 9 |
| 2 | Batch production: advantages and disadvantages | U6 | Theory | 2 of 9 (mass or batch 7 of 9) |
| 3 | Methods of predicting future capacity | U9 | Theory | 2 of 9 (all capacity topics 6 of 9) |
| 4 | Codification: meaning and objectives | U13 | Theory | 5 of 9 |
| 5 | Waste management and resource management | U14 | Theory | 2 of 9 (all waste topics 6 of 9) |
| 6 | When to use PERT and when CPM | U8 | Theory | 2 of 9 (PERT 4 of 9) |
| 7 (a) | Computerised layout planning | U4 | Short note | 1 of 9 |
| 7 (b) | Time management of the project | U8 | Short note | 2 of 9 |
| 7 (c) | Quality management | U11 | Short note | 1 of 9 |
| 7 (d) | Classification of materials | U13 | Short note | 3 of 9 |
| 7 (e) | Materials management | U1 | Short note | 1 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper, as a long question or a short note.*

> **परीक्षेत लिहिताना:** Q4, Q6 आणि Q2 आधी पाहा; codification, PERT आणि batch production हे विषय अनेक पेपरमध्ये आले आहेत. Q5 मध्ये एक आकृती आणि एक छोटे गणित पुरते. Q6 निवडला तर Q7 (b) सोपे जाते, कारण विषय तोच आहे. वेळ अशी वाटा: पेपर वाचून निवड १० मिनिटे, पाच उत्तरे × ३३ मिनिटे = १६५ मिनिटे, शेवटची तपासणी ५ मिनिटे; एकूण १८० मिनिटे.

## Q1. What do you understand by intermittent flow process? Explain its characteristics also. (माल थांबत-थांबत, वेगवेगळ्या मार्गांनी पुढे जाणारी पद्धत) [20 marks]

> **In short:** In an intermittent process, many products share general machines and follow different routes. It gives flexibility, but also waiting, half-finished stock and difficult planning.

### Introduction

A **process** (कच्च्या मालापासून वस्तू तयार होण्याचा मार्ग) can be organised in different forms. The main forms are project, intermittent and continuous. The right form depends on volume and variety. When variety is large, the intermittent form is used.

### Meaning of intermittent flow process (माल एका यंत्राकडून दुसऱ्याकडे थांबत जातो)

In an **intermittent flow process** (काम थांबत-थांबत पुढे जाणारी पद्धत), each output takes its own route. It uses different inputs, needs different operations and takes a different time. Work is done on a single unit or on a small group, called a batch or lot.

Machines are not placed in one line. **Similar machines are kept together** in departments. An engineering firm has a foundry, machine shop, press shop and paint shop. A job goes only to those departments that it needs. In between, it waits.

```mermaid
flowchart LR
    A["Job arrives"] --> B["Waits in queue"]
    B --> C["Work at department 1"]
    C --> D["Waits again"]
    D --> E["Work at department 2"]
    E --> F["Job finished"]
```

*Figure: Stop-and-go movement of a job (draw this in the exam)*

### Characteristics of the intermittent form (या पद्धतीची चार मुख्य लक्षणे)

**1. Flexibility** (बदल सहज सामावून घेणे). The machines are **general-purpose** (अनेक प्रकारची कामे करणारी) and the staff have many skills. So the same shop can make many products. But there is much movement and going back between departments.

**2. Organised around standard operations.** Each department does one kind of operation. In a bank, the counters are for cash, deposits and loans. Each group becomes expert in its own work. This helps the firm to solve complex jobs.

**3. Material handling and in-process inventory.** Work moves from one department to another. The distance depends on the number of operations and the product mix. Batches wait when the next machine is busy. This waiting material is **work-in-process** (काम सुरू पण पूर्ण न झालेला माल).

**4. Difficult management of resources.** Every order is different. So routing, scheduling and control become elaborate. It is harder still when correct time standards are not available.

### Merits and limits that follow from these characteristics

| Merits | Limits |
|---|---|
| General machines cost less and are easy to resell | Variable cost per unit is high at large volume |
| Machines are well used, as all similar work comes to one place | Planning and tracking of many jobs is hard |
| A breakdown affects one department, not the whole plant | Large half-finished stock takes space and money |
| Work is varied, so workers feel proud of it | Skilled workers cost more |

*Table: Merits and limits of the intermittent form*

In a large shop, **expediters** (अडलेले काम मागे लागून पुढे नेणारे) are employed to push delayed jobs.

### Intermittent and continuous flow compared

| Basis | Intermittent flow | Continuous flow |
|---|---|---|
| Volume and variety | Low volume, high variety | High volume, low variety |
| Machines | General-purpose | Special-purpose |
| Layout | Process (by function) | Product (in one line) |
| Path | Different for each job | Same for all units |
| Stock between machines | High | Low |
| Fixed cost | Low | High |
| Variable cost per unit | High | Low |

*Table: Two forms of flow (draw this in the exam)*

### Where time is lost: a small example

A repair job *(hypothetical)* passes through three departments.

| Department | Waiting (hours) | Work (hours) |
|---|---|---|
| Lathe | 6 | 2 |
| Drill | 8 | 1 |
| Paint | 4 | 3 |
| **Total** | **18** | **6** |

*Table: Waiting and working time of one job*

- Total time in the shop = 18 + 6 = 24 hours
- Share of real work = 6 ÷ 24 × 100 = **25%**

So the job waits for 75% of the time. Better scheduling can save more time than a faster machine.

### How new technology helps (थांबणे कमी करण्याचे नवे मार्ग)

1. **Computerised production and inventory control** links the schedule with material needs.
2. **Computer-aided manufacturing** joins process planning, costing and machine control.
3. **MRP II** (माल, यंत्रे व पैसा एकत्र आखणे) links production with marketing, finance and personnel.
4. **Group technology** (सारख्या भागांचे गट करून उत्पादन) forms families of similar parts. Machines for one family are kept in one cell. So movement, waiting and stock come down.

### Example

A government hospital is a good example from services. One patient goes to the X-ray room and then to the pharmacy. Another goes to the blood laboratory first. The route depends on the need. The hospital can treat many illnesses, but patients wait in queues at each room.

### Conclusion

The intermittent process is the right choice when variety is high and volume is low. Its four characteristics are flexibility, grouping by operations, more handling with half-finished stock, and difficult control. Good scheduling, computers and group technology can reduce its weak points.

> **मराठीत समजून घ्या:** सरकारी दवाखान्यात प्रत्येक रुग्णाचा मार्ग वेगळा असतो. एकाला रक्त तपासणी, दुसऱ्याला क्ष-किरण, तिसऱ्याला फक्त औषध. प्रत्येक खिडकीपाशी थोडे थांबावे लागते. दवाखाना सर्व प्रकारचे आजार पाहू शकतो, हा फायदा; रांगा लागतात, हा तोटा. इंजिनिअरिंग कारखान्यातही कामे अशीच एका विभागातून दुसऱ्या विभागात थांबत जातात. लसीकरण शिबिरात मात्र सगळे एकाच रांगेत पुढे सरकतात; तो सलग प्रवाह.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - चारही characteristics ठळक लिहा: flexibility, standard operations, handling and stock, difficult management.
> - Continuous flow शी तुलनेचा तक्ता दिल्यास अर्थ स्पष्ट होतो; पण तो छोटा ठेवा.
> - नेहमीची चूक: intermittent म्हणजे फक्त batch production असे लिहिणे. Job shop सुद्धा याच प्रकारात येते.

*📘 Source: Block 1, Unit 2 "Product Selection and Process Selection" — §2.7, §2.9*

## Q2. Define batch production. Also, write its advantages and disadvantages. (एका वस्तूचा ठरावीक गट बनवून मग दुसरी वस्तू बनवणे, त्याचे फायदे-तोटे) [20 marks]

> **In short:** Batch production makes one lot of a product, then changes to another on the same machines. It is flexible and needs less investment, but it is slower and harder to plan.

### Introduction

A medicine company makes many tablets, but no single tablet needs a machine for the whole year. So it makes one lot of the first tablet, cleans the machine and then makes the second. This is batch production. It suits products with medium and regular demand.

### Definition (गटागटाने उत्पादन म्हणजे काय)

**Batch production** (एका वस्तूचे ठरावीक नग, मग दुसरी वस्तू) is "the manufacture of a product in small or large batches or lots at intervals by a series of operations, each operation being carried out on the whole batch before any subsequent operation is performed".

Three points in this definition are important:

1. **Batches or lots.** Units are made in groups, not one by one.
2. **At intervals.** The same product is made again only when its stock falls.
3. **Whole batch first.** One operation is finished on all units before the next operation begins.

```mermaid
flowchart LR
    A["Set up"] --> B["Whole batch: cutting"]
    B --> C["Whole batch: drilling"]
    C --> D["Whole batch: painting"]
    D --> E["Finished stock"]
```

*Figure: Every operation is done on the whole batch (draw this in the exam)*

### Position between mass and job production (तीन पद्धतींच्या मधली जागा)

| Basis | Job | Batch | Mass |
|---|---|---|---|
| Volume | One or few | Medium | Very high |
| Variety | Very high | Medium | Very low |
| Demand | Not known before | Regular, below production rate | Large and steady |
| Machines | General-purpose | Mostly general-purpose (अनेक कामे करणारी) | Special-purpose |
| Main planning question | Which job first? | How big a batch? | How to balance the line? |

*Table: Batch production compared with job and mass production (draw this in the exam)*

**When it is used:** the machine makes the product faster than customers buy it. So after one batch, the machine is free for other products. Drugs, garments, printed books, motors and machine tools are examples.

### Advantages of batch production

1. **Better use of machines.** Many products share the same machines. So fewer machines are needed and they stay busy.
2. **High flexibility.** Machines and workers can be moved easily from one product to another. The firm can serve many customers.
3. **Lower investment.** General-purpose machines cost less than special machines made for one product.
4. **More job satisfaction.** Operators do different jobs, so the work is less boring than on a line.
5. **Specialised supervision.** Each department has one type of machine. So its supervisor becomes an expert in that work.

### Disadvantages of batch production

1. **Costly material handling.** Batches travel long and irregular routes between departments.
2. **Complex planning and control.** Many products, routes and set-ups must be coordinated every day.
3. **Longer production time.** A batch waits in a queue at each machine. It also waits until the whole batch is finished.
4. **Large in-process inventory** (अर्धवट तयार माल). Half-finished goods collect between departments.
5. **Space and capital are tied up.** This half-finished stock needs floor space and blocks money.
6. **Higher skill needed.** Operators must handle different jobs and frequent set-ups, so they must be better trained.

### Choosing the batch size (एकदा किती नग बनवायचे)

The main question is how big a batch should be. A big batch saves **set-up cost** (नवी तुकडी सुरू करण्याच्या तयारीचा खर्च), but it raises **carrying cost** (माल साठवून ठेवण्याचा खर्च). The **economic batch quantity (EBQ)** (एकूण खर्च सर्वात कमी ठेवणारी तुकडी) makes the total of the two lowest.

> **EBQ = √[ 2AD ÷ { h × (1 − D/P) } ]**

*Example (from the book):* demand D = 6,000 units a year, production rate P = 18,000 units a year, set-up cost A = ₹2,000 per batch, carrying cost h = ₹100 per unit per year.

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1 | 1 − D/P | 1 − 6,000/18,000 | 0.6667 |
| 2 | 2AD | 2 × 2,000 × 6,000 | 2,40,00,000 |
| 3 | EBQ | √(2,40,00,000 ÷ 66.67) | **600 units** |
| 4 | Batches a year = D ÷ EBQ | 6,000 ÷ 600 | **10 batches** |

*Table: Finding the economic batch quantity*

**Meaning of the answer:** the firm should make 600 units at a time, ten times a year. Smaller batches raise set-up cost. Bigger batches raise carrying cost.

### How long does one batch run? (गणिताचा पुढचा भाग)

Take 300 working days a year.

- Daily production = 18,000 ÷ 300 = 60 units
- Daily demand = 6,000 ÷ 300 = 20 units
- Production run = 600 ÷ 60 = 10 days
- One full cycle = 600 ÷ 20 = 30 days

So the machine works on this product for 10 days. For the other 30 − 10 = **20 days** it is free for other products. This is exactly why batch production uses machines well.

### Ways to reduce the disadvantages

| Problem | Remedy |
|---|---|
| Long and costly set-up | Keep tools ready before the machine stops |
| Long movement | Group technology (सारख्या भागांचे गट करून उत्पादन) and cells |
| Waiting between departments | Better scheduling and progress checks |

*Table: Problems and remedies*

### Example

A bakery *(hypothetical)* makes bread at night, buns in the morning and biscuits in the afternoon in the same oven. It serves three types of customers with one oven. But the oven temperature must be changed three times a day, and the biscuits wait on trays until the oven is free.

### Conclusion

Batch production means making a product in lots at intervals. It gives good use of machines, flexibility and low investment. Its limits are movement, waiting, half-finished stock and complex planning. The correct batch size is the key to its success.

> **मराठीत समजून घ्या:** दिवाळीत घरी आधी सगळ्या करंज्या लाटतात, मग सगळ्या भरतात आणि शेवटी सगळ्या तळतात. त्यानंतर त्याच कढईत चकल्या. हेच गटागटाने उत्पादन. एका कढईत अनेक पदार्थ होतात, हा फायदा. पण लाटलेल्या करंज्या तळण्याची वाट पाहत थांबतात आणि तेल पुन्हा तयार करावे लागते, हा तोटा. एका वेळी किती करायच्या हे नीट ठरवले तर वेळ आणि सरपण दोन्ही वाचते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - व्याख्येत "whole batch before any subsequent operation" हे शब्द नक्की लिहा.
> - पाच फायदे आणि सहा तोटे, प्रत्येकी एका ओळीच्या कारणासह द्या; EBQ चे गणित शेवटी जोडा.
> - नेहमीची चूक: EBQ च्या सूत्रात (1 − D/P) विसरणे. ते विसरल्यास उत्तर ६०० ऐवजी सुमारे ४९० येते.

*📘 Source: Block 2, Unit 6 "Planning and Control for Batch Production" — §6.1–6.3; Block 1, Unit 1 — §1.5*

## Q3. "Long-term and medium-term forecast of the demand of an output are made by using various casual forecasting methods." Explain the various methods for predicting future capacity requirements. (पुढे किती मागणी येईल आणि किती क्षमता लागेल याचा अंदाज) [20 marks]

> **In short:** For stable products, use causal methods, experts, surveys or a similar older product. For new products, prepare three forecasts: high, expected and low.

*The paper prints "casual". The correct word is "causal", which means based on causes.*

### Introduction

A new plant takes years to build. So a firm must know today how much people will buy after five or ten years. If the forecast is too low, sales are lost. If it is too high, costly machines stand idle. Forecasting is therefore the first step of capacity planning.

### Meaning of the statement (मागणीचे कारण शोधून अंदाज करणे)

**Capacity** (ठरावीक काळात होऊ शकणारे जास्तीत जास्त उत्पादन) must match future demand. A **causal method** (मागणी कशामुळे बदलते ते शोधून केलेला अंदाज) does not simply extend past sales. It finds the causes of demand. For example, tyre demand rises because the number of vehicles rises.

The right method depends on the product:

```mermaid
flowchart TD
    F["Predicting future capacity"] --> A["Mature, stable product"]
    F --> B["New or uncertain product"]
    A --> C["Five forecasting methods"]
    B --> D["High, expected, low forecasts"]
```

*Figure: Which approach for which product (draw this in the exam)*

### A. Methods for mature products with stable demand (मागणी सावकाश वाढणारी उत्पादने)

Steel, cement, sugar, salt and electricity are examples. Their demand grows smoothly, so it can be predicted well.

**1. Regression analysis** (मागणी आणि तिची कारणे यांचे सूत्र). An equation links demand with the factors that cause it. Furniture demand depends on new houses, marriages and income. It needs good past data and time, because many possible causes must be tested.

*Example (hypothetical):* past data for a battery maker give this equation:

> **Yearly demand = 5,000 + 0.10 × number of vehicles sold**

If 8,00,000 vehicles will be sold, demand = 5,000 + 0.10 × 8,00,000 = 5,000 + 80,000 = **85,000 batteries**.

**2. Econometric forecasting** (अनेक समीकरणे एकत्र सोडवून अंदाज). This uses several equations together. Demand depends on national income, price and advertising. Price depends on cost and profit. Cost depends on the production level. All are solved together. It is powerful, but it needs much data, time and money.

**3. Delphi method** (तज्ज्ञांची न भेटवता लेखी मते घेऊन एकमत काढणे). A panel of experts gives written forecasts. The experts do not meet, so no strong person can influence the others. A coordinator sends back a summary, and the experts revise their views. Usually three to four rounds bring **consensus** (सगळ्यांना पटलेले एक मत). It was developed at the RAND Corporation, USA.

**4. Market survey** (ग्राहक व विक्रेत्यांना विचारून मागणी जाणणे). Customers, dealers and traders are asked questions. What makes them buy? Which features do they want? What will happen if the price changes? The answers are useful for long-term plans.

**5. Historical analogy and life-cycle analysis** (जुन्या सारख्या वस्तूच्या प्रवासावरून अंदाज). A new product often follows the path of a similar older product. Demand for colour television was compared with that for black-and-white television. In the same way, CFL lamps were compared with ordinary bulbs.

### The five methods compared

| Method | Based on | Best for | Main limit |
|---|---|---|---|
| Regression | Past data and causes | Cement, tyres, furniture | Needs good data |
| Econometric | Many equations together | Large, long-term decisions | Costly and slow |
| Delphi | Expert opinion | Uncertain future, little data | Takes several rounds |
| Market survey | Customers' answers | Consumer products | People may change their minds |
| Historical analogy | A similar older product | Product replacing an old one | The two may not behave alike |

*Table: Choosing a forecasting method (draw this in the exam)*

Regression and econometric methods are causal in the strict sense. The other three are based on opinion, survey and comparison.

### B. New outputs with uncertain demand (नेमका अंदाज न येणारी उत्पादने)

For a new product, one single forecast is dangerous. At least three are prepared:

1. **Optimistic:** demand grows fast; capacity must be added at once.
2. **Expected:** the middle case.
3. **Pessimistic:** demand grows slowly; capacity can be added later.

*Example (hypothetical):* a firm plans electric cycles.

| Forecast | Demand (units) | Chance | Demand × chance |
|---|---|---|---|
| Optimistic | 20,000 | 0.3 | 6,000 |
| Expected | 12,000 | 0.5 | 6,000 |
| Pessimistic | 5,000 | 0.2 | 1,000 |
| **Weighted demand** | | **1.0** | **13,000** |

*Table: Three forecasts joined into one figure*

### From demand to capacity (मागणीवरून यंत्रांची संख्या)

If one machine makes 2,500 units a year, machines needed = 13,000 ÷ 2,500 = 5.2, so **6 machines**. If the firm has 4 now, it must add 6 − 4 = **2 machines**.

When a firm has many products, demand is forecast for each. The needs are then added to get the total capacity.

### Conclusion

Future capacity depends on future demand. Stable products can be forecast by regression, econometric models, Delphi, surveys and analogy. New products need three forecasts. A careful firm uses more than one method and revises its forecast regularly.

> **मराठीत समजून घ्या:** गावात नवीन वसाहत होणार असे कळले की किराणा दुकानदार अंदाज करतो: घरे वाढली की साखर-तेल जास्त लागेल. हे कारणावरून काढलेले अनुमान. तो जुन्या दुकानदारांना विचारतो, लोकांशी बोलतो आणि शेजारच्या गावात अशी वसाहत झाली तेव्हा काय झाले ते पाहतो. नवी वस्तू विकायची असेल तर मात्र "खूप चालली, साधारण चालली, नाही चालली" असे तीन अंदाज करून मगच माल भरतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - पाच पद्धतींची नावे आधी लिहा; प्रत्येकीत अर्थ, एक उदाहरण आणि एक मर्यादा द्या.
> - नव्या उत्पादनासाठी तीन अंदाज (optimistic, expected, pessimistic) हा भाग अनेक जण विसरतात.
> - नेहमीची चूक: "casual" हाच शब्द उत्तरात वापरणे. "Causal" लिहा आणि त्याचा अर्थ सांगा.

*📘 Source: Block 3, Unit 9 "Capacity Planning" — §9.3–9.4*

## Q4. What do you understand by the term codification? Explain the various objectives of a codification system. (प्रत्येक वस्तूला एकच छोटा क्रमांक देणे आणि त्यातून काय साधते) [20 marks]

> **In short:** Codification gives every item one short code that shows its group, type and size. It prevents confusion and duplicate buying, and it makes storing, accounts and computer work easy.

### Introduction

A factory may keep thousands of items. One person writes "HB pencil", another writes "black pencil". The store thinks they are two different things and buys both. Codification removes this confusion, because every item has only one number.

### Meaning of codification (लांब वर्णनाऐवजी छोटा क्रमांक)

**Codification** (प्रत्येक वस्तूला एकच छोटा क्रमांक देणे) is the process of representing each item by a group of numbers and letters. The code shows the group, sub-group, type and dimensions of the item. It must identify the item **accurately, uniquely and adequately**.

The postal PIN code is a good comparison. Six digits identify a delivery area without a long description. A material code usually has 8 to 13 digits.

Codification comes after classification:

```mermaid
flowchart LR
    A["Classification: make groups"] --> B["Codification: give numbers"]
    B --> C["Standardisation: fix sizes"]
    C --> D["Variety reduction"]
```

*Figure: Place of codification in material control (draw this in the exam)*

### How a code is read (क्रमांकातील प्रत्येक अंक काय सांगतो)

The book gives the code **07.39.1236** for a black HB writing pencil.

| Digits | What they show |
|---|---|
| 07 | Stationery group |
| 3 | Pencil |
| 9 | Lead pencil |
| 1 | Black |
| 2 | HB quality |
| 3 | For writing |
| 6 | Price range ₹3.00–3.50 |

*Table: Reading the code 07.39.1236 of a black HB pencil (draw this in the exam)*

### Objectives of a codification system (क्रमांक पद्धतीचे सात उद्देश)

1. **Accurate and logical identification.** Each item gets its own code. The code shows size, quality, use and price range. So two items with the same common name are not confused.
2. **Prevention of duplication.** Similar items stay together under one group code. Each item has one code and one bin. So the same item is not ordered twice, and stock does not pile up.
3. **Standardisation and variety reduction** (अनावश्यक प्रकार कमी करणे). The store can see the whole range together. It can remove varieties that another item can replace. This cuts investment and carrying cost.
4. **Efficient purchasing.** Requisitions and orders become short and clear. The supplier understands the need quickly. Orders can be combined to get a bulk discount.
5. **Efficient recording and accounting.** Stock records have fewer mistakes. Pricing and valuation become reliable.
6. **Easy locating, indexing and inspection.** Items arranged by code are easy to find and check.
7. **Easy computerisation.** A computer handles a short code much better than a long description.

### Before and after codification

| Situation | Without a code | With a code |
|---|---|---|
| Asking for an item | Long description, many names | One short number |
| Buying | Same item may be bought twice | Duplicate is seen at once |
| Finding in the store | Depends on one person's memory | Bin is found by number |
| Stock records | Mistakes in names | Clear entries |
| Computer use | Difficult | Easy |

*Table: What changes after codification*

### Features needed to reach these objectives (चांगला क्रमांक कसा असावा)

A code meets the objectives only if it is well designed:

1. **Brief.** As few digits as possible.
2. **Logical.** The digits follow an order that users understand.
3. **Flexible** (नव्या वस्तूंसाठी जागा असणारा). New items fit in without changing old codes.
4. **Unique.** One code for one item only.
5. **Clear symbols.** Letters that look like digits, such as O and 0, or I and 1, are avoided.
6. **Equal length.** Write 001 to 199, not 1 to 199.
7. **Enough capacity.** There must be numbers left for future items.

The capacity of a code is found by **C = S^p**. S is the number of symbols and p is the number of places. A 3-digit number code gives 10 × 10 × 10 = **1,000 codes**. If a store has 4,000 items, three digits are not enough. Four digits give 10,000 codes.

### Systems of codification (क्रमांक देण्याच्या दोन प्रसिद्ध पद्धती)

| Basis | Brisch system | Kodak system |
|---|---|---|
| Digits | Usually seven, in three blocks | Ten |
| First grouping | Type of material | Source of supply |
| Way of writing | Blocks separated by a point | Ten-digit number |

*Table: Two known systems*

Colours are also used as codes. Pipes and electric wires are painted in fixed colours, so workers know at once what is inside.

### Example

A cycle factory *(hypothetical)* had three names for one bolt: "small bolt", "6 mm bolt" and "seat bolt". Three departments kept 500, 400 and 300 pieces under these names. After coding, the store saw that all were the same item. The total stock was 500 + 400 + 300 = 1,200 pieces, but 700 were enough for all.

- Extra stock = 1,200 − 700 = 500 pieces
- At ₹4 each, money released = 500 × 4 = **₹2,000**

This is a small saving for one bolt. For thousands of items, it becomes very large. It shows the second and third objectives: no duplication and less variety.

### Conclusion

Codification gives every item one short and unique identity. Its main objectives are correct identification, no duplication, less variety, better purchasing, reliable records, easy locating and computer use. A brief, logical and flexible code is needed to achieve them.

> **मराठीत समजून घ्या:** शाळेत एकाच वर्गात तीन "सचिन पाटील" असतील तर हजेरी घेताना गोंधळ होतो. हजेरी क्रमांक दिला की गोंधळ संपतो. कारखान्यातही एकाच बोल्टला तीन विभाग तीन नावे देतात आणि तोच माल तीनदा विकत घेतात. प्रत्येक वस्तूला एकच क्रमांक दिला की ती पटकन सापडते, दुहेरी खरेदी थांबते आणि संगणकावर नोंद सोपी होते. पिन कोडही याच कल्पनेवर चालतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - 07.39.1236 हा पेन्सिलचा क्रमांक अंकाअंकाने फोडून दाखवा; अर्थ लगेच स्पष्ट होतो.
> - प्रश्नाचा मुख्य भाग objectives आहे; सातही उद्देश कारणासह लिहा. Systems फक्त थोडक्यात द्या.
> - नेहमीची चूक: classification आणि codification एकच समजणे. आधी गट, मग क्रमांक.

*📘 Source: Block 4, Unit 13 "Standardisation, Codification and Variety Reduction" — §13.3*

## Q5. Discuss the complementary relationship of waste management and resource management. (साधनांचा जास्त उपयोग आणि कमी वाया घालवणे, या एकाच ध्येयाच्या दोन बाजू) [20 marks]

> **In short:** Resource management tries to use inputs fully. Waste management tries to lose as little as possible. Both have the same goal, so each one supports the other.

### Introduction

Every factory takes in material, energy, labour, machine time and money. Some of it becomes useful output. The rest is lost. A manager can look at this from two sides: how to use more, or how to lose less. These two sides are resource management and waste management.

### Why waste is always present (थोडे तरी वाया जाणारच)

An ideal system would turn every input into useful output. The laws of nature do not allow this. No machine gives 100% use of energy or material. So **some waste is inevitable** (टाळता येत नाही). The aim is to make it as small as possible.

> **Input = Useful output + Waste**

### Meaning of the two terms

- **Resource management** (साधनांचा जास्तीत जास्त उपयोग करणे) aims to maximise the use of resources.
- **Waste management** (कमीत कमी वाया जाईल असे पाहणे) aims to minimise the loss of resources. Its five elements are generation, reduction, collection, recycling and disposal.

```mermaid
flowchart TD
    G["Common goal: optimal use"] --> R["Resource management"]
    G --> W["Waste management"]
    R --> A["Maximise useful output"]
    W --> B["Minimise waste"]
```

*Figure: Two ways to one goal (draw this in the exam)*

### Comparison (एकच ध्येय, दोन दिशा)

| Point | Resource management | Waste management |
|---|---|---|
| Main question | How do we use more? | How do we lose less? |
| Looks at | Useful output | Unwanted output |
| Measured by | Productivity | Wastivity |
| Typical tools | Scheduling, inventory control, work study | Finding causes, reduction, recycling |
| Common goal | Best use of resources | Best use of resources |

*Table: Resource management and waste management*

### How the two complement each other (दोन्ही एकमेकांना कशी पूरक आहेत)

1. **Same goal, opposite sides.** The book uses the words **primal and dual** (एकाच प्रश्नाची मूळ बाजू आणि तिची उलट बाजू). One maximises use; the other minimises waste. Solving one helps to solve the other.
2. **Cause and effect.** Less waste is the cause; higher productivity is the effect. If waste falls, productivity rises without extra input.
3. **Different information.** Productivity tells how much output we got. It does not tell where the input was lost. Waste study shows the exact stage and cause.
4. **Each is stronger in some situations.** For planning machines and people, resource management works better. For scrap, leaks and pollution, waste management gives more.
5. **Waste becomes a resource.** Recycling sends waste back as input. So the need for new material falls.
6. **Each needs the other.** Saving only one resource can waste another. For example, a slow cutting method may save steel but use far more electricity. Resource management checks the total effect.

### Proof with wastivity and productivity (आकड्यांतून हा संबंध)

**Wastivity** (वापरलेल्यापैकी किती भाग वाया गेला) is waste divided by input.

- Productivity = useful output ÷ input
- Wastivity = waste ÷ input
- So **Productivity + Wastivity = 1**

*Example (hypothetical):* a furniture unit uses 2,000 kg of wood a month and wastes 400 kg. Useful output is 1,600 kg. Later, better cutting reduces waste to 300 kg.

| Measure | Before | After |
|---|---|---|
| Useful output | 2,000 − 400 = 1,600 kg | 2,000 − 300 = 1,700 kg |
| Wastivity | 400 ÷ 2,000 = 0.20 | 300 ÷ 2,000 = 0.15 |
| Productivity | 1,600 ÷ 2,000 = 0.80 | 1,700 ÷ 2,000 = 0.85 |
| Sum | 0.20 + 0.80 = 1 | 0.15 + 0.85 = 1 |

*Table: When wastivity falls, productivity rises (draw this in the exam)*

**Final answer:** wastivity fell by 5 percentage points and productivity rose by the same 5 points.

If 100 kg of the remaining waste is reused as small blocks inside the unit, net waste = 300 − 100 = 200 kg. **Net wastivity** (पुन्हा वापर वजा करून उरलेला अपव्यय) = 200 ÷ 2,000 = 0.10.

### Example from Indian industry

Sugar mills show both sides clearly. Resource management tries to get the most sugar from each tonne of cane. Waste management takes the leftover **bagasse** (ऊस पिळल्यावर उरणारा चोथा) and burns it to make steam and power. So the waste of one process becomes the fuel of another. The mill then needs less outside fuel.

### What a manager should do

1. Set targets for both output and waste.
2. Measure waste at every stage, not only at the end.
3. Remove the cause of the biggest waste first.
4. Reuse or sell what still remains.

**Zero waste** (कमीत कमी वाया आणि उरलेल्याचा पूर्ण उपयोग) is the goal. It does not mean that nothing is wasted. It means the least possible waste, with full use of what remains.

### Conclusion

Resource management and waste management are two faces of one coin. One increases useful output, and the other reduces loss. They are complementary, not competing. A firm that uses both saves material, money and the environment.

> **मराठीत समजून घ्या:** शेतकरी पाण्याचा दोन प्रकारे विचार करतो. एक, प्रत्येक थेंब पिकाला कसा मिळेल; म्हणून ठिबक सिंचन. दुसरा, पाणी कुठे गळते आणि कुठे वाहून जाते; म्हणून गळकी नळी दुरुस्त. दोन्हींचा शेवट एकच: कमी पाण्यात जास्त पीक. कारखान्यातही तसेच. साधनांचा उपयोग वाढवणे आणि अपव्यय कमी करणे ही दोन वेगळी कामे नसून एकाच नाण्याच्या दोन बाजू आहेत.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - "Primal and dual" हे शब्द आणि Input = Output + Waste हे समीकरण नक्की लिहा.
> - Productivity + Wastivity = 1 हे छोट्या गणिताने सिद्ध करा; संबंध लगेच दिसतो.
> - नेहमीची चूक: फक्त कचरा गोळा करण्याच्या पद्धती लिहिणे. प्रश्न दोन्हींच्या संबंधाबद्दल आहे.

*📘 Source: Block 4, Unit 14 "Waste Management" — §14.2, §14.4–14.5*

## Q6. Under what circumstances would you use PERT as opposed to CPM in project management? (कामाचा वेळ नक्की माहीत नसेल तर PERT, माहीत असेल तर CPM) [20 marks]

> **In short:** Use PERT when activity times are uncertain, the work is new and we need the chance of finishing by a date. Use CPM when times are known.

### Introduction

Building a house and developing a new medicine are both projects. The builder knows how long a wall takes. The scientist does not know how long a test will take. This one difference decides the method. CPM fits the first case and PERT fits the second.

### Meaning of the two methods (दोन्ही पद्धती थोडक्यात)

A **project** (एका उद्देशासाठी एकमेकांशी जोडलेली अनेक कामे) has many activities. Both methods draw them as a network and find the **critical path** (सर्वात लांब साखळी; तिला उशीर म्हणजे प्रकल्पाला उशीर).

- **CPM** (Critical Path Method) uses one fixed time for each activity.
- **PERT** (Programme Evaluation and Review Technique) uses three times for each activity.

### Circumstances in which PERT is used (PERT केव्हा निवडावी)

```mermaid
flowchart TD
    P["Use PERT when"] --> A["Times are uncertain"]
    P --> B["Work is new"]
    P --> C["Chance of deadline needed"]
    P --> D["Time matters most"]
    P --> E["Risk must be measured"]
```

*Figure: Five circumstances for choosing PERT (draw this in the exam)*

1. **Activity times are highly uncertain.** The work depends on tests, approvals or discoveries. One fixed time would be only a guess.
2. **The project is new.** There are no past records, as in research, a new product or a space mission.
3. **Management asks, "What is the chance of finishing by this date?"** Only PERT gives an answer as a probability.
4. **Time is more important than cost.** A launch date or a contract date must be met.
5. **Risk must be measured.** PERT shows which activities have the widest range of time. The manager can watch them closely.

### Circumstances in which CPM is better (CPM केव्हा योग्य)

- The work is well known, such as building a house or erecting a plant.
- Past records give reliable times.
- The manager wants to cut time at the least extra cost, called **crashing** (जास्त पैसे खर्च करून कामाचा वेळ कमी करणे).

### Difference between PERT and CPM

| Basis | PERT | CPM |
|---|---|---|
| Activity time | Three estimates; uncertain | One estimate; known |
| Type of work | New, research type | Known, repeated type |
| Project time | Expected time with a probability | Fixed time |
| Main concern | Time | Time and cost together |
| Examples | New medicine, space vehicle | House, plant maintenance |

*Table: PERT vs CPM (draw this in the exam)*

### How PERT handles uncertainty (तीन अंदाजांतून एक वेळ)

For each activity three times are taken: optimistic (to), most likely (tm) and pessimistic (tp).

> **te = (to + 4tm + tp) ÷ 6** and **variance V = [(tp − to) ÷ 6]²**

The variance shows how uncertain the activity is.

### Worked example (hypothetical)

A firm is developing a new water filter. Its critical path has three activities. Management wants it ready in 26 weeks.

| Activity | to | tm | tp | te (weeks) | Variance |
|---|---|---|---|---|---|
| Design | 4 | 6 | 8 | (4 + 24 + 8) ÷ 6 = 6 | (4 ÷ 6)² = 0.44 |
| Testing | 6 | 9 | 18 | (6 + 36 + 18) ÷ 6 = 10 | (12 ÷ 6)² = 4.00 |
| Approval | 4 | 7 | 16 | (4 + 28 + 16) ÷ 6 = 8 | (12 ÷ 6)² = 4.00 |
| **Total** | | | | **24** | **8.44** |

*Table: PERT calculation for the critical path*

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Standard deviation | σ = √(total variance) | √8.44 | 2.91 weeks |
| 2. Z value | (due date − expected time) ÷ σ | (26 − 24) ÷ 2.91 | 0.69 |
| 3. Probability | Normal table for Z = 0.69 | 0.7549 | **about 75%** |

*Table: Chance of finishing in 26 weeks*

**Final answer:** there is about a 75% chance of finishing within 26 weeks, and about a 25% chance of delay. CPM would take only one time for each activity. It could not show this risk.

Now management can act. It may start the approval work early, because approval has a high variance.

### Limits of PERT

1. Three good estimates are hard to get for each activity.
2. It assumes that activities are independent of each other.
3. It looks mainly at the critical path. Another path may become critical later.

### Can both be used together? (दोन्ही एकत्र वापरता येतात का)

Yes. A large project can have both known and uncertain parts. For a new factory, the building work can use fixed times. The trial of a new process can use three times.

### Conclusion

The choice depends on how sure we are about time. When the work is new, uncertain and bound by a date, PERT is the better method. When the work is familiar and cost control matters, CPM is better. Both help the manager to watch the critical path.

> **मराठीत समजून घ्या:** रोजच्या रस्त्याने कार्यालयात जायला किती वेळ लागतो हे माहीत असते; एकच आकडा पुरतो, ते CPM. पण पहिल्यांदाच अनोळखी गावी जायचे असेल तर "लवकर पोहोचलो तर दोन तास, साधारण तीन, वाहतूक अडकली तर सहा" असे तीन अंदाज करतो. मग लग्नाच्या मुहूर्ताला पोहोचण्याची शक्यता किती हे ठरवून निघतो. तीन अंदाजांतून शक्यता सांगणे म्हणजे PERT.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - उत्तराची सुरुवात circumstances पासून करा; फरकाचा तक्ता त्यानंतर द्या.
> - te चे सूत्र आणि एक छोटे गणित लिहा; probability शेवटी टक्क्यांत सांगा.
> - नेहमीची चूक: σ बेरीज करणे. आधी variance ची बेरीज करा, मग वर्गमूळ काढा.

*📘 Source: Block 2, Unit 8 "Planning and Control of Projects" — §8.4–8.6*

## Q7. Write short notes on any three of the following: (a) Computerized Layout Planning (b) Time Management of the Project (c) Quality Management (d) Classification of Materials (e) Materials Management (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [20 marks]

> **In short:** Each note needs a meaning, four or five points and one example. All five notes are given here; write any three in about 11 minutes each.

### (a) Computerized Layout Planning (संगणकाने चांगली मांडणी शोधणे)

**Meaning.** When a plant has many departments, thousands of arrangements are possible. A computer program makes and compares many layouts quickly. There are two kinds:

- **Construction programs** (सुरुवातीपासून नवी मांडणी तयार करणारे) build a new layout: CORELAP and ALDEP.
- **Improvement programs** (असलेल्या मांडणीत अदलाबदल करणारे) improve an existing layout: CRAFT.

| Point | CORELAP | ALDEP | CRAFT |
|---|---|---|---|
| Type | Construction | Construction | Improvement |
| Main input | Closeness ratings | Closeness ratings | Flow, cost and first layout |
| Method | Places the most related department first | Starts at random; scores many layouts | Swaps departments while cost falls |

*Table: Three layout programs (draw this in the exam)*

**Closeness ratings** come from the REL chart: A, E, I, O, U and X. A means "must be near" and X means "must not be near".

**Example** *(hypothetical)*. Two departments are 40 metres apart, with 50 trips a day at ₹2 a metre. Cost = 50 × 40 × 2 = ₹4,000 a day. After a swap, the distance is 15 metres. Cost = 50 × 15 × 2 = ₹1,500. CRAFT accepts a swap if the *total* cost of the plant falls.

**Limit.** The result is only a starting point. An engineer must adjust it for pillars, doors and safety.

**Takeaway:** the computer gives choices; the engineer decides.

*📘 Source: Block 1, Unit 4 "Facilities Layout and Material Handling" — §4.7*

### (b) Time Management of the Project (प्रकल्प वेळेत संपवण्यासाठी आखणी)

**Meaning.** Time management means making a workable schedule that finishes the project as early as possible. An activity can start only after all its **predecessors** (आधी पूर्ण व्हायला हवी अशी कामे) are complete.

**Steps.**

1. List the activities and their order.
2. Estimate the time of each activity.
3. Draw the network.
4. Find the critical path, which is the longest path.
5. Watch the critical activities closely, and correct delays.

**Choice of method.** If times are known, use **CPM**. If times are uncertain, use **PERT** with three estimates.

*Example (hypothetical):* a small shop is being set up.

| Path | Activities (days) | Total |
|---|---|---|
| 1 | Repair room (6) → Fit shelves (3) → Arrange goods (2) | 6 + 3 + 2 = **11 days** |
| 2 | Order goods (5) → Arrange goods (2) | 5 + 2 = 7 days |

*Table: The longest path fixes the project time (draw this in the exam)*

The project needs 11 days. Ordering goods has spare time, called **float** (उशीर झाला तरी चालेल एवढी मुभा), of 11 − 7 = 4 days. A delay in room repair, however, delays the opening.

**Takeaway:** control the critical activities first, because they decide the finish date.

*📘 Source: Block 2, Unit 8 "Planning and Control of Projects" — §8.4–8.5*

### (c) Quality Management (तपासणीपासून संपूर्ण कंपनीच्या जबाबदारीपर्यंत)

**Meaning.** **Quality** means *fitness for use* (वापरासाठी योग्य असणे) and *conformance to requirements* (ठरवलेल्या मापदंडाप्रमाणे असणे). An extra-fine finish is not quality if the customer does not need it.

**Four levels of quality work.** Each level is wider than the one before.

```mermaid
flowchart LR
    A["Assessment"] --> B["Control"]
    B --> C["Assurance"]
    C --> D["Total quality control"]
```

*Figure: Growth of quality management (draw this in the exam)*

1. **Quality assessment:** find the present level of quality.
2. **Quality control:** find defects and correct the cause.
3. **Quality assurance:** build quality into design, process and training.
4. **Total quality control:** every department shares the duty, and top management leads.

**Cost of quality.** There are four groups: prevention, assessment, control, and loss due to lack of control, such as scrap and rework.

**Tools.** Control charts and acceptance sampling.

**Example** *(hypothetical)*. A firm loses ₹5,00,000 a year on rework. It spends ₹1,00,000 on training, and rework falls to ₹2,00,000. Net saving = 5,00,000 − 2,00,000 − 1,00,000 = **₹2,00,000**.

**Takeaway:** it is cheaper to prevent defects than to find them later.

*📘 Source: Block 3, Unit 11 "Value Engineering and Quality Assurance" — §11.9–11.12*

### (d) Classification of Materials (सारख्या वस्तूंचे गट करणे)

**Meaning.** Classification means arranging items in groups according to their common features. One item may fall in more than one class, depending on the basis.

**Objectives.** Common rules can then be made for planning, buying, inspection, storing and accounts.

| By nature (वस्तू कशाची आहे) | By usability (वापरता येते का) |
|---|---|
| Raw materials, machinery | Serviceable (वापरण्याजोगी) |
| Consumables, chemicals | Unserviceable (न वापरता येणारी) |
| Inflammable items, fuel | Obsolete (जुनी, आता न लागणारी) |
| Furniture, scrap | Finished and semi-finished |
| Packaging, general items | Dead stock and unused items |

*Table: Two bases of classification (draw this in the exam)*

**Why it matters.**

1. Dangerous items get a safe and separate place.
2. Loan items, such as tools and furniture, are tracked.
3. Useless stock is found and sold.
4. It is the first step before codification.

**Example.** Coal is a fuel in most plants. In a steel plant it is also a raw material. So the class depends on the use.

**Takeaway:** first make groups, then give codes.

*📘 Source: Block 4, Unit 13 "Standardisation, Codification and Variety Reduction" — §13.2*

### (e) Materials Management (माल खरेदी, साठवण आणि वापर एकत्र सांभाळणे)

**Meaning.** **Materials management** joins all functions that support the full cycle of material flow. It starts with purchase and control of work-in-process. It ends with storing, shipping and distribution of finished goods.

**Importance.** Materials are more than half of the production cost in most Indian industries, and 60–70% in some. The book says that a good programme may cut cost by 15–20%.

**Objectives.**

1. Steady supply, so that production never stops.
2. Low cost of buying, storing and handling.
3. Less money locked in stock.
4. Less waste, theft and spoilage.
5. Sale of surplus and scrap.

**Integrated approach** (सर्व संबंधित कामे एकाच जबाबदारीखाली). These areas are managed together: value analysis, purchasing, handling, inventory control, stores, waste control and codification. If each works alone, one department's saving can become another's cost.

**Example** *(hypothetical)*. Sales are ₹100 lakh, material cost is ₹60 lakh and profit is ₹10 lakh. If material cost falls by 5%, the saving is 60 × 5 ÷ 100 = ₹3 lakh. Profit becomes 10 + 3 = ₹13 lakh, a rise of 3 ÷ 10 × 100 = **30%**.

*Figure to draw: Purchase → Store → Production → Finished goods → Customer*

**Takeaway:** a small saving in material gives a big rise in profit.

*📘 Source: Block 1, Unit 1 "Operations Management — An Overview" — §1.6*

> **मराठीत समजून घ्या:** घर बदलताना कपाट कुठे ठेवायचे हे मोबाइलवर आधी हलवून पाहणे म्हणजे संगणकीय मांडणी. लग्नात हॉल मिळाल्याशिवाय पत्रिका छापता येत नाहीत; असा क्रम आणि वेळ सांभाळणे म्हणजे प्रकल्पाचे वेळ नियोजन. जेवण बिघडल्यावर टाकण्यापेक्षा आधीच नीट शिजवणे म्हणजे गुणवत्ता. धान्य, भांडी, औषधे वेगळी ठेवणे म्हणजे वर्गीकरण. आणि महिन्याचे सामान योग्य तेवढेच आणणे म्हणजे साहित्य व्यवस्थापन.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - (a) मध्ये CORELAP, ALDEP, CRAFT यांचे प्रकार बरोबर लिहा; फक्त CRAFT हा improvement program आहे.
> - (c) मध्ये चार पातळ्यांची साखळी, (e) मध्ये नफ्याचे छोटे गणित द्या.
> - नेहमीची चूक: (b) मध्ये फक्त PERT ची सूत्रे लिहिणे. आधी schedule, क्रम आणि critical path सांगा.
