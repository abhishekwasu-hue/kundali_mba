# MMPC-008: Information Systems for Managers — Solved Paper, December 2022

*3 hours · 100 marks · attempt any five of seven questions · 20 marks each · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Application software and system software | 3 | Theory | 2 of 9 |
| Q2 | MIS; two-way relationship of organisation and IS | 5 | Theory | 3 of 9 |
| Q3 | System life cycle and phases with high user involvement | 10 | Theory | 6 of 9 |
| Q4 | Data mining: benefits and choice of tools | 13 | Theory | 1 of 9 |
| Q5 | Integrated applications: Oracle and SAP compared | 8 | Theory | 4 of 9 |
| Q6 | Outsourcing information systems | 9 | Theory | 2 of 9 |
| Q7 (a) | Metropolitan Area Network | 4 | Short notes | 2 of 9 |
| Q7 (b) | Characteristics of information | 6 | Short notes | 1 of 9 |
| Q7 (c) | Features of Java | 11 | Short notes | 3 of 9 |
| Q7 (d) | Blockchain | 15 | Short notes | 2 of 9 |
| Q7 (e) | Smart devices | 2 | Short notes | 1 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper. Q3 counts every question on the system life cycle. Q5 counts every question on integrated applications; the Oracle–SAP comparison itself came only here.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे पेपर वाचा आणि सातपैकी पाच प्रश्न निवडा. प्रत्येक उत्तराला ३३ मिनिटे द्या आणि शेवटची ५ मिनिटे उत्तरे तपासायला ठेवा: १० + ५ × ३३ + ५ = १८० मिनिटे. Q1, Q2, Q3 आणि Q6 यांची उत्तरे ठरलेल्या मुद्द्यांची आहेत, म्हणून ती आधी पाहा. Q5 साठी सॉफ्टवेअरच्या भागांची (modules) नावे पाठ असावी लागतात. Q7 मधील तीन टिपा नीट येत असतील तरच तो निवडा; एका टिपेला ११ मिनिटे मिळतात.

## Q1. “System software coordinates the various parts of computer system and mediates between the application software and computer hardware.” Explain in brief, the meaning of application software. Also, state the difference between application software and system software. (आपले काम करणारे आणि संगणक चालवणारे सॉफ्टवेअर यांतील फरक) [20 marks]

> **In short:** Application software does the user's own work, such as writing or accounting. System software runs the computer itself and stands between applications and hardware.

### Introduction

**Software** (संगणकाला काम सांगणाऱ्या सूचनांचा संच) is a set of programs that tells the computer what to do. There are two main kinds: system software and application software. The user works with an application. The application asks the system software for help, and the system software controls the hardware.

```mermaid
flowchart TD
    A["User"] --> B["Application software"]
    B --> C["System software"]
    C --> D["Computer hardware"]
```

*Figure: System software stands between applications and hardware (draw this in the exam)*

### What the statement means (system software मध्यस्थ का आहे)

The statement gives two jobs to system software:

1. **It coordinates the parts of the computer.** The processor, memory, disk, keyboard and printer must work together. The **operating system** (यंत्र व वापरणारा यांतील मुख्य सॉफ्टवेअर) decides which program gets which part, and when.
2. **It mediates.** An application does not control the printer directly. It only says "print this page". The operating system changes this request into the detailed instructions that the printer needs.

System software has three groups:

- **Operating system,** such as Windows, Linux or Android.
- **Language translators** (प्रोग्राम यंत्राच्या भाषेत बदलणारे सॉफ्टवेअर), such as compilers, interpreters and assemblers.
- **Utility programs** (संगणकाच्या देखभालीची छोटी साधने), which do common jobs such as copying files.

### Meaning of application software (वापरणाऱ्याचे काम करून देणारे प्रोग्राम)

**Application software** is a complete program that does a specific job directly for the user. Writing a letter, preparing a salary sheet and booking a ticket are such jobs. It uses the power of the computer through the operating system.

It can take four forms:

1. **Single program:** one small program, such as an image viewer.
2. **Software package:** a few programs that work together, such as a spreadsheet.
3. **Software suite** (एकत्र मिळणारा अनेक प्रोग्रामचा संच): a larger group with a common look, such as Microsoft Office. A spreadsheet can be placed inside a Word file.
4. **Software system:** for example, a **database management system** (माहितीसाठा सांभाळणारे सॉफ्टवेअर), which serves many other applications.

| Type of application | Examples |
|---|---|
| Word processing | Microsoft Word, Google Docs |
| Spreadsheet | Microsoft Excel, Google Sheets |
| Graphics | Adobe Photoshop, CorelDRAW |
| Social media and messaging | WhatsApp, LinkedIn |
| Virtual meetings | Zoom, Google Meet |
| Business applications | ERP, CRM, SCM |

*Table: Common types of application software*

A firm can build an application itself, give the work to an outside company, or buy a ready package and change it if needed.

### Difference between application software and system software (सात मुद्द्यांत फरक)

| Basis | Application software | System software |
|---|---|---|
| Purpose | Solves a specific problem of the user | Runs and controls the computer |
| Installation | Installed when the user needs it | Installed with the operating system |
| User contact | User works with it directly | Works mostly in the background |
| Dependence | Cannot run without system software | Can run without application software |
| Number on a machine | Many applications at the same time | Usually one operating system |
| Level | High-level, close to the user | Low-level, close to the hardware |
| Examples | Word processor, ERP, media player | Operating system, compiler, **device driver** (एखादे यंत्र चालवणारा छोटा प्रोग्राम) |

*Table: Application software and system software compared (draw this in the exam)*

The most important point is **dependence** (कोण कोणाशिवाय चालू शकत नाही). A computer with only an operating system can still start. A computer with only MS Word and no operating system cannot do anything.

### Example

**Example** *(hypothetical)*. Sunita is an accountant in a Nashik shop. She prepares the salary sheet in Excel and clicks "Save" and "Print".

- Excel is the application software. It adds the salaries and shows the total.
- Windows is the system software. It gives Excel some memory, stores the file on the disk and sends the page to the printer.

Sunita sees only Excel. But without Windows, Excel could not even open.

### Conclusion

Application software makes the computer useful, and system software makes it usable. The two depend on each other in daily work. A manager should choose applications by the needs of the business, and then check that the system software can support them.

> **मराठीत समजून घ्या:** बँकेत ग्राहक खिडकीवरील कर्मचाऱ्याशी बोलतो. तो कर्मचारी स्वतः तिजोरी उघडत नाही; तो रोखपालाला सांगतो आणि रोखपाल तिजोरीतून पैसे काढून देतो. ग्राहक म्हणजे वापरणारा, खिडकीवरचा कर्मचारी म्हणजे application software, रोखपाल म्हणजे system software आणि तिजोरी म्हणजे hardware. रोखपाल नसेल तर खिडकीवरचे काम थांबते. तसेच system software शिवाय application software चालत नाही.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आधी चार चौकटींची आकृती काढा: User, Application, System software, Hardware.
> - तक्त्यात किमान सहा मुद्दे लिहा आणि प्रत्येकासाठी उदाहरण द्या.
> - Compiler आणि device driver हे system software आहे; ते application software मध्ये लिहू नका.

*📘 Source: Block 1, Unit 3 "Computer Software" — §3.3–3.5, 3.7*

## Q2. Define the term “Management Information System (MIS).” Also, explain the statement, “There is a two-way relationship between organization and information system.” (MIS म्हणजे काय; संस्था आणि माहिती प्रणाली एकमेकांना कसे बदलतात) [20 marks]

> **In short:** MIS is a man-machine system that gives information for operations, management and decisions. The organisation decides its shape, and then the system changes the organisation.

### Introduction

Managers need correct information at the right time. An information system collects data, processes it and gives this information. It is built for one organisation, so the organisation leaves its mark on it. After it starts working, it also changes the way people work. This is the two-way relationship.

### Definition of MIS (व्यवस्थापकांना निर्णयासाठी माहिती देणारी व्यवस्था)

A **Management Information System** is *an integrated system of man and machine for providing information to support the operations, management and decision-making functions of the organisation.*

The definition has four ideas:

1. **Integrated:** all parts are joined, so the same data serves many departments.
2. **Man and machine:** people and computers work together. The machine processes the data; the person judges.
3. **Routine and planned:** data is collected in a fixed way and at a fixed time, not by chance.
4. **Decision-oriented** (निर्णयासाठी उपयोगी पडणारी): the output must help a decision. A design package (CAD) processes data, but it is not an MIS, because no management decision comes from it.

### Organisation as a socio-technical system (माणसे आणि तंत्र दोन्ही मिळून चालणारी संस्था)

H. J. Leavitt said that an organisation is a **socio-technical system**. It has people, tasks, technology, structure and culture, all joined around its goals. If one part changes, the others must adjust. An information system is part of technology, so it affects the other parts and is affected by them.

```mermaid
flowchart TD
    G["Goals of the organisation"] --> P["People"]
    G --> T["Tasks"]
    G --> E["Technology and IS"]
    G --> S["Structure"]
    G --> C["Culture"]
```

*Figure: Leavitt's model: five parts joined around the goals (draw this in the exam)*

### Direction 1: the organisation shapes the information system (संस्था जशी, तशी तिची प्रणाली)

1. **Structure.** The designer finds out who takes the main decisions. Reports are then sent to those people.
2. **Centralisation** (सगळे मोठे निर्णय वरच्या पातळीवर घेणे). In a tall, centralised firm, the MIS sends control information to top management.
3. **Functional design.** If the firm works through marketing, finance and production departments, the MIS also has these parts.
4. **Standard procedures.** Rules and policies of the firm are written into the MIS.
5. **Culture and environment.** If the firm rewards efficiency, the MIS reports efficiency. When the market changes, the goals change, and the MIS must change too.

### Direction 2: the information system changes the organisation (प्रणाली आली की काम बदलते)

1. **Processes become faster.** In the IGNOU book's loan example, a paper file moves from table to table and takes two weeks. With a good MIS, officers work on it at the same time, and it takes less than a week.
2. **Structure becomes flatter** (वरिष्ठ-कनिष्ठ पातळ्या कमी होणे). Data reaches the top directly, so fewer middle levels are needed.
3. **Decisions move down.** Branch staff see the same data as head office, so they can decide more. This is **decentralisation** (निर्णयाचा अधिकार खालच्या पातळीपर्यंत देणे).
4. **Jobs and skills change.** Some routine work ends, and people need training for new work.
5. **New services start.** Banks could offer mobile banking only after they had such systems.

*(Points 2 to 5 are not in the IGNOU book's section — addition.)*

| Point | Organisation → system | System → organisation |
|---|---|---|
| Structure | Decides who gets which report | Reduces levels |
| Work | Rules are built into the system | Steps are removed or done together |
| People | Their needs decide the design | They need new skills |
| Culture | Decides what is measured | Moves towards decisions based on data |

*Table: The two directions compared*

### Example

**Example** *(hypothetical)*. In a credit society, the chairman takes all loan decisions. So the first system sends every report only to him. Later a mobile app is added, and branch managers can also see the data. The chairman now allows them to approve loans up to ₹50,000. First the organisation shaped the system; then the system changed the organisation.

### Conclusion

MIS gives the right information for decisions. It cannot be copied from another firm, because each organisation has its own structure and culture. It also cannot be installed without change in the organisation. So managers must plan the system and the organisational change together.

> **मराठीत समजून घ्या:** नवे घर बांधताना कुटुंबाच्या गरजेप्रमाणे खोल्या ठरवतात; म्हणजे कुटुंब घराला आकार देते. पण राहायला गेल्यावर घरही कुटुंबाच्या सवयी बदलते. अभ्यासाची वेगळी खोली मिळाली की मुलांचे वेळापत्रक बदलते. संस्था आणि माहिती प्रणाली यांचे नाते असेच आहे. संस्थेची रचना, नियम आणि संस्कृती पाहून प्रणाली बनते. प्रणाली सुरू झाली की कामाचा वेग, अधिकार आणि माणसांची कौशल्ये बदलतात.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - प्रश्नाचे दोन भाग आहेत: आधी MIS ची व्याख्या आणि चार मुद्दे, मग two-way relationship.
> - दोन्ही दिशांना वेगळी शीर्षके द्या; फक्त एकच दिशा लिहिणे ही नेहमीची चूक आहे.
> - Leavitt चे नाव आणि पाच भागांची आकृती विसरू नका.

*📘 Source: Block 2, Unit 5 "MIS and Control Systems" — §5.1, 5.4–5.5*

## Q3. What are the different phases of traditional system life cycle? What are the three phases of traditional system life cycle where users are highly involved? (प्रणाली उभारण्याचे टप्पे आणि वापरणाऱ्यांचा सहभाग जास्त असलेले तीन टप्पे) [20 marks]

> **In short:** The traditional life cycle has four phases: initiation, development, implementation, and operation and maintenance. Users are highly involved in the first three.

### Introduction

The **systems development life cycle, SDLC** (प्रणाली टप्प्याटप्प्याने उभारण्याची पद्धत) is the oldest method of building an information system. It assumes that a system, like a living being, has a beginning, a middle and an end. The work is divided into phases. Each phase gives a fixed **deliverable** (टप्प्याच्या शेवटी तयार होणारी वस्तू किंवा कागदपत्र), which becomes the input of the next phase.

### Phases of the traditional system life cycle (चार मुख्य टप्पे)

```mermaid
flowchart LR
    A["1. Initiation"] --> B["2. Development"]
    B --> C["3. Implementation"]
    C --> D["4. Operation and maintenance"]
```

*Figure: Four phases of the traditional life cycle (draw this in the exam)*

1. **Initiation** (प्रणाली का हवी हे ठरवणे). The firm states the problem and how the system should help. It makes a **feasibility study** (प्रकल्प शक्य व परवडणारा आहे का याची तपासणी) and a project plan.
2. **Development** (गरजा लिहून प्रणाली तयार करणे). The detailed requirements are written. Then the system is designed, hardware is bought, programs are written and tested, and user manuals are prepared.
3. **Implementation** (तयार प्रणाली प्रत्यक्ष कामात आणणे). Users are trained, old data is moved, and the new system becomes part of daily work.
4. **Operation and maintenance** (प्रणाली चालू ठेवणे व दुरुस्त करणे). The system runs every day. Errors are corrected and improvements are made until the system is replaced.

The project can also go back. If the scope changes during development, the team returns to initiation. If a fault is found during implementation, the team returns to development.

The IGNOU book also shows the same cycle in seven smaller phases. This is called the **waterfall model** (पाणी वरून खाली पडते तसे टप्पे पुढे जातात).

| Four traditional phases | Seven phases of the waterfall model |
|---|---|
| Initiation | 1. Identification and selection; 2. Initiation and planning |
| Development | 3. Analysis; 4. Logical design; 5. Physical design; coding part of phase 6 |
| Implementation | 6. Implementation: training, conversion, acceptance |
| Operation and maintenance | 7. Operation and maintenance |

*Table: The four phases and the seven phases side by side (the match is approximate; in the seven-phase form, the feasibility study comes inside Analysis)*

### Three phases where users are highly involved (वापरणाऱ्यांशिवाय हे तीन टप्पे होत नाहीत)

| Phase | Step with high user involvement | Deliverable |
|---|---|---|
| Initiation | Feasibility study | Functional specification |
| Development | Detailed requirements analysis | External specification |
| Implementation | Planning, training, conversion, acceptance testing, audit | Trained users; system in use and accepted |

*Table: Phases with high user participation, from Table 10.1 of the book (draw this in the exam)*

**1. Initiation.** Only users know where the present system fails. They explain the problem and say what benefit they expect. With managers and technical staff, they check whether the project is technically possible, affordable and acceptable to people. *If users are left out,* the firm may solve the wrong problem.

**2. Development: detailed requirements analysis.** The **analyst** (वापरकर्ता व प्रोग्रामर यांतील दुवा असलेला तज्ज्ञ) interviews users, watches their work and studies their forms. Users decide which inputs, reports and screens are needed. In the rest of this phase their role is small. They have no part in internal design and programming, and a medium part in documentation and system testing.

**3. Implementation.** User involvement is high in all five steps:

- **Implementation planning:** users help to fix who will do what, and when.
- **Training:** they learn to use the new system.
- **Conversion** (जुन्या प्रणालीकडून नव्या प्रणालीकडे जाणे): they help to move from the old system to the new one.
- **Acceptance testing** (वापरणारे स्वतः तपासून मान्यता देतात): they use the system and certify that it is ready.
- **Post-implementation audit:** they report whether the expected benefits came.

In operation and maintenance, user involvement is low or medium. It becomes high only when users ask for a new feature or a correction.

### Example

**Example** *(hypothetical)*. A hospital in Solapur wants a new billing system.

- *Initiation:* billing clerks say that patients wait 40 minutes for a bill.
- *Development:* nurses and clerks list the charges that every bill must show.
- *Implementation:* clerks are trained, make 50 test bills and accept the system.

The programming between these steps is done by technical staff alone.

### Conclusion

The traditional life cycle gives order and control, though it is slow. It also shows that building a system is not only technical work. Users define the need, fix the requirements and accept the result. A system built without them may work well and still not be used.

> **मराठीत समजून घ्या:** शिंप्याकडे कपडा शिवायला दिला असे समजा. आधी आपण कोणता कपडा हवा आणि किती खर्च चालेल ते सांगतो; हे initiation. मग तो आपली मापे घेतो; हे requirements analysis. कापणे आणि शिवणे तो एकटा करतो; तेथे आपली गरज नसते. शेवटी आपण कपडा घालून पाहतो आणि बसला की घेतो; हे implementation. म्हणजे सुरुवातीला, मापे देताना आणि शेवटी आपण लागतोच.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आधी चार टप्प्यांची साखळी काढा; सात टप्पे फक्त छोट्या तक्त्यात दाखवा.
> - तीन टप्पे स्पष्ट नावांनी लिहा: Initiation, Development, Implementation. चौथा टप्पा यात येत नाही.
> - Development मध्ये फक्त requirements analysis या पायरीत सहभाग "High" असतो; programming मध्ये नसतो.

*📘 Source: Block 3, Unit 10 "System Analysis and Design" — §10.4–10.5, Table 10.1*

## Q4. “Data mining is the exploration and analysis of large quantities of data in order to discover meaningful patterns and rules.” Explain, in view of the statement, the benefits of mining the data. Also, write the criteria for selecting data mining tools. (प्रचंड माहितीतून उपयोगी नमुने शोधण्याचे फायदे आणि साधन निवडण्याच्या कसोट्या) [20 marks]

> **In short:** Data mining finds hidden patterns in huge data and helps a firm sell better, control risk and predict. The tool must be accurate, fast, scalable and easy to understand.

### Introduction

A firm collects lakhs of bills, calls and payments every day. No person can read them all. **Data mining** (प्रचंड माहितीतून दडलेले उपयोगी नमुने शोधणे) uses software to do this. Like a miner who digs tonnes of earth for a little gold, it digs through data for useful knowledge.

### Meaning of the statement (व्याख्येतील प्रत्येक शब्दाचा अर्थ)

The definition is by Berry and Linoff. They add that the work is done "by automatic or semi-automatic means".

- **Large quantities of data:** it studies detailed records of each transaction, not only totals.
- **Exploration and analysis:** the software searches by itself. The user need not know the answer in advance.
- **Meaningful patterns and rules** (व्यवसायाला उपयोगी पडणारे नियम): for example, "customers who buy X also buy Y".

It differs from **OLAP** (आकडे अनेक बाजूंनी पाहण्याचे साधन). OLAP reports the past; data mining predicts the future.

| OLAP asks | Data mining asks |
|---|---|
| Who were our top 100 customers in the last three years? | Which 100 customers offer the best profit potential? |
| Which customers did not repay loans in the last two years? | Which customers are likely not to repay? |

*Table: Past and future questions*

### Benefits of data mining (व्यवसायाला काय मिळते)

```mermaid
flowchart TD
    A["Benefits of data mining"] --> B["Know customers"]
    A --> C["Sell more"]
    A --> D["Catch fraud"]
    A --> E["Control risk"]
    A --> F["Predict demand"]
    A --> G["Keep customers"]
```

*Figure: Main benefits of data mining (draw this in the exam)*

1. **Better knowledge of customers.** It forms groups of customers with similar habits. This is **customer segmentation** (सारख्या सवयीच्या ग्राहकांचे गट पाडणे). Each group can get a suitable offer.
2. **Higher sales.** **Market basket analysis** (कोणत्या वस्तू एकत्र खरेदी होतात ते शोधणे) finds products that sell together. A supermarket can rearrange its shelves and earn more.
3. **Cheaper, better-aimed advertising.** A mail-order company sends offers only to people who are likely to reply.
4. **Detection of fraud.** A card company notices unusual spending. A health insurer finds false claims.
5. **Control of risk.** Lenders find in advance which borrowers may not repay. Insurers judge the risk of each customer.
6. **Demand prediction** (पुढे कोणता माल किती विकेल याचा अंदाज). A store prepares stock before demand rises.
7. **Keeping customers.** A bank sees early signs that a customer is going to leave. It can act in time.

Without data mining, this knowledge would stay buried in the data.

### Criteria for selecting data mining tools (योग्य साधन निवडताना काय तपासायचे)

Three general points come first. The tool must work with the **data warehouse** (निर्णयासाठी जुनी माहिती एकत्र ठेवलेला मोठा साठा) and its metadata. Its patterns must be accurate, because a wrong pattern is more dangerous than no pattern. It must also explain how it found the pattern.

The ten criteria are:

| Criterion | What to check |
|---|---|
| 1. Data access | Can it read the warehouse and other sources quickly? |
| 2. Data selection | Can it filter unwanted data and derive new items? |
| 3. Sensitivity to data quality | Does it notice missing data and report errors? |
| 4. Data visualisation | Does it show results as charts? |
| 5. Extensibility | Does it join with warehouse administration tools? |
| 6. Performance | Is it steady, whatever the amount of data? |
| 7. Scalability (माहिती वाढली तरी काम करण्याची क्षमता) | Can it handle very large volumes? |
| 8. Openness | Can it share output with spreadsheets and other software? |
| 9. Suite of algorithms | Does it offer several **algorithms** (उत्तरापर्यंत नेणाऱ्या ठरलेल्या पायऱ्या)? |
| 10. Multi-technique support | Can it use more than one technique and cross-check the results? |

*Table: Ten criteria for selecting a data mining tool (draw this in the exam)*

### Example

**Example** *(hypothetical)*. A grocery chain in Pune studies 10 lakh old bills. It finds that people who buy tea often buy biscuits in the same bill. It keeps both on nearby shelves, and biscuit sales rise. Before buying the tool, the manager checked two things: it could read all 10 lakh bills (scalability), and it showed the result as a simple chart (visualisation).

### Conclusion

Data mining changes stored data into better decisions. But the benefit comes only when managers act on the patterns. The tool should fit the firm's data, size and staff, not just its budget.

> **मराठीत समजून घ्या:** जुना किराणा दुकानदार ग्राहकाला पाहूनच ओळखतो की हा काय घेईल, कोण उधारी वेळेवर देईल आणि सणाआधी कोणता माल संपेल. हे ज्ञान त्याला अनेक वर्षांच्या अनुभवातून मिळते. मोठ्या कंपनीकडे लाखो ग्राहक असतात, म्हणून एका माणसाला हे जमत नाही. तेथे संगणक जुन्या नोंदी तपासून अशाच सवयी शोधतो. शोधलेला नमुना चुकीचा असेल तर मात्र नुकसान होते, म्हणून साधन विचारपूर्वक निवडावे लागते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - व्याख्येसोबत Berry and Linoff यांची नावे लिहा.
> - फायद्याचे प्रत्येक नाव एका व्यवसायाशी जोडा: बँक, विमा, दुकान.
> - दहा कसोट्या क्रमांकासह तक्त्यात लिहा; किमान आठ तरी आठवल्या पाहिजेत.
> - फायदे आणि कसोट्या यांना साधारण सारखी जागा द्या.

*📘 Source: Block 4, Unit 13 "Data Warehousing and Data Mining" — §13.10*

## Q5. Compare the business software solutions from Oracle and SAP. Clearly highlight the features which are common between the two. (Oracle आणि SAP यांच्या व्यवसाय-सॉफ्टवेअरची तुलना आणि दोघांतील सारखेपणा) [20 marks]

> **In short:** Oracle and SAP both sell integrated software for the whole firm. They differ in origin, products and module names, but their functions, cloud and analytics are largely common.

### Introduction

A firm needs software for accounts, stock, sales, staff and production. If each department uses separate software, the figures do not match. An **ERP** (सर्व विभाग एकाच माहितीसाठ्यावर चालवणारे सॉफ्टवेअर) joins all departments on one database. Oracle and SAP are two leading suppliers of such software. Microsoft, with Dynamics 365, is another.

### Business software from Oracle (ओरॅकलची मुख्य उत्पादने)

- **Products:** Oracle E-Business Suite (EBS), JD Edwards EnterpriseOne, PeopleSoft, Hyperion and Siebel. PeopleSoft had bought JD Edwards in 2003, and Oracle bought PeopleSoft in 2005.
- **Main suite:** EBS is a complete set of applications that automates whole business processes. The book lists 14 **modules** (एका विभागाचे काम करणारा सॉफ्टवेअरचा भाग), such as Financials, Human Capital Management, Procurement, Manufacturing, Order Management and Sales.
- **Cloud:** EBS Cloud Manager helps a firm run EBS on Oracle Cloud Infrastructure. EBS also has mobile apps.
- **Platform:** Oracle also gives tools for database management, application development and analytics.

### Business software from SAP (सॅपची मुख्य उत्पादने)

- **Company:** five former IBM employees started SAP in Germany on 1 April 1972. Their aim was one standard software for all business processes.
- **Products:** R/3 came in 1992. The Business Suite is based on **SAP ERP Central Component (ECC)**. The latest generation is S/4HANA (2015).
- **Special strength:** SAP HANA (2011) is an **in-memory database** (माहिती थेट मुख्य स्मृतीत ठेवणारा वेगवान साठा). Work that took days can be done in seconds.
- **Modules:** they are known by short codes, such as FI, CO, SD, MM and PP.

### Comparison: how they differ (दोघांतील मुख्य फरक)

| Basis | Oracle | SAP |
|---|---|---|
| Origin | Began as a database company | Began in 1972 with integrated business software |
| Main suites | EBS, JD Edwards, PeopleSoft, Siebel, Hyperion | ECC (Business Suite), S/4HANA |
| How the range grew | Bought other application companies | Own suite R/3 to ECC to S/4HANA, plus purchases such as Ariba and SuccessFactors |
| Database and cloud | Oracle database; Oracle Cloud Infrastructure | SAP HANA; Business Technology Platform |
| Module names | Full names: Financials, Procurement | Short codes: FI, CO, MM, SD |
| Users | Firms of many kinds and sizes | Mainly medium and large firms |

*Table: Oracle and SAP compared (draw this in the exam)*

### Features common to both (दोघांत काय सारखे आहे)

The question asks us to highlight these clearly. First, almost every business function has a module in both:

| Business function | Oracle EBS module | SAP module |
|---|---|---|
| Accounts and finance | Financials | FI and CO |
| Staff | Human Capital Management | HCM |
| Purchase and stock | Procurement | MM and SRM |
| Production | Manufacturing | PP |
| Sales and orders | Sales; Order Management | SD |
| Machine maintenance | Maintenance Management | PM |
| Projects | Projects | PS |
| Product life | Product Lifecycle Management | PLM |
| Supply chain | Supply Chain Management | SCM |

*Table: Same functions, different module names*

Other common features are:

1. **One integrated system** (एकदा भरलेली माहिती सगळ्यांना मिळते). Data is entered once, and all departments share it.
2. **Modular design.** A firm can start with a few modules and add others later.
3. **Real-time information** (घटना घडताच मिळणारी माहिती). A manager sees today's stock and sales, not last month's.
4. **Cloud support.** Both can run on the cloud, so the firm need not keep all servers itself.
5. **Analytics.** Both turn data into reports and forecasts.
6. **Technology platform.** Both offer tools for databases, new applications and integration.
7. **Growth by acquisition** (दुसऱ्या कंपन्या विकत घेऊन वाढणे). Both added products by buying other companies.

### Example

**Example** *(hypothetical)*. A scooter-parts maker in Pune gets an order for 5,000 parts. In Oracle EBS, the order enters Order Management, stock is checked, and the invoice goes to Financials. In SAP, the same order enters SD, stock is checked in MM, and the invoice goes to FI. The names differ, but the flow is the same.

### Conclusion

Oracle and SAP are different in history, products and names. In function they are very similar. So a firm should compare them on its own needs, present software, cost and the skill of the service provider. The number of modules alone should not decide the choice.

> **मराठीत समजून घ्या:** दोन मोठी किराणा दुकाने शेजारी आहेत असे समजा. दोन्हीकडे धान्य, तेल, मसाले, साबण मिळते; फक्त मांडणी, कप्प्यांची नावे आणि भाव वेगळे असतात. Oracle आणि SAP यांचेही असेच आहे. हिशेब, खरेदी, विक्री, पगार आणि उत्पादन हे सगळे दोघांकडे आहे. Oracle भागांना पूर्ण नाव देते, तर SAP दोन अक्षरांची खूण वापरते. म्हणून निवड करताना नावाकडे नाही, तर आपल्या गरजेकडे आणि खर्चाकडे पाहायचे असते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन तक्ते काढा: एक फरकाचा, एक सारख्या भागांचा (modules). "Clearly highlight" म्हटल्यामुळे common features ला वेगळे शीर्षक द्या.
> - SAP च्या पाच खुणा अर्थासह लिहा: FI, CO, SD, MM, PP.
> - SAP ची सुरुवात १९७२ आणि Oracle चे EBS हे दोन मुद्दे विसरू नका.

*📘 Source: Block 2, Unit 8 "Integrated Applications" — §8.3, 8.6–8.8, Tables 8.1–8.2*

## Q6. “If a firm does not want to use its own internal resources to build and operate information systems, it can hire an external organization that specializes in providing these services to do the work.” Explain Outsourcing Information System along with its advantages. (संगणक प्रणालीचे काम बाहेरच्या तज्ज्ञ कंपनीला देणे आणि त्याचे फायदे) [20 marks]

> **In short:** Outsourcing means giving information system work to an outside specialist. It saves money, improves service, makes costs predictable and frees the firm's own people.

### Introduction

Every firm needs information systems, but not every firm wants to run a computer department. Skilled staff, machines and software are costly. The statement says that such a firm has another way: it can hire an outside expert. This is called outsourcing.

### Meaning of outsourcing information systems (माहिती प्रणालीचे काम बाहेर देणे)

**Outsourcing** (बाहेरच्या तज्ज्ञ कंपनीकडून काम करून घेणे) means handing over information system work to an outside **vendor** (सेवा विकणारी बाहेरची कंपनी) who specialises in it. Three kinds of work can be given:

1. running the computer centre;
2. managing the telecommunication network;
3. developing applications.

It is not a new idea. In 1963, Electronic Data Systems (EDS) already processed data for Frito-Lay and Blue Cross. Outsourcing grew because IT became a very large part of the spending of big firms. Managers began to look for ways to control this cost.

### Advantages of outsourcing (काम बाहेर दिल्याने काय मिळते)

```mermaid
flowchart TD
    A["Advantages of outsourcing"] --> B["Economy"]
    A --> C["Service quality"]
    A --> D["Predictability"]
    A --> E["Flexibility"]
    A --> F["Variable cost"]
    A --> G["Free resources"]
```

*Figure: Six advantages of outsourcing (draw this in the exam)*

1. **Economy.** The vendor serves many clients with the same skills and machines. This gives **economies of scale** (खूप ग्राहकांमुळे प्रत्येकामागचा खर्च कमी होणे). So it can give the same service for less money.
2. **Service quality.** A vendor that gives poor service loses the client. So the firm has more control over a vendor than over its own staff. It may get better service at the same cost or less.
3. **Predictability** (खर्च किती येईल ते आधीच कळणे). A contract fixes the price and the level of service. The firm knows its cost in advance.
4. **Flexibility.** When business grows, the vendor supplies more capacity. The firm need not rebuild its own computer centre.
5. **Fixed costs become variable.** In some contracts the firm pays per unit, for example per salary cheque processed. It pays only for what it uses.
6. **People and money become free.** Skilled staff can move to more important work. Sometimes the firm also sells its computers to the vendor and gets cash.

### Risks to remember (फायद्यासोबत येणारे धोके)

The question asks for advantages, but a manager must also know the risks:

- **Loss of control:** the firm may have to accept the vendor's technology and fees.
- **Leak of secrets:** outsiders handle important business information.
- **Dependency** (बाहेरची कंपनी अडचणीत आली तर आपणही अडकणे): if the vendor fails, the client's work also suffers.

### When should a firm outsource? (कोणते काम बाहेर द्यायचे आणि कोणते नाही)

| Question to ask | Outsource | Keep inside |
|---|---|---|
| Does it give a **competitive edge** (स्पर्धकांपेक्षा पुढे ठेवणारी खास गोष्ट)? | No: payroll, cafeteria accounts | Yes: airline reservation, plant scheduling |
| Can the service stop for a few hours? | Yes: employee insurance claims | No: airline reservation, catalogue orders |
| Will we still keep technical knowledge? | Yes | No |
| Is our own IT ability weak or old? | Yes | No |

*Table: What to outsource and what to keep (draw this in the exam)*

Outsourcing must also be managed well:

- Keep **mission-critical** work (बंद पडले तर संस्थाच थांबेल असे काम) and technology planning inside the firm.
- Write clear standards for response time, security and **backup** (माहितीची दुसरी जपून ठेवलेली प्रत).
- Make the contract flexible, because the business may change.

### Example

**Example** *(hypothetical)*. A sugar factory near Kolhapur has 800 workers. Its own payroll section costs ₹60,000 a month. A payroll company offers to do the work at ₹50 per worker. The new cost is 800 × 50 = ₹40,000 a month, so the factory saves ₹20,000. In the off-season only 300 workers remain, and the cost falls to 300 × 50 = ₹15,000. This shows both economy and variable cost. The factory still keeps its cane-price planning inside, because that information is secret.

### Conclusion

Outsourcing gives a firm expert service without building everything itself. Its main gains are lower cost, better service and freedom to grow. But the firm hands over only the work, not the responsibility. It must choose the right work, the right vendor and a clear contract.

> **मराठीत समजून घ्या:** लग्नात पाचशे माणसांचा स्वयंपाक घरी करता येतो, पण भांडी, माणसे आणि धावपळ खूप लागते. म्हणून लोक आचाऱ्याला ठरावीक दराने काम देतात. एका ताटाचा दर आधीच ठरतो, जेवढी ताटे तेवढेच पैसे, आणि घरची माणसे पाहुण्यांकडे लक्ष देऊ शकतात. कंपनी पगारपत्रकासारखे काम बाहेर देते तेव्हा हेच घडते. पण आचारी आला नाही तर अडचण होते, म्हणून करार नीट करावा लागतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सहा फायदे आकृतीत लिहा आणि प्रत्येक फायदा दोन वाक्यांत समजावा; प्रश्नाचा मुख्य भाग तोच आहे.
> - धोके फक्त तीन ओळींत लिहा, त्यांवर वेळ घालवू नका.
> - EDS, 1963 हे उदाहरण आणि payroll विरुद्ध airline reservation हा फरक लक्षात ठेवा.

*📘 Source: Block 3, Unit 9 "Building Information Systems" — §9.6*

## Q7. Write short notes on any three of the following: (a) Metropolitan Area Network (MAN) (b) Characteristics of Information (c) Features of Java (d) Blockchain (e) Smart Devices (पाचपैकी तीन छोट्या टिपा) [20 marks]

> **In short:** A MAN joins a city, good information has nine qualities, Java runs anywhere, blockchain is a shared record and smart devices act partly on their own.

### (a) Metropolitan Area Network (MAN) (एका शहरातील नेटवर्क जोडणारे मोठे नेटवर्क)

**Meaning.** A **MAN** (एका शहरापुरते पसरलेले नेटवर्क) is bigger than the LAN of one building but smaller than a WAN. It usually covers 5 to 50 km, that is, a city or a large area.

**Main points.**

1. **Structure.** It is generally several LANs joined by a fast **backbone** (सर्व नेटवर्कना जोडणारी मुख्य वेगवान वाहिनी).
2. **Links used.** Ethernet, optical fibre, point-to-point Wi-Fi, wireless LAN or microwave.
3. **Owner.** One organisation with many buildings, several organisations in one area, or the city itself as a public network.
4. **Campus network.** If all the buildings stand on one continuous property, the MAN is called a campus network.

| Basis | LAN | MAN | WAN |
|---|---|---|---|
| Area | One building, few km | City, 5–50 km | Many cities, countries |
| Speed | Highest | High | Lower |
| Owner | One organisation | One or a few organisations, or the city | Many carriers working together |

*Table: MAN compared with LAN and WAN (draw this in the exam)*

**Example** *(hypothetical)*. A university in Pune has ten colleges in the city. Each college has its own LAN. Optical fibre joins all ten LANs, so every college can use the central library database.

**Takeaway:** a MAN joins the LANs of one city into one fast network.

*📘 Source: Block 1, Unit 4 "Networking Technologies" — §4.4*

### (b) Characteristics of Information (चांगल्या माहितीची नऊ लक्षणे)

**Meaning.** **Data** (प्रक्रिया न केलेले कच्चे आकडे) is raw fact. Information is data put into a meaningful form for a person who has to decide. It is valuable only when it has these qualities:

| Characteristic | Meaning |
|---|---|
| 1. Accurate | Free from error. Wrong input gives wrong output: "garbage in, garbage out" |
| 2. Complete | Nothing important is hidden or left out |
| 3. Economical | Its benefit is much more than its cost |
| 4. Flexible | The same data can serve different users in different ways |
| 5. Reliable and verifiable | The user can trust it and check it |
| 6. Relevant (निर्णयाशी थेट संबंध असलेली) | It is connected with the decision |
| 7. Simple | Too much detail causes **information overload** (खूप माहितीमुळे महत्त्वाचे काय ते न कळणे) |
| 8. Timely | It comes before the decision, not after it |
| 9. Accessible and secure | Open to authorised people, closed to others |

*Table: Nine characteristics of valuable information (draw this in the exam)*

**Example.** The IGNOU book uses a bank. "1234, 5000" is only data. "Account 1234 withdrew ₹5,000 today" is information. The manager wants the total of all withdrawals, but a customer wants only his own balance. This is flexibility. If the total comes the next day, it is late and has little value.

**Takeaway:** the worst information is wrong information that the user believes to be right.

*📘 Source: Block 2, Unit 6 "Information Systems Economics and Security" — §6.3*

### (c) Features of Java (जावा भाषेची वैशिष्ट्ये)

**Meaning.** Java is a high-level, general-purpose, object-oriented language. Sun Microsystems developed it from 1991 and released it in 1995. Oracle bought Sun in 2010.

**Features.**

1. **Simple and familiar.** It is based on C and C++, but drops their difficult parts.
2. **Compiled and interpreted.** The compiler turns the program into **bytecode** (कोणत्याही यंत्रावर चालणारे मधले रूप). The **Java Virtual Machine, JVM** (बाइटकोड चालवणारा संगणकातील आभासी संगणक) then runs it.
3. **Platform-independent.** The same bytecode runs on Windows, Linux or Mac. The slogan is "Write Once, Run Anywhere".
4. **Object-oriented.** Data and the code that uses it are kept together inside a class.
5. **Secure and robust.** Bytecode is checked before it runs. Errors are handled, and unused memory is freed automatically.
6. **Distributed.** A program can use objects on another computer as easily as local ones.
7. **Multithreaded** (एकाच प्रोग्राममध्ये अनेक कामे एकाच वेळी). It can play music while the user scrolls the page.
8. **High performance and extensible.** A **Just-In-Time compiler** translates only the parts being used. New classes can be linked while it runs.

```mermaid
flowchart LR
    A["Source code .java"] --> B["javac compiler"]
    B --> C["Bytecode .class"]
    C --> D["JVM of any computer"]
    D --> E["Output"]
```

*Figure: Why Java runs anywhere (draw this in the exam)*

**Example** *(hypothetical)*. A bank writes its loan program once in Java. Head office runs it on Linux and the branches run it on Windows, without any change.

**Takeaway:** bytecode plus JVM makes Java independent of the machine.

*📘 Source: Block 3, Unit 11 "Computer Programming and Languages" — §11.6*

### (d) Blockchain (साखळीत जोडलेल्या, सर्वांकडे असलेल्या नोंदी)

**Meaning.** **Blockchain** is a digital record of transactions. It is shared by many computers instead of one owner. It is also called **distributed ledger technology** (एकच हिशोबवही सर्वांकडे ठेवण्याचे तंत्र).

**How it works.**

```mermaid
flowchart LR
    A["Transaction entered"] --> B["Sent to network"]
    B --> C["Network validates"]
    C --> D["Grouped in a block"]
    D --> E["Joined to the chain"]
    E --> F["Complete"]
```

*Figure: Steps in a blockchain transaction (draw this in the exam)*

**Main features.**

1. **Blocks in time order.** Each full block is closed, gets the time, and is linked to the block before it.
2. **Practically cannot be changed.** New records can be added, but old ones cannot be edited or deleted.
3. **No central owner.** Every member computer keeps a copy.
4. **Digital signature** (व्यवहार खऱ्या मालकानेच केला याची संगणकीय खूण). It protects each transaction from tampering.
5. **Trust without a middleman,** such as a bank.

**Uses.** Cryptocurrency such as Bitcoin, tracking of food and goods, trade finance and payments between countries.

**Limits** (not in the IGNOU book — addition). Some types use much electricity, are slower than a normal database, and have unclear rules.

**Example** *(hypothetical)*. A mango exporter, a transporter and a foreign buyer share one blockchain. Each adds the date and temperature at every stage. Nobody can secretly change an old entry later.

**Takeaway:** many equal copies make the record trustworthy.

*📘 Source: Block 4, Unit 15 "Emerging Trends in IT" — §15.7*

### (e) Smart Devices (स्वतः माहिती घेऊन थोडे काम करणारी यंत्रे)

**Meaning.** **Smart devices** are electronic gadgets that understand simple commands and help in daily work. They connect to other devices, usually by Wi-Fi or Bluetooth, and can work partly on their own.

**Common examples.** Smartphone, tablet, smartwatch and smart glasses. Refrigerators and container trackers can also be smart.

**Features.**

1. **Connected.** They share data with the user and with other devices.
2. **Interactive.** They react to touch, voice or movement.
3. **Partly independent.** They can act without a person giving every order.
4. **Small but powerful.** They have their own processor and gigabytes of storage.
5. **Intelligent.** Many use **artificial intelligence** (यंत्राला माणसासारखा विचार करायला शिकवणे) and machine learning.

When many smart devices are joined by the Internet, they form the **Internet of Things, IoT** (इंटरनेटने एकमेकांशी जोडलेल्या रोजच्या वस्तू).

**Business uses.** Machine watching in factories, patient care in hospitals and tracking of goods.

**Example.** A FASTag on a car is read at the toll plaza, and the toll is paid without stopping. A smart electricity meter sends its reading to the power company. (not in the IGNOU book — addition)

**Takeaway:** a smart device senses, connects and acts. But its data must be kept private.

*📘 Source: Block 1, Unit 2 "Computer Systems and Smart Devices" — §2.9*

### Conclusion

These topics belong to one chain. Smart devices collect data, and networks such as a MAN carry it. Java programs process it, and blockchain can store it safely. The result is useful only if the information is accurate, relevant and timely.

> **मराठीत समजून घ्या:** दूध संघाचे उदाहरण घ्या. प्रत्येक गावात दूध मोजणारे यंत्र आकडा स्वतः पाठवते; हे smart device. शहरातील सर्व संकलन केंद्रे एकमेकांशी जोडलेली असतात; हे MAN. एकच प्रोग्राम सगळ्या संगणकांवर चालतो; हे Java चे वैशिष्ट्य. शेतकरी, वाहतूकदार आणि संघ यांच्याकडे तीच नोंद असते आणि ती कोणी बदलू शकत नाही; हे blockchain. हा आकडा अचूक आणि वेळेवर मिळाला तरच दर ठरवायला उपयोगी पडतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फक्त तीन टिपा लिहा; प्रत्येकीला ११ मिनिटे द्या.
> - प्रत्येक टिपेत अर्थ, ४–५ मुद्दे, एक छोटी आकृती किंवा तक्ता आणि एक उदाहरण असावे.
> - MAN चे अंतर ५ ते ५० किमी, माहितीची नऊ लक्षणे आणि Java चे bytecode व JVM हे शब्द विसरू नका.
