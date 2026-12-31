# MMPC-008: Information Systems for Managers — Solved Paper, December 2025

*3 hours · 100 marks · attempt any five of seven questions · all questions carry equal marks (20 each) · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Types of computers and speed factors | 2 | Theory | 1 of 9 |
| Q2 | Internet, intranet and TCP/IP | 4 | Theory | 3 of 9 (TCP/IP 1 of 9) |
| Q3 | Information system as a base for human judgment | 5, 7 | Theory (comment) | 1 of 9 |
| Q4 | Integrated software applications | 8 | Theory | 4 of 9 |
| Q5 | SDLC: phases and importance | 10 | Theory | 6 of 9 |
| Q6 | Data, information, DBMS and its components | 6, 12 | Theory | 2 of 9 |
| Q7 (a) | Blockchain | 15 | Short notes | 2 of 9 |
| Q7 (b) | Cryptocurrency | 15 | Short notes | 1 of 9 |
| Q7 (c) | Algo trading | 14 | Short notes | 1 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper, as a long question or a short note.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे सातही प्रश्न वाचा आणि पाच निवडा. मग प्रत्येक उत्तराला ३४ मिनिटे द्या: १० + ५ × ३४ = १८० मिनिटे. या पेपरमध्ये Q4 आणि Q5 हे विषय सर्वात जास्त वेळा आले आहेत, म्हणून ते आधी पाहा. Q2 आणि Q6 मध्ये तक्ता व आकृती सहज काढता येते. Q7 मध्ये पर्याय नाही: तिन्ही टिपा लिहाव्या लागतात. Algo trading पुस्तकात नीट समजावलेले नाही, म्हणून तिन्ही येत असतील तरच Q7 घ्या.

## Q1. What are the various types of computers ? What factors affect the speed of a computer ? (संगणकाचे लहान-मोठे प्रकार आणि वेग कशावर अवलंबून असतो) [20 marks]

> **In short:** Computers range from supercomputers to network computers. Speed depends on word length, clock speed, bus width, instruction set and memory, not on clock speed alone.

### Introduction

A **computer** is an electronic machine that accepts data, processes it by a stored program and gives a result. All computers do this basic work. But they differ in power, size, price and use. A bank's main computer and a student's laptop are not the same.

### Types of computers (कामानुसार लहान-मोठे संगणक)

```mermaid
flowchart TD
    A["1. Supercomputer"] --> B["2. Mainframe"]
    B --> C["3. Minicomputer"]
    C --> D["4. Workstation"]
    D --> E["5. Microcomputer (PC)"]
    E --> F["6. Network computer"]
```

*Figure: Types of computers, from the most powerful to the least (draw this in the exam)*

1. **Supercomputer** (सर्वात ताकदीचा व महाग संगणक). It does huge calculations very fast. *Use:* weather forecasting and scientific research. India's C-DAC builds the PARAM series (addition).
2. **Mainframe** (मोठ्या संस्थेचा मुख्य केंद्रीय संगणक). It is less powerful and cheaper than a supercomputer. It works as the central database and file server of a large organisation. *Use:* main systems of banks, railway reservation.
3. **Minicomputer or midrange computer.** It is less powerful than a mainframe. Large firms may use many of them instead of one mainframe. Then the work does not stop if one fails. Small firms use one as a server.
4. **Workstation** (चित्रे व अवघड गणिते करणाऱ्या तज्ज्ञाचा संगणक). It has very clear graphics and fast calculation. *Use:* engineering design and financial analysis.
5. **Microcomputer or personal computer.** It is for general use by one person. It may be a desktop or a portable laptop. *Use:* office work and study.
6. **Network computer** (स्वतःची साठवण जवळजवळ नसलेला, मुख्य संगणकावर चालणारा). It has a screen and keyboard but little storage or processing power. It uses the power of a central computer. *Use:* low-cost counters and call centres.

Today **smart devices** (स्वतः माहिती घेऊन काम करणारी यंत्रे) such as smartphones and smart watches also work as small computers.

### Measuring speed (वेग कसा मोजतात)

The **CPU** (सूचना वाचून काम करणारा संगणकाचा मेंदू) carries out machine instructions. Speed is the number of machine instructions completed in one second. It is measured in **MIPS**, millions of instructions per second, or BIPS, billions per second.

### Factors that affect speed (वेग वाढवणाऱ्या किंवा कमी करणाऱ्या गोष्टी)

| Factor | Meaning | Effect on speed |
|---|---|---|
| Word length (एका वेळी किती बिट हाताळतो) | Bits processed in one cycle | 64-bit is faster than 32-bit |
| Clock speed (एका सेकंदात किती ठोके) | Cycles per second, in gigahertz | More cycles, more work |
| Bus width (माहिती नेणाऱ्या मार्गाची रुंदी) | Bits carried at one time | If it is half the word length, one word needs two cycles |
| Instruction set (CPU ला समजणाऱ्या सूचनांचा संच) | Simple or long instructions | Simple instructions (RISC) finish faster |
| Main memory, RAM | Working space for programs | Too little RAM makes the computer slow |
| Cache (पुन्हा लागणारी माहिती हाताशी ठेवणारी स्मृती) | Very fast memory near the CPU | CPU waits less for data |

*Table: Factors that affect the speed of a computer*

The first four factors are in the book's section on speed. Memory and cache come from its next section.

**Other factors in modern computers (addition):**

- **Cores** (एकाच चिपवरील स्वतंत्र काम करणारे मेंदू): many cores can share the work.
- **Storage:** a solid-state disk gives data faster than a hard disk.
- **Software:** too many programs running together slow the computer.

### Clock speed is not everything

A higher clock speed does not always mean a faster computer. The book says there is **no direct relationship** between clock frequency alone and real speed. If memory is slow, a fast CPU only waits.

So experts use **benchmark programs** (प्रत्यक्ष वेग मोजणारे चाचणी प्रोग्राम). The same test program is run on two computers. The one that finishes first is faster for that work.

### Example

*(Hypothetical)* A diagnostic centre in Pune compares two computers:

| Point | Computer A | Computer B |
|---|---|---|
| Clock speed | 4.0 GHz | 3.2 GHz |
| RAM | 4 GB | 16 GB |
| Disk | Hard disk | Solid-state disk |
| Time to open one scan (test) | 14 seconds | 6 seconds |

*Table: Result of a simple benchmark test*

Computer B wins although its clock is slower. Its memory and disk feed the CPU quickly. The centre chooses B for the doctor and a simple PC for the billing counter.

### Conclusion

Computers range from supercomputers to network computers, and each type suits a different need. Speed is the result of the CPU, bus, memory and software working together. A manager should choose the type by the work and compare speed by a real test.

> **मराठीत समजून घ्या:** ट्रक, टेम्पो आणि दुचाकी या सगळ्या गाड्याच, पण काम वेगळे; संगणकाचे प्रकारही तसेच. आता वेग पाहा. माल लवकर पोहोचायचा असेल तर फक्त गाडीचे इंजिन जोरदार असून चालत नाही. रस्ता रुंद हवा (bus width), एका वेळी जास्त माल मावला पाहिजे (word length) आणि माल दाराजवळ तयार हवा (cache). यातले एकही कमी पडले तरी गाडी थांबून राहते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन भाग आहेत: सहा प्रकारांची उतरती साखळी काढा आणि वेगाच्या घटकांचा तक्ता द्या.
> - Word length, clock speed, bus width, instruction set हे पुस्तकातील चार घटक नक्की लिहा; MIPS चा उल्लेख करा.
> - "जास्त GHz म्हणजे जास्त वेग" असे लिहिणे ही नेहमीची चूक आहे; benchmark चाचणी सांगा.

*📘 Source: Block 1, Unit 2 "Computer Systems and Smart Devices" — §2.4, §2.5, §2.11*

## Q2. Differentiate between Internet and Intranet. Describe TCP/IP protocol suite briefly. Give suitable examples of protocols. (जगाचे व संस्थेचे नेटवर्क आणि दोन्ही चालवणारे नियम) [20 marks]

> **In short:** The Internet is open to the whole world, while an intranet is only for one organisation. Both use TCP/IP, a set of rules such as HTTP, SMTP, TCP and IP.

### Introduction

When computers are joined, they can share data. Some networks serve the whole world, and some serve only one firm. Both need common rules to send and receive messages. These rules are called **protocols** (संगणकांनी एकमेकांशी बोलण्याचे ठरलेले नियम).

### Internet and intranet (सर्वांसाठी खुले आणि फक्त संस्थेपुरते)

- The **Internet** (जगभरच्या नेटवर्कना जोडणारे मोठे नेटवर्क) is a network of networks. Routers join thousands of networks. It has no central administration.
- An **intranet** (फक्त संस्थेतील लोकांसाठीचे नेटवर्क) links the computers of one organisation. It uses the same web tools, such as browsers. It stays behind a **firewall** (नको असलेल्यांना बाहेर रोखणारा पहारेकरी).

| Basis | Internet | Intranet |
|---|---|---|
| Users | Anyone | Authorised staff only |
| Area | Whole world | One organisation, at any number of places |
| Owner | No single owner | The organisation |
| Access | Open | Login and permission needed |
| Security | Lower; open to many threats | Higher; protected by a firewall |
| Information | Public pages, shopping, social media | Stock, circulars, HR rules |
| Use | Search, e-commerce, e-mail | Internal communication and records |
| Example | Searching on Google | Employee portal of a company |

*Table: Internet and intranet compared*

An **extranet** (निवडक बाहेरच्यांना दिलेला मर्यादित प्रवेश) opens a part of the intranet to selected outsiders, such as dealers and suppliers.

### TCP/IP protocol suite (इंटरनेट चालवणारा नियमांचा संच)

**TCP/IP** means Transmission Control Protocol / Internet Protocol. It is not one rule but a group of rules, so it is called a suite. Both the Internet and intranets use it.

The work is divided into four layers:

```mermaid
flowchart TD
    A["1. Application"] --> B["2. Transport"]
    B --> C["3. Internet"]
    C --> D["4. Network access"]
```

*Figure: Four layers of TCP/IP, from the user down to the cable (draw this in the exam)*

| Layer | Its work | Protocols |
|---|---|---|
| Application | Serves the user's program | HTTP, FTP, SMTP, DNS |
| Transport | Breaks and joins the message; checks errors | TCP, UDP |
| Internet | Gives the address and finds the route | IP, ARP |
| Network access | Sends data through cable or Wi-Fi | Ethernet, Wi-Fi |

*Table: Layers of TCP/IP (standard names)*

The IGNOU book names the four layers application, network, data link and physical. Either set is correct if you explain it.

**Work of TCP** (संदेश तुकडे करून बिनचूक पोहोचवणे):

1. It breaks a large message into small **packets** (मोठ्या संदेशाचे छोटे तुकडे).
2. It gives each packet a number.
3. It checks for errors and sends a lost packet again.
4. It joins the packets in the right order at the other end.

**Work of IP** (प्रत्येक तुकड्यावर पत्ता लिहून मार्ग दाखवणे): It puts the address of the sender and the receiver on each packet. An **IP address** is a number such as 192.168.1.10. Packets may travel by different routes.

### Examples of protocols (कोणता नियम कोणत्या कामाला)

| Protocol | Work |
|---|---|
| HTTP | Brings web pages to the browser |
| FTP | Sends and receives files |
| SMTP | Sends e-mail |
| POP3 | Downloads e-mail to the user's computer |
| IMAP | Lets the user read mail kept on the server |
| Telnet | Lets the user work on a distant computer |
| DNS | Changes a name like www.ignou.ac.in into an IP address |
| DHCP | Gives an IP address to a computer automatically |
| ARP | Finds the hardware address for an IP address |

*Table: Common protocols of the TCP/IP suite*

### Example

A student opens www.ignou.ac.in. DNS finds the IP address of the site. HTTP asks for the page. TCP breaks the page into packets, and IP brings them by the best routes. TCP joins them again, and the browser shows the page.

*(Hypothetical)* A bank clerk in Akola opens a circular on the bank's intranet. The same protocols work, but the firewall keeps outsiders away.

### Conclusion

The Internet connects the world, and an intranet connects one organisation safely. Both speak the same language, TCP/IP. TCP makes delivery reliable, IP finds the way, and other protocols handle web pages, files and e-mail.

> **मराठीत समजून घ्या:** इंटरनेट म्हणजे सगळ्यांसाठी खुला महामार्ग, आणि intranet म्हणजे कारखान्याच्या आवारातील आतला रस्ता; फाटकावर पहारेकरी असतो. आता TCP/IP पाहा. मोठे सामान दुसऱ्या गावी पाठवताना आपण त्याचे खोके करतो आणि प्रत्येकावर क्रमांक लिहितो, हे TCP चे काम. खोक्यावर पत्ता लिहून योग्य गाडीत टाकणे, हे IP चे काम. तिकडे पोहोचल्यावर क्रमाने खोके उघडले की सामान पूर्ण मिळते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फरकाचा तक्ता किमान सहा मुद्द्यांचा काढा: users, owner, access, security, information, example.
> - TCP/IP चे चार थर आणि TCP व IP यांचे काम वेगळे लिहा.
> - प्रत्येक protocol पुढे त्याचे काम लिहा; SMTP पाठवते आणि POP3 उतरवून घेते, यात गोंधळ करू नका.

*📘 Source: Block 1, Unit 4 "Networking Technologies" — §4.4, §4.6*

## Q3. “In the end, the information system is recognized only as a foundation for human judgment, insight and inventiveness.” Do you agree with this statement ? Discuss. (प्रणाली फक्त पाया आहे; अंतिम निर्णय माणसाचाच, हे पटते का) [20 marks]

> **In short:** Yes, I largely agree. The system gives facts, analysis and alternatives, but people supply judgment, insight and new ideas. Only routine decisions can be left to the system.

### Introduction

Computers today calculate in seconds what took months earlier. So some people feel that machines will take all decisions. The statement gives a different view. It says that an information system is only the base, and the human mind builds on it.

### Meaning of the statement (पाया प्रणालीचा, इमारत माणसाची)

- **Foundation:** the system supplies correct and timely information.
- **Judgment** (अनुभव व परिस्थिती पाहून योग्य-अयोग्य ठरवणे): the manager weighs the facts and chooses.
- **Insight** (आकड्यांमागचे खरे कारण ओळखणे): he sees what lies behind the figures.
- **Inventiveness** (पूर्वी नसलेला नवा उपाय सुचणे): he thinks of something new.

```mermaid
flowchart TD
    A["Data"] --> B["Information"]
    B --> C["Knowledge"]
    C --> D["Wisdom"]
```

*Figure: From data to wisdom; the system is strong in the first two, people in the last two (draw this in the exam)*

### Why I agree (माणसाशिवाय निर्णय का पूर्ण होत नाही)

1. **A system assists; it does not decide.** Keen and Scott Morton say that a **DSS** (अवघड निर्णयासाठी पर्याय तपासणारी प्रणाली) supports managerial judgment and does not replace it.
2. **Many decisions have no fixed rule.** Herbert Simon speaks of three stages: **intelligence** (समस्या ओळखणे), **design** (पर्याय तयार करणे) and **choice** (एक पर्याय निवडणे). When none of these follows a set rule, the decision is **non-programmed** (नवा, अनपेक्षित, नियम नसलेला निर्णय). A new factory is an example. Here the manager must think.
3. **Output depends on input.** Wrong data gives a wrong report. A person must notice that something is odd.
4. **Models are simple pictures.** A model leaves out many real things, such as fear, trust and local customs.
5. **New ideas come from people.** A system can show that sales are falling. A person thinks of a new product.
6. **Responsibility is human.** A computer cannot answer to a customer or a court. Questions of fairness need human values.
7. **Even AI has limits.** The IGNOU book says that AI **augments** (माणसाला बाजूला न सारता त्याची क्षमता वाढवणे) human ability and does not replace it.

### The other side (प्रणाली स्वतः निर्णय कधी घेते)

The word "only" in the statement is a little too strong. Some work is now done by the system itself.

| Type of decision | Who can decide | Example |
|---|---|---|
| Programmed (पुन्हा पुन्हा येणारा, नियमाने घेता येणारा) | The system, by a rule | Reorder stock below 100 units |
| Semi-programmed | System and manager together | Studying a cost difference |
| Non-programmed | The manager, with help | Entering a new market |

*Table: Role of the system in three types of decisions*

A system can also give a competitive advantage. For example, quick online booking can attract customers. But people designed that system, set its rules and must watch it.

### How systems strengthen human judgment

- **MIS** gives regular reports, so the manager sees problems early.
- **DSS** answers "what-if" questions, so he can test an idea without risk.
- **EIS** shows trends to top managers in simple graphs.
- Routine work goes to the computer, so people get time to think.

Without a good foundation, judgment becomes guesswork. Without judgment, the foundation is of no use. Both are needed.

### Example

*(Hypothetical)* A tractor company sees in its MIS that sales in Vidarbha fell by 20%. The DSS suggests a price cut. The sales manager visits the villages. He finds that farmers like the tractor but cannot pay the full price before the harvest. He starts a plan with payment after the harvest. Sales recover without a price cut.

The system showed the problem. Human insight found the cause, and human inventiveness gave the solution.

### Conclusion

I agree with the statement, except that routine decisions can be left to the system. For new, important and ethical decisions, the system is the foundation and the manager is the builder. The best result comes when the system informs and the human decides.

> **मराठीत समजून घ्या:** शेतकऱ्याच्या मोबाईलवर पावसाचा अंदाज, बाजारभाव आणि मातीचा अहवाल येतो. ही सगळी माहिती उपयोगाची आहे. पण कोणते पीक घ्यायचे, कर्ज किती काढायचे आणि शेजाऱ्यांपेक्षा वेगळे काय करायचे, हे तो आपल्या अनुभवाने आणि कल्पनेने ठरवतो. मोबाईल चुकीचा अंदाजही देऊ शकतो. म्हणून माहिती प्रणाली हा पाया आहे; त्यावर घर कसे बांधायचे हे माणूसच ठरवतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - "Do you agree?" याचे उत्तर पहिल्याच परिच्छेदात द्या: Yes, largely agree.
> - Judgment, insight, inventiveness या तिन्ही शब्दांचा अर्थ एकेका ओळीत लिहा.
> - Simon, Keen and Scott Morton ही नावे द्या. फक्त एकच बाजू मांडणे ही नेहमीची चूक आहे; programmed निर्णयांची दुसरी बाजूही लिहा.

*📘 Source: Block 2, Unit 5 "MIS and Control Systems" — §5.4, §5.6; Unit 6 — §6.3; Unit 7 — §7.6, §7.10; Block 4, Unit 14 — §14.3*

## Q4. What are integrated software applications ? Discuss their advantages and business utility. (सर्व विभागांचे काम एकाच सॉफ्टवेअरवर आणि त्याचा उपयोग) [20 marks]

> **In short:** Integrated software applications join all departments on one shared set of data. They give real-time information, lower cost, better control and better customer service.

### Introduction

In a growing firm, sales, stores and accounts often use separate programs. The figures do not match, and reports come late. Integrated software joins them into one system.

### Meaning of integrated software applications (सगळीकडे एकच आकडा दिसणारी व्यवस्था)

"Integration" means joining together. **Integrated software applications** (सर्व विभागांना एकाच माहितीसाठ्यावर जोडणारे सॉफ्टवेअर) bring all information sources of a business into one framework. Data is entered once. Every department then uses the same data.

```mermaid
flowchart TD
    E["ERP: one shared database"] --> F["Finance and HR"]
    E --> M["Production"]
    E --> C["CRM: customers"]
    E --> S["SCM: suppliers"]
    E --> B["BI: reports"]
```

*Figure: Integrated applications around one database (draw this in the exam)*

| Part | What it does |
|---|---|
| ERP, Enterprise Resource Planning (सर्व विभाग एकाच माहितीसाठ्यावर चालवणारे सॉफ्टवेअर) | Joins planning, production, sales, finance and HR. Gartner coined the term around 1990 |
| CRM, Customer Relationship Management (ग्राहकाची माहिती ठेवून नाते टिकवणे) | Handles every contact with customers |
| SCM, Supply Chain Management (कच्च्या मालापासून ग्राहकापर्यंतचा प्रवास सांभाळणे) | Manages goods and data from supplier to consumer |
| BPR, Business Process Re-engineering (जुनी कामपद्धत मोडून नव्याने आखणे) | Redesigns the work for better cost and speed |
| BI, Business Intelligence (आकड्यांतून धंद्याला उपयोगी अर्थ काढणारी साधने) | Analyses data for forecasts |
| PMS, Project Management System | Tracks tasks, cost and deadlines of a project |

*Table: Parts of integrated business software*

*Products:* SAP S/4HANA, Oracle E-Business Suite, Microsoft Dynamics and Tally. Odoo and ERPNext are open source.

### Advantages (एकत्र जोडल्याने काय मिळते)

1. **Single, consistent data.** There is no repeated entry and no mismatch.
2. **Real-time information** (घटना घडताच लगेच मिळणारी माहिती). Managers see today's position today.
3. **Faster decisions.** Nobody waits for a summary from each department.
4. **Lower cost.** Paperwork and useless steps are removed.
5. **Better use of the four Ms:** materials, machines, men and money.
6. **Transparency and control.** Every activity is visible, and the system records who did what.
7. **Better customer service.** The customer gets quick news of the order and payment.
8. **Easy maintenance on the cloud** (दुसऱ्याच्या संगणकावरून इंटरनेटने मिळणारी सेवा). The firm need not keep its own servers.

### Business utility (व्यवसायाला प्रत्यक्ष उपयोग)

1. **To survive competition.** Rivals work at low cost with quick information. A firm without integration falls behind.
2. **To serve many fields.** Factories, banks, hospitals and colleges use it.
3. **To plan the future.** BI tools use company data and web data for forecasts.
4. **To manage projects.** PMS shows which task is late and how much money is spent.
5. **To change the way of working.** ERP and BPR together remove old, slow methods.
6. **To grow into e-business** (व्यवसायाची सगळी कामे डिजिटल पद्धतीने करणे). The book shows four generations:

```mermaid
flowchart TD
    A["1. Website"] --> B["2. Online shop"]
    B --> C["3. CRM and SCM linked"]
    C --> D["4. Whole firm online"]
```

*Figure: Four generations of e-business (draw this in the exam)*

E-commerce is only buying and selling online. E-business is wider, because it covers every process of the firm.

### Limits and care needed

- It costs money and takes time.
- Staff may resist the new method, so training is necessary (addition).
- Write the present method (**As-Is**) and the new method (**To-Be**) clearly.
- Involve the users of every department till the end.
- One small mistake can stop the whole business, because everything is connected.

### Example

The IGNOU book gives this example. A customer orders online. The system gives the order to a plant and checks the stock. It orders the raw material that is short. It also updates accounts and inventory at the same time. Nobody types the same data again.

*(Hypothetical)* A small trader in Latur does the same with simple accounting software. One sales bill reduces the stock, adds to the party's dues and updates the tax record.

### Conclusion

Integrated applications turn separate departments into one connected firm. They give everyone the same correct data, reduce cost and speed up decisions. But the firm gets these benefits only with good planning and trained people.

> **मराठीत समजून घ्या:** मोठ्या उपाहारगृहात वाढपी, स्वयंपाकघर, कोठार आणि गल्ला वेगवेगळ्या वह्या ठेवत असतील तर गोंधळ होतो. एकाच यंत्रावर मागणी नोंदवली की स्वयंपाकघराला पदार्थ कळतो, कोठारातील साठा कमी होतो आणि गल्ल्यावर बिल तयार होते. मालकाला एका पडद्यावर दिवसभराची विक्री दिसते. Integrated software कंपनीच्या सर्व विभागांसाठी हेच करते. मात्र यंत्र चुकले तर सगळेच थांबते, म्हणून आधी नीट तयारी हवी.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - मध्यभागी ERP आणि भोवती CRM, SCM, BI, Finance अशी आकृती काढा.
> - Advantages आणि business utility एकत्र करू नका; दोन वेगळी शीर्षके द्या.
> - E-business च्या चार पिढ्या आणि चार M (materials, machines, men, money) विसरू नका.

*📘 Source: Block 2, Unit 8 "Integrated Applications" — §8.3–8.5*

## Q5. Explain the different phases of system development life cycle. Discuss the importance of each step. (प्रणाली उभारण्याचे सात टप्पे आणि प्रत्येकाचे महत्त्व) [20 marks]

> **In short:** SDLC builds a system in seven phases, from identifying the project to maintaining the system. Each phase gives an output that the next phase needs.

### Introduction

A large information system cannot be built in one jump. The work must be divided into steps, and each step must be checked. This planned method is called the life cycle.

### Meaning of SDLC (गरजेपासून देखभालीपर्यंतच्या ठरलेल्या पायऱ्या)

The **system development life cycle, SDLC**, is a step-by-step method of building an information system. It keeps the project under control. It makes sure that the final system meets the needs of the users.

The traditional life cycle has four steps: initiation, development, implementation, and operation and maintenance. The IGNOU book explains it in detail through seven phases. This is also called the **waterfall model** (पाणी वरून खाली पडते तसे टप्पे पुढेच जातात).

```mermaid
flowchart TD
    A["1. Identification and selection"] --> B["2. Initiation and planning"]
    B --> C["3. Analysis"]
    C --> D["4. Logical design"]
    D --> E["5. Physical design"]
    E --> F["6. Implementation"]
    F --> G["7. Operation and maintenance"]
```

*Figure: Seven phases of the SDLC; when the system becomes old, the cycle starts again (draw this in the exam)*

### The phases and the importance of each (टप्प्यात काय होते आणि तो का हवा)

**1. Project identification and selection.** Users report a problem, a new task or a new opportunity. The firm lists all requests and selects the most useful project.

*Importance:* money goes to the right project first.

**2. Project initiation and planning.** The team fixes the **scope** (प्रणालीत काय येणार आणि काय नाही). It prepares a baseline plan of time, people and cost. Benefits are compared with costs.

*Importance:* a clear scope prevents delay and extra cost.

**3. Analysis.** Analysts study the present system. They use documents, observation, questionnaires and interviews. A **feasibility study** (प्रकल्प शक्य व फायदेशीर आहे का याची तपासणी) checks technical, economic and organisational sides. All needs are written in the **SRS** (प्रणालीकडून हव्या असलेल्या सर्व गोष्टींचा लेखी दस्तऐवज).

*Importance:* if the needs are wrong, the whole system is wrong.

**4. Logical design** (यंत्र न ठरवता प्रणाली काय करेल ते मांडणे). It shows *what* the system will do: inputs, outputs, processes and controls. **Data flow diagrams** (माहिती कुठून येते व कुठे जाते याचे चित्र) are drawn.

*Importance:* users can check the plan before money is spent on machines.

**5. Physical design** (तेच काम कोणत्या यंत्रावर व कसे होईल ते ठरवणे). It shows *how* the system will be built. The team selects the language, database, hardware and network.

*Importance:* programmers get exact instructions.

**6. Implementation.** It includes coding, testing, training and **conversion** (जुन्या प्रणालीकडून नव्या प्रणालीकडे जाणे). Testing has three levels: unit, system and acceptance testing.

*Importance:* errors are found before real work begins, and users learn the system.

**7. Operation and maintenance.** The system is used every day, backed up and improved. Maintenance has three types:

- *Corrective:* removing errors.
- *Adaptive:* changing for new rules, such as a new rate of Dearness Allowance.
- *Perfective:* making the system better.

*Importance:* it keeps the system useful for many years.

### Four ways of conversion

| Method | How it works | Risk |
|---|---|---|
| Parallel | Old and new run together | Lowest, but costly |
| Direct | Old stops, new starts the same day | Highest |
| Pilot | New system first in one branch | Low |
| Phased | One part changes at a time | Low, but slow |

*Table: Conversion strategies in phase 6*

### Output of each phase

| Phase | Main output |
|---|---|
| 1 | List of approved projects |
| 2 | Baseline project plan |
| 3 | Functional specification and SRS |
| 4 | Data flow diagrams and layouts |
| 5 | Technical specification for programmers |
| 6 | Tested system and trained users |
| 7 | Operations manual and improved versions |

*Table: Deliverables of the seven phases*

### Example

*(Hypothetical)* A credit society in Beed wants a loan system. It selects this project first (1) and fixes a budget of ₹8 lakh (2). Analysts interview clerks and write the needs (3). They draw screens and reports (4) and select the database (5). The system runs in one branch for a month, and the staff are trained (6). Later the interest rule changes, and the program is updated (7).

### Limits of SDLC

It is a long process. It is not easy to go back to an earlier phase. In a hurry, people may sign papers they do not understand.

### Conclusion

SDLC divides a big, risky project into seven clear phases. Every phase has its own output and purpose. A mistake in an early phase costs much more later, so no step should be skipped.

> **मराठीत समजून घ्या:** घर बांधण्याचा क्रम आठवा. घर हवे का (1), किती पैसे आणि किती खोल्या (2), कुटुंबाच्या गरजा (3), नकाशा (4), विटा-सिमेंट-नळ ठरवणे (5), बांधकाम, तपासणी आणि गृहप्रवेश (6), मग रंग व दुरुस्ती (7). नकाशातील चूक कागदावर खोडरबराने सुधारते, पण भिंत उभी राहिल्यावर ती पाडावी लागते. म्हणूनच सुरुवातीच्या टप्प्यांना इतके महत्त्व आहे.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सात टप्प्यांची साखळी काढा आणि प्रत्येक टप्प्याखाली "Importance" अशी वेगळी ओळ लिहा; प्रश्नात ते स्पष्ट विचारले आहे.
> - Logical म्हणजे "what" आणि physical म्हणजे "how", हा फरक चुकवू नका.
> - Testing चे तीन, conversion चे चार आणि maintenance चे तीन प्रकार लिहा.

*📘 Source: Block 3, Unit 10 "System Analysis and Design" — §10.4–10.5*

## Q6. What do you understand by ‘data’ and ‘information’ ? What do you understand by DBMS ? Describe its components. (कच्चे आकडे, त्यांचा अर्थ आणि ते सांभाळणारे सॉफ्टवेअर) [20 marks]

> **In short:** Data is raw facts, and information is processed data useful for a decision. A DBMS is software that stores, protects and finds data through seven components.

### Introduction

Every sale, payment and visit creates data. A firm that keeps this data well can take better decisions. A Database Management System does this work.

### Data and information (कच्चे आकडे आणि त्यांतून निघालेला अर्थ)

**Data** (प्रक्रिया न केलेले कच्चे आकडे व नोंदी) means raw facts and figures. **Information** (निर्णयाला उपयोगी पडेल अशी मांडलेली माहिती) is data put into a useful context and given to a person who decides.

*Example from the IGNOU book.* A paper shows: 1234 5000.00, 2345 7000.00, 3456 4500.00, 2571 8000.00. This is only data. Now add two headings, "Account number" and "Money withdrawn today". The total is 5,000 + 7,000 + 4,500 + 8,000 = **₹24,500**. The bank manager can now decide how much cash to keep. This is information.

| Basis | Data | Information |
|---|---|---|
| Nature | Raw facts | Processed and arranged |
| Meaning | No clear meaning alone | Meaning in a context |
| Role | Input | Output |
| Use | Not directly useful for decisions | Helps to decide |
| Example | Each sale bill of a day | Total sale of the day |

*Table: Data and information compared*

Good data should be **accurate, timely and relevant**.

### Meaning of DBMS (माहितीसाठा तयार करणारे व सांभाळणारे सॉफ्टवेअर)

A **database** (एकमेकांशी जोडलेल्या नोंदींचा नीट मांडलेला साठा) is an organised collection of related data. A **Database Management System, DBMS**, is the software that creates, stores, changes and protects the database. *Examples:* Oracle, SQL Server, MySQL and Microsoft Access.

**Why it is useful:**

1. All authorised users can share the data.
2. It reduces **redundancy** (तीच माहिती अनेक ठिकाणी साठवणे).
3. It protects data from unauthorised users.
4. The user need not know where or how the data is stored.

The book compares it to a restaurant. The customer reads the menu and orders. He need not know how the kitchen is arranged.

### Components of a DBMS (मागणी समजून माहिती आणून देणारे सात भाग)

```mermaid
flowchart TD
    A["User's query"] --> B["Query processor"]
    B --> C["Data manager"]
    C --> D["File manager"]
    D --> E["Disk manager"]
    E --> F["Stored database"]
```

*Figure: How a user's question reaches the database; the data dictionary helps at each step (draw this in the exam)*

1. **DML pre-compiler.** DML commands insert, change, delete and fetch data. This part changes DML statements inside a program into normal calls of the host language.
2. **DDL compiler.** DDL commands define the structure of tables. This part changes the definitions into tables of **metadata** (साठवलेल्या माहितीची ओळख सांगणारी माहिती).
3. **File manager** (नोंद कोणत्या फाइलमध्ये आहे ते शोधणारा). It manages the structure of files and the space on the disk.
4. **Disk manager.** It is a part of the operating system. It does the actual reading and writing on the disk.
5. **Data manager** (सर्व कामांचा मुख्य भाग). It is the heart of the DBMS. It stands between the stored data and the queries. It enforces rules and stops unauthorised users. *Example of a rule:* the date of joining cannot be before the date of birth.
6. **Query processor** (वापरणाऱ्याचा प्रश्न समजून घेणारा). It changes the user's question into a form that the data manager can use.
7. **Data dictionary** (कोणती माहिती कुठे याची यादी). It keeps details of tables, columns, users and permissions. It works like the index of a book.

The **Database Administrator, DBA** (माहितीसाठ्याची जबाबदारी घेणारी व्यक्ती) is not a software part. He looks after the whole system.

### Example

*(Hypothetical)* A clerk of a hospital in Sangli asks, "Which patients visited Dr. Patil today?" The query processor reads the question. The data dictionary tells which table has the visits. The data manager checks that the clerk has permission. The file manager and disk manager bring the records. The clerk sees a list of 18 names within a second.

### Limits of a DBMS

- Software and trained staff cost money.
- One failure can affect all users if there is no backup.

### Conclusion

Data becomes valuable only when it turns into information. A DBMS keeps data in one safe place and gives it to the right person. Its seven components work together, so the user gets an answer without knowing the technical details.

> **मराठीत समजून घ्या:** ग्रंथालय आठवा. तुम्ही पुस्तकाचे नाव सांगता; ग्रंथपाल यादी पाहतो, तुमचे ओळखपत्र तपासतो आणि मदतनीस योग्य कपाटातून पुस्तक आणतो. ग्रंथपाल म्हणजे data manager, पुस्तकांची यादी म्हणजे data dictionary आणि मदतनीस म्हणजे file व disk manager. कोणते पुस्तक कोणत्या कपाटात आहे हे तुम्हाला माहीत नसले तरी चालते. DBMS मुळे माहितीही अशीच सहज मिळते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - प्रश्नाचे तीन भाग आहेत: data व information, DBMS चा अर्थ आणि components. Components ना निम्मी जागा द्या.
> - सातही घटकांची नावे आठवून लिहा; DBA हा त्यांतला घटक नाही.
> - बँकेचे ₹24,500 चे उदाहरण आणि restaurant ची तुलना लिहा; दोन्ही पुस्तकातील आहेत.

*📘 Source: Block 2, Unit 6 "Information Systems Economics and Security" — §6.3; Block 4, Unit 12 "Database Resource Management" — §12.3, §12.5*

## Q7. Write short notes on the following : (a) Blockchain (b) Cryptocurrency (c) Algo trading (तिन्ही टिपा लिहायच्या: साखळी नोंदवही, डिजिटल चलन, आपोआप व्यापार) [20 marks]

> **In short:** Blockchain is a shared record that practically cannot be changed. Cryptocurrency is digital money built on it. Algo trading means a computer trades by fixed rules.

### (a) Blockchain (सर्वांकडे असलेली, न बदलणारी नोंदवही)

**Meaning.** A blockchain is a **digital ledger** (संगणकातील व्यवहारांची वही) shared by many computers. Records are kept in groups called **blocks**. Each full block is time-stamped and linked to the earlier block. So the blocks make a chain. It is also called **Distributed Ledger Technology, DLT**.

```mermaid
flowchart TD
    A["1. New transaction"] --> B["2. Sent to network"]
    B --> C["3. Network validates"]
    C --> D["4. Grouped in block"]
    D --> E["5. Block chained"]
    E --> F["6. Transaction complete"]
```

*Figure: Steps of a blockchain transaction (draw this in the exam)*

**Main features.**

1. **Shared copies.** Every computer in the network keeps a copy. One failure does not destroy the record.
2. **Practically immutable** (एकदा लिहिले की बदलता न येणारी). New records can be added, but old ones cannot be changed.
3. **Secure.** Each transaction has the owner's **digital signature** (व्यवहार खरा मालकानेच केला याची संगणकीय सही).
4. **No middleman.** People can trust the record without a bank or registrar.

| Point | Ordinary database | Blockchain |
|---|---|---|
| Control | One owner | Shared by many |
| Old records | Can be changed | Cannot be changed in practice |
| Trust | On the owner | On the system |

*Table: Ordinary database and blockchain compared*

**Uses.** Cryptocurrency, food and supply-chain tracking, trade finance and payments across borders.

**Limits** (addition). Some designs use much electricity. It is slower than a central database.

**Example** *(hypothetical)*. A box of Ratnagiri mangoes is recorded by the farmer, the packer and the exporter. The buyer abroad can check the full journey. Nobody can quietly change the farm's name.

**Takeaway:** blockchain creates trust without a middleman.

*📘 Source: Block 4, Unit 15 "Emerging Trends in IT" — §15.7*

### (b) Cryptocurrency (बँकेशिवाय चालणारे, फक्त संगणकातील चलन)

**Meaning.** Cryptocurrency is digital money that exists only as entries in an online ledger. It is protected by **cryptography** (संदेश गुप्त लिपीत बदलून सुरक्षित करणे). It moves directly from one person to another, without a bank.

**How it works.**

1. Every transfer is recorded on a blockchain.
2. New coins are created by **mining** (संगणकाने अवघड गणित सोडवून नवे नाणे मिळवणे). People can also buy coins on an exchange.
3. Coins are kept in a **digital wallet**. The owner has a secret **key**. If the key is lost, the coins are lost.

**Examples.** Bitcoin (2009) was the first. Others include Litecoin (2011), Ripple (2012) and Ethereum (2015). Coins other than Bitcoin are called **altcoins**.

| Benefits | Risks (addition) |
|---|---|
| Easy transfer across borders | Price rises and falls sharply |
| No minimum or maximum amount | Fraud and theft |
| No bank in between | No authority to complain to |

*Table: Benefits and risks of cryptocurrency*

**Position in India** (not in the IGNOU book — addition). Cryptocurrency is not legal tender. But it is not simply "banned" either. Income from its transfer is taxed at 30% from 1 April 2022, and 1% TDS applies from 1 July 2022. The digital rupee (e₹) is different, because the RBI issues it.

**Example** *(hypothetical)*. Ravi buys coins for ₹1,00,000 and sells them for ₹1,40,000. His gain is ₹40,000. Tax at 30% is 40,000 × 30% = **₹12,000**, before cess.

**Takeaway:** cryptocurrency is a new idea of money, but it carries high risk.

*📘 Source: Block 4, Unit 15 "Emerging Trends in IT" — §15.7*

### (c) Algo trading (ठरलेल्या नियमांनी संगणकाने आपोआप शेअर खरेदी-विक्री करणे)

**Meaning.** Algo trading is short for algorithmic trading. An **algorithm** (काम पूर्ण करण्याच्या ठरलेल्या पायऱ्या) is a fixed set of steps. In algo trading, a computer program places buy and sell orders by set rules of price, time and quantity. The IGNOU book only names it as a use of AI in finance. The details below are an addition.

```mermaid
flowchart TD
    A["1. Write the rule"] --> B["2. Test on old data"]
    B --> C["3. Connect to broker"]
    C --> D["4. Trade automatically"]
    D --> E["5. Watch and correct"]
```

*Figure: Working of algo trading (draw this in the exam)*

**A simple rule.** Buy 100 shares if the average price of the last 50 days goes above the average of the last 200 days. Sell if it goes below.

**Benefits.**

1. **Speed:** orders go within a fraction of a second.
2. **No emotion:** fear and greed do not affect the order.
3. **Accuracy:** typing mistakes are fewer.
4. **Testing:** the rule can be checked on past data first.

**Risks.**

1. A mistake in the program can cause a big loss very quickly.
2. Good results on old data may not come again.
3. Many programs selling together can shake the market.

**Control.** In India, **SEBI** (शेअर बाजारावर देखरेख ठेवणारी सरकारी संस्था) makes the rules for algo orders. The trader should also set a limit on the daily loss.

**Example** *(hypothetical)*. A program is told to buy a share at ₹500 or less and sell it at ₹520. It buys 100 shares at ₹500 and sells them at ₹520. The gain is 100 × 20 = **₹2,000**, before charges.

**Link with the course.** It is a **programmed decision** (नियमाने घेता येणारा निर्णय). The rule is made by a person, and the computer only follows it.

**Takeaway:** algo trading gives speed and discipline, but a human must watch it.

*📘 Source: Block 4, Unit 14 "Artificial Intelligence Application in Decision Making" — §14.3.3 (name only; details are an addition)*

### Conclusion

All three topics show how computers are changing finance. Blockchain changes how records are kept, cryptocurrency changes the form of money, and algo trading changes how orders are placed. Each brings speed, but each also needs rules and care.

> **मराठीत समजून घ्या:** भिशीची कल्पना करा. प्रत्येक सदस्याकडे हिशोबाची तीच वही आहे; एकाने खाडाखोड केली तर बाकीच्या वह्या ती पकडतात. हे blockchain. याच वहीत फक्त नोंदीच्या रूपात असलेले, हातात न घेता येणारे पैसे म्हणजे cryptocurrency. आता शेतकरी मुलाला सांगतो, "कांदा ₹30 किलो झाला की विक, खाली आला तर थांब." मुलगा नियम पाळतो. संगणक शेअर बाजारात असाच नियम पाळतो, हे algo trading.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - या पेपरमध्ये तिन्ही टिपा लिहाव्याच लागतात; प्रत्येकीला साधारण ११ मिनिटे द्या.
> - Blockchain च्या सहा पायऱ्यांची आकृती आणि cryptocurrency चा benefits-risks तक्ता काढा.
> - भारतात cryptocurrency वर बंदी आहे किंवा ती कायदेशीर चलन आहे, असे दोन्ही लिहू नका. योग्य वाक्य: it is taxed, but it is not legal tender.
