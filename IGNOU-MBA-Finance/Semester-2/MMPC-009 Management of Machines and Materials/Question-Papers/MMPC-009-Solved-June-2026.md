# MMPC-009: Management of Machines and Materials — Solved Question Paper, June 2026 (Term-End Examination)

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)
**Note:** Attempt any five questions. All questions carry equal marks (20 each).

> Model answers prepared from the IGNOU MMPC-009 blocks. In the exam, write ~3–4 pages for each full question; for short notes write ~1 page each. Each answer is written in simple words, with a diagram or table you can redraw, a real-life example and a conclusion.

---

## Q1. “On the whole, development effort is innovative vis-à-vis research which is more inventive — the thrust being on developing new product ideas, technologies and processes.” Discuss.

### Introduction
Every product a firm sells is backed by **Research and Development (R&D)**. We usually say the two words together, but they are different jobs.
**Research invents something new; development improves and extends what has already been invented.** The statement asks us to see this difference and its effect on strategy.

### Research — the inventive part
- **Creates new knowledge** – new product ideas, new technologies and new processes.
- **Exploratory and uncertain** – many projects fail; results take years.
- **Proves feasibility** – it shows that an idea is technically possible and economically viable.
- *Example:* the invention of the transistor, or a new drug molecule.

### Development — the innovative part
**Development is the work that improves existing knowledge through better ideas, systems and techniques.** It takes a researched idea and modifies or extends it to improve **performance, cost and value-for-money**.
- Improves the working of the product (debugging).
- Adds **options and features**.
- Creates **variants** of the basic product.
- *Example:* each new model of a smartphone or car — better battery, better mileage, more safety features.

```mermaid
flowchart LR
    A["Research: new idea"] --> B["Feasible and viable?"]
    B -->|"No"| A
    B -->|"Yes"| C["Development: debug and improve"]
    C --> D["Launch"]
    D --> E["Options and features"]
    E --> F["Variants and extensions"]
    F --> G["Withdrawal"]
```
*Figure: Research comes first; development runs through the whole product life (draw this as a simple box diagram in the exam)*

### Development effort over the product life cycle (IGNOU Figure III)

| PLC stage | What development does |
|---|---|
| **Introduction** | Starts after research has tested and refined the idea; effort rises as bugs are removed |
| **Growth** | Effort keeps rising — mainly adding options and features |
| **Maturity** | Effort **peaks**, then falls; **variants** are offered to stretch the life cycle |
| **Decline** | Small product extensions till the product is withdrawn |

So development is an **ongoing process from launch to withdrawal**, while research is concentrated **before** launch.

### Research vs development at a glance

| Basis | Research | Development |
|---|---|---|
| Nature | **Inventive** – new knowledge | **Innovative** – better use of knowledge |
| Output | New ideas, technologies, processes | Better performance, features, variants, lower cost |
| Risk | Very high | Moderate |
| Timing | Before launch | Throughout product life |
| Share of effort today | Smaller | Larger |

*Table: Two sides of R&D (draw as a two-column comparison in the exam)*

### Why firms now spend more on development
1. **Complex products** – items like colour TVs (and today, smartphones) need long debugging and tuning.
2. **Costly research** – firms are under pressure to **commercialise ideas early**.

**The risk:** a firm that neglects research becomes open to a **technological breakthrough** by a rival, which can create a whole new generation of products. So the **research–development trade-off is a strategic decision**.

> **Example:** Kodak's own engineer, Steven Sasson, built the first digital camera in 1975. Kodak kept putting effort into improving its film business instead of the new technology, and it filed for bankruptcy in 2012 (widely reported; Kodak history). In India, total R&D spending is only about **0.6–0.7% of GDP** (DST, R&D Statistics 2022-23), and much of corporate effort goes into development — new variants and local adaptation — rather than basic research.

### Conclusion
Research invents; development innovates. Development keeps an existing product fresh and profitable, while research secures the firm's long-term future. A wise firm balances both: too little research leaves it exposed to disruptive technology, and too little development wastes good ideas.

Source: Block 1, Unit 2 – Product Selection and Process Selection (2.4 Product Development)

---

## Q2. “An assembly line is relatively inflexible.” Explain. How, by using the notion of modular production or group technology, can flexibility be attained in a flow shop configuration?

### Introduction
An **assembly line** (product layout) moves a product through a fixed sequence of work stations. It suits **high volume and low variety**.
**Its great efficiency comes at the cost of flexibility** — it is hard to change the product, the mix or the volume.

### Why an assembly line is inflexible
1. **Product decides the layout** – machines stand in the order of one product's operations. A design change may need a new layout.
2. **Special-purpose equipment** – costly, dedicated machines cannot easily make other products.
3. **Balanced for one cycle time** – any change in mix or volume upsets **line balance**; the slowest (bottleneck) station sets the pace.
4. **One breakdown stops the whole line** – buffers and strong maintenance are needed.
5. **Multi-product lines lose efficiency** – station times differ by product (IGNOU example: **73% and 100%** efficiency for two products on one line).
6. **Narrow, repetitive jobs** – the worker becomes "a cog in the machine"; boredom leads to resistance to change.

> **Example:** Henry Ford's moving assembly line (1913) made the Model T cheap, but it was famously inflexible — "any colour the customer wants, so long as it is black" (Ford Motor Company history). When customers wanted variety, General Motors overtook Ford with yearly models.

### How flexibility can be attained

```mermaid
flowchart TD
    A["Need: flow efficiency plus variety"] --> B["Modular production"]
    A --> C["Group technology"]
    B --> D["Common modules used in many products"]
    D --> E["Each module gets high volume"]
    E --> F["Variety at final assembly"]
    C --> G["Part families of similar parts"]
    G --> H["Machine cells, one per family"]
    H --> I["Each cell works like a mini flow line"]
```
*Figure: Two routes to a flexible flow shop (draw this as a simple box diagram in the exam)*

**1. Modular production**
- The firm specialises in **modules** — parts or sub-assemblies **common to several products**.
- Because one module goes into many products, it gets **enough volume for a flow line**.
- **Variety is created at final assembly** by combining modules in different ways.
- It also **enlarges jobs** – assembling a whole module reduces monotony and gives a sense of achievement.
- *Example:* one engine or platform used in several car models; one standard circuit board used in many TV models.

**2. Group technology (GT)**
- GT groups **families of similar parts** – e.g., shafts needing mainly turning form one family; plates needing grinding and drilling form another.
- Machines are re-arranged into **cells**, one cell for each family. A process layout becomes a **GT / cellular layout**.
- Each cell behaves like a **small flow line** for its family: less set-up time, less handling, less work-in-progress.
- GT affects **component manufacture**, not final assembly.

| Lever | How it adds flexibility |
|---|---|
| **Common modules** | Flow economy at module level, many end-products |
| **Part families and cells** | Flow-shop efficiency with batch variety |
| **Mixed-model lines** | Similar products share one line and precedence diagram |
| **Buffers, multi-skilled workers, programmable robots** | Absorb variation and model changes |

> **Example:** Maruti Suzuki's **HEARTECT** platform (introduced with the Baleno in 2016) is shared by several models such as the Swift and Dzire (company releases). One platform gives volume; different bodies and trims give variety — modular production in action.

### Conclusion
An assembly line gives low cost but resists change. **Modular production** and **group technology** build volume at the level of modules and part families, so the firm keeps flow-shop efficiency while offering variety. These ideas are the base of today's cellular and flexible manufacturing systems.

Source: Block 2, Unit 5 – Planning and Control for Mass Production (5.4 Notion of Assembly Lines; 5.5 Design of an Assembly Line; 5.8 Modular Production and Group Technology)

---

## Q3. Explain the significance of time scheduling in project management. Also, differentiate between CPM and PERT with respect to activity time estimation.

### Introduction
**A project is a set of inter-related activities carried out once, for a common goal, within a time and budget** — for example, building a plant or launching a satellite.
**Time scheduling** fixes when each activity should start and finish. It is the heart of project management, because delay usually means cost overrun and penalties.

### Significance of time scheduling

```mermaid
flowchart LR
    A["List activities"] --> B["Draw network"]
    B --> C["Estimate times"]
    C --> D["Find critical path and floats"]
    D --> E["Allocate resources"]
    E --> F["Crash if needed"]
    F --> G["Monitor and update"]
```
*Figure: Steps of project time scheduling (draw this as a simple box diagram in the exam)*

1. **Feasible schedule** – an activity starts only after its predecessors; the project finishes at the **earliest possible time**.
2. **Finds critical activities** – any delay in them delays the whole project, so managers watch them closely.
3. **Shows floats (slack)** – non-critical activities can be shifted, giving flexibility.
4. **Base for resource allocation and levelling** – manpower, machines and materials are planned smoothly.
5. **Base for time–cost trade-off (crashing)** – shows which activities to speed up at least cost.
6. **Monitoring and control** – actual progress is compared with the plan and the network is updated.
7. **Coordination** – contractors, suppliers and departments work to one timetable and meet contract deadlines.

### CPM vs PERT — activity time estimation

| Basis | **CPM** | **PERT** |
|---|---|---|
| Nature of time | **Deterministic** – known with certainty | **Probabilistic** – uncertain |
| Estimates | **One** time estimate | **Three**: optimistic (TO), most likely (TM), pessimistic (TP) |
| Distribution | None | **Beta distribution** |
| Expected time | Given duration | TE = (TO + 4TM + TP)/6 |
| Variability | Not measured | SD = (TP − TO)/6; variance = SD² |
| Project duration | Length of critical path, certain | Sum of TE on critical path; variance = sum of variances; normal distribution |
| Output | Exact finish time, floats | **Probability** of finishing by a target date |
| Typical use | Construction, plant erection, maintenance | R&D, space and defence, new products |
| Cost side | Time–cost trade-off (crashing) built in | Mainly time-focused |

> **PERT formulas:** TE = (TO + 4TM + TP) / 6  |  σ = (TP − TO) / 6  |  Z = (T − TE) / σ

### Worked illustration (IGNOU data)

| Activity | TO | TM | TP | TE | Variance |
|---|---|---|---|---|---|
| A | 1 | 2 | 9 | (1 + 8 + 9)/6 = **3** | (8/6)² = 16/9 |
| B | 3 | 5 | 7 | **5** | (4/6)² = **4/9** |
| C | 2 | 4 | 12 | **5** | (10/6)² = **25/9** |

B and C have the **same expected time (5)**, but C is far more uncertain. CPM, with a single estimate, cannot show this; PERT can.

*Hypothetical extension:* if the critical path has TE = 20 weeks and σ = 2 weeks, the chance of finishing within 22 weeks is Z = (22 − 20)/2 = 1 → about **84%**.

> **Example:** CPM was developed by **DuPont and Remington Rand** (1957) for plant maintenance, where times were known. PERT was developed for the **US Navy's Polaris missile programme** (1958), where nobody knew exact times — which is why PERT uses three estimates (project management history, widely documented).

### Conclusion
Time scheduling turns a project idea into a workable timetable and shows where management attention is needed. **CPM** suits projects with known, repeatable durations and adds cost control; **PERT** handles uncertainty through three estimates and probability. Modern project software combines both.

Source: Block 2, Unit 8 – Planning and Control of Projects (8.4 Time Management of the Project; 8.5 CPM; 8.6 PERT; 8.7 Time–Cost Relationship)

---

## Q4. List the important factors that must be addressed in job design and briefly discuss the importance of each one.

### Introduction
**Job design is the planned structuring of the work done by a person or a team.** It answers what, who, where, when, why and how of a job.
Its aim is to meet the needs of the **organisation and technology** while also meeting the **personal needs** of the worker. Every job has a **work element** and a **human element** (physical, social and psychological).

```mermaid
mindmap
  root["Job design factors"]
    a["Degree of specialisation"]
    b["Design factors - ergonomics"]
    c["Environmental factors"]
    d["Organisational factors - work and rest"]
    e["Behavioural dimensions"]
    f["Socio-technical approach"]
```
*Figure: Six factors to address in job design (draw as a spider diagram in the exam)*

### 1. Degree of labour specialisation
- **Merits:** quick training, easy hiring, high output, easy control.
- **Demerits (if extreme):** boredom, fatigue, absenteeism, turnover, poor quality.
- **Importance:** the designer must pick the **right level**, not the maximum.

### 2. Design (technological) factors — ergonomics
- **Layout of equipment and seating** – start from the operator, using **anthropometric data** (body measurements); good posture; **principles of motion economy**.
- **Display design** – digital counters for exact readings; warnings by both sound and light.
- **Compatibility** – controls should move the "natural" way (clockwise = on/increase).
- **Control design** – crank, knob, lever, pedal or push-button chosen by force, speed and accuracy needed.
- **Importance:** fewer errors, less fatigue, more safety and output.

### 3. Environmental factors
- **Temperature and humidity** – outside the comfort zone, efficiency falls and accidents rise.
- **Vibration** – causes fatigue and injury (e.g., "white finger").
- **Noise** – irritation and hearing loss; control at source, absorb, use tree belts.
- **Lighting** – enough light, good contrast, no glare or flicker, suitable colours.
- **Importance:** a comfortable workplace keeps output steady and protects health.

### 4. Organisational factors — work–rest schedules
- Heavy work is measured by **energy use**. About **5 kcal/min** is acceptable.
- Above 5 kcal/min, work in cycles of about **10 minutes work and 7 minutes rest** (IGNOU).
- **Rest pauses and meal breaks** reduce fatigue; for light repetitive work the real problem is **boredom**.

### 5. Behavioural dimensions
| Method | What it does | Benefit |
|---|---|---|
| **Job enlargement** | Adds more tasks of similar level | Variety, task identity |
| **Job enrichment** | Adds planning and control duties | Responsibility, motivation |
| **Job rotation** | Moves workers between jobs | Less monotony, multi-skilling |
| **Participative design** | Workers help design jobs | Commitment, acceptance |

### 6. Socio-technical approach (Tavistock Institute — Eric Trist)
- **Jointly optimise** the technical system and the social system.
- Good job: optimum variety, a meaningful set of tasks, suitable work cycle, own standards and feedback, respected skill, visible contribution to the product.
- Group level: interlocking tasks and **autonomous work groups**.

> **Example:** Volvo's **Kalmar plant (Sweden, 1974)** replaced the long assembly line with teams that each built a large part of the car (Volvo history; a classic socio-technical case). In India, IT firms invest in **ergonomic chairs, adjustable desks and break reminders** to reduce back and eye strain in long screen jobs.

### Conclusion
Good job design balances **efficiency** (work element) with **human needs** (ergonomic, environmental, organisational and behavioural factors). Ignoring the human side raises fatigue, accidents and turnover. A socio-technical view delivers both productivity and a better quality of work life.

Source: Block 3, Unit 10 – Work and Job Design (10.6 Introduction to Job Design; 10.7 Design Factors; 10.8 Environmental Factors; 10.9 Organisational Factors; 10.10 Behavioural Dimensions)

---

## Q5. Critically examine: “Value Engineering is more of a human relations, team building and motivation programme than anything else.”

### Introduction
**Value Engineering (VE) is an organised, creative approach to find and remove unnecessary cost — cost that adds neither quality, use, life, appearance nor customer features (L.D. Miles).**
> **Value = Function (quality) / Cost**

The statement claims that VE is mainly about people. To examine it, we look at both its **human side** and its **technical side**.

### Arguments FOR the statement — the human side
1. **Built on teams** – VE uses **multi-disciplinary teams** (design, production, purchase, finance, marketing) led by a value engineer.
2. **Mudge's Job Plan – general phase** stresses human skills all through: good human relations ("**assistance in place of resistance**"), teamwork (put ego below the group), overcoming roadblocks, sound business judgement.
3. **Creativity** – brainstorming needs an open, non-threatening climate.
4. **Roadblocks are behavioural** – busy members, conservative teams, vested interests and fear of change.
5. **VE as a philosophy** – a "conditioning of mind" so every employee becomes **value-conscious**.
6. **Origin at GE** (World War II) was a team effort to find substitute materials.

### Arguments AGAINST — VE is much more

```mermaid
flowchart LR
    A["Information"] --> B["Function analysis"]
    B --> C["Creation - brainstorm"]
    C --> D["Evaluation"]
    D --> E["Investigation"]
    E --> F["Recommendation"]
```
*Figure: The VE Job Plan — a technical, step-by-step method (draw this as a simple box diagram in the exam)*

1. **A systematic technique** – a formal job plan plus tools such as the **function–cost matrix, value tests, FAST diagram and DARSIRI**.
2. **Function analysis** – finding basic and secondary functions and removing unneeded ones is technical work.
3. **Hard results** – lower cost **without** loss of quality, reliability or maintainability.
4. **Wide use** – products, processes, procedures, services, projects, purchase, packaging and distribution.
5. Human relations without analysis would create goodwill, **not value**.

| Human system (enabler) | Technical system (content) |
|---|---|
| Teams and coordination | Function analysis |
| Creative climate | Job plan phases |
| Motivation, top-management support | Cost data and value tests |
| Overcoming resistance | FAST diagram, evaluation matrix |

*Table: VE needs both halves (draw as a two-column table in the exam)*

### Critical view
The statement **over-simplifies**. Human relations, teamwork and motivation are the **enabling conditions** — without them VE fails. But the **content** of VE is a rigorous, function-based analytical method. VE **integrates a behavioural system with a technical system**.

> **Example:** At GE in the 1940s, **Lawrence D. Miles** was asked to find substitutes for scarce wartime materials. His team found that many substitutes did the same **function** at lower cost — a technical finding, achieved through teamwork (GE / SAVE International history). In India, public works and highway authorities now invite **value engineering proposals** from contractors to cut project cost without lowering quality.

### Conclusion
VE is best described as **"a team-based, organised creative technique for value improvement."** People make it work; function–cost analysis makes it worthwhile. Treating it only as a motivation programme would miss its real power — systematic cost reduction with full function.

Source: Block 3, Unit 11 – Value Engineering and Quality Assurance (11.1 Basic Concepts; 11.3 Functions and Value; 11.4 VE Job Plan; 11.7 Behavioural and Organisational Aspects)

---

## Q6. What do you understand by codification in materials management? Why is it important? Explain the structure and principles of an effective codification system.

### Introduction
**Codification is representing each item by a group of numbers and letters that shows its group, sub-group, type and dimensions.**
Like a **PIN code**, a code identifies each item uniquely and briefly. Codes usually have **8 to 13 digits** and may be based on the nature of items, end-use, source of supply or alphabetical order.

### Why is it important?
1. **Accurate identification** – separates items that share the same name.
2. **No duplication** in ordering and storing.
3. **Standardisation and variety reduction.**
4. **Efficient purchasing** – simple requisitions and orders; bulk buying.
5. **Better records and accounts** – fewer mistakes, correct pricing and valuation.
6. **Easy location** and inspection in stores.
7. **Easy computerisation** – computers handle codes better than long descriptions.

### Structure of a code (IGNOU 13-digit illustration)

```mermaid
flowchart LR
    A["1-2: Major group"] --> B["3-4: Sub-group"]
    B --> C["5-7: Dimensions"]
    C --> D["8: Minor variation"]
    D --> E["9: Storage location"]
    E --> F["10-11: User department"]
    F --> G["12: Product line"]
    G --> H["13: Accounts or purchase info"]
```
*Figure: Reading a 13-digit material code from left to right (draw this as a simple box diagram in the exam)*

**Worked example:** a black HB writing pencil coded **07.39.1236**

| Digit(s) | 07 | 3 | 9 | 1 | 2 | 3 | 6 |
|---|---|---|---|---|---|---|---|
| Meaning | Stationery | Pencil | Lead pencil | Black | HB | Writing | Price range |

**Systems in use:**
- **Brisch** – numeric, three blocks separated by points: major class → sub-class → detail (usually 7 digits).
- **Kodak** – 10 digits; first level based on source of supply; 100 basic classes; spare digits for future items.
- **Colour coding** – for cables, pipes and gas cylinders.

### Principles of an effective codification system

```mermaid
mindmap
  root["Good code"]
    a["Brief"]
    b["Logical"]
    c["Flexible"]
    d["Unique"]
    e["Easy to understand"]
    f["Clear symbols"]
    g["Uniform length"]
    h["Enough capacity"]
```
*Figure: Eight principles of good codification (draw as a spider diagram in the exam)*

1. **Brevity** – as few digits as possible.
2. **Logical** – suits users; a higher digit means a higher range.
3. **Flexibility** – new items fit in without disturbing old codes (like library codes).
4. **Uniqueness** – one item, one code.
5. **Easy to understand.**
6. **Clear symbols** – avoid look-alikes (O/0, I/1, S/5, Z/2) and sound-alikes (B, D, P, T; M, N).
7. **Uniform layout** – equal-length codes (001–199, not 1–199); long codes split into segments.
8. **Adequate capacity** – **C = S^p**. Three numeric positions give 10³ = **1,000** codes; two letter positions give 26² = 676.

**Limitations:** codes can become complicated; finish and tolerance are hard to code; wrong codes cause wrong issues; different buyers using different codes confuse vendors.

> **Example:** India's GST system classifies goods by the **HSN code** — the 6-digit international Harmonized System, extended to **8 digits** in India's customs tariff (CBIC). Like a store code, the first digits give the chapter (broad group) and later digits narrow down to the exact item. Indian Railways similarly identifies stores items by a numeric **PL (Price List) number**.

### Conclusion
A good codification system is the **common language of materials management**. It links purchase, stores, accounts and production, and it is the base for standardisation and computerised inventory control. Brief, logical, flexible and unique codes save money and errors every day.

Source: Block 4, Unit 13 – Standardization, Codification and Variety Reduction (13.3 Codification)

---

## Q7. Write short notes on any three of the following

### (a) Historical development of Operations Management
Operations management grew step by step, from factory efficiency to quality and services.

```mermaid
timeline
    title Milestones in Operations Management
    1776 : Adam Smith - division of labour
    1911 : Taylor - scientific management : Gilbreths - motion study
    1913 : Ford - moving assembly line : Gantt chart
    1924-1932 : Shewhart control charts : Wilson EOQ model 1928 : Dodge and Romig sampling tables : Hawthorne studies
    1950s : Operations research : Value engineering : CPM and PERT 1957-58
    1960s-70s : Services join - operations management : Systems approach
    1980s onward : JIT and Kanban : TQM and ISO 9000 : CAD CAM FMS : e-business
```
*Figure: Timeline of operations management (draw as a horizontal timeline in the exam)*

- **Charles Babbage (1832)** applied scientific methods to factory problems; **Tippett (1937)** introduced work sampling.
- **Elton Mayo's** Hawthorne studies added the human side.
- Late 1950s: **production management** became a discipline; late 1960s it extended to services as **operations management**.
- Recent: quality circles, group technology, **TQM** (Deming, Juran, Crosby), Internet-based operations.

**Takeaway:** OM moved from "make it faster" to "make it right, flexible and customer-focused".

Source: Block 1, Unit 1 – Operations Management — An Overview (1.9 Historical Development)

### (b) Gravity model for facility location
- Locates **one new facility** at the **centre of gravity** of existing sources and markets, to minimise transport cost.
- Assumes **straight-line (Euclidean) movement**; the median model assumes rectilinear movement.

> **Formulas:** X = ΣLi·ai / ΣLi ; Y = ΣLi·bi / ΣLi ; distance = √[(X − ai)² + (Y − bi)²]

**IGNOU Example 3.1 (loads in tonnes):**

| Point | (a, b) | Load L | L·a | L·b |
|---|---|---|---|---|
| S1 | (30, 70) | 30 | 900 | 2,100 |
| S2 | (20, 30) | 20 | 400 | 600 |
| S3 | (10, 60) | 15 | 150 | 900 |
| D1 | (40, 50) | 40 | 1,600 | 2,000 |
| D2 | (50, 40) | 10 | 500 | 400 |
| **Total** | | **115** | **3,550** | **6,000** |

X = 3,550/115 = **30.87**; Y = 6,000/115 = **52.17**. Transport cost at Rs 2 per tonne per unit distance ≈ **Rs 3,932**, lower than **Rs 4,700** under the median model at (30, 50).

**Limitations:** only one facility; every point assumed feasible; straight-line travel may be unrealistic.

**Takeaway:** a quick, data-based first answer to "where should the new warehouse go?"

Source: Block 1, Unit 3 – Facilities Location (3.6 Some Quantitative Models for Facility Location)

### (c) Examples of n jobs one machine case
- Arises when **many jobs wait for one facility**: cars at a service station, patients before one doctor, programs on one computer, jobs on a lathe, broken machines with one mechanic.
- **Makespan is fixed** (sum of processing times), so other criteria are used: mean flow time, lateness, tardiness, number of tardy jobs.

| Rule | Order jobs by | Best for |
|---|---|---|
| **FCFS** | Arrival | Fairness |
| **SPT** | Shortest time first | Mean flow time, waiting time, WIP, mean lateness |
| **WSPT** | ti/wi ascending | Weighted mean flow time |
| **EDD** | Earliest due date | Maximum lateness |
| **Hodgson** | Algorithm | Number of tardy jobs |

**IGNOU 8-job example:** SPT (4-8-1-3-7-2-5-6) gives mean flow time 191/8 = **23.9**, mean lateness **−3.6**, **4** tardy jobs, maximum lateness 22. EDD (2-1-3-5-4-6-7-8) gives mean flow time **32**, but maximum lateness only **9** (6 tardy jobs).

**Takeaway:** no single rule is best — choose the rule that matches the goal.

Source: Block 2, Unit 7 – Planning and Control for Job Shop Production (7.3 n Jobs One Machine Case)

### (d) Ergonomics
- **Ergonomics (human engineering / human factors engineering)** studies human abilities and limits to design tools, equipment and workplaces.
- **Aim:** fit the machine, software, environment and organisation to the people who use them.

```mermaid
flowchart TD
    A["Ergonomics"] --> B["Workplace and seating - anthropometry"]
    A --> C["Displays and controls - compatibility"]
    A --> D["Environment - heat, noise, light, vibration"]
    B --> E["Less fatigue and fewer errors"]
    C --> E
    D --> E
```
*Figure: Areas of ergonomics and their result (draw this as a simple box diagram in the exam)*

- **Benefits:** fewer accidents, faster learning, higher productivity and job satisfaction.
- *Example:* a tilted lathe or redesigned crane cab for better visibility; adjustable office chairs.

**Takeaway:** design the job for the human, not the human for the job.

Source: Block 3, Unit 10 – Work and Job Design (10.7 Design Factors; 10.8 Environmental Factors)

### (e) Taxonomy of waste
- **Waste** = any unnecessary input to, or unwanted output from, a system. **Taxonomy** = classifying waste so it can be managed systematically.

```mermaid
flowchart TD
    W["Taxonomy of waste"] --> A["By resource wasted"]
    W --> B["By source of origin"]
    W --> C["By property"]
    W --> D["By recoverability"]
    A --> A1["Material, energy, manpower, machine, time, money"]
    B --> B1["Agricultural, industrial, municipal, domestic, commercial, construction"]
    C --> C1["Hazardous and non-hazardous"]
    D --> D1["Recoverable and non-recoverable"]
```
*Figure: Four bases of classifying waste (draw this as a tree diagram in the exam)*

- Non-recoverable waste includes lost **manpower, capacity and time** — gone for ever.
- **Wastivity = Waste / Input**; Productivity = 1 − Wastivity. **Net wastivity** excludes recycled waste.

**Takeaway:** what is classified can be measured, and what is measured can be reduced.

Source: Block 4, Unit 14 – Waste Management (14.3 Taxonomy of Wastes; 14.4 Wastivity)
