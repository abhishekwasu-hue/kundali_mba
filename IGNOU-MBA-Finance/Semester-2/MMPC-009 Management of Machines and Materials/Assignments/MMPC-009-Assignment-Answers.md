# MMPC-009: Management of Machines and Materials — Assignment Answers

| Item | Details |
|---|---|
| Course Code | MMPC-009 |
| Course Title | Management of Machines and Materials |
| Assignment Code | MMPC-009/TMA/JAN/2026 |
| Session | January 2026 and July 2026 Sessions |
| Coverage | All Blocks |
| Last date | 30 April 2026 (January 2026 session); 31 October 2026 (July 2026 session) |
| Maximum Marks | 100 (5 questions; 20 marks each — standard IGNOU TMA weighting) |

> Note: Attempt all questions. These answers are written in simple exam language so that they can be hand-written. Read them, then write in your own handwriting (IGNOU does not accept typed/printed assignments).

---

## Q1. Explain the objectives of Operations Management. How does a service organization fix its performance objectives?

### Introduction
Operations Management (OM) is the management of the conversion (transformation) process through which inputs — men, machines, materials, money and information — are converted into goods or services that satisfy customer needs. Since every organisation (a cement plant or a bank) is a purposeful system, it must have clearly identified, properly structured and explicitly stated objectives. The objectives form a hierarchy: sub-goals lead to goals, goals lead to objectives and objectives lead to the mission of the organisation.

In general terms the objective of operations is **to produce goods or services of the required quality, in the required quantity, as per schedule, and at minimum cost**. Quantity, quality and time determine customer satisfaction; if these are provided at the lowest cost, the "value" of the output increases and the firm stays competitive. IGNOU groups these objectives into two categories: **performance objectives** and **cost objectives**.

### A. Performance Objectives
| Objective | Meaning |
|---|---|
| Efficiency / Productivity | Output per unit of input ("doing things right"). |
| Effectiveness | Whether the right set of outputs is being produced ("doing the right things"). |
| Quality | Extent to which the product/service satisfies customer needs and conforms to specifications. |
| Lead time | Manufacturing lead time or throughput time; reduced by cutting idle time, delays and waiting. |
| Capacity utilisation | Percentage utilisation of manpower, machines and other facilities. |
| Flexibility | Ability of the conversion process to produce a combination of outputs to satisfy varied customer needs. |

### B. Cost Objectives
High performance must be combined with low cost. Costs may be:
- **Explicit (visible) costs** — material, direct and indirect labour, scrap/rework, maintenance.
- **Implicit (hidden) costs** — inventory carrying cost, stock-out and lost-sales cost, cost of delayed delivery, material handling, inspection, grievances, downtime and opportunity costs.

For decision making, the manager should consider the **total relevant system cost** (visible + invisible) and its long-term implications, not only short-term savings.

### How a service organisation fixes its performance objectives
Service operations differ from goods production (Unit 1): services are intangible and cannot be stored, the customer participates in the process, production and consumption are simultaneous, services are heterogeneous, demand fluctuates hourly/daily, operations are labour-intensive and local, and a service once rendered cannot be taken back. Hence a service organisation translates the general objectives into customer-centred, measurable targets through the following steps:

1. **Understand the customer and the service bundle** — identify what the customer actually values (speed, courtesy, reliability, accuracy, ambience). Most outputs are a bundle of goods and services (e.g., a restaurant serves dosa-idli plus service).
2. **Define quality in terms of customer perception** — since two customers can perceive the same service differently, quality objectives are framed as service standards: e.g., "a cheque to be cleared within the same day", "complaint resolved within 48 hours".
3. **Set lead-time / waiting-time targets** — because the customer is present, waiting time is the most visible performance measure (queue length at a bank counter, OPD waiting time at a hospital, turnaround time of a flight).
4. **Capacity objectives matched to peak demand** — service output cannot be inventoried, so capacity (counters, beds, staff shifts) must be planned for variable demand; capacity is measured as bed-days for a hospital, man-hours per week for a bank branch, consultations per year for a consultancy.
5. **Flexibility objectives** — ability to customise (e.g., different loan products, personalised treatment) and to vary staffing with demand (part-time staff, appointments, off-peak pricing).
6. **Productivity / efficiency objectives** — customers served per employee, cost per transaction; technology and self-service (ATMs, online booking) are used to improve productivity in labour-intensive services.
7. **Dependability objectives** — keeping promises: on-time delivery, accuracy of bills, safety (airlines, hospitals).
8. **Benchmark and monitor** — compare with competitors, collect customer feedback, and revise standards periodically.

**Indian illustration:** Indian Railways sets objectives such as punctuality of trains, cleanliness ratings and online ticket-booking capacity (IRCTC) in tickets per minute; a private bank sets targets such as account opening in one day, ATM up-time and number of customers served per teller per hour.

### Conclusion
The basic objectives of OM — right quality, quantity, time and cost — are common to manufacturing and services. A service organisation, however, must express them as customer-experience measures (waiting time, reliability, courtesy, flexibility) because the customer is part of the process and the output cannot be stored or returned.

Source: Block 1, Unit 1 – Operations Management — An Overview (Sections 1.2 and 1.3)

---

## Q2. What is a batch production system? Describe how the optimum batch size is determined in batch production.

### Introduction
When a variety of products is to be made and the volume of each is not large enough to justify a separate production line, the products are made in **batches** using general-purpose machines. This is batch production — an intermediate system between job production and mass production.

### Meaning and features of batch production
- There is a **continuous demand** for certain products, but the **rate of production exceeds the rate of demand**, so the product is produced in lots (batches) and the machine is then switched to another product.
- General-purpose machines are used, arranged in a **process (functional) layout** — similar machines grouped in departments; each batch follows its own route.
- Material flow is more complex than in mass production; production time is longer.
- Two key scheduling questions: **(i) what should be the batch size?** and **(ii) in what sequence should batches be produced?**
- Examples: pharmaceutical tablets, readymade garments, bakery products, machine-tool components, paints.

**Advantages (process layout):** better machine utilisation (fewer machines), high flexibility in allocating men and machines, lower investment, greater job satisfaction due to variety, specialised supervision.
**Disadvantages:** longer and irregular flow lines (costly handling), complex production planning and control, longer total production time, large work-in-process inventory, space and capital locked in WIP, higher skill requirement.

### Determining the optimum batch size (Economic Batch Quantity — EBQ)
**Assumptions (single-product model):**
- Demand is continuous at **D** units per year.
- Production rate is **P** units per year, with **P > D**.
- Set-up cost per batch = **A** (independent of batch size Q).
- Unit variable cost = **C**; holding cost per unit per year **h = iC** (i = carrying cost rate).
- No shortages allowed.

**Inventory behaviour:** During production, inventory builds up at the rate (P − D); after the batch is complete it is depleted at rate D.
- Time to produce one batch: t = Q/P
- Maximum inventory: I_max = Q(1 − D/P)
- Average inventory: Q/2 × (1 − D/P)

**Total annual cost:**

  TC(Q) = C·D + (A·D/Q) + (iC/2)·Q·(1 − D/P)

The set-up cost (A·D/Q) falls as Q increases (favours large batches) while the carrying cost rises with Q (favours small batches). Differentiating TC with respect to Q and equating to zero gives:

  **Q\* = √[ 2AD / ( iC (1 − D/P) ) ]**

At Q\*, annual set-up cost equals annual carrying cost. The total-cost curve is flat near the optimum and steeper on the left, so in practice a range of batch sizes around Q\* (within, say, k times minimum cost) is acceptable and Q\* may be rounded to suit storage, machine or procurement constraints.

### Worked illustration (IGNOU Example 6.1)
Consumption = 500 units/month → D = 6,000 per year; production = 1,500 units/month → P = 18,000 per year; set-up cost A = Rs 2,000 per batch; holding cost h = Rs 100 per unit per year; item cost C = Rs 1,000.

| Step | Working | Result |
|---|---|---|
| 1 − D/P | 1 − 6,000/18,000 | 0.6667 |
| Q\* | √[2 × 2,000 × 6,000 / (100 × 0.6667)] = √360,000 | **600 units** |
| Number of batches/year | 6,000 / 600 | 10 |
| Annual set-up cost | 2,000 × 10 | Rs 20,000 |
| Annual holding cost | (100/2) × 600 × 0.6667 | Rs 20,000 |
| Annual item cost | 1,000 × 6,000 | Rs 60,00,000 |
| Production run per batch | 600 / 1,500 per month | 0.4 month |
| Cycle length | 600 / 500 per month | 1.2 months |

**Total relevant cost = Rs 40,000 per year; total annual cost including item cost = Rs 60,40,000.**

### Multi-product case (common cycle)
When n products share one machine, individual EBQs may not fit together (one product runs out before another's turn). IGNOU therefore uses a **common cycle time T** for all products:
- Feasibility check: Σ (Dj/Pj) ≤ 1 (if it is, say, 2.4, at least 3 machines are needed).
- Optimum common cycle: **T\* = √[ 2ΣAj / Σ iCj·Dj(1 − Dj/Pj) ]**, and batch size of each product Qj = T\* × Dj.

### Conclusion
Batch production gives flexibility to make many products on common facilities. Its main planning decision — batch size — is settled by balancing set-up cost against inventory carrying cost through the EBQ formula, extended to a common-cycle model when several products share a machine.

Source: Block 2, Unit 6 – Planning and Control for Batch Production (Sections 6.1–6.3)

---

## Q3. Under what circumstances would you use PERT as opposed to CPM in project management? Give some examples of projects where each would be more applicable than the other.

### Introduction
A project is a set of inter-related, non-repetitive activities organised for a common goal (e.g., erecting a plant, launching a satellite). Network techniques show these inter-relationships and help in time management. IGNOU classifies projects by the **nature of activity times**: (1) projects where activity times can be estimated with sufficient certainty — handled by **CPM (Critical Path Method)**; and (2) projects with a high degree of uncertainty about activity times — handled by **PERT (Programme Evaluation and Review Technique)**.

### CPM in brief
- Activity durations are **deterministic** (one time estimate).
- Computes earliest start (ES), earliest finish (EF), latest start (LS), latest finish (LF) and **float/slack** for each activity.
- Identifies the **critical path** — the longest path; delay in any critical activity delays the whole project.
- Activity oriented; also used for **time–cost trade-off (crashing)** — reducing duration by spending more on critical activities — and resource allocation.

### PERT in brief
- Used when it is unrealistic to assume known activity times, e.g., R&D projects.
- Three time estimates per activity: optimistic (TO), most likely (TM), pessimistic (TP), based on a Beta distribution.
- Expected time **TE = (TO + 4TM + TP)/6**; variance **V = [(TP − TO)/6]²**.
- Expected project duration = length of critical path using TE; project variance = sum of variances of critical activities; project duration is treated as **normally distributed**, so the **probability of completing by a target date** can be estimated: Z = (Target − Expected)/SD.
- Event oriented; deals with uncertainty.

### When to use PERT rather than CPM
| Circumstance | Prefer |
|---|---|
| New, first-of-its-kind work with no past data | PERT |
| Activity times uncertain/variable (research, design, testing) | PERT |
| Management wants probability of meeting a deadline | PERT |
| Repetitive/familiar work with reliable time standards | CPM |
| Cost of time-reduction (crashing) is important | CPM |
| Resource levelling, contract scheduling of construction | CPM |

### Illustration of PERT
In IGNOU's example, critical activities B, E, F, H have variances 25/9, 16/9, 1/9 and 1/9. Expected duration = 17 weeks; project variance = 43/9 = 4.78; SD = √4.78 ≈ 2.19 weeks. Probability of finishing in 19 weeks: Z = (19 − 17)/2.19 = 0.91 → about 82%. Such a probability statement is impossible in CPM.

### Examples
**PERT is more applicable:**
- Launching a space vehicle or satellite (e.g., ISRO missions) — PERT itself originated in the US Navy Polaris missile programme (1958).
- Developing a new drug or vaccine; new product development in R&D.
- Software development of a new system, research projects, organising a first-time international event.

**CPM is more applicable:**
- Construction of a building, road, bridge or metro station.
- Erection/commissioning of a manufacturing plant.
- Preventive maintenance or shutdown overhaul of a chemical plant or refinery (CPM was developed by Du Pont for plant maintenance, 1957).
- Annual repeat events — conducting an examination, organising a tea party, installing standard machinery.

### Conclusion
Both techniques use the same network logic. CPM is chosen when activity times are known and cost-time trade-off matters; PERT is chosen when times are uncertain and the manager needs to estimate the probability of completing the project on time. In practice many organisations use a combined PERT/CPM approach.

Source: Block 2, Unit 8 – Planning and Control of Projects (Sections 8.2, 8.4–8.7)

---

## Q4. What do you understand by ‘Capacity’? Differentiate between licensed capacity and rated capacity of a plant.

### Introduction
Capacity decisions reveal the operations strategy of an organisation because creating capacity always needs investment — machines in a factory, beds in a hospital, counters in a bank.

### Meaning of capacity
IGNOU defines capacity as **"the limiting capability of a productive unit to produce within a stated time period"**. This capability depends on the **intensiveness of use**: by working seven days instead of six, by overtime, or by working two or three shifts instead of one, capacity of the same unit can be increased.

Key points:
- When a process consists of many sub-processes, the capacity of the system is governed by the **weakest link (bottleneck)**. Strengthening it through balancing equipment or subcontracting increases the capacity of the whole unit.
- **Design capacity** is the rate of output under full-scale operating conditions.
- **Rough-cut capacity planning** checks whether the master production schedule is feasible with available capacity.

### Measures of capacity
| Organisation | Measure |
|---|---|
| Textile mill | Metres of cloth per day |
| Automobile company | Vehicles per month |
| Thermal power plant | Megawatts |
| Hospital | Bed-days per month |
| Bank branch | Man-hours per week |
| Trucking company | Tonne-km per day |
| Job shop | Available units of the limiting resource per day |

### Types of capacity
1. **Licensed capacity** — the capacity licensed or permitted by the concerned government authority.
2. **Installed capacity** — the capacity provided when the plant was installed (as per equipment design).
3. **Rated capacity** — capacity based on the highest production rate established by actual trials.

### Licensed vs Rated capacity
| Basis | Licensed capacity | Rated capacity |
|---|---|---|
| Meaning | Output permitted by government licence/approval | Highest output actually demonstrated in trial runs |
| Determined by | Government authority (statutory) | Technical performance of plant, established by trials |
| Nature | Legal/administrative limit | Technical/engineering limit |
| Purpose | Regulation of industrial capacity, pollution, resource allocation | Production planning, scheduling, capacity utilisation |
| Relation to actual plant | May be higher or lower than what plant can produce | Reflects real capability of installed machines |
| Change | Needs fresh approval/endorsement | Can rise through debottlenecking, better methods, more shifts |
| Example | Earlier Industrial Licensing regime in India fixed tonnes of cement/sugar a unit could produce; today environmental consent may limit capacity | A cement plant installed for 1 MTPA achieving 1.1 MTPA in performance trials |

**Interpretation:** If rated capacity exceeds licensed capacity, the firm cannot legally produce the extra output without permission; if licensed capacity exceeds rated capacity, the firm needs investment or balancing equipment to use its licence. After the 1991 de-licensing, licensed capacity is relevant mainly for a few reserved/regulated industries and environmental consents.

### Conclusion
Capacity is a time-based, intensity-dependent limit on output. Licensed capacity is the legal ceiling, installed capacity the design provision, and rated capacity the demonstrated technical ceiling; the capacity planner must reconcile all three with forecast demand.

Source: Block 3, Unit 9 – Capacity Planning (Sections 9.2 and 9.3)

---

## Q5. Define standardisation and explain its significance in materials management. Discuss the benefits of standardisation with respect to economy, efficiency, safety, quality control, communication, and environmental protection, and examine its limitations in the context of changing consumer preferences and product innovation.

### Introduction
Large organisations handle thousands — sometimes lakhs — of stores items. Many of them differ only slightly in size, grade or quality. Standardisation, together with classification and codification, brings order to this variety.

### Definition
IGNOU defines standardisation as **"the process of formulating and applying rules for an orderly approach to a specific activity for the benefit and with the cooperation of all concerned, in particular for the promotion of optimum overall economy, taking due account of functional conditions and safety requirements."** A **standard** is a model or agreed rule established by authority, consensus or custom. Standards exist at individual, departmental, company, industry, national (BIS) and international (ISO) levels.

Standardisation logically leads to **simplification or variety reduction** — eliminating unnecessary varieties and fixing the most economical sizes, grades, shapes and colours.

### Significance in materials management
- Specifying items clearly for purchase (market grades, commercial standards, performance specifications).
- **Interchangeability of parts** and easier replacement.
- **More suppliers** can supply a standard item → better availability, price and delivery.
- **Routine purchasing**, rate/running contracts, economic lot sizes at supplier's end.
- **Fewer items, less stock and fewer obsolete items**.
- **Less inspection** — items with ISI mark are often checked only on a sample basis.
- Also applies to forms, procedures and reports in purchase and stores.

**Process of variety reduction (IGNOU):** list all items → classify by function and dimension → group similar items → choose the most representative dimension → compare with national/international standards; adopt them if performance is satisfactory, otherwise adopt a company standard.

### Benefits
| Aspect | Benefit |
|---|---|
| **Economy** | Lower inventory, bulk buying, cost reduction, minimum human effort, conservation of scarce materials; easier sourcing and spares. |
| **Efficiency** | Fewer inventory items; simpler planning, storage and handling; routine purchase; interchangeable parts reduce downtime. |
| **Safety** | Standards protect human life — e.g., helmets as PPE for workers, firefighters and two-wheeler riders; standards for electrical appliances, LPG cylinders. |
| **Health** | Standards for infant food and food products limit harmful substances. |
| **Quality control** | Specifications clearly spelt out, inspection simplified; hallmarking of gold and silver prevents fraud; standards build confidence in export markets. |
| **Communication** | Common standards for weights, measures and traffic signals allow communication across cultures and languages; common codes/specifications avoid misunderstanding between user, buyer and supplier. |
| **Environmental protection** | Limits on toxic emissions from industries and vehicles (e.g., Bharat Stage emission norms), standards for effluents and packaging. |

India's **Bureau of Indian Standards (BIS)** had developed more than 20,000 standards covering raw materials, components and finished products by 2021.

### Limitations — changing consumer preferences and innovation
1. **Change in public taste, fashion and trends** can seriously hurt a company producing only a standardised range (e.g., a garment or footwear maker with rigid designs).
2. **Reduced variety** for consumers, who increasingly want customised and personalised products.
3. **Hampers product development** — monotony and inflexibility of the product range slow innovation; standards may lock a firm into older technology.
4. **Worker boredom** due to repetitive routine.
5. **Cost of change** — once dies, tools and suppliers are standardised, switching to new designs is expensive.

**Balancing approach:** Modern firms standardise **components and platforms** while differentiating the **final product** — modular design, common platforms in the automobile industry, and periodic review of standards. Thus standardisation and innovation can co-exist.

### Conclusion
Standardisation is a powerful tool of materials management that yields economy, efficiency, safety, quality and better communication, and also protects the environment. However, it must be applied with flexibility and reviewed regularly so that it does not block responsiveness to changing customer preferences and innovation.

Source: Block 4, Unit 13 – Standardisation, Codification and Variety Reduction (Section 13.4)
