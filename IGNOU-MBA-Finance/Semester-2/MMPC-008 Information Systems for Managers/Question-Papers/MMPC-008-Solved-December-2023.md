# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, December 2023

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** (i) This paper consists of seven questions. (ii) Attempt any five questions. (iii) All questions carry equal marks (20 each).

> All seven questions, including all five short-note options in Q7, are answered below.

---

## Q1. "Main memory holds the programs and data required by the CPU for carrying out its operations." Explain, in view of the statement, the meaning and types of main memory.

### Meaning of main memory
- **Where it fits:** A computer stores data in two kinds of memory:
  - **primary (main) memory**, which holds programs and data *during processing*;
  - **secondary storage** (disks, tapes, SSDs), which keeps them permanently for future use.
- **Why the CPU needs it:** The CPU can execute only instructions in main memory. Programs are loaded from disk into main memory, and the control unit fetches each instruction and its data from there, decodes it, and directs the ALU to execute it. Results go back to main memory before being displayed or saved.
- **Key features:**
  1. **Semiconductor device** built from integrated circuits.
  2. **Binary storage:** Data is stored in binary form (bits). Eight bits make a **byte**, which can represent 256 characters. Capacity is measured in KB (1,024 bytes), MB, GB and TB.
  3. **Fast:** Access time is in **nanoseconds**, far quicker than disks.
  4. **Random access:** Any location can be reached directly, in the same time.
  5. **Relatively small and costly** per byte compared with secondary storage.
  6. **Mostly volatile:** RAM loses its contents when power is switched off, which is why work must be saved to secondary storage.
- **Effect on speed:** More and faster main memory lets more programs run without slow **virtual-memory** paging to disk.

### Types of main memory
Main memory is broadly of two types, **RAM** and **ROM**, supplemented by **cache** and registers.

**1. Random Access Memory (RAM)**
- RAM has become a synonym for main memory. It was once called *core memory*, after the old technology.
- It is read/write and **volatile**.
- **Dynamic RAM (DRAM):**
  - The most common kind. Data is stored in cells of transistors and capacitors, which must be **refreshed every few milliseconds**.
  - It is cheaper and denser.
- **Static RAM (SRAM):**
  - Needs **no periodic refresh**.
  - **Faster but more expensive** than DRAM, so it is used for cache.
- **Synchronous DRAM (SDRAM):**
  - Synchronised with the system clock. It is the type used today.
  - Its **DDR (Double Data Rate)** versions began in 1998 and have progressed to **DDR5** (2020), each generation offering higher speed and capacity.

**2. Read-Only Memory (ROM)**
- ROM cannot normally be erased or changed. It is **non-volatile**, so its contents survive a power cut.
- It stores the **boot program** (BIOS/firmware) and other permanent instructions.
- **PROM (Programmable ROM):** Can be written **only once**, by the computer designer rather than the chip maker, for specialised applications.
- **EPROM (Erasable PROM):** Can be erased (by ultraviolet light) and reprogrammed many times.
- **EEPROM / flash memory:** Erased electrically. This is modern firmware storage and is related to the flash used in pen drives and SSDs.

**3. Cache memory**
- A small, very high-speed, expensive memory (SRAM) between the CPU and RAM. It holds the parts of programs and data the CPU is likely to use frequently, reducing trips to slower RAM.
- **Levels:**
  - **L1:** very fast, small, inside the processor chip;
  - **L2:** larger, on the CPU or a separate chip;
  - **L3:** larger still, shared by cores.

**4. CPU registers**
Tiny, fastest storage inside the CPU. They hold the current instruction, addresses and intermediate ALU results.

### Comparison
| Feature | RAM | ROM | Cache |
|---|---|---|---|
| Read/write | Read & write | Read only (mostly) | Read & write |
| Volatility | Volatile | Non-volatile | Volatile |
| Use | Running programs and data | Boot/firmware | Frequently used data/instructions |
| Speed | Fast | Slower than RAM | Fastest (after registers) |
| Cost per byte | Moderate | Low | High |

### Conclusion
Main memory is the CPU's working area. Its size and speed largely decide how fast and how many programs a computer can run. RAM gives fast temporary workspace, ROM keeps permanent start-up instructions, and cache bridges the speed gap between the CPU and RAM.

**Source:** Block 1, Unit 2 (2.3 Components of a Computer; 2.4 Central Processing Unit; 2.5 Storage and Storage Devices – Main Memory, Types of Main Memory, Cache).

---

## Q2. What are the various ways of assessing the value of information? Explain any four methods in brief.

### Value of information
The **value of information** is measured by the **benefits** it brings to the organisation, net of its cost.
- **Tangible benefits** can be measured in money. For example, information that raises sales by 5% (₹50,000) and costs ₹20,000 has a value of ₹50,000 − ₹20,000 = **₹30,000**.
- **Intangible benefits** cannot easily be measured in money. For example, customers feel more connected and employees feel respected when information is shared, so attrition falls.

To use information to advantage, firms build information systems. Before doing so, they assess the IS's net benefit.

### Ways of assessing the value of information / IS
1. Cost-benefit analysis (Total Cost of Ownership)
2. Return on Investment (ROI)
3. Earnings growth
4. Market share
5. Customer awareness and satisfaction

(Other approaches: payback period, NPV/IRR, and value of information in decision analysis, i.e. expected value with information minus expected value without it.)

### Four methods explained

**1. Cost-benefit analysis / Total Cost of Ownership (TCO)**
The most comprehensive and explicit method. IT projects need investment in advance, so all costs and benefits are listed.
- **Direct costs:**
  - hardware (servers, PCs, printers, backup and network/security equipment);
  - software (OS, RDBMS, networking and security software);
  - installation and configuration (wiring, customisation, re-engineering);
  - overheads (electricity, UPS, air-conditioning, consumables);
  - training;
  - maintenance (service contracts, upgrades).
- **Indirect human costs:** Often larger and "very elusive". They include management time, effort and dedication, training and retraining, personnel issues, cost of ownership, employee time and motivation.
- **Indirect organisational costs:** productivity losses, strain on resources, opportunity cost and risk, BPR and integration, and covert resistance.
- **Benefits:**
  - lower head count, manufacturing cost, inventory cost and downtime;
  - better quality control;
  - new customers and more sales from existing customers;
  - better image, higher morale and lower attrition;
  - ability to recruit better staff;
  - elimination of data duplication.

TCO includes every cost of *owning* the system. It has often exposed IS that are under-utilised or mismanaged.

**2. Return on Investment (ROI)**
- **What it measures:** The additional profit generated, as a percentage of the IS investment.
- **Formula:** ROI = additional benefit ÷ investment × 100.
- **Example (from the unit):** A firm invests ₹5 crore in IS and gains an extra ₹50 lakh from increased sales. ROI = 50,00,000 ÷ 5,00,00,000 × 100 = **10%**.
- **When to use it:** It can be computed before installation (expected ROI) and after it (actual ROI), to compare delivered benefits with expectations.

**3. Earnings growth**
- **What it measures:** Value is the **increase in the growth rate of earnings or sales** after installing the IS.
- **Example:** Sales growth was 7% in 2015. After the IS was installed it became 15%. If no other factor changed, the **8 percentage-point** increase is attributed to the IS.
- **Limitation:** The assumption "no other factors" is a weakness. Market conditions and other changes must be controlled for.

**4. Market share**
- **What it measures:** Value is judged by the **increase in market share** after the IS is in place.
- **Why it applies:** Organisational growth depends on information, and the IS acts as the backbone of decision making. Better pricing, distribution and customer service through IS can win share from competitors.

**5. Customer awareness and satisfaction** (a fifth method)
- One of the most valued **intangible** benefits.
- Online systems let customers track orders and check stock before ordering.
- Satisfaction surveys, often conducted by independent agencies, measure this value.

### Characteristics that give information value
Information is valuable only if it is:
- accurate (avoid GIGO)
- complete
- economical (benefit much greater than cost)
- flexible
- reliable and verifiable
- relevant
- simple (avoid information overload)
- timely
- accessible to authorised users and secure

### Conclusion
No single measure captures the full value of information. Managers combine financial measures (TCO, ROI, earnings growth, market share) with non-financial measures (customer satisfaction, morale, decision quality) and check them again after implementation.

**Source:** Block 2, Unit 6 (6.3 Data–Information–Knowledge – characteristics; 6.4 Value and Cost of Information – Cost-benefit analysis, TCO, ROI, Earning Growth, Market Share, Customer Awareness and Satisfaction).

---

## Q3. "System development life cycle mainly consists of seven phases." Name them. Explain any two phases in brief.

### SDLC and its seven phases
The **Systems Development Life Cycle (SDLC)** is the traditional, structured method for building information systems. It treats a system as having a life with a beginning, middle and end. Each phase produces deliverables that feed the next phase, a "waterfall" of steps. The seven phases are:
1. **Project identification and selection**
2. **Project initiation and planning**
3. **Analysis**
4. **Logical design**
5. **Physical design**
6. **Implementation**
7. **Operation and maintenance**

(The traditional life cycle groups these into four steps: Initiation, Development, Implementation, and Operation & Maintenance.)

### Brief note on all phases
| Phase | Key question / work | Main output |
|---|---|---|
| 1. Identification and selection | "Why do we need a new system?" Prioritise requests | List of projects to undertake |
| 2. Initiation and planning | Scope, cost-benefit, schedule | Baseline project plan |
| 3. Analysis | Requirements, alternatives, feasibility | Functional specification / SRS |
| 4. Logical design | *What* the system will do (inputs, outputs, processes, data, controls) | Logical design (DFDs etc.) |
| 5. Physical design | *How* it will be built (hardware, software, database, language) | Physical system specification |
| 6. Implementation | Coding, testing, training, conversion, installation | Working, accepted system |
| 7. Operation and maintenance | Support and corrective/adaptive/perfective changes | System in use; maintenance plan |

### Two phases explained in detail

**Phase 3: Analysis**
- **Purpose:** Understand the problem thoroughly and decide what the new system must do. It has several sub-phases.
- **Requirements determination:** Analysts work with users to find their requirements and expectations, using:
  - review of documents, forms and reports;
  - **observation** of work;
  - **questionnaires**;
  - **interviews**.
- **Systems study:** The problems of the existing manual or automated system are analysed in detail and objectives for the solution are set.
- **Alternative solutions** are generated: build, buy, customise or outsource.
- **Feasibility study** of each alternative:
  - **technical:** does the technology exist, and do we have experience with it?
  - **economic:** do benefits exceed costs, can we afford it, does it have priority?
  - **organisational:** is there enough support, and can the change be absorbed?
  - **schedule:** can it be done in time?
- **Outputs:**
  - a **functional specification** of the recommended alternative;
  - plans to acquire hardware, software and people;
  - the **System Requirement Specification (SRS)**, which users and developers consult throughout the project.
- **Importance:**
  - Most failures arise from wrong or missing requirements, and correcting them here is cheapest.
  - User participation is **high** in this phase.

**Phase 6: Implementation**
- **Purpose:** Turn the design specifications into a working system and put it into use.
- **Coding:** Programmers write the programs, often in teams for large systems.
- **Testing** at three levels:
  - **Unit (program) testing:** each program separately.
  - **System testing:** the whole system, covering performance, peak loads, recovery and manual procedures.
  - **Acceptance testing:** users certify the system is ready for production.

  Users help design realistic test data.
- **Training and documentation:** Training plans, user manuals and SOPs. Lack of training and documentation is a known cause of failure.
- **Conversion** from old to new system. There are four strategies:
  1. **Parallel:** run both systems together. Safest but costly.
  2. **Direct cutover:** switch on a fixed day. Cheapest but riskiest.
  3. **Pilot:** start in one unit, then roll out.
  4. **Phased:** introduce in stages, by function or by unit.

  Data conversion is often the most time-consuming step and must be verified.
- **Post-implementation audit:** Reviews results and lessons learned.
- **Importance:** This phase delivers the actual system. User involvement is **high** in implementation planning, training, conversion, acceptance and audit.

### Conclusion
The seven phases give structure, control and documentation to system building. Analysis ensures the *right* system is built, and implementation ensures it is built *right* and actually used.

**Source:** Block 3, Unit 10 (10.4 Systems Development Life Cycle; 10.5 Phases of SDLC – 10.5.1 to 10.5.7; Table 10.1).

---

## Q4. What are data models? How would you classify the data models? Explain them briefly.

### Meaning
- **Data model:** A representation of the **different views of data and the underlying relationships among them**.
- **Data modelling:** The process of creating such a model for an information system. It gives a visual picture of the whole system or part of it, showing:
  - what data is used and stored;
  - how data elements relate;
  - how data is grouped and organised;
  - formats and attributes.
- **How it is built:** Around **business needs and rules**, gathered from stakeholders and users, which are translated into data structures and then into a database design. It is like an architect's blueprint or a roadmap.
- **Benefits:**
  - fewer errors in software and database development;
  - consistent documentation and design across the enterprise;
  - better application and database performance;
  - easier data mapping;
  - better communication between developers and business teams.
- **Tools:** erwin Data Modeler, ER/Studio, Enterprise Architect, Open ModelSphere.

### Classification 1: by level of abstraction
1. **Conceptual data model:**
   - The highest-level view. It shows *what* the system will contain, how it is organised, and which business rules apply.
   - Includes entity classes, their characteristics and constraints, relationships, and security and integrity requirements.
   - Created while gathering initial requirements.
   - Example: entities *Time, Product, Store, Sales*.
2. **Logical data model:**
   - More detail: attributes, data types and lengths, and relationships among entities, without technical storage details.
   - Example: Product has Product ID, Description, Category, Unit Price. Sales has Product ID (FK), Store ID (FK), Date (FK), Items Sold, Sales Amount.
3. **Physical data model:**
   - The least abstract. It gives the actual **schema**: tables, columns, data types (e.g. INTEGER(10), VARCHAR(30)), primary and foreign keys, associative tables, and DBMS-specific settings such as performance tuning.
   - Ready to implement in a relational database.

The process moves from conceptual to logical to physical.

### Classification 2: by data structure
**A. Record-based models**
1. **Hierarchical model:**
   - The early model of the 1970s. Data is organised as a **tree** (parent–child, one-to-many).
   - Example: IBM's **IMS**, widely used in banking.
   - Less efficient for complex relationships, but the hierarchical idea survives in XML and GIS.
2. **Network model:**
   - Developed because the hierarchical model could not represent items that exist at two levels.
   - Allows **many-to-many** links: a record can have several parents.
   - Examples: IDMS, ADABAS, DBMS-10. Used in telecom and manufacturing.
   - Powerful but complex.
3. **Relational model:**
   - Data is held in **tables (relations)** of rows and columns, linked by keys.
   - Simple and elegant, and the basis of almost all commercial DBMS (RDBMS): dBase, Oracle (11g–19c), SQL Server, MySQL.
   - Designed in two steps: **ER modelling** (entities, attributes and relationships in ER diagrams) and **normalisation** (removing redundancy).

**B. Object-oriented data model**
- Became popular in the mid-1990s with object-oriented programming.
- Data is stored as **objects**, abstractions of real-world entities with attributes and methods, grouped in **class hierarchies** with inheritance.
- Supports complex relationships and is used for multimedia and hypertext databases.
- Removes more redundancy, so it uses less storage, but is less simple than ER modelling.
- **Object-relational** databases combine the two approaches.

**C. Dimensional data model**
- Designed for **fast retrieval and analysis** in data warehouses and OLAP.
- **Fact tables** (measures) are surrounded by **dimension tables** (time, product, location), in **star** or **snowflake** schemas.
- Deliberately accepts redundancy for reporting speed, whereas ER and OO models aim at efficient storage.

### ER model concepts
- **Entity:** a real-world object, e.g. Employee.
- **Attribute:** a property, e.g. name or date of birth.
- **Relationship:** an association, e.g. *works in* a department, with cardinality 1:1, 1:N or M:N.

**Source:** Block 4, Unit 12 (12.6 Data Modelling; 12.7 Attributes in Tables; 12.8 Developments in Database).

---

## Q5. Explain the following statement, "There is a two-way relationship between organization and information systems."

### Introduction
An organisation is a system, and an information system (IS) is a subsystem within it. The relationship runs both ways:
- the **organisation shapes the IS**, because its structure, culture, people and goals decide what system is built and how;
- the **IS reshapes the organisation**, because a new IS changes tasks, structures, power and even the business model.

### A. The organisation influences the information system
**Leavitt's socio-technical model:** An organisation has five interacting elements centred on its **goals**: **people, tasks, technology, structure and culture**. A change in any one affects the others.

The organisation is an **open system**: it adapts to its environment, and as goals change it must change. MIS design must therefore treat the organisation as a system:
1. **Human side and culture:** MIS design must respect people and culture, or it will be resisted.
2. **Power centres:** The designer must study the structure and identify the main decision makers, so reports go to them.
3. **Structure:**
   - In a **tall hierarchy with high centralisation**, the MIS should give **control information to higher management**.
   - In a **functional organisation**, the MIS should have a **functional design** (marketing, finance, production, HR subsystems).
4. **Standard procedures:** Where rules, policies, systems and procedures are laid down, they **become part of the MIS**.
5. **Management levels:** Anthony's strategic, tactical and operational levels need different information, so the organisation's levels determine the IS design.
6. **Changing goals:** When goals and the environment change, the IS must be revised.

### B. The information system influences the organisation
Building an IS is **planned organisational change**. It decides:
- what tasks are done and how fast;
- the nature and intensity of supervision;
- who holds what information;
- how work groups operate;
- where decisions are made.

**Laudon's four levels of IT-enabled change** (rising risk and return):
1. **Automation:** faster performance of existing tasks, e.g. payroll, teller terminals, airline reservations.
2. **Rationalisation of procedures:** removing the bottlenecks that automation exposes.
3. **Business process re-engineering:** radical redesign of workflows, combining steps and eliminating paper and sometimes jobs.
4. **Paradigm shift:** rethinking the nature of the business itself. For example, a bank may abandon branches for Internet banking.

**Other effects:**
- **Flatter organisations and digital firms:** Fewer levels, more data and decision authority for lower-level staff, remote and mobile work.
- **Centralisation or decentralisation:** IS can push information up to head office or spread it out to field units.
- **New ways of working:** Workflow systems, groupware, intranets and virtual teams.
- **Strategic change:** IS supports operations, decisions and competitive advantage, and may create new products and channels (e-commerce).
- **Risk of failure:** Deep change is hard to manage. The unit cites an expert estimate that about 70% of re-engineering and paradigm-shift efforts fail, so change management is vital.

### Mutual adjustment (illustration)
A firm with a functional structure installs separate departmental systems (organisation → IS). Later it implements ERP, which integrates processes across departments, forces standard procedures, and moves the firm towards process-based teams (IS → organisation). The new structure then generates new information needs, prompting further IS changes. This cycle continues.

### Conclusion
Information systems are neither neutral tools nor fully independent forces. They are designed to fit the organisation and, once in place, transform it. Managers must therefore plan IS and organisational change together, aligning technology with people, structure, culture and goals.

**Source:** Block 2, Unit 5 (5.4 Framework for Understanding MIS; 5.5 Organization and Information System – Two-way Relationship); Block 3, Unit 9 (9.4 Redesigning the Organization with Information Systems); Block 1, Unit 1 (1.6, digital firms).

---

## Q6. "Metadata in a data warehouse is similar to the data dictionary in the context of a database." Explain, in view of the statement, the various types of metadata.

### Meaning of metadata
**Metadata is "data about data".**
- **In a database:** The **data dictionary** stores descriptions of tables, attributes, relationships, users and authorisations. It helps the DBA design and maintain the database and helps users find data.
- **In a data warehouse:** **Metadata** plays the same role. It describes the warehouse's contents, structure, sources, transformations, summaries and usage.

Warehouse metadata is not very different in kind from database metadata, but it is **versioned** to permit historical analysis.

### Why metadata is especially important in a data warehouse
1. It is the **glue** that connects all parts of the warehouse: sources, staging, storage and access tools.
2. It tells **developers** about contents and structure.
3. It **opens the door for end-users**, making the contents recognisable in their own business terms.

Inmon notes that a new user wants to know:
- what tables, attributes and keys exist;
- where each set of data came from;
- what transformation logic was applied;
- how data changed over time;
- what aliases exist;
- how technical terms map to business terms;
- how often data is reloaded;
- how much data there is (so as to avoid unrealistic queries).

### Types of metadata
**1. Operational metadata**
- Warehouse data comes from many operational systems with different data structures, field lengths, data types and coding schemes.
- Loading it requires splitting records, combining parts of records from different files, and reconciling codes.
- Operational metadata records **all information about the operational data sources**, so delivered information can be **traced back to the original source data**. This is the warehouse's lineage record.

**2. Extraction and transformation metadata**
- Data about **extraction from source systems**: extraction frequencies, extraction methods and the business rules for extraction.
- Data about all **transformations in the staging area**: cleansing, conversions, merging, derivations and aggregations.
- **Mapping details** (Prism's breakdown):
  - identification of source fields;
  - attribute-to-attribute mapping;
  - attribute and physical-characteristic conversions;
  - encoding and reference-table conversions;
  - naming and key changes;
  - defaults;
  - logic for choosing among multiple sources;
  - algorithmic changes.

**3. End-user metadata**
- The **navigational map** of the warehouse. It lets end-users find information using **their own business terminology**, in the way they normally think about the business.
- Examples:
  - business definitions;
  - aliases (e.g. "Widgets produced by each factory" instead of "MF-STATS");
  - predefined queries and reports;
  - data owners.

### Other metadata components (Prism)
- **Extract history:** a record of when rules changed. If sales territories were remapped in a given year, earlier results may not be directly comparable with later ones.
- **Summarisation and aggregation algorithms:** how lightly and heavily summarised data is derived from detail.
- **Status information:** tables marked in-design, in-test, inactive or active.
- **Volumetric information:** number of rows, growth rate, usage, indexing and size, so users can judge query cost.
- **Purging criteria:** time scales for archiving and deleting old data.

### Metadata by user class (Table 13.4)
| Use | IT professionals | Power users | Casual users |
|---|---|---|---|
| Analysis and discovery | Tables, columns, server platforms | Databases, tables, columns | Predefined queries, reports, business views |
| Meaning of data | Data structures, definitions, mapping, cleansing and transformation rules | Business terms, definitions, mapping, transformation rules | Business terms, definitions, filters, sources, data owners |
| Information access | Program code (SQL, 3GL, 4GL), front-end apps, security | Query toolsets, database access for complex analysis | Authorisation requests, retrieval into spreadsheets |

### Conclusion
Like a data dictionary, warehouse metadata describes the data. It goes further by recording **where data came from, how it was transformed, and how business users should find and interpret it**. Without metadata a warehouse becomes a huge, unusable store.

**Source:** Block 4, Unit 13 (13.6 Metadata – Types of Metadata, Special Significance, Metadata Requirements, Table 13.4, Metadata Components); Unit 12 (12.5 DBMS – Data Dictionary).

---

## Q7. Write short notes on any three of the following:

### (a) Metropolitan Area Network (MAN)
- **Meaning:**
  - A computer network larger than a single-building **LAN** but smaller than a **WAN**, covering a city or similar area.
  - Typically **5 to 50 km**.
  - It is usually several LANs interconnected by **dedicated high-speed backbone connections**.
- **Ownership:**
  - It may be a private network of one organisation spread over several buildings in a city, or several organisations linked in the same area.
  - It may also be public networking infrastructure of a municipality or region.
  - If all buildings are on one contiguous property, it may be called a **campus network**.
- **Technologies:** Ethernet, **optical fibre**, point-to-point Wi-Fi, wireless LAN (WLAN), microwave radio links. Routers connect the LANs.
- **Examples:**
  - a university's campuses across a city;
  - a bank's branches within a city linked to a city data centre;
  - city-wide cable TV and broadband networks;
  - smart-city networks.

  At state level, India's **SWAN (State Wide Area Network)** links state, district and block headquarters, with gateways to NICNET.
- **Advantages:**
  - high speed compared with WAN;
  - efficient resource sharing across a city;
  - lower cost than leasing many long-distance lines.
- **Limitations:**
  - more complex and costly than a LAN;
  - needs skilled administration;
  - security across public links.

**Source:** Block 1, Unit 4 (4.4 Types of Networks – LAN, MAN, SWAN, WAN).

### (b) MIS as decision assisting tool
- **Basis: Simon's model.** Decision making has three phases:
  - **intelligence**: finding problems and opportunities;
  - **design**: developing alternatives;
  - **choice**: selecting a course of action.

  MIS supports all three.
- **Structured problems:**
  - Decisions can be made by rule, procedure or quantitative method, e.g. raising a purchase order for every requisition, or fixed reorder points and quantities.
  - These are **programmed decisions**, handled by TPS and MIS, which generate reports for people to act on.
- **Unstructured problems:**
  - Rules can at best help identify alternatives.
  - A **Decision Support System (DSS)** assists **non-programmed decisions**. It uses a large database managed by a DBMS and presents flexible views (graphs or tables).
  - Users **roll up or drill down**. For example, a sales manager sees totals for areas A, B and C, but detail by sub-area only for area A.
- **Analytical support:**
  - statistical analysis, e.g. separating seasonal fluctuations from real demand change;
  - access to secondary web data;
  - **what-if analysis**, e.g. best and worst case for an IT project's payback;
  - **simulation** where no closed-form solution exists;
  - **goal-seeking**, working back from a target, e.g. from an inventory budget to stock levels, reorder points and delivery times.
- **Limitation:** No DSS is general, perfect and useful at once. In practice DSS are built for specific problems, and the manager's judgment remains central.

**Source:** Block 2, Unit 5 (5.6 MIS as Decision Assisting Tool; 5.4 Simon's Model).

### (c) Features of Visual Basic (VB.NET)
- **Background:**
  - **VB.NET** was launched by Microsoft in **2002** as the successor to classic Visual Basic (the last version was VB6). The ".NET" was dropped from the name in 2005.
  - It runs on the **.NET Framework**, which supports web, mobile and Windows applications.
  - It is **not backward-compatible** with VB6.
- **Features:**
  1. **Object-oriented:** Built on objects containing data (fields or properties) and code (methods). Supports encapsulation, inheritance and polymorphism.
  2. **Easy to learn:** Its foundation is BASIC (Beginner's All-purpose Symbolic Instruction Code) and VB6, with English-like syntax.
  3. **Structured language:** User-defined **Structure** data types represent information more complex than a single integer, character or Boolean.
  4. **Efficient programs:** Optimal use of processing time and memory.
  5. **Multi-platform:** Can be compiled and run on Windows, Linux, Mac and mobiles through .NET.
  6. **Rich data types:** Boolean, Byte (1 byte), Char (2 bytes), Date (8), Decimal (16), Double (8), Integer (4), Long (8), Object (4 or 8 bytes depending on platform), String, and others.
  7. **Visual, event-driven development:** Forms and controls are dragged and dropped in the Visual Studio IDE. Code responds to events such as button clicks, enabling rapid application development (RAD).
  8. **Full .NET library access:** Includes database connectivity (ADO.NET), web (ASP.NET), exception handling, garbage collection and multithreading.
- **Use:** A popular professional language for general-purpose business applications, Windows desktop tools and database front ends.

**Source:** Block 3, Unit 11 (11.5 Overview and Features of Visual Basic (VB.NET)).

### (d) Neural Networks
- **Meaning:**
  - **Artificial neural networks (ANNs)** are mathematical structures that can **learn**. They are electrical analogues of the brain's biological neurons.
  - A network is a set of connected input/output units (nodes) in which **each connection carries a weight**.
  - Like neurons, each node receives signals, combines them with weights, and passes the result forward.
- **Structure:**
  - an **input layer** (measured attributes x₁…xᵢ);
  - one or more **hidden layers**;
  - an **output layer** that emits the prediction.

  A network with one hidden layer is a *two-layer* network; with two hidden layers it is a *three-layer* network.
- **Training:** Weights are adjusted on past data until the network predicts or classifies the target as well as possible.
- **Difference from statistics:** Neural networks discover rules from the data. Statistical models assume a pre-specified functional form.
- **Strengths:**
  - derive meaning from complex or imprecise data;
  - good at spotting patterns and trends, so well suited to **prediction, forecasting and classification**.
- **Weaknesses (Berry and Linoff):**
  - opaque "black box" models;
  - perform poorly with hundreds or thousands of inputs, so decision trees can be used to select variables.
- **Business applications:**
  1. stock and currency prediction for investment analysis;
  2. monitoring aircraft engines for fault prediction;
  3. targeting marketing mail-shots;
  4. medical diagnostic expert systems;
  5. voice classification in criminal investigation;
  6. robot path planning;
  7. knowledge acquisition for expert systems (fuzzy neural nets);
  8. face recognition;
  9. cognitive modelling.

  Today they also power credit scoring, fraud detection and **deep learning**.

**Source:** Block 4, Unit 14 (14.5 Neural Networks); Unit 15 (15.8 Machine Learning – deep learning).

### (e) Teleconferencing
- **Meaning:**
  - The use of electronic transmission to hold **same-time, different-place** meetings.
  - A phone call is a minimal teleconference, but the term usually refers to the forms below.
  - It is one of the four categories of **communication systems**, alongside messaging, groupware and knowledge management.
- **Forms:**
  1. **Audio conferencing:** A single telephone call with three or more people in at least two locations. Speakerphones let a group in one room take part.
  2. **Audio-graphic conferencing:** Audio plus shared pictures or graphics, e.g. a spreadsheet or model discussed under different assumptions. Useful for information hard to describe verbally.
  3. **Video conferencing:** Two or more groups see and hear each other on screens. It ranges from desktop or phone cameras to full meeting rooms. Today it runs on Internet tools such as Zoom, Microsoft Teams, Google Meet, Cisco Webex and Skype, with screen sharing.
- **Benefits:**
  - Simulates face-to-face meetings **without travel**, saving time, energy and air and hotel costs.
  - Faster sharing of ideas and quicker product development and negotiation.
  - Offices can be located where resources are best.
  - Remote interviews, training and online classes.
  - Banks can run teller-less branches where customers open accounts by video with remote staff.
  - It was essential for business continuity during Covid-19.
- **Limitations:**
  - Less effective when participants lack a prior social bond, so it may not build the personal relationships needed in sales.
  - Depends on bandwidth and technology.
  - Security and privacy concerns.
  - "Meeting fatigue".

**Source:** Block 3, Unit 9 (9.3.2 Communication Systems – Teleconferencing); Block 1, Unit 1 (1.6 Internet and its Business Application); Unit 4 (4.5 Advantages of Internet).
