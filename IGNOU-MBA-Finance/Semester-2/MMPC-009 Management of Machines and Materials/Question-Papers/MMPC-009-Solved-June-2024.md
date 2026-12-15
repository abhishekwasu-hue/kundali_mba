# MMPC-009: Management of Machines and Materials – Solved Paper, Term-End Examination June 2024

| Item | Details |
|---|---|
| Course | MMPC-009 Management of Machines and Materials |
| Exam | Term-End Examination, June 2024 |
| Time / Marks | 3 hours / 100 marks |
| Instructions | The paper has seven questions. Attempt **any five**. Each question carries equal marks (20 each). |

> Model answers prepared from the IGNOU MMPC-009 study material.

---

## Q1. What do you understand by intermittent flow process? Explain its characteristics also.

### Meaning
The transformation process takes one of three forms: **project**, **intermittent flow** and **continuous (line) flow**. In an **intermittent flow process**, materials and jobs move through the facility **in a stop-and-go manner**. They wait in queues, are processed on general-purpose machines grouped by function, and then move to the next department, each job or batch following its own route. Production is **not continuous**: facilities are periodically set up for a job or batch and then changed over for another.

It covers **job-shop** production (one or a few units to order) and **batch** production (lots of moderate size).

### Characteristics
1. **Variety of products in low to moderate volumes:** Many different products or jobs share the same facilities.
2. **Process (functional) layout:** Similar machines are grouped together (lathe section, milling section, heat treatment).
3. **General-purpose machines and tools** that can do a wide range of operations.
4. **Skilled and versatile labour,** often paid by time.
5. **Jumbled, variable flow:** Each job has its own routing and sequence. There is a lot of back-tracking and material handling (often by fork-lift or trolleys rather than conveyors).
6. **Frequent set-ups and change-overs:** Set-up cost and time matter, so EBQ is important for batches.
7. **High work-in-process inventory and queues:** Jobs wait before machines, and throughput time is long and uncertain.
8. **Complex production planning and control:** loading, sequencing (FCFS, SPT, EDD), scheduling, dispatching and expediting. Bottlenecks shift as the job mix changes.
9. **Flexibility:** It can respond to custom orders and design changes.
10. **Lower capital investment** than dedicated lines, but **higher unit cost**.
11. **Make-to-order** (job shop) or **make-to-stock in lots** (batch).
12. **Lower machine utilisation** and difficulty in balancing workloads.

### Examples
Machine shops, tool rooms, printing presses, garment units, pharmaceutical formulation plants, bakeries making several products, hospitals (patients routed through departments), and repair workshops.

### Improving intermittent processes
**Group technology** and **cellular manufacturing** (grouping parts with similar processing into families and dedicated cells), CNC and FMS, set-up reduction (SMED), computerised scheduling and MRP.

### Conclusion
An intermittent flow process trades efficiency for flexibility. It handles variety through general-purpose resources and functional layout, at the cost of high WIP, long lead times and complex control, which modern techniques try to reduce.

**Source:** Block 1, Unit 2 – Product Selection and Process Selection (Sections 2.7 and 2.9)

---

## Q2. Define batch production. Also, write its advantages and disadvantages.

### Definition
**Batch production** is an intermittent production system in which a **limited quantity (batch or lot)** of a product is manufactured at a time on general-purpose facilities. After the batch is complete, the facilities are **changed over** to produce a batch of another product. Batches may be repeated at intervals according to demand.

It is used when demand for each product is **moderate**, several products share the same facilities, and the **production rate exceeds the demand rate** of each item. The facility therefore alternates between products. The key decision is the **economic batch quantity**:

EBQ = √(2DS / (H(1 – d/p)))

where D = annual demand, S = set-up cost per batch, H = holding cost per unit per year, d = demand rate and p = production rate.

*Examples:* pharmaceuticals, paints, garments, bakery products, machine components, chemicals, books.

### Advantages
1. **Flexibility:** Many products can be made on the same equipment, and product mix and designs can be changed easily.
2. **Better utilisation of facilities** than job production. Machines are shared across products.
3. **Lower capital investment** than mass production, since general-purpose machines are used.
4. **Economies of batch size:** Set-up costs are spread over the batch, giving lower unit cost than job production.
5. **Suits moderate and seasonal demand.** Production can be planned for stock.
6. **Specialisation of departments** (process layout) builds expertise.
7. **Batch traceability** for quality control and recalls (pharma, food).
8. **Less risk:** If one product's demand falls, the facilities can be used for others.

### Disadvantages
1. **Frequent set-ups:** time lost in change-overs, set-up costs and idle machines.
2. **High WIP inventory** and storage, because batches wait between operations.
3. **Longer and variable throughput times.**
4. **Complex production planning and control:** EBQ, sequencing, scheduling, aggregate planning, and balancing many products.
5. **Higher material-handling cost** due to the jumbled flow in a process layout.
6. **Unit cost higher than mass production.**
7. **Lower machine utilisation** than continuous lines. Bottlenecks shift.
8. **Need for skilled or semi-skilled workers** and more supervision.
9. **Risk of obsolescence** if batches are larger than demand.

### Conclusion
Batch production is a middle path between job and mass production. It offers variety and flexibility at moderate cost. Its success depends on choosing economic batch sizes, reducing set-up times and scheduling batches well.

**Source:** Block 2, Unit 6 – Planning and Control for Batch Production

---

## Q3. "Long-term and medium-term forecast of the demand of an output are made by using various causal forecasting methods." Explain the requirements.

### Context
Capacity planning starts by **predicting future capacity requirements**, which depends on forecasting long-term and medium-term demand. For **mature outputs with stable demand growth** (steel, cement, sugar, salt, electricity, textiles, hospital and municipal services), demand is less volatile and can be forecast accurately with **causal methods**. These methods look for the *causes* of demand rather than simply extending past trends.

### Causal and related methods, and their requirements
**1. Regression analysis**
- Builds a **regression equation** expressing demand as a function of variables that cause or control it.
- *Examples:* demand for tyres, tubes and batteries as a function of vehicles sold. Demand for furniture as a function of new construction, marriages and disposable income.
- *Requirements:* reliable historical data on demand and causal variables; identification of the right variables; testing various hypotheses; statistical expertise; forecasts of the independent variables themselves. It takes considerable **time and cost**.

**2. Econometric forecasting**
- An extension of regression: a **system of simultaneous equations**.
- *Example:* demand = f(GNP, price, advertising); price = f(cost, selling and distribution expenses, profit); cost = f(production and inventory levels); and so on. Four relationships are estimated together.
- *Requirements:* extensive data, economic modelling skills, computing support. **High time and cost.** It is justified for large, long-term decisions.

**3. Delphi method** (qualitative, used along with causal methods)
- A structured panel of experts gives independent forecasts. A coordinator summarises and feeds back in several rounds (usually 3–4) until **consensus** emerges, without domination by influential members.
- *Requirements:* panel members **unknown to each other**; an **unambiguous initial questionnaire** explaining every matter on which opinion is sought; a skilled coordinator; written feedback; time for several rounds.

**4. Market surveys**
- Primary data on customer behaviour: what makes customers buy, which features they prefer, how they perceive competing products, the likely impact of price changes, and desired product changes.
- *Requirements:* proper sampling, a well-designed questionnaire, trained investigators, and analysis. Costly, but gives insight for the long term.

**5. Historical analogy and life-cycle analysis**
- Predicts demand growth from the product's position in its **life cycle** and by comparison with a similar product's life cycle.
- *Examples:* colour TV compared with B/W TV; CFL with incandescent bulbs; CDs with cassettes. Today one might compare electric two-wheelers with the earlier growth of mobile phones.
- *Requirements:* a truly analogous product, data on its life cycle, and judgement about differences.

### General requirements for good long and medium-term forecasting
- Clear definition of the **output and planning horizon** (often 5–10 years for capacity).
- **Reliable, consistent data** on demand and its drivers.
- **Understanding of causal relationships** (economic, demographic, technological).
- Forecasts of **independent variables** (GDP, population, vehicle sales).
- **Expertise and resources:** statisticians, economists, software.
- **Combination of methods** and judgement, with **periodic revision** as conditions change.
- For **multiple outputs**, forecast each and add the results, keeping in mind different sub-process requirements.
- Forecasts should then be converted into **physical capacity requirements**.

For **new outputs** with highly uncertain demand, forecasts are less reliable, so optimistic, expected and pessimistic scenarios and decision trees are used.

### Conclusion
Causal methods (regression, econometric models), supported by Delphi, market surveys and life-cycle analogy, are used for long and medium-term demand forecasts. They require good data, expertise, time and cost, but give the reliable basis needed for capacity planning.

**Source:** Block 3, Unit 9 – Capacity Planning (Section 9.4)

---

## Q4. What do you understand by the term codification? Explain the various objectives of a codification system.

### Meaning
**Codification** is the process of representing each item of material by a **unique code** of numbers, letters or both (alphanumeric), based on a logical **classification** of materials. The code replaces long descriptions and identifies each item **accurately, uniquely and adequately**.

**Systems:**
- **Brisch system:** digits 0–9 in three blocks separated by decimal points (about 7 digits). Major class → sub-class → specific details.
- **Kodak system:** 10 digits; first grouping by source of supply; 100 basic classifications.
- **Decimal / alphanumeric systems:** for example 601-87-XX XXX for chemical (60), sulphuric acid (1), type B (87), with digits left blank for expansion.
- **Colour coding:** cables, pipes, switches.

### Objectives of a codification system
1. **Accurate and logical identification:** a separate code for each item, so that there is no confusion even when items look similar or have local names.
2. **Uniqueness:** one code for one item and one item for one code, which avoids duplication.
3. **Avoiding duplication and helping variety reduction:** similar items fall together in the code structure, revealing duplicates and near-duplicates for standardisation.
4. **Brevity and simplicity:** short codes save time in requisitions, purchase orders, bin cards and records.
5. **Systematic grouping:** like items are grouped, which helps classification, storage and selective control (ABC/VED).
6. **Facilitating computerisation:** codes are needed for data processing, MRP and ERP.
7. **Efficient storage and retrieval:** codes can be linked to bin locations, making issue and receipt faster.
8. **Better communication:** a common language across stores, purchase, production, accounts and vendors.
9. **Efficient purchasing:** precise specifications and consolidated buying.
10. **Costing and accounting:** charging materials correctly to jobs, cost centres and accounts.
11. **Inventory control:** accurate records, stock verification and analysis.
12. **Flexibility and expansion:** room for new items without disturbing the system.
13. **Secrecy where needed:** specifications are not obvious to outsiders.

### Features of a good code
Unique, simple, brief, logical, flexible (expandable), uniform in structure, mnemonic where possible, and avoiding confusing characters (I/1, O/0, S/5, B/8).

### Conclusion
Codification gives every material a unique, systematic identity. Its objectives are accurate identification, avoiding duplication, efficient storage, purchasing and inventory control, computerisation and better communication, all of which make materials management more economical.

**Source:** Block 4, Unit 13 – Standardisation, Codification and Variety Reduction

---

## Q5. Discuss the complementary relationship of waste management and resource management.

### Introduction
Every system takes **inputs**, processes them and gives **outputs**. An **ideal system** would turn all input into useful output. Physical laws make this impossible: **100% resource utilisation cannot be achieved, and some waste is inevitable**.

```
INPUT ──► PROCESSING ──► OUTPUT
              │
              └──► WASTE
```

### Two approaches to the same goal
| Resource management | Waste management |
|---|---|
| Aims to **maximise utilisation** of resources (men, materials, machines, money, energy, time) | Aims to **minimise waste** of those resources |
| Focus on productivity (output/input) | Focus on **wastivity** (waste/input) |
| Positive formulation | "Dual" formulation |
| Tools: planning, scheduling, inventory control, work study, maintenance | Tools: waste identification, reduction, collection, recycling, reuse, disposal |

**The common goal** is the **optimal utilisation of available resources** for higher efficiency and growth. The approaches differ. As the study material puts it, *if one is the **primal** formulation of a problem, the other is the **dual***. Since Input = Output + Waste, increasing useful output from a given input is the same as reducing waste.

### How they complement each other
1. **Same equation, two sides:** Improving resource use automatically lowers waste, and reducing waste raises resource productivity.
2. **Different insights:** Resource management looks at what is achieved. Waste management highlights what is lost, and where and why (causes such as poor planning, poor handling, poor layout, lack of standardisation, poor maintenance).
3. **Situational advantage:** Depending on constraints and objectives, resource-management techniques are better in some cases (capacity planning, scheduling) and waste management in others (scrap, energy loss, pollution).
4. **Recovery and recycling:** Waste management turns waste into a resource (by-products, energy recovery), increasing total resource availability.
5. **Environmental dimension:** Waste management adds pollution control and sustainability, which resource management alone may ignore.
6. **Integrated measurement:** Productivity and wastivity together give a complete picture of performance.
7. **Cost accounting:** Normal and abnormal waste are treated in cost accounts, linking both approaches to profitability.

### Examples
- **Sugar industry:** Resource management maximises sugar recovery from cane. Waste management uses bagasse for cogeneration, molasses for ethanol and press mud as manure.
- **Steel plants:** Resource management improves blast-furnace productivity. Waste management recycles slag into cement and recovers waste heat.
- **Inventory:** Good inventory control (resource management) prevents obsolescence and deterioration (waste).

### Conclusion
Waste management and resource management pursue the same objective, optimal use of resources, from opposite directions. One maximises useful output and the other minimises loss. Used together they give higher efficiency, lower cost and sustainable growth.

**Source:** Block 4, Unit 14 – Waste Management (Sections 14.2–14.4)

---

## Q6. Under what circumstances would you use PERT as opposed to CPM in project management?

### Introduction
Both **PERT** (Programme Evaluation and Review Technique, US Navy Polaris project, 1958) and **CPM** (Critical Path Method, DuPont, 1957) are network techniques. Both break a project into activities and precedence relationships, find the **critical path**, compute floats, and help plan and control. They differ mainly in how they treat **activity times** and **costs**.

### Differences
| Basis | PERT | CPM |
|---|---|---|
| Time estimates | **Probabilistic**: three estimates (a, m, b); tₑ = (a + 4m + b)/6; σ² = ((b – a)/6)² | **Deterministic**: a single time estimate |
| Nature of projects | New, non-repetitive, R&D type with high **uncertainty** | Repetitive and well-known (construction, maintenance) with past data |
| Orientation | **Event-oriented** | **Activity-oriented** |
| Focus | **Time**: probability of meeting deadlines | **Time–cost trade-off**: crashing at least cost |
| Output | Expected duration, variance, **probability of completion** by a given date (Z = (D – T)/σ) | Normal and crash schedules, optimum duration and cost |
| Critical path | Path with the longest expected time | Path with the longest time; zero float |

### Circumstances for using PERT rather than CPM
1. **Activity times are uncertain:** there is no past experience, as in R&D, new product development, defence and space projects, software development with new technology, or a first-of-its-kind plant.
2. **Management needs the probability of meeting a deadline**, for example a contract date or a launch date, and needs to judge schedule risk.
3. **Time is more important than cost:** the main concern is completing on time rather than minimising cost.
4. **Event-oriented control** is needed: milestones and reporting to sponsors.
5. **Large, one-time projects** where estimates come from expert judgement (optimistic, most likely, pessimistic).
6. **Assessing which paths are risky:** near-critical paths with high variance may become critical.

### When CPM is preferred
Construction, plant maintenance and shutdowns, installation projects, and other repetitive projects where times are known and **time–cost trade-offs (crashing)** and resource planning are important.

### Illustration
A new drug-development project has a critical-path expected time of 40 weeks and a variance of 16 (σ = 4). Probability of finishing in 44 weeks: Z = (44 – 40)/4 = 1.0, giving about **84%**. This information is available only from PERT. A building contractor with well-known activity times would use CPM to decide which activities to crash to finish two weeks earlier at minimum extra cost.

*(In practice both are combined in modern project software as PERT/CPM.)*

### Conclusion
Use **PERT** when activity durations are uncertain and the probability of meeting deadlines matters, typically in R&D and novel projects. Use **CPM** when durations are known and the main issue is time–cost optimisation.

**Source:** Block 2, Unit 8 – Planning and Control of Projects

---

## Q7. Write short notes on any three of the following:

*(All five are answered for practice.)*

### (a) Computerized Layout Planning
- For process layouts with many departments, the number of possible arrangements is huge, so computer programs are used.
- **CRAFT (Computerised Relative Allocation of Facilities Technique):** an **improvement** algorithm. It starts from an initial layout and a from–to flow (load) matrix with unit handling costs, then repeatedly exchanges the locations of department pairs to reduce **total material-handling cost** (Σ flow × distance × cost) until no further improvement is possible.
- **CORELAP (Computerised Relationship Layout Planning):** a **construction** algorithm. It uses the **REL chart** (closeness ratings A, E, I, O, U, X), places the department with the highest total closeness rating first, and adds others by relationship.
- **ALDEP (Automated Layout Design Programme):** a construction algorithm that generates many random layouts based on closeness ratings and scores them.
- **Benefits:** quick evaluation of many alternatives, objective cost measures. **Limitations:** need accurate data, ignore qualitative factors, and produce irregular shapes that need manual adjustment.

**Source:** Block 1, Unit 4 (Section 4.7)

### (b) Time Management of the Project
- Ensures that the project is completed within the scheduled time.
- **Steps:**
  1. Define activities (WBS).
  2. Sequence activities (precedence, network diagram).
  3. Estimate durations (CPM single estimate; PERT three estimates).
  4. Develop the schedule: forward and backward pass for ES, EF, LS, LF; floats; **critical path**.
  5. Control the schedule: monitor progress, update the network, Gantt charts, milestone reports.
- **Tools for compressing time:** **crashing** critical activities with the lowest cost slope (cost slope = (crash cost – normal cost)/(normal time – crash time)), fast-tracking (overlapping activities), and resource reallocation from activities with float.
- **Resource levelling and smoothing** to avoid peaks.
- **Probability analysis** (PERT) for deadlines.

**Source:** Block 2, Unit 8

### (c) Quality Management
- **Quality** means fitness for use and conformance to specifications. It covers quality of design, quality of conformance and quality of performance.
- **Evolution:** inspection → statistical quality control → quality assurance → **Total Quality Management (TQM)**.
- **Quality assurance:** all planned and systematic actions to give confidence that a product will satisfy quality requirements.
- **Statistical tools:** **control charts** (X-bar and R charts for variables; p, np and c charts for attributes) to monitor processes; **acceptance sampling** (single and double sampling plans, OC curve, AQL, LTPD, producer's and consumer's risk).
- **Costs of quality:** prevention, appraisal, internal failure, external failure.
- **TQM principles:** customer focus, continuous improvement (kaizen), employee involvement (quality circles), process approach, and the contributions of Deming, Juran and Crosby. **ISO 9000** standards, Six Sigma.
- **Indian examples:** Deming Prize winners such as Sundaram-Clayton, TVS Motor and Mahindra & Mahindra divisions.

**Source:** Block 3, Unit 11 – Value Engineering and Quality Assurance (Sections 11.9 onwards)

### (d) Classification of Materials
- Arranging materials into **logical groups** with common characteristics. It is the basis of codification.
- **Common classes:** raw materials; bought-out components; work-in-process; finished goods; consumables (oils, lubricants); maintenance, repair and operating (MRO) supplies and spares; tools, jigs and fixtures; packing materials; scrap and surplus.
- **Bases:** nature or physical form; use; source of supply; value (ABC); criticality (VED); movement (FSN); procurement difficulty (SDE).
- **Requirements:** exhaustive (covers every item), mutually exclusive (no overlap), stable, flexible for additions.
- **Uses:** systematic storage, codification, selective inventory control, purchasing, accounting.

**Source:** Block 4, Unit 13

### (e) Materials Management
- The **integrated** planning, organisation and control of the **flow of materials**, from identifying needs and purchasing, through receiving, storing, inventory control and issue to production, to the disposal of scrap and surplus.
- **Functions:** materials planning and budgeting; purchasing and vendor development; receiving and inspection; stores management; inventory control (EOQ, ROP, ABC/VED/FSN); standardisation, codification and variety reduction; value analysis; transportation and handling; scrap and surplus disposal.
- **Objectives:** low prices, high inventory turnover, low acquisition and holding cost, continuity of supply, consistent quality, good supplier relations, development of personnel, good records.
- **Integrated approach:** a single materials manager avoids conflicts between purchase, stores and production, and reduces total cost.
- **Importance:** materials are often 50–60% of the cost of production in Indian manufacturing, so savings directly raise profits.
- **Modern trends:** JIT, MRP/ERP, e-procurement, supply-chain management, vendor-managed inventory.

**Source:** Block 1, Unit 1 (Section 1.6); Block 4, Units 12–14
