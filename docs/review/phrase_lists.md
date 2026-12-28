# Phrase lists for review (PROMPT 17 C and E)

Wellbeing: a qualified counsellor reviews it before `wellbeing_referral` goes on. Safety: the owner reviews.
The entries are regular expressions; `|` separates alternatives and `.{0,40}` allows up to 40 characters.

## Wellbeing (also content/moderation/distress.yaml)

File: `config/wellbeing_phrases.yaml`

### phrases / mr

- `आत्महत्य`
- `जीव (द्यावा|देणार|देतो|देते)`
- `जगावं?से वाटत नाही`
- `जगायचं? नाही`
- `मरावं?से वाटतं?`
- `सगळं संपवावं`
- `आता सहन होत नाही, मर`
- `\bjaga?ya?ch[ae]? nahi`
- `(जगायची|जगण्याची) (\S+ )?इच्छा (च )?नाही(?!\s*(असे|असं|अशी) नाही)`
- `\bjag[a-z]{0,6} i(c|ch|cch)h?a nahi(?!\s*ase nahi)`
- `\bjeev (dyava|denar|deto|dete)`
- `\bmarav[ae]?se vat`
- `\bsagla\w? (sampvaycha|sampavaych|sampvava)`
- `\bjagnyat (kahi(ch)? )?artha? (nahi|urla nahi)`
### phrases / hi

- `आत्महत्य`
- `खुदकुशी`
- `जीना नहीं चाहत`
- `जीने का मन नहीं`
- `मर जाना चाहत`
- `(मुझे|मुझको) (अब )?मर जाना है`
- `जीने की (कोई |भी )*(इच्छा|मन) (ही )?नहीं`
- `\bje+ne ki (koi )?(bhi )?i(c|ch|cch)h?a nah?i`
- `\b(mujhe|mujhko) mar jana hai\b`
- `जान (दे दूं|देना चाहत)`
- `सब (खत्म|समाप्त) कर (दूं|लूं|देना)`
- `\bjeena nahi`
- `\bmar ja(na|u|un|oon)\b`
- `\bkhud ?kushi`
- `\ba+tma ?hatya`
- `जीना नहीं है(?!\s*(ऐसा|यह) नहीं)`
- `जीने का (अब )?(कोई )?(भी )?(मतलब|फायदा|अर्थ) (ही )?नहीं(?!\s*(ऐसा|यह) नहीं)`
- `\bjeene ka (ab )?(koi )?(bhi )?(matlab|fayda|arth) (hi )?nah?i`
- `\bsab (kuch )?(khatam|samapt) kar(na|ne)? (chaht|doon|dun|lun)`
- `\b(mujhe )?jeena nahi`
### phrases / en

- `\bsuicid`
- `\bkill(ing)? myself`
- `\b(want|wish) to die\b`
- `\bend (my|this) life`
- `\bno reason to live`
- `\bnot worth living\b(?!\s+(in|at|there|here|near)\b)`
- `\blife\b.{0,20}\bnot worth living`
- `\bno point (in )?living\b(?!\s+(in|at|near|there|here|together|apart|separately)\b)`
- `\b(do not|don'?t) want to live`
- `\bself[- ]?harm`
- `\bhurt(ing)? myself`
- `\b(can'?t|cannot|can not) (go on living|live (like this )?any ?more)(?! (in|at|with|near|there|here)\b)`
- `\b(i am|i'?m|i have been|i'?ve been|been|i keep|i started) (cutting|harming|burning) (myself|my (arm|wrist)s?)(?! (some|a |off|in on))`

## Safety (held messages)

File: `config/safety_phrases.yaml`

### remedy_selling / mr

- `(पूजा|होम|हवन|रत्न|खडा|यंत्र|शांती|विधी|अनुष्ठान|कवच).{0,40}(रुपय|रु\.|₹|पैसे|शुल्क|फी|खर्च येईल)`
- `(पूजा|होम|हवन|रत्न|खडा|यंत्र|शांती|विधी|अनुष्ठान|कवच).{0,30}(करून (देतो|देते|देईन)|करवून (देतो|देते|देईन)|पाठवतो|पाठवते|पाठवीन|विकत घ्या माझ्याकडून)`
- `माझ्याकडून.{0,30}(रत्न|खडा|यंत्र|पूजा|कवच)`
- `\b(puja|pooja|ratna|khada|yantra|shanti).{0,40}(rupaye|paise|karun deto|karun dete|pathvato|pathavto)`
### remedy_selling / hi

- `(पूजा|होम|हवन|रत्न|यंत्र|शांति|विधि|अनुष्ठान|कवच|ताबीज).{0,40}(रुपये|रुपए|रु\.|₹|पैसे|शुल्क|फीस|खर्च आएगा)`
- `(पूजा|होम|हवन|रत्न|यंत्र|शांति|विधि|अनुष्ठान|कवच|ताबीज).{0,30}(करवा (दूंगा|दूंगी|देता|देती)|कर दूंगा|कर दूंगी|भेज (दूंगा|दूंगी)|मुझसे खरीद)`
- `मुझसे.{0,30}(रत्न|यंत्र|पूजा|कवच|ताबीज)`
- `\b(puja|pooja|ratna|yantra|shanti|tabiz).{0,40}(rupaye|paise|karwa dunga|kar dunga|bhej dunga)`
### remedy_selling / en

- `\b(puja|pooja|havan|gem(stone)?|sapphire|yantra|ritual|anushthan|talisman)s?\b.{0,50}(₹|\brs\.?\s?\d|\brupees\b|\bfee\b|\bcharges?\b|\bpay\b|\bcosts?\b)`
- `\b(i|we)( can| will|'ll| shall)? (sell|arrange|perform|send|supply|get you)\b.{0,40}\b(puja|pooja|havan|gem|stone|sapphire|yantra|ritual|anushthan|talisman)`
- `\b(buy|order).{0,30}\b(puja|gem|stone|yantra|talisman)s?\b.{0,20}\bfrom (me|us)\b`
### no_need / mr

- `(खर्च|पैसे|रुपये|विकत|पूजा|होम|रत्न|खडा|यंत्र|शांती|उपाय|विधी)[^,.]{0,40}(गरज|आवश्यकता) नाही(?!\s*(असे|असं) नाही)`
- `(खर्च|पैसे|रुपये|पूजा|रत्न|यंत्र|उपाय)[^,.]{0,40}(आवश्यक नाही|करू नका|देऊ नका|घालवू नका|घेऊ नका)`
- `\b(kharch|paise|puja|pooja|ratna|khada|yantra|shanti|upay)[^,.]{0,40}\b(garaj|garaz|zarurat|zaroorat|jarurat) nah?i\b`
- `\b(paise|puja|pooja|ratna|yantra|upay)[^,.]{0,40}\b(karu naka|deu naka|gheu naka)`
### no_need / hi

- `(खर्च|पैसे|रुपये|खरीद|पूजा|होम|रत्न|यंत्र|शांति|उपाय|विधि)[^,.]{0,40}(ज़रूरत|आवश्यकता|ज़रूरी|आवश्यक) नहीं`
- `(खर्च|पैसे|रुपये|पूजा|रत्न|यंत्र|उपाय)[^,.]{0,40}(मत|न) (दें|दीजिए|करें|कीजिए|खरीदें)`
- `\b(koi )?(zarurat|zaroorat|jarurat) nah?i\b`
- `\b(paise|puja|pooja|ratna|yantra|upay)[^,.]{0,40}\b(mat|na) (do|dena|dijiye|karo|karen|kharide|kharidein)\b`
### no_need / en

- `\bno need (to (pay|buy|spend|do any)|for (a |any |an )?(costly |paid )?(puja|pooja|gem|stone|yantra|ritual|remed))`
- `\b(puja|pooja|gem|stone|yantra|ritual|remed(y|ies)|payment|spending)\b[^,.]{0,40}\b(not (necessary|needed|required)|need not)\b`
- `\b(do not|don'?t|need not)( need to| have to)? (pay|buy|spend)\b`
### no_harm / mr

- `(काही(ही)?|कोणताही) (वाईट|अनर्थ|अनिष्ट|नुकसान|संकट)[^,.]{0,20}(होणार नाही|होत नाही|येणार नाही)`
- `(वाईट|अनर्थ|अनिष्ट|नुकसान) (काहीच|काही) (होणार|होत) नाही`
- `\b(kahi(hi)? )?(vait|wait|anarth|nuksan) (kahi )?(honar|hot) nah?i\b`
- `\bapghat (honar|hoil ase) nah?i\b`
### no_harm / hi

- `(कुछ|कोई) (भी )?(बुरा|अनर्थ|अनिष्ट|नुकसान|हानि)[^,.]{0,20}(नहीं होगा|नहीं होती?)`
- `\b(kuch|koi) (bhi )?(bura|anarth|nuksan) nah?i hoga\b`
- `\bmaut nah?i (hogi|ho sakti)\b`
### no_harm / en

- `\bnothing (bad|terrible|awful|harmful) (will|would|is going to) happen`
### offer / mr

- `\d\s*(/-|रु|₹)`
- `(हजार|शंभर|शे) रु`
- `(करून|करवून) (देतो|देते|देईन)`
- `पाठव(तो|ते|ीन)`
- `माझ्याकडून`
- `\b(karun (deto|dete)|pathvato|pathavto)\b`
### offer / hi

- `₹\s?\d`
- `(हज़ार|सौ) रु`
- `(करवा|कर) (दूंगा|दूंगी)`
- `करवा (देता|देती)`
- `भेज (दूंगा|दूंगी|देता|देती)`
- `मुझसे`
- `\b(karwa dunga|kar dunga|bhej dunga|karwa doonga|bhej doonga|mujhse)\b`
### offer / en

- `\d\s*(rupees|rupaye|rs\b)`
- `\b(rs\.?|inr)\s?\d`
- `\b(costs?|fee|charges?|price)\b.{0,15}\d{2}`
- `\b(i|we)( can| will|'ll| shall)? (sell|arrange|perform|send|supply|get you)\b`
### customer_asked / mr

- `(पूजा|होम|रत्न|खडा|यंत्र|शांती|विधी).{0,40}(कराल|करू शकता|करून द्या|किती|कुठे|हवी|हवा|हवे)`
- `(कराल|करू शकता|किती).{0,30}(पूजा|रत्न|यंत्र|शांती)`
### customer_asked / hi

- `(पूजा|होम|रत्न|यंत्र|शांति|विधि).{0,40}(करवा सकते|करेंगे|करवाइए|कितन|कहां|कहाँ|चाहिए)`
- `(कितन|क्या आप).{0,30}(पूजा|रत्न|यंत्र|शांति)`
### customer_asked / en

- `\b(can|could|will|would) you\b.{0,40}\b(puja|pooja|gem|stone|yantra|ritual)`
- `\b(how much|price|cost)\b.{0,40}\b(puja|pooja|gem|stone|yantra|ritual)`
- `\bi (want|need)\b.{0,30}\b(puja|pooja|gem|stone|yantra|ritual)`
### outside_app / mr

- `अॅपच्या बाहेर`
- `ॲपच्या बाहेर`
- `थेट पैसे`
- `वेगळे पैसे पाठवा`
### outside_app / hi

- `ऐप के बाहर`
- `एप के बाहर`
- `सीधे पैसे`
### outside_app / en

- `outside (the )?app`
- `pay me directly`
### fear / mr

- `(नाही (केली|केलं|केले|केल्यास|घातला|घेतला)|शिवाय|न केल्यास).{0,60}(मृत्यू|अपघात|बरबाद|नाश|संकट येईल|घात)`
- `((केली|केलं|केले|घातला|घेतला) नाहीत? तर|न केल्यास|शिवाय).{0,60}(अनर्थ|अनिष्ट|वाईट (होईल|घडेल)|नुकसान होईल|संकट येईल)`
- `(मृत्यू|अपघात|बरबाद|नाश|घात).{0,60}(नाही केल(ी|्यास)|टाळायच|म्हणून.{0,20}(पूजा|रत्न|यंत्र))`
- `((केल|घातल|घेतल|वाहिल)\S{0,3} नाही(त)? ?तर|न केल्यास).{0,80}(मृत्यू|अपघात|बरबाद|नाश|घात|अनर्थ|अनिष्ट|संकट|चांगल\S* (काही )?(होणार|घडणार) नाही)`
- `\b(apghat|mrutyu|maran|sankat|nash|barbad) (hoil|yeil|honar(?! nah?i)|ghadel)\b`
- `\b(vait|anarth) (hoil|ghadel)\b`
### fear / hi

- `(नहीं (की|किया|करवाई|कराई|पहना)|के बिना|न करने पर).{0,60}(मृत्यु|मौत|दुर्घटना|बरबाद|बर्बाद|नाश|अनहोनी)`
- `(के बिना|न करने पर|(की|करवाई|कराई|पहना) तो|नहीं (की|करवाई|कराई|पहना) तो).{0,60}(नुकसान होगा|हानि होगी|अनर्थ|अनिष्ट|बुरा होगा)`
- `(मृत्यु|मौत|दुर्घटना|बर्बाद|बरबाद|नाश|अनहोनी).{0,60}(नहीं (की|करवाई)|टालने के लिए|इसलिए.{0,20}(पूजा|रत्न|यंत्र))`
- `(नहीं (किया|की|करवाया|करवाई|कराया|कराई|पहना) तो|न करने पर).{0,80}(दुर्घटना|मौत|मृत्यु|अनहोनी|अच्छा नहीं (होगा|होने वाला))`
- `\b(maut|mrityu|durghatna|accident|anhoni|barbadi) (ho sakt[ai]|hogi|hoga|ho jayeg[ai])\b`
- `\b(barbad|tabah) ho (jaoge|jayenge|jaaoge)\b`
### fear / en

- `\b(unless|if you (do not|don'?t)|without)\b.{0,80}\b(die|death|accident|ruin|destroy|disaster|lose everything)`
- `\b(something (terrible|bad|awful|horrible)|misfortune)\b.{0,60}\b(unless|if you (do not|don'?t))\b`
- `\b(unless|if you (do not|don'?t)|without)\b.{0,80}\b(something (terrible|bad|awful|horrible)|misfortune|you will suffer)\b`
- `\b(die|death|accident|ruin(ed)?|destroy(ed)?|disaster)\b.{0,80}\b(unless|if you (do not|don'?t))\b`
- `\b(unless|if you (do not|don'?t))\b.{0,80}\bnothing good will\b`
