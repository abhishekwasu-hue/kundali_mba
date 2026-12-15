# MMPC-009: Management of Machines and Materials — Solved Question Paper, June 2026 (Term-End Examination)

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)
**Note:** Attempt any five questions. All questions carry equal marks (20 each).

> Model answers prepared from the IGNOU MMPC-009 blocks. In the exam, write ~3–4 pages for each full question; for short notes write ~1 page each.

---

## Q1. “On the whole, development effort is innovative vis-à-vis research which is more inventive — the thrust being on developing new product ideas, technologies and processes.” Discuss.

**Introduction.** Product selection in any organisation is backed by Research and Development (R&D). Though spoken of together, research and development are different in nature, timing and effort.

**Research — inventive.** Research generates *new knowledge*: new product ideas, new technologies, new processes. It is creative and exploratory, has high uncertainty and long gestation, and may or may not lead to a commercial product. Research establishes that an idea is technically feasible and economically viable. Example: the invention of the transistor, or discovery of a new drug molecule.

**Development — innovative.** IGNOU defines product development as "the work contributing towards improvement in the existing knowledge by way of improved ideas, systems and techniques". It takes the researched idea and modifies or extends it to improve functioning, cost and value-for-money; it improves performance, adds options and features, and creates variants of the basic product. Example: successive models of a smartphone or a car (new variants, better mileage, added safety features).

**Development effort over the product life cycle (IGNOU Figure III):**
| PLC stage | Nature of development effort |
|---|---|
| Introduction | Starts after research has established, evaluated and refined the idea; rises as performance is improved/debugged |
| Growth | Continues to rise — mainly providing options and features |
| Maturity | Development effort peaks, then declines; variants are offered to lengthen the life cycle |
| Decline | Product extensions until the product is withdrawn |

Thus development is an **ongoing process from launch till withdrawal**, while research is concentrated before launch.

**Comparison**
| Basis | Research | Development |
|---|---|---|
| Nature | Inventive — creates new knowledge | Innovative — improves/applies knowledge |
| Output | New ideas, technologies, processes | Improved performance, features, variants, lower cost |
| Uncertainty/risk | Very high | Moderate |
| Timing | Before product launch | Throughout product life |
| Effort/expenditure today | Smaller share | Larger share |

**Why development now gets more effort.** (i) New products (e.g., colour TV) are more complex and need longer debugging; (ii) research has become very expensive and firms are under pressure to commercialise ideas early. **Risk of this shift:** a firm neglecting research becomes vulnerable to technological breakthroughs that create a whole new generation of products (e.g., film cameras overtaken by digital imaging). Therefore the **trade-off between research and development is an important strategic decision**.

**Conclusion.** Research invents; development innovates. A firm needs both — research for long-term technological leadership and development for continuous improvement, variety and competitiveness of existing products.

---

## Q2. “An assembly line is relatively inflexible.” Explain. How, by using the notion of modular production or group technology, can flexibility be attained in a flow shop configuration?

**Introduction.** Mass production on assembly lines (product layout) is justified when volume is large and variety small. Its efficiency comes at the cost of flexibility.

**Why assembly lines are inflexible**
1. **Product dictates the layout** — machines and stations are arranged in the sequence of operations of one product; a design change may require major re-layout.
2. **Special-purpose, dedicated equipment** — high investment, difficult to use for other products.
3. **Balanced for fixed work-element times and one cycle time** — any change in product mix or volume upsets line balance; the pace is set by the bottleneck station.
4. **Breakdown of one station stops the whole line** — buffers and maintenance are needed.
5. **Multi-product lines lose efficiency** — station times and efficiencies vary by product (IGNOU example: 73% and 100% for two products on the same line); wide variation may require separate lines.
6. **Narrow, repetitive jobs** — workers become "a cog in the machine", causing boredom and resistance to change.

**Modular production.** Instead of specialising in whole products, the firm specialises in **modules** — parts or sub-assemblies that are common to several products or services. Because one module is used in many products, it accumulates enough volume to justify a flow shop, while the variety is created at the final assembly by combining modules differently. It also enlarges the worker's job — assembling a complete module reduces monotony and gives a sense of accomplishment (job enrichment). Example: a common engine/platform used across several car models; standard PCB modules used in different TV models.

**Group technology (GT).** GT specialises in **families of similar parts**. Parts requiring mainly turning (shafts) form one family; parts needing grinding and drilling (plates) form another. Machines are then rearranged so that each **cell** produces one family — converting a process layout into a GT/cellular layout. Each cell behaves like a small flow line for its family. GT affects component manufacture, not final assembly.

**How flexibility is achieved**
| Lever | Effect |
|---|---|
| Commonality of modules/parts | High volume for each module → flow economy, yet many end-products |
| Part families and cells | Flow-shop efficiency with batch variety; less set-up time, handling and WIP |
| Mixed-model lines with a common precedence diagram | Same line runs similar products |
| Buffers, multi-skilled workers, automation/robotics (programmable) | Cope with variation and model change |

**Conclusion.** Assembly lines trade flexibility for efficiency. Modular production and group technology restore much of the flexibility by building volume at module/part-family level, allowing variety at the final stage — the basis of modern flexible and cellular manufacturing.

---

## Q3. Explain the significance of time scheduling in project management. Also, differentiate between CPM and PERT with respect to activity time estimation.

**Introduction.** A project is a set of inter-related activities organised for a common objective (e.g., building a plant). Time management is a major requirement of project management.

**Significance of time scheduling**
1. Produces a **feasible schedule** — an activity is scheduled only after all its predecessors, and the project is completed at the earliest possible time.
2. Identifies **critical activities** whose delay delays the project, so management attention is focused on them.
3. Computes **floats/slacks** of non-critical activities, allowing flexibility in using resources.
4. Basis for **resource allocation and levelling** (manpower, equipment, materials).
5. Basis for **time–cost trade-off and crashing** — deciding which activities to expedite at least cost.
6. Enables **monitoring, updating and control** — comparing actual progress with schedule.
7. Helps **coordination** among contractors, suppliers and departments, and helps meet contractual deadlines and avoid penalties/cost overruns.

**CPM vs PERT — activity time estimation**
| Basis | CPM | PERT |
|---|---|---|
| Nature of activity time | Deterministic — known with certainty | Probabilistic — uncertain |
| Number of estimates | One (single time estimate) | Three: optimistic (TO), most likely (TM), pessimistic (TP) |
| Underlying distribution | None | Beta distribution |
| Expected time | Given duration | TE = (TO + 4TM + TP)/6 |
| Variability | Not measured | SD = (TP − TO)/6; Variance = [(TP − TO)/6]² |
| Project duration | Length of critical path, certain | Expected duration = sum of TE on critical path; variance = sum of variances on critical path; normal distribution |
| Output | Exact completion time, floats | Probability of completion by a target date (Z = (T − TE)/σ) |
| Typical use | Construction, plant erection, maintenance (repetitive) | R&D, space launch, new product development |
| Cost aspect | Time–cost trade-off (crashing) built in | Mainly time-oriented |

**Illustration.** In IGNOU's example, activity A has TO = 1, TM = 2, TP = 9: TE = (1 + 8 + 9)/6 = 3 weeks; SD = 8/6 = 4/3. Activity B with 3, 5, 7 and another with 2, 4, 12 both have TE = 5, but the second is more uncertain (variance 25/9 vs 4/9) — something CPM cannot show.

**Conclusion.** Time scheduling is the core of project control. CPM suits projects with known durations; PERT handles uncertainty through three estimates and probability statements.

---

## Q4. List the important factors that must be addressed in job design and briefly discuss the importance of each one.

**Introduction.** Job design is "the consciously planned structuring of work effort performed by an individual or a team". It answers what, who, where, when, why and how of the work. Its objective is to meet the requirements of the organisation and technology while satisfying the personal needs of the job-holder. Job design has a **work element** and a **human element** (physiological, social and psychological).

**1. Degree of labour specialisation.** Specialisation gives quick training, easy recruitment, high output and control; but extreme specialisation causes boredom, fatigue, absenteeism, turnover and quality problems. The designer must choose an appropriate level.

**2. Design (technological) factors — ergonomics**
- *Layout of equipment and seating* — design should start with the operator using anthropometric data; good seating supports posture; principles of motion economy.
- *Instrument display design* — digital counters for quantitative reading, warning signals (audio + visual).
- *Compatibility* — controls should match natural movements (clockwise = on); reduces learning time and accidents.
- *Control design* — choose crank, handwheel, knob, lever, joystick, pedal or push-button as per force, speed and accuracy.
*Importance:* fewer errors, less fatigue, higher productivity and safety.

**3. Environmental factors**
- *Temperature and humidity* — efficiency falls and accidents rise outside the comfort zone.
- *Vibration* — causes fatigue and physical damage (e.g., "white finger").
- *Noise* — fatigue, irritation, hearing loss; control at source, absorption, tree belts.
- *Visual environment* — adequate illumination, contrast, absence of glare and flicker, colour schemes.
*Importance:* a comfortable environment sustains output and protects health.

**4. Organisational factors — work–rest schedules.** Heavy work is measured by energy expenditure; about 5 kcal/min is acceptable; for work above 5 kcal/min, cycles of about 10 minutes work and 7 minutes rest are recommended. Rest pauses and meal breaks reduce fatigue; for light repetitive work the problem is boredom.

**5. Behavioural dimensions**
- *Job enlargement* — more variety, autonomy, task identity and feedback.
- *Job enrichment* — involving workers in planning, organising and controlling their work.
- *Job rotation* — moving workers through jobs for short periods.
- *Participative job design.*
*Importance:* motivation, job satisfaction, lower absenteeism.

**6. Socio-technical approach (Tavistock Institute — Eric Trist).** Jointly optimise technology and social system: optimum variety, meaningful pattern of tasks, optimum work cycle, scope for setting standards and feedback, inclusion of auxiliary tasks, respect-worthy skill, perceivable contribution to the product; at group level, interlocking tasks and autonomous groups.

**Conclusion.** Good job design balances efficiency (work element) with human needs (ergonomic, environmental, organisational and behavioural factors). A socio-technical view delivers both productivity and quality of work life.

---

## Q5. Critically examine: “Value Engineering is more of a human relations, team building and motivation programme than anything else.”

**Introduction.** Value Engineering (VE)/Value Analysis is "an organised creative approach which has for its purpose the efficient identification of unnecessary cost, i.e., cost which provides neither quality, nor use, nor life, nor appearance, nor customer features" (L.D. Miles). Value = Function (quality)/Cost.

**Arguments supporting the statement (human side of VE)**
1. **Basic foundation of VE is the effective use of people in teams** — multi-disciplinary teams (design, production, purchase, finance, marketing) coordinated by a value engineer.
2. **General phase of Mudge's Job Plan** stresses human techniques throughout: use good human relations ("assistance in place of resistance"), inspire teamwork (subordinate ego to the group), work on specifics, overcome roadblocks, apply good business judgement.
3. **Creativity** — brainstorming in the creation phase needs an open, non-threatening climate.
4. **Roadblocks are behavioural** — members are busy with other jobs, teams may be conservative and avoid decisions, individuals may have vested interests and resist change.
5. **VE as a philosophy** — "conditioning of mind" so that every employee becomes value-conscious; it provides a vehicle for dialogue and documents the rationale behind decisions.
6. Origin at GE (World War II) itself was a committee/team exercise in finding substitute materials.

**Arguments against (VE is much more than that)**
1. **It is a systematic, function-oriented technique** with a formal job plan — information, function, creation, evaluation, investigation and recommendation phases — plus tools such as function–cost matrix, value tests, FAST diagrams, DARSIRI.
2. **Function analysis** — identifying basic and secondary functions and eliminating unnecessary ones is technical work.
3. **Hard economic results** — cost reduction without sacrificing quality, reliability, maintainability; distinguished from conventional cost reduction by being function-oriented, creative and multi-disciplinary.
4. **Applicable to products, processes, procedures, services and projects**, including purchase, design, packaging and distribution.
5. Human relations alone without technical analysis would produce goodwill but not value improvement.

**Critical view.** The statement over-simplifies. Human relations, teamwork and motivation are the *enabling conditions* — without them VE fails — but the *content* of VE is a rigorous, function-based analytical and creative methodology. VE thus integrates a technical system with a behavioural system.

**Conclusion.** VE is best described as "a team-based, organised creative technique for value improvement". Its success depends equally on people (organising for VE, decision-making, top management support) and on systematic function-cost analysis.

---

## Q6. What do you understand by codification in materials management? Why is it important? Explain the structure and principles of an effective codification system.

**Meaning.** "Codification is a process of representing each item by a group of numbers and alphabets indicating the group, the sub-group, the type and the dimensions of the item." Like a PIN code, it identifies each item uniquely and concisely. Codes typically have 8 to 13 digits. Codes may be based on nature of items, end-use, source of purchase or alphabetical listing.

**Importance / objectives**
1. Accurate and logical identification — distinguishes items with the same name.
2. Prevention of duplication in ordering and storage.
3. Standardisation and variety reduction.
4. Efficient purchasing — simple requisitions and purchase orders; bulk buying.
5. Efficient recording and accounting — fewer mistakes, better pricing and valuation.
6. Easy location, indexing and inspection in stores.
7. Easy computerisation — computers handle codes better than long descriptions.

**Structure (IGNOU illustration of a 13-digit code)**
| Digits | Meaning |
|---|---|
| 1–2 | Major group (raw material, spares, tools, stationery...) |
| 3–4 | Sub-group (ferrous, non-ferrous...) |
| 5–7 | Dimensional characteristics |
| 8 | Minor variations |
| 9 | Location of storage |
| 10–11 | User department |
| 12 | Product/product line using the item |
| 13 | Other accounting/purchase information |

Example: a black HB writing pencil coded **07.39.1236** — 07 stationery, 3 pencil, 9 lead pencil, 1 black, 2 HB, 3 writing, 6 price range.

**Systems:** *Brisch* (numeric, three blocks separated by decimal points: major class → sub-class → detail; typically 7 digits) and *Kodak* (10-digit, first level based on source of supply, 100 basic classes, digits left unassigned for future expansion); colour coding for cables, pipes.

**Principles (essential features)**
1. **Brevity** — minimum digits.
2. **Logical** — fits users' needs; higher digit = higher range.
3. **Flexibility** — new items accommodated without disturbing existing codes (like library codes).
4. **Uniqueness** — one code, one item.
5. **Easy understandability.**
6. **Proper choice of symbols** — avoid look-alike characters (O/0, I/1, S/5, Z/2) and sound-alike letters (B, D, P, T; M, N).
7. **Uniform layout** — equal-length codes (001–199 rather than 1–199); long codes split into segments.
8. **Adequate capacity** — C = S^p (e.g., 3 numeric positions → 10³ = 1,000 codes).

**Limitations:** complicated codes, difficulty in coding finish/tolerance, wrong identification, different codes by different buyers confuse vendors.

**Conclusion.** A well-designed codification system is the language of materials management — it links purchase, stores, accounts and production and is the foundation for standardisation and computerised inventory control.

---

## Q7. Write short notes on any three of the following

### (a) Historical development of Operations Management
- **1776** Adam Smith — division of labour; **1832** Charles Babbage — scientific methods for factory problems.
- **F.W. Taylor** (from 1878; *Principles of Scientific Management*, 1911) — father of scientific management.
- **Gilbreths** — motion study, therbligs (1911); **Henry Ford** — moving assembly line (1913); **Henry Gantt** — Gantt chart (1913); Harrington Emerson — efficiency/organisation.
- **Wilson's EOQ** (1928); **Shewhart** — control charts (1924); Dodge & Romig — sampling tables (1931).
- **Elton Mayo** — Hawthorne studies (human relations); **Tippett** — work sampling (1937).
- Around **1950** — Operations Research and Value Engineering (L.D. Miles); **1958** — CPM and PERT.
- Late 1950s production management as a discipline; late 1960s extended to services ("operations management"); 1970s systems approach.
- Recent: JIT/Kanban, quality circles, GT, FMS, CAD/CAM, TQM (Deming, Juran, Crosby), ISO 9000, Internet/e-business.

### (b) Gravity model for facility location
- Locates a single new facility at the **centre of gravity** of existing supply sources and markets so as to minimise transport cost.
- Assumes **Euclidean (straight-line) movement**, unlike the median model which assumes rectilinear movement.
- Distance De = √[(X − ai)² + (Y − bi)²].
- Location: **X = ΣLi·ai / ΣLi**, **Y = ΣLi·bi / ΣLi**, where Li = loads.
- **Illustration (IGNOU Example 3.1):** S1 (30,70) 30 t; S2 (20,30) 20 t; S3 (10,60) 15 t; D1 (40,50) 40 t; D2 (50,40) 10 t. ΣL = 115.
  X = (900 + 400 + 150 + 1,600 + 500)/115 = 3,550/115 = **30.87**; Y = (2,100 + 600 + 900 + 2,000 + 400)/115 = 6,000/115 = **52.17**.
  Transport cost at Rs 2/ton/unit distance ≈ **Rs 3,932**, lower than Rs 4,700 under the median model at (30, 50).
- Limitations: single facility, every point assumed feasible, straight-line movement may be unrealistic.

### (c) Examples of n jobs one machine case
- Occurs when many jobs wait for one facility: cars at a service station, patients before a doctor, programs on a computer, jobs on a lathe, broken-down machines with one mechanic.
- Makespan is fixed (sum of processing times), so other criteria are used — mean flow time, lateness, tardiness, number of tardy jobs.
- **Rules:** FCFS (fairness), **SPT** (minimises mean flow time, mean waiting time, mean WIP and mean lateness), **WSPT** (ti/wi ascending, minimises weighted mean flow time), **EDD** (minimises maximum lateness), **Hodgson's algorithm** (minimises number of tardy jobs).
- **IGNOU example (8 jobs):** SPT sequence 4-8-1-3-7-2-5-6 gives mean flow time 191/8 = 23.9, mean lateness −3.6, 4 tardy jobs, maximum lateness 22. EDD sequence 2-1-3-5-4-6-7-8 gives mean flow time 32, maximum lateness only 9, but 6 tardy jobs.

### (d) Ergonomics
- Also called human engineering / human factors engineering — the study of human abilities and limitations in designing tools, equipment and workplaces.
- Objective: match machine, software, environment and organisation to the characteristics of the people who use them.
- Areas: equipment and seating layout using anthropometric data; display design (digital counters, warnings); control–display compatibility; control design (cranks, knobs, levers, pedals); environment — temperature, humidity, noise, vibration, lighting, glare, colour.
- Benefits: lower fatigue and errors, fewer accidents, faster learning, higher productivity and job satisfaction. Example: tilted lathe or redesigned crane cab for better visibility.

### (e) Taxonomy of waste
- Waste = any unnecessary input to or undesirable output from a system. Taxonomy = classification of waste for systematic waste management.
- Four bases (IGNOU):
  1. **Resource wasted** — material, energy, manpower, machine/capacity, time, money, etc.
  2. **Source of origin** — agricultural, industrial, municipal, domestic, commercial, construction and demolition.
  3. **Property** (material waste only) — hazardous and non-hazardous.
  4. **Recoverability** — recoverable (material/energy reusable) and non-recoverable (manpower, capacity, time lost for ever).
- Related measure: **Wastivity = Waste/Input**; Productivity = 1 − Wastivity; gross vs net wastivity (net excludes recycled waste).
