# MMPC-019 : Total Quality Management – Solved Assignment

| | |
|---|---|
| **Course Code** | MMPC-019 |
| **Course Title** | Total Quality Management |
| **Assignment Code** | MMPC-019/TMA/JAN/2026 |
| **Sessions** | January 2026 and July 2026 |
| **Coverage** | All Blocks |
| **Last date** | 30 April 2026 (January 2026 session); 31 October 2026 (July 2026 session) |
| **Maximum Marks** | 100 (5 questions; 20 marks each, as per the usual IGNOU TMA pattern) |

> Model answers based on the IGNOU MMPC-019 blocks. Write them in your own handwriting and add examples from your own workplace where possible.

---

## Q1. A small manufacturing organization plans to modernize its production process. Discuss two total quality management tools it should adopt.

### Introduction
Modernising production is not only about buying new machines. Unless the new process is **stable, capable and continuously improved**, modern equipment will still turn out defects. TQM offers simple statistical and management tools that even a small firm can use at low cost. Kaoru Ishikawa formalised the **seven quality control (7 QC) tools**: flowchart, histogram, Pareto chart, cause-and-effect diagram, scatter diagram, run chart and control chart. He claimed they can solve the large majority of shop-floor quality problems.

For a small manufacturer, I recommend two tools that complement each other:
1. **Pareto analysis with a cause-and-effect (fishbone) diagram**, to *find and remove* the main causes of defects.
2. **Statistical Process Control (SPC) using control charts**, to *keep* the modernised process stable and capable.

### Tool 1: Pareto chart and cause-and-effect diagram

**Pareto chart.** This is a bar chart of problem categories arranged from the most frequent to the least frequent, with a cumulative-percentage line. It is based on Vilfredo Pareto's observation and Juran's idea of the **"vital few and trivial many"**: roughly 80% of the defects come from 20% of the causes.

*Illustration (small auto-component unit, one month's rejections):*

| Defect type | No. | % | Cumulative % |
|---|---|---|---|
| Dimensional variation | 180 | 45 | 45 |
| Burrs / surface finish | 120 | 30 | 75 |
| Wrong drilling position | 50 | 12.5 | 87.5 |
| Packing damage | 30 | 7.5 | 95 |
| Others | 20 | 5 | 100 |
| **Total** | **400** | 100 | |

Two defect types make up 75% of the rejections, so improvement effort should go there first.

**Cause-and-effect (Ishikawa / fishbone) diagram.** For the top defect ("dimensional variation"), the team brainstorms causes under the main bones: **Man, Machine, Method, Material, Measurement, Environment**. Examples: untrained operator; worn tool, spindle vibration; no standard operating procedure; hardness variation in bar stock; uncalibrated vernier; temperature. The team then collects data to confirm the real root cause.

**Benefits:** focuses scarce resources; involves workers through brainstorming and quality circles; moves the firm from guesswork to facts and data. It also tells the firm which new machine or fixture is actually needed during modernisation.

### Tool 2: Statistical Process Control (control charts)
A **control chart** plots a quality characteristic over time against a centre line and **upper and lower control limits set at ±3σ** (Walter Shewhart). It separates:
- **Common (chance) causes**: natural, random variation in the system; and
- **Special (assignable) causes**: tool wear, a new operator, a bad batch of material.

If all points stay within the limits with no unusual pattern, the process is *in statistical control*. A point outside the limits, or a run of points on one side of the centre line, signals a special cause that needs action. The unit notes that SPC is the core of quality monitoring, and many customers, such as automotive OEMs, demand evidence of SPC from suppliers.

**Types:**
- For *variables*: X̄ and R charts, X̄ and s charts.
- For *attributes*: p chart (fraction defective), np chart, c chart (defects per unit), u chart.

*Illustration (X̄–R chart for shaft diameter, subgroup size n = 5):* the grand mean X̄̄ = 50.00 mm, the average range R̄ = 0.80 mm, and A₂ = 0.577 for n = 5.
- UCL = 50.00 + 0.577 × 0.80 = **50.46 mm**; LCL = 50.00 − 0.46 = **49.54 mm**
- R chart: UCL = D₄R̄ = 2.114 × 0.80 = **1.69 mm**; LCL = D₃R̄ = 0

The operator plots each hour's sample. When a point crosses 50.46 mm, the machine is stopped and the tool is checked *before* defective parts pile up.

**Process capability.** Once the process is in control, the indices **Cp = (USL − LSL)/6σ** and **Cpk** show whether the modernised process can meet the specification. Cp ≥ 1.33 is generally considered capable.

**Benefits:** prevention rather than detection; less scrap and rework; less inspection cost; data for the supplier-audit evidence that buyers need; a base for Six Sigma later.

### How the two tools work together
Pareto and fishbone diagrams **diagnose and remove** the major causes (the "Plan" stage of PDCA). Control charts **hold the gain and watch for new special causes** (the "Check" stage). Together with 5S and Poka-Yoke on the shop floor, they make modernisation pay off.

### Conclusion
A small manufacturer does not need expensive software to start TQM. Pareto/fishbone analysis and control charts are simple, cheap and need only basic training, yet they build a culture of **managing by facts, prevention and continuous improvement**. Firms such as small auto-component suppliers to Maruti Suzuki and Tata Motors became world-class through these tools.

*Source: Block 3, Unit 7 – Statistical Quality Control (7.2 Process Capability, 7.3 Seven Quality Improvement Tools, 7.4–7.6 Control Charts)*

---

## Q2. How can the PDCA (Plan-Do-Check-Act) cycle be applied in an organization? Explain with the help of an illustration.

### Introduction
The **PDCA cycle** was developed by Walter **Shewhart** and popularised by W. Edwards **Deming** (who later replaced "Check" with "Study", giving PDSA). In Japan it is widely used as the **cycle of control and continuous improvement**. The four stages are arranged in a circle because the process never ends. Each turn of the cycle raises performance to a new level, which is then standardised (the SDCA cycle) before the next turn starts. No single step alone is control; control is the *linking* of all four steps.

### The four stages
| Stage | What is done | Tools used |
|---|---|---|
| **P – Plan** | Identify the problem, collect data, analyse root causes, set a goal or standard, design countermeasures, and decide the 5W + 1H (who, what, where, when, why, how) | Flowchart, Pareto, fishbone, brainstorming |
| **D – Do** | Implement the plan, preferably first on a small scale (pilot); train people; record data | Check sheets, training |
| **C – Check / Study** | Measure and analyse results against the target; is the gap closed? Any side-effects? | Run charts, control charts, histograms |
| **A – Act** | If successful, **standardise** (revise SOPs, train everyone, roll out). If not, find out why and start a new cycle. Act on **causes, not symptoms** | SOPs, Poka-Yoke, SDCA |

**Juran's seven sub-steps of control:** (1) choose the control subject; (2) choose a unit of measure; (3) set a standard value; (4) create a sensing device; (5) measure actual performance; (6) interpret the difference between actual and standard; (7) decide and act on the difference.

### Steps for applying PDCA in an organisation
1. **Top management commitment:** make PDCA the standard method for problem-solving and policy deployment (*Hoshin Kanri*).
2. **Train employees** in PDCA and the 7 QC tools.
3. **Define control items** for each job (what will be measured), with clear authority and responsibility.
4. **Form cross-functional teams or quality circles** to take up problems.
5. **Use data at every stage.** The unit stresses that "planning" means identifying problems and their causes, not abstract thinking.
6. **Standardise and share** successful results; recognise the teams.
7. **Repeat the cycle** for the next problem or a higher target. Repetition leads to more effective planning and more efficient control.

### Illustration: reducing customer complaints about late delivery in a bakery-products company

**PLAN**
- *Problem:* 18% of orders to retailers delivered late last quarter; complaints rising.
- *Data:* a Pareto analysis of 250 late deliveries showed that 60% were due to late dispatch from the plant, 25% to route planning, and 15% to vehicle breakdown.
- *Root cause (fishbone and 5 Whys):* dispatch was late because packing started only after the whole batch was finished, and the packing line had a bottleneck at labelling.
- *Target:* reduce late deliveries from 18% to 5% in 3 months.
- *Countermeasures:* start packing in parallel with baking; add a second labelling machine; daily route planning using a simple app.

**DO**
- Pilot on one production line and two delivery routes for 4 weeks; train packers and drivers; record dispatch times on a check sheet.

**CHECK**
- Late deliveries on the pilot routes fell to 6%; average dispatch time improved by 70 minutes; no rise in packing errors.

**ACT**
- Standardise the new packing sequence in the SOP; buy labelling machines for all lines; extend route planning to all 20 routes.
- Next cycle (new PDCA): attack vehicle breakdowns through preventive maintenance.

After two cycles, late deliveries fell below 4% and customer complaints dropped by more than half.

### Benefits of PDCA
- Gives a disciplined, scientific approach to improvement.
- Prevents "fire-fighting"; tackles root causes.
- Encourages ownership and responsibility, since tasks are assigned at each stage.
- Can be used for data gathering, choosing the best way to implement improvements, measuring improvement, and setting new standards.
- Works for both manufacturing and services, and for personal improvement too.

### Conclusion
PDCA is the engine of continuous improvement in TQM. When everyone in the organisation, from the CEO setting policy to the worker improving a workstation, thinks and acts in PDCA terms, improvement becomes a routine way of working rather than a one-time project.

*Source: Block 1, Unit 3 – Building Blocks of TQM (3.7 Plan-Do-Check-Act Cycle); Block 4, Unit 10 – Quality Culture and Leadership (10.4 Setting goals through PDCA)*

---

## Q3. Suppose you are working in a service organization. How will you implement TQM so that customer satisfaction improves? Discuss.

### Introduction
In a service organisation such as a bank, hospital, hotel, airline or telecom company, the "product" is **intangible, produced and consumed at the same time, variable and perishable**. The customer takes part in the process, and every *moment of truth* (each contact with an employee) shapes satisfaction. TQM's first core value, *"a TQM system must begin and end with its customers"*, is therefore even more important in services.

*Assumed setting: I work in the retail branch network of a private-sector bank.*

### Step-by-step implementation plan

**Step 1 – Top-management commitment and a quality vision**
- The CEO and senior team commit openly and adopt a vision such as "the most trusted and hassle-free bank for every customer".
- Form a **steering committee** of senior managers; appoint a **TQM coordinator**, with **champions** in each branch.
- Allocate time and budget. The IGNOU unit stresses that lack of top support is the main reason TQM fails.

**Step 2 – Understand the customer (voice of the customer)**
- Identify external customers (account holders, borrowers) and internal customers ("the next process is the customer", in Ishikawa's words).
- Collect data through surveys, complaint analysis, mystery shopping, focus groups and Net Promoter Score.
- Measure on service-quality dimensions (SERVQUAL): **reliability, responsiveness, assurance, empathy, tangibles**.
- Find gaps between expectations and perceptions. **Customer value** = perceived benefits relative to price and effort.

**Step 3 – Set quality standards and measures**
- Turn customer needs into measurable service standards using **Quality Function Deployment (QFD)**, the "house of quality". Examples: account opening within 20 minutes; cheque-book delivery within 3 days; complaint resolution within 48 hours; queue waiting time under 10 minutes.

**Step 4 – Map and improve processes**
- Draw **flowcharts or service blueprints** of key processes (account opening, loan sanction).
- Remove non-value-adding steps and duplicate documents (Kaizen, **re-engineering** where needed).
- Use **Pareto analysis** of complaints and **fishbone diagrams** to find root causes; apply **PDCA**.
- Build in **Poka-Yoke** (mistake-proofing): system validation of IFSC or PAN to avoid errors.

**Step 5 – Empower and train people**
- Train every employee in customer handling, product knowledge and the quality tools (**continuing education for all**).
- Empower frontline staff to resolve common complaints on the spot (for example, reversing small wrong charges).
- Form **quality circles** and cross-functional teams.
- Change appraisal and rewards to include customer-satisfaction scores; recognise "service stars".

**Step 6 – Benchmark**
- Benchmark against the best in class (competitor banks, or even hotels and airlines for customer experience) and adopt their best practices.

**Step 7 – Use technology and data**
- Use a CRM system, queue-management system, mobile app and chatbot; track complaints in real time; run **control charts** on turnaround times.

**Step 8 – Partner with suppliers**
- Set service-level agreements (SLAs) with outsourced partners (courier, call centre, IT vendor), because their failures reach the customer.

**Step 9 – Measure, review, recognise and sustain**
- Monthly review of quality indicators by the steering committee; branch rankings.
- Quality audits; adopt **ISO 9001** (and **ISO 20000** for IT services).
- Celebrate successes and roll out best practices across branches; repeat the cycle.

### Expected results
Shorter waiting and turnaround times, fewer errors and complaints, more customer loyalty and positive word of mouth, more cross-selling, and lower costs of poor quality (fewer compensation payouts and less rework).

**Example:** Indian private banks such as HDFC Bank built their reputation on process standardisation, service-level norms and customer-feedback systems. Hospitals such as Aravind Eye Care and Narayana Health use TQM-style standard processes to deliver high quality at low cost.

### Conclusion
TQM in services means designing every process around the customer, measuring what matters to them, empowering the people who serve them, and improving continuously. When customer satisfaction becomes everyone's job, it improves steadily, and profitability follows.

*Source: Block 2, Unit 5 – TQM and Business Strategy (5.3 Total Quality and Customer Value; 5.5–5.6 Customer Value Determination); Unit 6 (6.4 Customer Orientation); Block 4, Unit 9 – Organization for Quality (9.2 Implementation of TQM); Block 3, Unit 8 (Benchmarking, QFD); Block 5, Unit 14 (ISO 20000)*

---

## Q4. What is the role of leadership in implementing TQM? Discuss.

### Introduction
TQM is not a technique that can be handed over to a quality department. It is an **organisation-wide transformation of culture**. The IGNOU unit observes that great organisations are never produced accidentally: they are the product of great leadership. Deming's 14 points, Juran's trilogy, the Baldrige criteria and the EFQM model all put leadership first. Without visible commitment from the top, TQM becomes a slogan and fails.

### Key elements of leadership in TQM (actions of leaders)
1. **Shaping the future: mission and shared vision.** The leader defines why the enterprise exists (mission) and where it should be in a given time (vision). These are created *with* people so that they are shared. The leader's own commitment must be so strong that followers have no doubt it will happen.
2. **Having a sound theory or philosophy of management.** All of a leader's actions come from their "theory" (McGregor's Theory X or Theory Y). TQM provides a sound theory: quality first, respect for people, management by facts, and the organisation as a system.
3. **Defining current reality.** Leaders must see the true situation. They should not encourage "rose-tinting" or punish bad news. They must visit the *gemba* (workplace), use their five senses, and spot waste, delays and unsafe conditions, acting "as doctors making house calls".
4. **Setting goals and making plans through PDCA:** challenging but achievable goals, not manipulative "stretch targets".
5. **Building teamwork:** promoting cooperation rather than internal competition, because the components of a system are interdependent.
6. **Aligning and empowering people:** aligning everyone to the mission, the TQM philosophy and the way work is done, then empowering them to improve their own processes.

### Elements of leadership behaviour
- **Maturity:** courage balanced with consideration.
- **Abundance mentality:** win-win solutions.
- **Learning and self-renewal:** listening to people.
- **Compelling commitment:** humility combined with energy over a long period.
- **Acknowledgement:** valuing people unconditionally.

### Specific roles of top management in TQM implementation
- **Commitment and involvement:** lead from the front, not as cheerleaders. Personally chair the **steering committee**; appoint a TQM coordinator.
- **Policy deployment:** cascade quality goals to every level (Hoshin Kanri).
- **Resources and time:** budget for training, consultants and team meetings; be patient, because results take years.
- **Education and training:** continuing education for all.
- **Creating a quality culture:** move from blame and inspection to prevention, openness and data. Remove fear (Deming).
- **Customer focus and stakeholder balance.**
- **Recognition and rewards** for teams and individuals.
- **Avoiding stumbling blocks:** overselling TQM, setting mediocre goals, poor diagnosis, failing to train, making improvement too complex, failing to celebrate success.
- **Ethics and integrity:** carry out an ethics audit and policy, because TQM rests on honesty.

### Example
- **Tata Steel and TVS Motor:** top leaders personally drove TQM, and both won the Deming Prize (TVS Motor in 2002, Tata Steel in 2008). The chairman reviewed quality-improvement projects, visited shop floors and linked quality to strategy.
- **Toyota:** leaders practise *genchi genbutsu* ("go and see").
- In contrast, many firms that launched TQM with a single speech by the CEO and delegated it to a junior manager saw it fade within a year.

### Conclusion
Leadership is the **driver** of the TQM system. Systems, tools and teams are the components that it powers. Leaders create the vision, model the values, provide resources, remove barriers and keep up the momentum. Their sustained, personal commitment decides whether TQM becomes a way of life or another passing fad.

*Source: Block 4, Unit 10 – Quality Culture and Leadership (10.4 Actions of Leaders, 10.5 Elements of Leadership Behaviour, 10.7 Change to Quality Culture); Block 1, Unit 3 – Building Blocks of TQM (3.5 Key Success Factors, 3.6 Role of Top Management); Block 2, Unit 6 (6.2 Role of Top Management in Quality Improvement)*

---

## Q5. Why is Kaizen essential for TQM? Explain with suitable example.

### Introduction
**Kaizen** (Japanese: *kai* = change, *zen* = good) means **continuous improvement in small steps, involving everyone, every day**. It defines management's role as continuously encouraging and implementing small improvements, usually at little or no cost and without sophisticated equipment. Masaaki Imai popularised it in the West. Continuous improvement is one of the core values of TQM, and Kaizen is the method that puts it into practice.

**Three main objectives of Kaizen (IGNOU):** (1) broaden management practice and involvement; (2) shift social and cultural values towards quality; (3) improve organisational effectiveness through leadership, motivation and goal-setting.

### Kaizen tools and focus areas
- Separating **value-added from non-value-added** work.
- **Muda:** the 7 wastes – overproduction, waiting (delay), transportation, over-processing, inventory, unnecessary motion, defects.
- **3-Mu checkpoints:** *Muda* (waste), *Muri* (strain, overburden), *Mura* (unevenness, discrepancy), checked against man, machine, materials, methods and measurement.
- **5S:** Seiri (sort), Seiton (set in order), Seiso (shine), Seiketsu (standardise), Shitsuke (sustain).
- Standard operating procedures; the **SDCA** cycle; **visual management**.
- **Just-in-Time (JIT); Poka-Yoke** (mistake-proofing); **Jidoka** (autonomation: machines stop on defects); suggestion systems; quality circles.

### Why Kaizen is essential for TQM
1. **It makes continuous improvement real.** TQM's belief no. 3 is that incremental improvement over time is the most effective way to improve. Kaizen provides the daily mechanism.
2. **It involves everyone.** TQM believes that "people are untapped resources" and that "those who do the work are best placed to improve it". Kaizen suggestion schemes and quality circles draw on that knowledge.
3. **It is process-oriented, not just result-oriented.** It improves the process, so results improve automatically. It rewards effort as well as achievement and restores pride in work.
4. **It supports prevention over detection:** Poka-Yoke, source inspection and "right first time" lead towards **zero defects** and remove the need for inspection.
5. **It eliminates waste and cuts the cost of quality:** less rework, scrap, inventory and waiting.
6. **It keeps customer focus:** "the next process is the customer" and "market-in, not product-out".
7. **It sustains innovation.** Innovation is a "great leap" that decays over time unless it is followed by Kaizen, which maintains and compounds the gains.
8. **It needs little capital**, so even small firms and service organisations can practise it.
9. **It builds culture:** teamwork, discipline (through standardisation), communication, and fewer departmental barriers.

**Innovation vs Kaizen (IGNOU Table 3.2):** innovation is creative, individual, specialist- and technology-oriented, and seeks new technology. Kaizen is adaptive, team-based, generalist- and people-oriented, cross-functional, builds on existing technology, and has comprehensive feedback.

### Example
**Kaizen at a two-wheeler assembly plant (in the style of TVS Motor or Hero MotoCorp suggestion schemes)**
- *Problem:* workers walked about 8 metres to fetch bolts for each engine fitment, which caused fatigue and a 12-second loss per vehicle.
- *Kaizen idea from an operator:* place a gravity-fed bin with colour-coded bolt trays at the workstation (5S plus visual management) and a magnetic tray that holds exactly the number of bolts needed (Poka-Yoke: a leftover bolt signals a missed fitment).
- *Cost:* about ₹1,500.
- *Result:* walking eliminated, cycle time reduced by 12 seconds, missed-bolt defects reduced to zero, and less operator fatigue. With about 2,000 vehicles a day, roughly 6.7 hours of labour saved daily.
- The improvement was standardised (SDCA), the operator was recognised, and the idea was copied to other lines (*yokoten*).

The IGNOU unit gives a similar simple example: changing the colour of a welding booth from black to white improved visibility, which improved weld quality a little and operator satisfaction a lot.

**Service example:** a hospital reduced patient discharge time from 4 hours to 90 minutes through a series of small Kaizen changes: pre-preparing bills, a discharge checklist and parallel pharmacy clearance.

### Limitations and how to start
Kaizen needs time, sustained commitment and a change in attitude. Organisations find it hard to start, to keep the momentum, and to move away from an inspection culture. The IGNOU guideline is: **start simple and small**, choose achievable projects, involve top management, publicise results, standardise, and start again.

### Conclusion
TQM sets the philosophy of total quality, and Kaizen is how that philosophy is practised every day on the shop floor and in the office. Thousands of small improvements by everyone add up to large gains in quality, cost, delivery and morale. That is why Kaizen is essential to TQM, and why Japanese firms such as Toyota became world leaders.

*Source: Block 1, Unit 3 – Building Blocks of TQM (3.3 TQM Beliefs; 3.8 Kaizen)*
