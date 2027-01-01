// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Hindi (`hi`).
class AppLocalizationsHi extends AppLocalizations {
  AppLocalizationsHi([String locale = 'hi']) : super(locale);

  @override
  String get appName => 'कुंडली';

  @override
  String get promise =>
      'आपकी कुंडली, आपकी भाषा में, कर्म के लिए साफ़ मार्गदर्शन के साथ';

  @override
  String get createKundli => 'मुफ़्त कुंडली बनाएँ';

  @override
  String get myKundlis => 'मेरी कुंडलियाँ';

  @override
  String get home => 'होम';

  @override
  String get panchang => 'पंचांग';

  @override
  String get settings => 'सेटिंग्स';

  @override
  String get language => 'भाषा';

  @override
  String get todayPanchang => 'आज का पंचांग';

  @override
  String get noKundlis => 'अभी कोई कुंडली नहीं है।';

  @override
  String get offline => 'इंटरनेट कनेक्शन नहीं है। कृपया फिर कोशिश करें।';

  @override
  String get somethingWrong => 'थोड़ी दिक्कत आई। कृपया फिर कोशिश करें।';

  @override
  String get retry => 'फिर कोशिश करें';

  @override
  String get next => 'आगे';

  @override
  String get back => 'पीछे';

  @override
  String get cancel => 'रद्द करें';

  @override
  String get open => 'खोलें';

  @override
  String get remove => 'हटाएँ';

  @override
  String get stepBirth => 'जन्म विवरण';

  @override
  String get stepWork => 'काम और दिनचर्या';

  @override
  String get stepQuestions => 'आपके प्रश्न';

  @override
  String get stepGenerate => 'भाषा और सहमति';

  @override
  String get fullName => 'पूरा नाम';

  @override
  String get gender => 'लिंग (वैकल्पिक)';

  @override
  String get male => 'पुरुष';

  @override
  String get female => 'महिला';

  @override
  String get preferNot => 'नहीं बताना';

  @override
  String get birthDate => 'जन्म तारीख (दिन/महीना/साल)';

  @override
  String get birthTime => 'जन्म समय (घंटा:मिनट)';

  @override
  String get timeAccuracy => 'समय कितना सही है?';

  @override
  String get accExact => 'बिल्कुल सही';

  @override
  String get accApprox => 'लगभग (±१५ मिनट)';

  @override
  String get accUnknown => 'पता नहीं';

  @override
  String get birthPlace => 'जन्म स्थान (शहर, तहसील या गाँव)';

  @override
  String get placeHint => 'कम से कम दो अक्षर लिखें';

  @override
  String get placeNotFound => 'जगह नहीं मिली। पास का शहर खोजें।';

  @override
  String get timezone => 'समय क्षेत्र';

  @override
  String get timeStandardAsk => 'इस जन्म के लिए कौन-सा समय इस्तेमाल हुआ था?';

  @override
  String get std_ist => 'भारतीय मानक समय';

  @override
  String get std_war_time => 'युद्धकालीन समय (+१ घंटा)';

  @override
  String get std_bombay_time => 'बंबई समय';

  @override
  String get std_calcutta_time => 'कलकत्ता समय';

  @override
  String get std_madras_time => 'मद्रास समय';

  @override
  String get std_local_mean_time => 'स्थानीय समय';

  @override
  String get std_civil => 'घड़ी बदलने से पहले का समय';

  @override
  String get std_civil_after_change => 'घड़ी बदलने के बाद का समय';

  @override
  String yourLagna(String sign, String degree) {
    return 'आपका लग्न: $sign ($degree°)';
  }

  @override
  String get timeUnknownNote =>
      'जन्म का समय पता नहीं है। इसलिए सभी भाव चंद्र राशि से गिने गए हैं और लग्न, नवांश व दशमांश कुंडली नहीं दी गई है। नक्षत्र चरण दोपहर 12 बजे मानकर निकाला गया है, इसलिए अनुमानित है। दशा के लिए जन्म का समय चाहिए, इसलिए चालू दशा और दशा की तारीखें नहीं दी गई हैं।';

  @override
  String timeUnknownDiffers(String items) {
    return 'जन्म के दिन समय के साथ ये बदलते हैं: $items।';
  }

  @override
  String get strengthNeedsTime =>
      'षड्बल और ग्रहों का बलवान / सँवारने योग्य आकलन जन्म के समय पर निर्भर है, इसलिए यह नहीं दिया गया है।';

  @override
  String get lagnaPoint => 'लग्न';

  @override
  String timeApproxDiffers(String items) {
    return 'जन्म का समय अनुमानित है। 15 मिनट पहले या बाद मानने पर ये बदलते हैं: $items। कृपया समय एक बार जाँचें।';
  }

  @override
  String get sens_lagna => 'लग्न राशि';

  @override
  String get sens_d9_lagna => 'नवांश लग्न';

  @override
  String get sens_d10_lagna => 'दशमांश लग्न';

  @override
  String get sens_moon_sign => 'चंद्र राशि';

  @override
  String get sens_nakshatra => 'नक्षत्र';

  @override
  String get sens_pada => 'नक्षत्र चरण';

  @override
  String get sens_dasha => 'दशा की तारीखें';

  @override
  String get checkTime =>
      'लग्न दो राशियों की सीमा के पास है। थोड़े समय के अंतर से यह बदल जाता है। कृपया जन्म समय एक बार जाँचें।';

  @override
  String get whyWork =>
      'आपकी कुंडली संभावनाएँ दिखाती है; आपका रोज़ का काम परिणाम तय करता है। इसलिए यह पूछते हैं।';

  @override
  String get mainActivity => 'अभी का मुख्य काम';

  @override
  String get job_government => 'नौकरी - सरकारी';

  @override
  String get job_private => 'नौकरी - निजी';

  @override
  String get business => 'व्यवसाय';

  @override
  String get farming => 'खेती';

  @override
  String get profession => 'पेशा (डॉक्टर, वकील आदि)';

  @override
  String get student => 'विद्यार्थी';

  @override
  String get homemaker => 'गृहिणी / गृहस्थ';

  @override
  String get retired => 'सेवानिवृत्त';

  @override
  String get looking => 'काम की तलाश में';

  @override
  String get other => 'अन्य';

  @override
  String get jobTitle => 'क्षेत्र या पद (वैकल्पिक)';

  @override
  String hoursPerDay(String n) {
    return 'रोज़ के काम के घंटे: $n';
  }

  @override
  String daysPerWeek(String n) {
    return 'सप्ताह में काम के दिन: $n';
  }

  @override
  String workExperience(String n) {
    return 'इस काम का अनुभव, वर्ष: $n';
  }

  @override
  String get incomeTitle => 'आय योजना कैलकुलेटर';

  @override
  String get incomeOwn =>
      'यह पूरी तरह आपके दिए आँकड़ों का हिसाब है; यह भविष्यवाणी नहीं है, और कुंडली से कोई रिटर्न नहीं निकाला गया।';

  @override
  String get incomeAdvice =>
      'यह वित्तीय या निवेश सलाह नहीं है; सलाह देने के व्यवसाय के लिए नियामक के पास पंजीकरण ज़रूरी होता है।';

  @override
  String get incomeCapital => 'शुरुआती पूँजी';

  @override
  String get incomeReturn => 'आपका औसत मासिक रिटर्न, %';

  @override
  String get incomeReinvest => 'मुनाफ़े का दोबारा लगाया जाने वाला हिस्सा, %';

  @override
  String get incomeTopup => 'हर महीने जोड़ी जाने वाली राशि';

  @override
  String get incomeMonths => 'महीने';

  @override
  String get incomeSpans => 'किसी अवधि के लिए अलग रिटर्न (वैकल्पिक)';

  @override
  String get incomeAddSpan => 'अवधि जोड़ें';

  @override
  String get incomeFrom => 'किस महीने से';

  @override
  String get incomeTo => 'किस महीने तक';

  @override
  String get incomeCalculate => 'हिसाब करें';

  @override
  String get incomeCheck => 'आँकड़े जाँचें: सभी खानों में सही संख्या भरें।';

  @override
  String get incomeMonth => 'महीना';

  @override
  String get incomeOpening => 'आरंभिक राशि';

  @override
  String get incomeProfit => 'लाभ या हानि';

  @override
  String get incomeTaken => 'निकाली गई राशि';

  @override
  String get incomeClosing => 'महीने के अंत की राशि';

  @override
  String incomeTotals(String closing, String taken, String added) {
    return 'अंत में शेष: $closing · निकाला: $taken · जोड़ा: $added';
  }

  @override
  String get responsibilities => 'मुख्य ज़िम्मेदारियाँ (वैकल्पिक)';

  @override
  String get otherActivities => 'अन्य नियमित काम';

  @override
  String get side_business => 'साइड व्यवसाय';

  @override
  String get study => 'पढ़ाई / सीखना';

  @override
  String get social_work => 'समाज सेवा';

  @override
  String get sports => 'खेल / फ़िटनेस';

  @override
  String get arts => 'कला';

  @override
  String get spiritual => 'आध्यात्मिक साधना';

  @override
  String get family_care => 'परिवार की देखभाल';

  @override
  String get goals => 'अभी के लक्ष्य';

  @override
  String get goal_career => 'करियर में प्रगति';

  @override
  String get goal_skill => 'नया कौशल';

  @override
  String get goal_business => 'व्यवसाय शुरू करना';

  @override
  String get goal_finance => 'आर्थिक स्थिरता';

  @override
  String get goal_education => 'शिक्षा';

  @override
  String get goal_fitness => 'सेहत और फ़िटनेस';

  @override
  String get goal_family => 'पारिवारिक सौहार्द';

  @override
  String get goal_peace => 'मन की शांति';

  @override
  String get goalsText => 'लक्ष्य के बारे में और (वैकल्पिक)';

  @override
  String get wakeTime => 'उठने का समय (वैकल्पिक)';

  @override
  String get exercise => 'व्यायाम / योग की आदत';

  @override
  String get meditation => 'ध्यान की आदत';

  @override
  String get habit_none => 'नहीं';

  @override
  String get habit_sometimes => 'कभी-कभी';

  @override
  String get habit_daily => 'रोज़';

  @override
  String get questionsHelp =>
      'हर प्रश्न को आपकी कुंडली में अलग विस्तृत भाग मिलता है।';

  @override
  String get addQuestion => 'प्रश्न जोड़ें';

  @override
  String get yourQuestion => 'आपका प्रश्न (३०० अक्षर तक)';

  @override
  String get examples => 'उदाहरण (चुनने के लिए टैप करें)';

  @override
  String get cat_career => 'करियर';

  @override
  String get cat_money => 'पैसा';

  @override
  String get cat_education => 'शिक्षा';

  @override
  String get cat_family => 'परिवार';

  @override
  String get cat_marriage => 'विवाह';

  @override
  String get cat_health_lifestyle => 'सेहत-आदतें';

  @override
  String get cat_business => 'व्यवसाय';

  @override
  String get cat_other => 'अन्य';

  @override
  String get ex1 => 'काम में प्रगति के लिए मुझे क्या करना चाहिए?';

  @override
  String get ex2 => 'मेरी बचत कैसे बढ़ेगी?';

  @override
  String get ex3 => 'आगे की पढ़ाई के लिए अच्छा समय कौन-सा है?';

  @override
  String get ex4 => 'घर का माहौल खुशहाल कैसे रखूँ?';

  @override
  String get ex5 => 'विवाह के लिए मैं कैसे तैयारी करूँ?';

  @override
  String get ex6 => 'नया व्यवसाय कब शुरू करूँ?';

  @override
  String get reportLanguage => 'रिपोर्ट की भाषा';

  @override
  String get consentAge => 'मेरी उम्र १८ या उससे अधिक है।';

  @override
  String get consentStore =>
      'कुंडली बनाने के लिए मेरा विवरण रखने की मैं सहमति देता/देती हूँ।';

  @override
  String get consentImprove =>
      'सेवा बेहतर करने के लिए मेरी गुमनाम जानकारी इस्तेमाल करें (वैकल्पिक)।';

  @override
  String get privacyNotice => 'गोपनीयता सूचना';

  @override
  String get disclaimer =>
      'यह आत्मचिंतन और कर्म के लिए मार्गदर्शन है; चिकित्सा, कानूनी या वित्तीय सलाह नहीं।';

  @override
  String get generate => 'मेरी कुंडली बनाएँ';

  @override
  String get required => 'यह भरना ज़रूरी है।';

  @override
  String get badDate => 'सही और आज तक की तारीख लिखें (दिन/महीना/साल)।';

  @override
  String get badTime => 'सही समय लिखें (जैसे ०७:४५)।';

  @override
  String get needConsent => 'यह विवरण सहेजने के लिए आपकी सहमति ज़रूरी है।';

  @override
  String get date_out_of_range =>
      'गणना केवल १८५० से २१४९ के जन्मों के लिए हो सकती है।';

  @override
  String get reportDateRange =>
      'रिपोर्ट की तारीख जन्म के बाद की, १९०० से २१०० के बीच और जन्म से १२० वर्ष के भीतर होनी चाहिए।';

  @override
  String get reportDate => 'किस तारीख की रिपोर्ट? (वैकल्पिक)';

  @override
  String get today => 'आज';

  @override
  String get rateLimited => 'बहुत कोशिशें हुईं। थोड़ी देर बाद फिर करें।';

  @override
  String get stage1 => 'ग्रहों की स्थिति निकाल रहे हैं';

  @override
  String get stage2 => 'बल पक्ष देख रहे हैं';

  @override
  String get stage3 => 'आपका विश्लेषण लिख रहे हैं';

  @override
  String get stage4 => 'PDF बना रहे हैं';

  @override
  String eta(String seconds) {
    return 'अनुमानित समय: $seconds सेकंड';
  }

  @override
  String get analysisSoon => 'आपका विस्तृत विश्लेषण जल्द तैयार होगा।';

  @override
  String get chartSection => 'कुंडली और आँकड़े';

  @override
  String get analysisSection => 'आपका विश्लेषण';

  @override
  String get downloadPdf => 'PDF डाउनलोड करें';

  @override
  String get darkPdf => 'गहरा PDF';

  @override
  String get lagnaChart => 'लग्न कुंडली';

  @override
  String get moonChart => 'चंद्र कुंडली';

  @override
  String get d9Chart => 'नवांश (D9)';

  @override
  String get d10Chart => 'दशमांश (D10)';

  @override
  String get northIndian => 'उत्तर भारतीय';

  @override
  String get southIndian => 'दक्षिण भारतीय';

  @override
  String get markers => '(व) वक्री, (अ) अस्त, (उ) उच्च';

  @override
  String get markRetro => 'व';

  @override
  String get markCombust => 'अ';

  @override
  String get markExalted => 'उ';

  @override
  String get planetTable => 'ग्रह तालिका';

  @override
  String get colPlanet => 'ग्रह';

  @override
  String get colSign => 'राशि और अंश';

  @override
  String get colNakshatra => 'नक्षत्र-चरण';

  @override
  String get colHouse => 'भाव';

  @override
  String get colRules => 'स्वामी';

  @override
  String get colDignity => 'ग्रह स्थिति';

  @override
  String get colStrength => 'बल';

  @override
  String get strong => 'मज़बूत';

  @override
  String get toNurture => 'निखारने योग्य';

  @override
  String get savChart => 'सर्वाष्टकवर्ग गुणांकन';

  @override
  String get total => 'कुल';

  @override
  String get legendStrong => '३० या अधिक: बल पक्ष';

  @override
  String get legendMid => '२५ से २९: ध्यान दें';

  @override
  String get legendLow => '२५ से कम: योजना बनाएँ';

  @override
  String get shadbalaTitle => 'षड्बल (ज़रूरी बल की तुलना में)';

  @override
  String get houseScores => 'भावों के अंक';

  @override
  String get points => 'बिंदु';

  @override
  String get yogasTitle => 'कुंडली के योग';

  @override
  String get dashaTimeline => 'अगले १० साल की दशाएँ';

  @override
  String get pratyantarList => 'अगले १२ महीनों की प्रत्यंतर दशाएँ';

  @override
  String get currentPeriod => 'वर्तमान अवधि';

  @override
  String get transitsTitle => 'आज के ग्रह और आने वाले महीने';

  @override
  String get fromLagna => 'लग्न से';

  @override
  String get fromMoon => 'चंद्र से';

  @override
  String get colMotion => 'गति';

  @override
  String get colBindus => 'बिंदु';

  @override
  String get colHits => 'जन्मकुंडली से संबंध';

  @override
  String get focusScores => 'महत्त्वपूर्ण ग्रह क्यों महत्त्वपूर्ण';

  @override
  String get score => 'कुल अंक';

  @override
  String get focusScoresAstrologer => 'ग्रह चयन के अंक (केवल ज्योतिषी के लिए)';

  @override
  String get strengthFactorsAstrologer => 'ग्रह-बल के घटक (ज्योतिषी के लिए)';

  @override
  String get scoreFrom => 'अंक किस कारण';

  @override
  String get score_dasha_mahadasha => 'महादशा स्वामी';

  @override
  String get score_dasha_antardasha => 'अंतर्दशा स्वामी';

  @override
  String get score_dasha_pratyantar => 'प्रत्यंतर दशा स्वामी';

  @override
  String get score_dasha_antardasha_coming => 'आने वाली अंतर्दशा का स्वामी';

  @override
  String get score_natal_hit => 'मूल बिंदुओं से संबंध';

  @override
  String get score_double_transit => 'गुरु-शनि दोहरा गोचर';

  @override
  String get score_bindus_high => 'अधिक बिंदु';

  @override
  String get score_bindus_low => 'कम बिंदु';

  @override
  String get score_natal_yoga => 'जन्मकुंडली का योग';

  @override
  String get score_lagna_lord => 'लग्न का स्वामी';

  @override
  String get score_slow_planet => 'धीमी चाल वाला ग्रह';

  @override
  String get hitConjunct => 'युति';

  @override
  String get hitAspect => 'दृष्टि';

  @override
  String get periodContinues => 'आगे भी जारी';

  @override
  String get houseScoreKey =>
      'ये /१० अंक केवल अष्टकवर्ग बिंदुओं पर आधारित नहीं हैं: भावेश की राशि-स्थिति, उसका स्थान, षड्बल, नवांश और भाव पर ग्रहों की दृष्टि-युति भी गिनी जाती है।';

  @override
  String get houseScoreKeyNoTime =>
      'ये /१० अंक केवल अष्टकवर्ग बिंदुओं पर आधारित नहीं हैं: भावेश की राशि-स्थिति, उसका स्थान और भाव पर ग्रहों की दृष्टि-युति भी गिनी जाती है।';

  @override
  String get saturnNote_sade_sati => 'साढ़ेसाती का चरण: धैर्य और योजना का समय।';

  @override
  String get saturnNote_ashtama_shani =>
      'अष्टम शनि का चरण: तैयारी और अनुशासन का समय।';

  @override
  String get birthDetails => 'जन्म विवरण';

  @override
  String get currentDasha => 'वर्तमान दशा';

  @override
  String get generatedOn => 'रिपोर्ट की तारीख';

  @override
  String kundliOf(String name) {
    return '$name की कुंडली';
  }

  @override
  String get page => 'पृष्ठ';

  @override
  String get shortDisclaimer => 'मार्गदर्शन के लिए; पेशेवर सलाह नहीं।';

  @override
  String get premium => 'प्रीमियम';

  @override
  String get largerText => 'बड़े अक्षर';

  @override
  String get theme => 'रंग थीम';

  @override
  String get darkTheme => 'गहरा';

  @override
  String get lightTheme => 'हल्का';

  @override
  String get signIn => 'ईमेल से साइन इन';

  @override
  String get email => 'ईमेल';

  @override
  String get sendCode => 'कोड भेजें';

  @override
  String get code => '६ अंकों का कोड';

  @override
  String get verify => 'जाँचें';

  @override
  String get signedIn => 'आपने साइन इन कर लिया है।';

  @override
  String get guestNote =>
      'अतिथि के रूप में बनी कुंडलियाँ सर्वर से ७ दिन बाद हटा दी जाती हैं।';

  @override
  String get deleteData => 'मेरा डेटा हटाएँ';

  @override
  String get deleteConfirm => 'सभी प्रोफ़ाइल और रिपोर्ट हमेशा के लिए हटाएँ?';

  @override
  String get deleted => 'आपका सारा डेटा हटा दिया गया है।';

  @override
  String privacyBody(String email) {
    return 'हम नाम, जन्म विवरण, काम की जानकारी, प्रश्न और रिपोर्ट रखते हैं। यह केवल कुंडली बनाने और दोबारा दिखाने के लिए है।\n\nवास्तु इस्तेमाल करने पर पता, जगह के अक्षांश-देशांतर, नक्शे और उनकी तस्वीरें भी रखी जाती हैं।\n\nजन्म विवरण और प्रश्न एन्क्रिप्ट करके रखे जाते हैं। अतिथि का डेटा ७ दिन बाद हटता है। खाते का डेटा आपके हटाने तक रहता है।\n\nजब रिपोर्ट का पाठ AI सेवा (Anthropic का Claude) से लिखवाया जाता है, तब उसे गणना की गई जानकारी, लिंग (यदि दिया हो), आपका काम, ज़िम्मेदारियाँ, दिनचर्या, लक्ष्य और आपके टाइप किए प्रश्न भेजे जाते हैं। नाम नहीं भेजा जाता। आपके लिखे पाठ से नाम, जन्म तारीख, समय और स्थान, फ़ोन और ईमेल भेजने से पहले अपने-आप हटा दिए जाते हैं; पर यह पूरी तरह पक्का नहीं है, इसलिए उन्हें वहाँ न लिखें।\n\nसेटिंग्स के गोपनीयता केंद्र से सारी जानकारी हटाई जा सकती है: अतिथि का डेटा तुरंत, और साइन इन वाला खाता कुछ दिनों की मोहलत के बाद। उस दौरान आप रद्द कर सकते हैं।\n\nचालान और धन-बही जैसे कुछ रिकॉर्ड निजी विवरण के बिना रखे जाते हैं। बैकअप प्रतियाँ १४ दिन में समाप्त होती हैं।\n\nआपकी कुंडली की अपलोड की गई फ़ाइल, उससे आपकी भरी हुई राशियाँ और उनका विवेचन एन्क्रिप्ट करके रखे जाते हैं। वह फ़ाइल केवल आपको दिखाने और समझाने के लिए इस्तेमाल होती है (PDF का पाठ हमारे सर्वर पर पढ़कर जन्म विवरण का फ़ॉर्म भरा जाता है); उसे किसी बाहरी सेवा को नहीं भेजा जाता। अपलोड पेज की सूची से उसे कभी भी हटाया जा सकता है; खाता हटाने या रखी हुई जानकारी मिटाने पर भी वह हट जाती है।\n\nसंपर्क: $email';
  }

  @override
  String get dataCredits =>
      'स्थान डेटा: GeoNames (CC BY 4.0)। समय क्षेत्र सीमाएँ: OpenStreetMap योगदानकर्ता (ODbL)। ग्रह गणना: NASA JPL DE440।';

  @override
  String get tapPlanet => 'जानकारी के लिए ग्रह पर टैप करें';

  @override
  String get about_sun => 'सूर्य आत्मविश्वास और नेतृत्व दिखाता है।';

  @override
  String get about_moon => 'चंद्र मन और भावनाएँ दिखाता है।';

  @override
  String get about_mars => 'मंगल साहस और कर्म दिखाता है।';

  @override
  String get about_mercury => 'बुध बुद्धि और संवाद दिखाता है।';

  @override
  String get about_jupiter => 'गुरु ज्ञान और वृद्धि दिखाता है।';

  @override
  String get about_venus => 'शुक्र रिश्ते और कला दिखाता है।';

  @override
  String get about_saturn => 'शनि अनुशासन और निरंतरता दिखाता है।';

  @override
  String get about_rahu => 'राहु नए और अलग रास्ते दिखाता है।';

  @override
  String get about_ketu => 'केतु चिंतन और सादगी दिखाता है।';

  @override
  String get badCode => 'कोड गलत है या उसका समय खत्म हो गया है।';

  @override
  String get tooManyQuestions => 'अधिकतम ५ प्रश्न पूछे जा सकते हैं।';

  @override
  String get pickDate => 'कैलेंडर से चुनें';

  @override
  String get day => 'दिन';

  @override
  String get month => 'महीना';

  @override
  String get year => 'साल';

  @override
  String get hour => 'घंटा';

  @override
  String get minute => 'मिनट';

  @override
  String get am => 'पूर्वाह्न (AM)';

  @override
  String get pm => 'अपराह्न (PM)';

  @override
  String get use24h => '२४ घंटे की घड़ी';

  @override
  String get savedPeople => 'सहेजे गए लोग';

  @override
  String get fillFrom => 'सहेजा विवरण भरें';

  @override
  String get newForPerson => 'इसी व्यक्ति के लिए नई कुंडली';

  @override
  String get status_queued => 'विश्लेषण तैयार हो रहा है';

  @override
  String get status_delayed => 'विश्लेषण थोड़ी देर में मिलेगा';

  @override
  String get status_ready => 'तैयार';

  @override
  String get panchangPlace => 'पंचांग का स्थान';

  @override
  String get sunrise => 'सूर्योदय';

  @override
  String get sunset => 'सूर्यास्त';

  @override
  String get close => 'बंद करें';

  @override
  String chartDescription(String house, String sign, String planets) {
    return '$house: $sign. ग्रह: $planets';
  }

  @override
  String get noPlanets => 'कोई नहीं';

  @override
  String get kundliReady => 'आपकी कुंडली तैयार है।';

  @override
  String get openKundli => 'कुंडली देखें';

  @override
  String get needLagna => 'जन्म स्थान सूची से चुनें।';

  @override
  String get topic_career => 'काम और करियर';

  @override
  String get topic_money => 'पैसा और बचत';

  @override
  String get topic_trading => 'व्यापार और निवेश';

  @override
  String get topic_education => 'पढ़ाई';

  @override
  String get topic_marriage => 'विवाह और साझेदारी';

  @override
  String get topic_children => 'संतान';

  @override
  String get topic_home => 'घर और संपत्ति';

  @override
  String get topic_health => 'सेहतमंद दिनचर्या';

  @override
  String get topic_travel => 'यात्रा';

  @override
  String get topic_spiritual => 'आध्यात्मिक साधना';

  @override
  String get topic_timing => 'सही समय';

  @override
  String get chooseTopic => 'आपका प्रश्न किस बारे में है?';

  @override
  String get featureOff => 'यह सुविधा अभी बंद है।';

  @override
  String get needPermission =>
      'किसी और की जानकारी रखने के लिए पुष्टि करें कि उनकी अनुमति है।';

  @override
  String get badIdToken => 'साइन इन की जाँच नहीं हो पाई। कृपया फिर कोशिश करें।';

  @override
  String get recentSignInNeeded => 'सुरक्षा के लिए एक बार फिर साइन इन करें।';

  @override
  String get identityInUse => 'यह पहले से किसी दूसरे खाते से जुड़ा है।';

  @override
  String get identityAlreadySet => 'इस खाते में ऐसी जानकारी पहले से जुड़ी है।';

  @override
  String get signInFirst => 'पहले साइन इन करें।';

  @override
  String get forbidden => 'आपको यह करने की अनुमति नहीं है।';

  @override
  String get exportReady => 'आपकी जानकारी की कॉपी तैयार है।';

  @override
  String deletionScheduled(String date) {
    return 'आपका खाता $date को हटाया जाएगा। उससे पहले आप रद्द कर सकते हैं।';
  }

  @override
  String get signInTitle => 'साइन इन';

  @override
  String get signInWithPhone => 'मोबाइल नंबर से साइन इन करें';

  @override
  String get addPhone => 'मोबाइल नंबर जोड़ें';

  @override
  String get phoneNumber => 'मोबाइल नंबर, +91 के साथ';

  @override
  String get badPhone => 'देश कोड के साथ सही मोबाइल नंबर लिखें।';

  @override
  String get badEmail => 'सही ईमेल पता लिखें।';

  @override
  String get signOut => 'साइन आउट';

  @override
  String signedInAs(String who) {
    return '$who से साइन इन किया है।';
  }

  @override
  String get acceptNotice =>
      'मेरी उम्र १८ साल या उससे ज़्यादा है और मैंने गोपनीयता सूचना पढ़कर स्वीकार की है।';

  @override
  String get needAccept => 'आगे बढ़ने के लिए यह बॉक्स चुनें।';

  @override
  String get profiles => 'प्रोफ़ाइल';

  @override
  String get profilesHelp => 'परिवार और दोस्तों का जन्म विवरण यहाँ रखें।';

  @override
  String get noProfiles => 'अभी कोई प्रोफ़ाइल नहीं है।';

  @override
  String get addProfile => 'प्रोफ़ाइल जोड़ें';

  @override
  String get editProfile => 'प्रोफ़ाइल बदलें';

  @override
  String get save => 'सहेजें';

  @override
  String get saved => 'सहेज लिया गया।';

  @override
  String get relation => 'आपसे रिश्ता';

  @override
  String get rel_self => 'मैं खुद';

  @override
  String get rel_spouse => 'पति / पत्नी';

  @override
  String get rel_child => 'बेटा / बेटी';

  @override
  String get rel_parent => 'माता / पिता';

  @override
  String get rel_sibling => 'भाई / बहन';

  @override
  String get rel_relative => 'रिश्तेदार';

  @override
  String get rel_friend => 'दोस्त';

  @override
  String get rel_other => 'अन्य';

  @override
  String get permission =>
      'इस व्यक्ति ने अपनी जानकारी यहाँ रखने की अनुमति दी है।';

  @override
  String get dailyHoroscope => 'इस व्यक्ति का रोज़ का राशिफल चाहिए';

  @override
  String get horoscopeFor => 'मेरा रोज़ का राशिफल किसके लिए';

  @override
  String get nobody => 'कोई नहीं चुना';

  @override
  String get history => 'पिछले बदलाव';

  @override
  String get noHistory => 'जन्म विवरण में अभी कोई बदलाव नहीं हुआ।';

  @override
  String changedOn(String date) {
    return 'बदलने की तारीख: $date';
  }

  @override
  String get deleteProfile => 'प्रोफ़ाइल हटाएँ';

  @override
  String get deleteProfileAsk => 'यह प्रोफ़ाइल और इसका इतिहास हटाएँ?';

  @override
  String get consents => 'सहमतियाँ';

  @override
  String get consentsHelp => 'आप कभी भी सहमति दे या वापस ले सकते हैं।';

  @override
  String get con_privacy => 'गोपनीयता सूचना';

  @override
  String get con_privacy_help =>
      'आपकी जानकारी कैसे इस्तेमाल होती है, इसे स्वीकार करना।';

  @override
  String get con_storage => 'जानकारी सहेजना';

  @override
  String get con_storage_help =>
      'कुंडली बनाने और दोबारा दिखाने के लिए विवरण रखना।';

  @override
  String get con_improve => 'सेवा बेहतर करने के लिए इस्तेमाल';

  @override
  String get con_improve_help => 'पहचान हटाई गई जानकारी से सेवा बेहतर करना।';

  @override
  String get con_marketing => 'ऑफ़र और खबरें';

  @override
  String get con_marketing_help => 'नई सुविधाओं और ऑफ़र के संदेश भेजना।';

  @override
  String get privacyCentre => 'गोपनीयता केंद्र';

  @override
  String get exportData => 'मेरी जानकारी की कॉपी';

  @override
  String get exportHelp => 'आपकी जानकारी और रिपोर्ट एक ज़िप फ़ाइल में मिलेंगी।';

  @override
  String get exportAsk => 'कॉपी माँगें';

  @override
  String get exportPreparing => 'कॉपी तैयार हो रही है। थोड़ी देर बाद जाँचें।';

  @override
  String get exportFailed => 'कॉपी तैयार नहीं हो पाई। फिर से माँगें।';

  @override
  String get exportDownload => 'जाँचें और डाउनलोड करें';

  @override
  String get deleteAccount => 'मेरा खाता हटाएँ';

  @override
  String get deleteAccountHelp =>
      'कुछ दिनों की मोहलत के बाद खाता और सारी जानकारी हमेशा के लिए हटा दी जाती है। उस दौरान आप रद्द कर सकते हैं।';

  @override
  String get deleteAccountAsk => 'खाता हटाने का अनुरोध करें?';

  @override
  String get cancelDeletion => 'हटाना रद्द करें';

  @override
  String get deletionCancelled => 'खाता हटाना रद्द कर दिया गया।';

  @override
  String get inbox => 'संदेश';

  @override
  String get emptyInbox => 'अभी कोई संदेश नहीं है।';

  @override
  String get loadMore => 'और दिखाएँ';

  @override
  String get unread => 'बिना पढ़ा';

  @override
  String get otherMessage => 'आपके लिए एक सूचना।';

  @override
  String get notificationSettings => 'सूचना सेटिंग्स';

  @override
  String get nc_account => 'खाता और सुरक्षा (हमेशा चालू)';

  @override
  String get nc_reports => 'रिपोर्ट';

  @override
  String get nc_horoscope => 'राशिफल';

  @override
  String get nc_alerts => 'ग्रह स्थिति की सूचनाएँ';

  @override
  String get nc_consultations => 'परामर्श सत्र';

  @override
  String get nc_offers => 'ऑफ़र';

  @override
  String get quietHours => 'शांत समय';

  @override
  String get quietHelp => 'इस समय फ़ोन पर सूचनाएँ नहीं आएँगी।';

  @override
  String quietFrom(String time) {
    return 'से: $time';
  }

  @override
  String quietTo(String time) {
    return 'तक: $time';
  }

  @override
  String get needBoxes => 'आगे बढ़ने के लिए दोनों सहमति ज़रूरी हैं।';

  @override
  String get storageAsk =>
      'इसे दोबारा दिखाने के लिए नाम और जन्म विवरण हमारे सर्वर पर रखे जाएँगे। क्या आप सहमत हैं? आप सहमति कभी भी वापस ले सकते हैं।';

  @override
  String get agree => 'सहमति दें';

  @override
  String get unknownNotice => 'सहमति की सूचना बदल गई है। कृपया फिर कोशिश करें।';

  @override
  String get emailSignInNeeded =>
      'इस ईमेल का खाता पहले से है। पहले ईमेल पर आने वाले कोड से साइन इन करें।';

  @override
  String get storageWithdrawn =>
      'आपने जानकारी सहेजने की सहमति वापस ले ली है। सहेजी प्रोफ़ाइल और कुंडलियाँ हटानी हों तो यहाँ दबाएँ।';

  @override
  String get withdrawStorageAsk =>
      'अब आगे कुछ नहीं सहेजा जाएगा। पहले से सहेजी प्रोफ़ाइल और कुंडलियाँ रखें या हटाएँ?';

  @override
  String get keepData => 'रहने दें';

  @override
  String get eraseStored => 'सहेजी जानकारी हटाएँ';

  @override
  String get eraseStoredAsk =>
      'सहेजी सभी प्रोफ़ाइल और कुंडलियाँ हमेशा के लिए हटाएँ?';

  @override
  String get profileNeeded => 'पहले एक प्रोफ़ाइल चुनें।';

  @override
  String get dateRange => 'यह तारीख या अवधि नहीं चल सकती। कृपया बदलकर देखें।';

  @override
  String get noSunrise => 'इस जगह पर उस दिन सूर्योदय या सूर्यास्त नहीं होता।';

  @override
  String get birthTimeNeeded => 'इसके लिए जन्म का समय चाहिए।';

  @override
  String get transitAlert => 'ग्रह गोचर में एक बदलाव पास आ रहा है।';

  @override
  String get linkExpired => 'यह लिंक अब काम नहीं करता। ऐप से फिर डाउनलोड करें।';

  @override
  String get deletePerson => 'व्यक्ति हटाएँ';

  @override
  String get deletePersonAsk =>
      'इस सहेजे गए व्यक्ति और इस डिवाइस पर उसकी रिपोर्टें हटाएँ?';

  @override
  String get busy => 'सर्वर अभी व्यस्त है। थोड़ी देर बाद फिर कोशिश करें।';

  @override
  String get freeTools => 'और मुफ़्त सेवाएँ';

  @override
  String get horoscope => 'राशिफल';

  @override
  String get horoscopeOf => 'किसके लिए';

  @override
  String get periodDay => 'आज';

  @override
  String get periodWeek => 'सप्ताह';

  @override
  String get periodMonth => 'महीना';

  @override
  String get periodYear => 'वर्ष';

  @override
  String get festivals => 'त्योहार और व्रत';

  @override
  String get matching => 'गुण मिलान';

  @override
  String get muhurta => 'मुहूर्त';

  @override
  String get learn => 'सीखें';

  @override
  String get annualChart => 'वर्षफल';

  @override
  String get upcoming => 'आने वाली तारीखें';

  @override
  String get dashaExplorer => 'दशा क्रम';

  @override
  String get chartViewer => 'वर्ग कुंडलियाँ';

  @override
  String get profileTools => 'इस व्यक्ति के लिए';

  @override
  String get monthView => 'महीने का पंचांग';

  @override
  String get previous => 'पिछला';

  @override
  String get nextOne => 'अगला';

  @override
  String get tithi => 'तिथि';

  @override
  String get nakshatra => 'नक्षत्र';

  @override
  String get yogaName => 'योग';

  @override
  String get karana => 'करण';

  @override
  String get moonSign => 'चंद्र राशि';

  @override
  String get moonrise => 'चंद्रोदय';

  @override
  String get moonset => 'चंद्रास्त';

  @override
  String get dayTimings => 'दिन के समय';

  @override
  String get choghadiya => 'चौघड़िया';

  @override
  String upto(String time) {
    return '$time तक';
  }

  @override
  String get traditionMr => 'मराठी पद्धति (अमांत)';

  @override
  String get traditionHi => 'हिंदी पद्धति (पूर्णिमांत)';

  @override
  String get personGroom => 'पहला व्यक्ति (वर)';

  @override
  String get personBride => 'दूसरा व्यक्ति (वधू)';

  @override
  String get useProfile => 'सहेजी प्रोफ़ाइल';

  @override
  String get typeDetails => 'विवरण भरें';

  @override
  String get checkMatch => 'गुण मिलाएँ';

  @override
  String get matchingNoteHeading => 'ध्यान दें';

  @override
  String get matchingStarUncertain =>
      'जन्म का समय पक्का न होने से जन्म नक्षत्र या चंद्र राशि बदल सकती है। इसलिए ये गुण अनुमानित हैं। जन्म का समय जाँचकर गुण मिलान दोबारा करें।';

  @override
  String get savedMatches => 'सहेजे गए गुण मिलान';

  @override
  String get needBothPeople => 'दोनों व्यक्तियों का विवरण पूरा करें।';

  @override
  String get deleteItemAsk => 'इसे हटाएँ?';

  @override
  String get muhKind => 'किस काम के लिए';

  @override
  String get muh_marriage => 'विवाह';

  @override
  String get muh_griha_pravesh => 'गृह प्रवेश';

  @override
  String get muh_vehicle => 'वाहन खरीद';

  @override
  String get muh_business_start => 'व्यवसाय आरंभ';

  @override
  String get muh_naming => 'नामकरण';

  @override
  String get muh_travel => 'यात्रा';

  @override
  String get muh_property => 'संपत्ति खरीद';

  @override
  String dateFrom(String date) {
    return 'से: $date';
  }

  @override
  String dateTo(String date) {
    return 'तक: $date';
  }

  @override
  String get forProfiles => 'किनके चंद्रबल के साथ (अधिकतम 4)';

  @override
  String get findTimes => 'मुहूर्त खोजें';

  @override
  String get saveSearch => 'यह खोज सहेजें';

  @override
  String get savedSearches => 'सहेजी गई खोजें';

  @override
  String get placeNeeded => 'पहले स्थान चुनें।';

  @override
  String get dashaVimshottari => 'विंशोत्तरी';

  @override
  String get dashaYogini => 'योगिनी';

  @override
  String get dashaChar => 'चर';

  @override
  String get runningNow => 'अभी चल रही';

  @override
  String get yogini_mangala => 'मंगला';

  @override
  String get yogini_pingala => 'पिंगला';

  @override
  String get yogini_dhanya => 'धान्या';

  @override
  String get yogini_bhramari => 'भ्रामरी';

  @override
  String get yogini_bhadrika => 'भद्रिका';

  @override
  String get yogini_ulka => 'उल्का';

  @override
  String get yogini_siddha => 'सिद्धा';

  @override
  String get yogini_sankata => 'संकटा';

  @override
  String get chalitChart => 'भाव चलित';

  @override
  String get division => 'वर्ग';

  @override
  String get chalitShifted => 'राशि कुंडली से भाव बदला';

  @override
  String get placeLabel => 'स्थान (शहर, तहसील या गाँव)';

  @override
  String get ageNeeded =>
      'खरीदने के लिए पुष्टि करें कि आपकी उम्र १८ वर्ष या उससे अधिक है।';

  @override
  String get priceUnavailable => 'यह अभी बिक्री के लिए उपलब्ध नहीं है।';

  @override
  String get paymentsUnavailable =>
      'भुगतान अभी उपलब्ध नहीं है। थोड़ी देर बाद फिर कोशिश करें।';

  @override
  String get paymentPathBlocked => 'इस डिवाइस पर यह खरीद नहीं हो सकती।';

  @override
  String get purchaseRefunded =>
      'यह खरीद पूरी नहीं हो सकी। आपका पैसा लौटा दिया जाएगा।';

  @override
  String get paymentCancelled => 'भुगतान पूरा नहीं किया गया।';

  @override
  String get paymentFailed => 'भुगतान नहीं हो सका। फिर कोशिश करें।';

  @override
  String get paymentPending =>
      'भुगतान अभी बाकी है। पूरा होने पर खरीद अपने-आप दिख जाएगी।';

  @override
  String get paymentConfirming => 'भुगतान की पुष्टि होने पर वह यहाँ दिखेगा।';

  @override
  String get quoteExpired => 'कीमत दोबारा देखनी होगी। कृपया फिर कोशिश करें।';

  @override
  String get badCoupon => 'यह कूपन कोड लागू नहीं होता।';

  @override
  String get badAmount => 'यह राशि मान्य नहीं है।';

  @override
  String get badSignature => 'अनुरोध की पुष्टि नहीं हो सकी।';

  @override
  String get tryAgain => 'थोड़ी देर बाद फिर कोशिश करें।';

  @override
  String get idempotencyKeyNeeded => 'अनुरोध अधूरा है। कृपया ऐप अपडेट करें।';

  @override
  String get idempotencyKeyReused =>
      'यह अनुरोध पहले अलग विवरण के साथ भेजा गया था।';

  @override
  String get purchaseNotVerified => 'खरीद की पुष्टि नहीं हुई।';

  @override
  String get alreadyProcessed => 'यह लेन-देन पहले ही दर्ज हो चुका है।';

  @override
  String get refundTooLarge => 'रिफ़ंड की राशि बची हुई राशि से अधिक है।';

  @override
  String get storeRefundOnly => 'इस खरीद का रिफ़ंड ऐप स्टोर से ही मिलता है।';

  @override
  String get refundPending => 'एक रिफ़ंड अभी प्रक्रिया में है।';

  @override
  String get adjustmentTooLarge => 'यह राशि तय सीमा से बाहर है।';

  @override
  String get walletBalanceLow =>
      'वॉलेट में इस खरीद के लिए पर्याप्त राशि नहीं है।';

  @override
  String get walletBalance =>
      'खाता हटाने से पहले वॉलेट की राशि इस्तेमाल करें या रिफ़ंड माँगें।';

  @override
  String get activeSubscription => 'आपकी सदस्यता पहले से चालू है।';

  @override
  String get planUnavailable => 'यह प्लान अभी उपलब्ध नहीं है।';

  @override
  String get cancelInStore => 'यह सदस्यता ऐप स्टोर से रद्द करें।';

  @override
  String get reportNotReady => 'रिपोर्ट अभी तैयार हो रही है।';

  @override
  String get questionNeeded => 'इस रिपोर्ट के लिए कम से कम एक प्रश्न लिखें।';

  @override
  String get paymentReceived => 'आपका भुगतान मिल गया।';

  @override
  String get refundDone => 'आपका रिफ़ंड भेज दिया गया है।';

  @override
  String get reportReady => 'आपकी रिपोर्ट तैयार है।';

  @override
  String get walletRecharge => 'वॉलेट रिचार्ज';

  @override
  String get refundTermsDigital =>
      'रिपोर्ट तैयार न होने पर पूरा रिफ़ंड मिलता है।';

  @override
  String get refundTermsSubscription =>
      'सदस्यता कभी भी रद्द की जा सकती है; भुगतान की गई अवधि तक वह चालू रहती है।';

  @override
  String get refundTermsWallet => 'बची हुई राशि का रिफ़ंड माँगा जा सकता है।';

  @override
  String get reportCareer => 'करियर रिपोर्ट';

  @override
  String get reportCareerAbout => 'काम, धन और सीखने पर विस्तार से मार्गदर्शन।';

  @override
  String get reportFamily => 'परिवार रिपोर्ट';

  @override
  String get reportFamilyAbout => 'परिवार, मन और दिनचर्या पर मार्गदर्शन।';

  @override
  String get reportYear => 'आने वाला साल रिपोर्ट';

  @override
  String get reportYearAbout => 'वर्तमान गोचर और अगले बारह महीनों की योजना।';

  @override
  String get reportQuestions => 'प्रश्नोत्तर रिपोर्ट';

  @override
  String get reportQuestionsAbout =>
      'आपके पाँच प्रश्नों तक के कुंडली के अनुसार उत्तर।';

  @override
  String get reportVastu => 'वास्तु रिपोर्ट';

  @override
  String get planMonthly => 'मासिक सदस्यता';

  @override
  String get planYearly => 'वार्षिक सदस्यता';

  @override
  String get reportPending =>
      'भुगतान की हुई रिपोर्ट अभी नहीं मिली है। रिपोर्ट बनने या रिफ़ंड मिलने के बाद खाता हटाया जा सकेगा।';

  @override
  String get reportOrdered =>
      'इस संपत्ति की भुगतान की हुई रिपोर्ट अभी बननी बाकी है। वह मिलने के बाद नई ली जा सकेगी।';

  @override
  String get notYourself => 'अपने खाते पर यह लेन-देन नहीं किया जा सकता।';

  @override
  String get refundNotPending => 'यह रिफ़ंड लंबित नहीं है।';

  @override
  String get paidReports => 'सशुल्क रिपोर्ट';

  @override
  String get myReports => 'मेरी रिपोर्ट';

  @override
  String get orderReport => 'यह रिपोर्ट मँगाएँ';

  @override
  String get taxAtCheckout => 'कर का विवरण अगले चरण में दिखेगा';

  @override
  String get chooseProfile => 'किसकी रिपोर्ट?';

  @override
  String get noProfileForReport =>
      'रिपोर्ट के लिए पहले जन्म विवरण वाली प्रोफ़ाइल सहेजें।';

  @override
  String get questionShort => 'हर प्रश्न कम से कम ३ अक्षरों का होना चाहिए।';

  @override
  String get couponOptional => 'कूपन कोड (वैकल्पिक)';

  @override
  String get seePrice => 'कीमत देखें';

  @override
  String get priceSummary => 'कीमत का विवरण';

  @override
  String get price => 'कीमत';

  @override
  String get discount => 'छूट';

  @override
  String taxIncluded(String percent) {
    return 'कर $percent% (कीमत में शामिल)';
  }

  @override
  String taxAdded(String percent) {
    return 'कर $percent%';
  }

  @override
  String get refundTerms => 'रिफ़ंड की शर्तें';

  @override
  String get paymentsNotYet =>
      'भुगतान अभी शुरू नहीं हुआ है। आपसे कोई राशि नहीं ली गई है।';

  @override
  String payAmount(String amount) {
    return '$amount का भुगतान करें';
  }

  @override
  String payFromWallet(String balance) {
    return 'वॉलेट से भुगतान करें (शेष $balance)';
  }

  @override
  String get ageTitle => 'उम्र की पुष्टि';

  @override
  String get ageAsk => 'खरीदने के लिए आपकी उम्र १८ वर्ष या अधिक होनी चाहिए।';

  @override
  String get ageYes => 'मेरी उम्र १८ या अधिक है';

  @override
  String get noReports => 'अभी कोई रिपोर्ट नहीं मँगाई है।';

  @override
  String get refresh => 'ताज़ा करें';

  @override
  String get orderAwaitingPayment => 'भुगतान की प्रतीक्षा';

  @override
  String get orderPreparing => 'तैयार हो रही है';

  @override
  String get orderReady => 'तैयार';

  @override
  String get orderFailed => 'तैयार नहीं हो सकी';

  @override
  String get orderRefunded => 'रिफ़ंड दिया गया';

  @override
  String get wallet => 'वॉलेट';

  @override
  String get walletBalanceTitle => 'शेष राशि';

  @override
  String get addMoney => 'राशि जोड़ें';

  @override
  String get creditPromo => 'उपहार राशि';

  @override
  String get creditPlay => 'Google Play से जमा';

  @override
  String get creditAdded => 'जमा की गई राशि';

  @override
  String get invoices => 'चालान';

  @override
  String get invoice => 'कर चालान';

  @override
  String get noInvoices => 'अभी कोई चालान नहीं है।';

  @override
  String get invoiceNumber => 'चालान संख्या';

  @override
  String get date => 'तारीख';

  @override
  String get seller => 'विक्रेता';

  @override
  String get buyer => 'ग्राहक';

  @override
  String get taxableValue => 'कर योग्य राशि';

  @override
  String get creditNote => 'क्रेडिट नोट';

  @override
  String get refunded => 'लौटाई गई राशि';

  @override
  String get plans => 'सदस्यता प्लान';

  @override
  String everyDays(String days) {
    return 'हर $days दिन';
  }

  @override
  String get choosePlan => 'यह प्लान चुनें';

  @override
  String get mySubscription => 'मेरी सदस्यता';

  @override
  String get noSubscription => 'अभी आपकी कोई सदस्यता नहीं है।';

  @override
  String get subActive => 'चालू है';

  @override
  String get subCancelled => 'रद्द हो गई';

  @override
  String get subEnded => 'समाप्त हो गई';

  @override
  String get subHalted => 'भुगतान न होने से रुकी है';

  @override
  String renewsOn(String date) {
    return 'अगला नवीनीकरण: $date';
  }

  @override
  String endsOn(String date) {
    return '$date को समाप्त होगी';
  }

  @override
  String get cancelSubscription => 'सदस्यता रद्द करें';

  @override
  String get cancelSubscriptionAsk =>
      'नवीनीकरण रुक जाएगा। भुगतान की गई अवधि तक सदस्यता चालू रहेगी।';

  @override
  String get sessionNotRequested => 'यह अनुरोध अब उपलब्ध नहीं है।';

  @override
  String get sessionNotActive => 'परामर्श सत्र अभी चालू नहीं है।';

  @override
  String get badMessage => 'यह संदेश नहीं भेजा जा सका।';

  @override
  String get notAstrologer => 'यह सुविधा केवल ज्योतिषियों के लिए है।';

  @override
  String get alreadyApplied => 'आपका आवेदन पहले ही मिल चुका है।';

  @override
  String get badSkill => 'विषय का नाम पहचाना नहीं गया।';

  @override
  String get contentNotAllowed =>
      'इसमें संपर्क विवरण, गारंटी या इलाज का दावा नहीं हो सकता।';

  @override
  String get wrongStatus => 'मौजूदा चरण में यह नहीं किया जा सकता।';

  @override
  String get badTest => 'तीनों कुंडलियों के उत्तर दें।';

  @override
  String get agreementNeeded => 'मौजूदा समझौता पढ़कर स्वीकार करें।';

  @override
  String get rateOutOfRange => 'दर तय सीमा के भीतर रखें।';

  @override
  String get notApproved =>
      'मंज़ूरी और KYC पूरी होने पर ही यह किया जा सकता है।';

  @override
  String get badSlot => 'समय की शुरुआत अंत से पहले होनी चाहिए।';

  @override
  String get sessionBusy => 'आपका या ज्योतिषी का दूसरा सत्र चल रहा है।';

  @override
  String get astrologerOffline => 'ज्योतिषी अभी ऑनलाइन नहीं हैं।';

  @override
  String get deletionCancelledByStaff =>
      'हमारी टीम का शुरू किया खाता हटाने का अनुरोध रद्द कर दिया गया है।';

  @override
  String get previewNoticeOutdated =>
      'सहमति का पाठ बदल गया है। कृपया ऐप अपडेट करें।';

  @override
  String get shareConsentNeeded => 'कुंडली दिखाने के लिए आपकी सहमति चाहिए।';

  @override
  String get disputeNotAllowed => 'इस सत्र पर अब विवाद दर्ज नहीं किया जा सकता।';

  @override
  String get disputeResolved => 'इस विवाद पर निर्णय हो चुका है।';

  @override
  String get payoutNotPending => 'यह भुगतान अब बदला नहीं जा सकता।';

  @override
  String get payoutNotReady => 'भुगतान भेजने के लिए मंज़ूरी और KYC चाहिए।';

  @override
  String get reviewNotAllowed =>
      'भुगतान वाले सत्र के बाद ही समीक्षा दी जा सकती है।';

  @override
  String get alreadyReviewed => 'इस सत्र की समीक्षा पहले ही दी जा चुकी है।';

  @override
  String get alreadyReplied => 'उत्तर पहले ही दिया जा चुका है।';

  @override
  String get summaryNotAllowed => 'अब सारांश नहीं भेजा जा सकता।';

  @override
  String get approvalIncomplete =>
      'परीक्षा, साक्षात्कार और समझौता पूरे होने चाहिए।';

  @override
  String get badScores => 'हर मापदंड के अंक सीमा के भीतर दें।';

  @override
  String get badSetting => 'यह सेटिंग सही नहीं है।';

  @override
  String get sessionOpen => 'परामर्श सत्र खत्म होने पर खाता हटाया जा सकेगा।';

  @override
  String get disputeOpen => 'विवाद का निर्णय होने पर खाता हटाया जा सकेगा।';

  @override
  String get earningsPending => 'आपकी बकाया राशि मिलने पर खाता हटाया जा सकेगा।';

  @override
  String get sessionAccepted => 'ज्योतिषी ने आपका अनुरोध स्वीकार कर लिया है।';

  @override
  String get sessionDeclined => 'ज्योतिषी अभी उपलब्ध नहीं हैं।';

  @override
  String get sessionExpired => 'अनुरोध का उत्तर नहीं मिला। कोई राशि नहीं कटी।';

  @override
  String get sessionEnded => 'परामर्श सत्र समाप्त हो गया है।';

  @override
  String get consultRequest => 'परामर्श के लिए नया अनुरोध आया है।';

  @override
  String get summaryReady => 'आपके सत्र का सारांश तैयार है।';

  @override
  String get payoutPaid => 'आपका भुगतान भेज दिया गया है।';

  @override
  String get astrologerStatus => 'आपके आवेदन की स्थिति बदल गई है।';

  @override
  String get interviewScheduled => 'आपके साक्षात्कार का समय तय हो गया है।';

  @override
  String get summaryTemplateGuidance =>
      'आज हमने इन विषयों पर बात की। आपके लिए अगले कदम: …';

  @override
  String get summaryTemplateFollowUp =>
      'अगली मुलाकात तक यह करके देखें और क्या बदला, लिखें: …';

  @override
  String get nothingToSettle => 'देने के लिए कोई राशि बाकी नहीं है।';

  @override
  String get consultTitle => 'ज्योतिषी से बात करें';

  @override
  String get consultHistory => 'मेरे परामर्श सत्र';

  @override
  String get forAstrologers => 'ज्योतिषी के रूप में काम करें';

  @override
  String get consultOff => 'परामर्श सेवा अभी बंद है।';

  @override
  String get filters => 'फ़िल्टर';

  @override
  String get searchName => 'नाम से खोजें';

  @override
  String get anyLanguage => 'कोई भी भाषा';

  @override
  String get anySkill => 'कोई भी विषय';

  @override
  String get anyPrice => 'कोई भी दर';

  @override
  String upToRate(String rate) {
    return '$rate/मिनट तक';
  }

  @override
  String get anyRating => 'कोई भी रेटिंग';

  @override
  String ratingAtLeast(String stars) {
    return '$stars★ और ऊपर';
  }

  @override
  String get onlineOnly => 'केवल ऑनलाइन';

  @override
  String get favouritesOnly => 'पसंदीदा';

  @override
  String get sortBy => 'क्रम';

  @override
  String get sortRating => 'रेटिंग';

  @override
  String get sortPriceLow => 'कम दर पहले';

  @override
  String get sortPriceHigh => 'अधिक दर पहले';

  @override
  String get sortExperience => 'अनुभव';

  @override
  String get noAstrologers => 'इस चुनाव में कोई ज्योतिषी नहीं है।';

  @override
  String get statusOnline => 'ऑनलाइन';

  @override
  String get statusBusy => 'व्यस्त';

  @override
  String get statusOffline => 'ऑफ़लाइन';

  @override
  String get verified => 'सत्यापित';

  @override
  String perMinute(String rate) {
    return '$rate प्रति मिनट';
  }

  @override
  String yearsExperience(String years) {
    return 'अनुभव: $years वर्ष';
  }

  @override
  String get noRating => 'अभी कोई रेटिंग नहीं';

  @override
  String get addFavourite => 'पसंदीदा में जोड़ें';

  @override
  String get removeFavourite => 'पसंदीदा से हटाएँ';

  @override
  String get reviews => 'समीक्षाएँ';

  @override
  String get noReviews => 'अभी कोई समीक्षा नहीं।';

  @override
  String get replyFromAstrologer => 'ज्योतिषी का उत्तर';

  @override
  String get availability => 'उपलब्ध समय (भारतीय समय)';

  @override
  String get day0 => 'सोमवार';

  @override
  String get day1 => 'मंगलवार';

  @override
  String get day2 => 'बुधवार';

  @override
  String get day3 => 'गुरुवार';

  @override
  String get day4 => 'शुक्रवार';

  @override
  String get day5 => 'शनिवार';

  @override
  String get day6 => 'रविवार';

  @override
  String get skill_vedic => 'वैदिक';

  @override
  String get skill_kp => 'के.पी. पद्धति';

  @override
  String get skill_jaimini => 'जैमिनी';

  @override
  String get skill_lal_kitab => 'लाल किताब';

  @override
  String get requestChat => 'चैट का अनुरोध करें';

  @override
  String minimumNeeded(String minutes, String amount) {
    return 'शुरू करने के लिए कम से कम $minutes मिनट की राशि ($amount) चाहिए।';
  }

  @override
  String get shareChart => 'कुंडली साझा करें';

  @override
  String get shareNone => 'साझा न करें';

  @override
  String get shareConsent =>
      'इस सत्र के लिए यह जन्म विवरण और कुंडली ज्योतिषी को दिखाने की मैं सहमति देता/देती हूँ।';

  @override
  String get stopSharing => 'साझा करना बंद करें';

  @override
  String get sharedNow => 'आपकी कुंडली ज्योतिषी को दिख रही है।';

  @override
  String get previewConsent =>
      'ज्योतिषी के अनुरोध स्वीकार करने से पहले मेरा प्रश्न और, कुंडली साझा करने पर, उसका लग्न, राशि, नक्षत्र व चालू दशा उन्हें दिखाने की मैं सहमति देता/देती हूँ। प्रश्न में नाम, फ़ोन नंबर या जन्म विवरण न लिखें; उन्हें छिपाने की कोशिश होती है, पर पूरी गारंटी नहीं है।';

  @override
  String get previewTitle => 'अनुरोध की झलक';

  @override
  String get previewNotShared =>
      'स्वीकार करने से पहले दिखाने की सहमति ग्राहक ने नहीं दी है।';

  @override
  String get previewSharedNow => 'आपकी झलक ज्योतिषी को दिख रही है।';

  @override
  String get stopPreview => 'झलक दिखाना बंद करें';

  @override
  String get consultQuestion => 'आपका प्रश्न (वैकल्पिक)';

  @override
  String get waitingForAstrologer => 'ज्योतिषी के उत्तर की प्रतीक्षा है...';

  @override
  String get waitingToStart => 'दोनों के जुड़ने पर सत्र शुरू होगा।';

  @override
  String get sessionPaused => 'कनेक्शन टूट गया है। तब तक कोई शुल्क नहीं लगता।';

  @override
  String get reconnecting => 'फिर से जोड़ रहे हैं...';

  @override
  String get cancelRequest => 'अनुरोध रद्द करें';

  @override
  String get acceptRequest => 'स्वीकार करें';

  @override
  String get declineRequest => 'अस्वीकार करें';

  @override
  String get endSession => 'सत्र समाप्त करें';

  @override
  String get endSessionAsk => 'यह सत्र अभी समाप्त करें?';

  @override
  String get billedTime => 'समय';

  @override
  String get runningCost => 'खर्च';

  @override
  String get balanceLeft => 'उपलब्ध राशि';

  @override
  String lowBalance(String time) {
    return 'राशि कम है। लगभग $time शेष।';
  }

  @override
  String get topUp => 'राशि भरें';

  @override
  String get typingNow => 'लिख रहे हैं...';

  @override
  String get messageHint => 'संदेश लिखें';

  @override
  String get sendMessage => 'भेजें';

  @override
  String get msgSending => 'भेज रहे हैं';

  @override
  String get msgSent => 'भेजा गया';

  @override
  String get msgDelivered => 'पहुँच गया';

  @override
  String get msgRead => 'पढ़ लिया';

  @override
  String get endedBy_userEnded => 'उपयोगकर्ता ने सत्र समाप्त किया।';

  @override
  String get endedBy_astrologerEnded => 'ज्योतिषी ने सत्र समाप्त किया।';

  @override
  String get endedBy_balanceExhausted => 'राशि खत्म होने से सत्र समाप्त हुआ।';

  @override
  String get endedBy_graceExpired => 'कनेक्शन वापस न आने से सत्र समाप्त हुआ।';

  @override
  String get endedBy_slotEnded => 'तय समय पूरा होने से सत्र समाप्त हुआ।';

  @override
  String get endedBy_reservedUsed =>
      'अग्रिम राशि पूरी होने से सत्र समाप्त हुआ।';

  @override
  String get endedBy_noAnswer => 'ज्योतिषी ने उत्तर नहीं दिया। कोई शुल्क नहीं।';

  @override
  String get endedBy_cancelled => 'अनुरोध रद्द हुआ।';

  @override
  String get endedBy_declined => 'अनुरोध स्वीकार नहीं हुआ। कोई शुल्क नहीं।';

  @override
  String get endedBy_other => 'सत्र समाप्त हुआ।';

  @override
  String get transcript => 'बातचीत';

  @override
  String get noMessages => 'इस सत्र में कोई संदेश नहीं।';

  @override
  String get summaryTitle => 'ज्योतिषी का सारांश';

  @override
  String get noSummary => 'सारांश अभी नहीं आया।';

  @override
  String get writeSummary => 'सारांश लिखें';

  @override
  String get sendSummary => 'सारांश भेजें';

  @override
  String get useTemplate => 'नमूना उपयोग करें';

  @override
  String get rateSession => 'अपना अनुभव बताएँ';

  @override
  String starsN(String stars) {
    return '$stars सितारे';
  }

  @override
  String get reviewText => 'समीक्षा (वैकल्पिक)';

  @override
  String get sendReview => 'समीक्षा भेजें';

  @override
  String get reviewSent => 'समीक्षा जाँच के बाद दिखेगी।';

  @override
  String get replyToReview => 'समीक्षा का उत्तर';

  @override
  String get reportSession => 'शिकायत करें';

  @override
  String get disputeSession => 'शुल्क पर आपत्ति';

  @override
  String get reasonLabel => 'कारण (कम से कम 3 अक्षर)';

  @override
  String get reportSent => 'शिकायत मिल गई।';

  @override
  String get disputeSent => 'आपत्ति दर्ज हुई।';

  @override
  String get disputeStatus_open => 'आपत्ति की जाँच हो रही है।';

  @override
  String get disputeStatus_rejected =>
      'आपत्ति पर निर्णय हो चुका है। कोई राशि वापस नहीं की गई।';

  @override
  String disputeStatus_resolved(String amount) {
    return 'आपत्ति का निपटारा हुआ। वापसी: $amount';
  }

  @override
  String get blockPerson => 'ब्लॉक करें';

  @override
  String get blockAsk => 'इसके बाद आप एक-दूसरे को नहीं मिलेंगे। ब्लॉक करें?';

  @override
  String get blocked => 'ब्लॉक कर दिया।';

  @override
  String get chartTab => 'कुंडली';

  @override
  String get chatTab => 'चैट';

  @override
  String get notesTab => 'नोट्स';

  @override
  String get notShared => 'उपयोगकर्ता ने कुंडली साझा नहीं की है।';

  @override
  String get questionsAsked => 'पूछे गए प्रश्न';

  @override
  String get findings => 'निष्कर्ष';

  @override
  String get privateNotes => 'निजी नोट्स (केवल आपको दिखते हैं)';

  @override
  String get dashboard => 'ज्योतिषी कक्ष';

  @override
  String get applyTitle => 'ज्योतिषी आवेदन';

  @override
  String get displayName => 'दिखाने का नाम';

  @override
  String get experienceYears => 'अनुभव (वर्ष)';

  @override
  String get systemsLabel => 'पद्धतियाँ';

  @override
  String get languagesLabel => 'भाषाएँ';

  @override
  String get skillsLabel => 'विषय';

  @override
  String get sampleWork => 'अपने काम का नमूना (कम से कम 20 अक्षर)';

  @override
  String get submitApplication => 'आवेदन भेजें';

  @override
  String get checkFields => 'सभी जानकारी पूरी भरें।';

  @override
  String get skillsTest => 'कौशल परीक्षा';

  @override
  String get testHelp =>
      'हर कुंडली का अपना विश्लेषण लिखें (कम से कम 20 अक्षर)।';

  @override
  String get submitTest => 'परीक्षा भेजें';

  @override
  String get agreementTitle => 'अनुबंध';

  @override
  String get agreementText =>
      'मैं प्लेटफ़ॉर्म के आचार नियम मानूँगा/मानूँगी: संपर्क जानकारी नहीं माँगूँगा, डर नहीं दिखाऊँगा, पक्के दावे नहीं करूँगा। (नमूना: वकील से जाँच बाकी।)';

  @override
  String get acceptAgreement => 'अनुबंध स्वीकारें';

  @override
  String get appStatus_applied => 'आवेदन मिला। परीक्षा और अनुबंध पूरा करें।';

  @override
  String get appStatus_test => 'परीक्षा की जाँच हो रही है।';

  @override
  String get appStatus_interview => 'साक्षात्कार तय हुआ है।';

  @override
  String get appStatus_approved => 'आप स्वीकृत ज्योतिषी हैं।';

  @override
  String get appStatus_rejected =>
      'आवेदन स्वीकार नहीं हुआ। आप फिर आवेदन कर सकते हैं।';

  @override
  String get appStatus_suspended => 'खाता निलंबित है।';

  @override
  String interviewAt(String when) {
    return 'साक्षात्कार: $when';
  }

  @override
  String get payoutSetup => 'भुगतान खाता (KYC)';

  @override
  String get payoutHelp =>
      'पहचान और बैंक विवरण भुगतान गेटवे को दिए जाते हैं, हमें नहीं।';

  @override
  String get phoneLabel => 'फ़ोन (10-13 अंक)';

  @override
  String get emailAddress => 'ईमेल';

  @override
  String get kyc_none => 'KYC बाकी';

  @override
  String get kyc_pending => 'KYC जाँच में';

  @override
  String get kyc_verified => 'KYC पूरा';

  @override
  String get goOnline => 'ऑनलाइन रहें';

  @override
  String get incoming => 'आए अनुरोध और चालू सत्र';

  @override
  String get noIncoming => 'अभी कोई अनुरोध नहीं।';

  @override
  String get ratesTitle => 'आपकी दर';

  @override
  String get rateRupees => 'चैट दर (रुपये प्रति मिनट)';

  @override
  String get profileTitle => 'सार्वजनिक प्रोफ़ाइल';

  @override
  String bioIn(String language) {
    return 'परिचय ($language)';
  }

  @override
  String get photoLink => 'फ़ोटो का https लिंक (वैकल्पिक)';

  @override
  String get addSlot => 'समय जोड़ें';

  @override
  String get slotFrom => 'से (घंटा:मिनट)';

  @override
  String get slotTo => 'तक (घंटा:मिनट)';

  @override
  String get earningsTitle => 'कमाई';

  @override
  String get outstanding => 'बकाया';

  @override
  String get noEarnings => 'अभी कोई कमाई नहीं।';

  @override
  String get grossAmount => 'कुल शुल्क';

  @override
  String get commissionAmount => 'कमीशन';

  @override
  String get netAmount => 'आपका हिस्सा';

  @override
  String get reversedAmount => 'वापस लिया गया';

  @override
  String get payoutsTitle => 'भुगतान';

  @override
  String get payoutStatus_pending => 'लंबित';

  @override
  String get payoutStatus_paid => 'भुगतान हुआ';

  @override
  String get payoutStatus_reversed => 'वापस लिया';

  @override
  String get chooseMonth => 'महीना चुनें';

  @override
  String get statementMonth => 'महीने का विवरण';

  @override
  String tdsTcs(String tds, String tcs) {
    return 'TDS $tds · TCS $tcs';
  }

  @override
  String get noConsults => 'अभी कोई परामर्श सत्र नहीं।';

  @override
  String get disputeWindowOpen =>
      'कुछ सत्रों पर शिकायत दर्ज करने की अवधि अभी पूरी नहीं हुई है।';

  @override
  String get callsUnavailable => 'कॉल सेवा अभी उपलब्ध नहीं है।';

  @override
  String get notACall => 'यह सत्र कॉल का नहीं है।';

  @override
  String get recordingConsentNeeded => 'कॉल से पहले रिकॉर्डिंग की सहमति चाहिए।';

  @override
  String get slotTaken => 'यह समय अब उपलब्ध नहीं है।';

  @override
  String get slotNotOffered => 'ज्योतिषी इस समय उपलब्ध नहीं हैं।';

  @override
  String get payModeNotAllowed => 'यह भुगतान विकल्प उपलब्ध नहीं है।';

  @override
  String get appointmentClosed => 'इस अपॉइंटमेंट में अब बदलाव नहीं हो सकता।';

  @override
  String get appointmentNotNow =>
      'यह केवल अपॉइंटमेंट के समय के आसपास हो सकता है।';

  @override
  String get rescheduleNotAllowed =>
      'इस अपॉइंटमेंट का समय अब नहीं बदला जा सकता।';

  @override
  String get userNotHere => 'ग्राहक अभी नहीं आए हैं।';

  @override
  String get appointmentOpen =>
      'तय अपॉइंटमेंट पूरा या रद्द होने पर खाता हटाया जा सकेगा।';

  @override
  String get appointmentBooked => 'अपॉइंटमेंट तय हो गया है।';

  @override
  String get appointmentReminder => 'आपका अपॉइंटमेंट जल्द है।';

  @override
  String get appointmentCancelled => 'अपॉइंटमेंट रद्द हो गया है।';

  @override
  String get appointmentMoved => 'अपॉइंटमेंट का समय बदल गया है।';

  @override
  String get appointmentNoShow => 'तय अपॉइंटमेंट नहीं हो पाया। विवरण देखें।';

  @override
  String get typeChat => 'चैट';

  @override
  String get typeVoice => 'ऑडियो कॉल';

  @override
  String get typeVideo => 'वीडियो कॉल';

  @override
  String get requestVoice => 'ऑडियो कॉल का अनुरोध';

  @override
  String get requestVideo => 'वीडियो कॉल का अनुरोध';

  @override
  String get voiceRateRupees => 'ऑडियो कॉल दर (रुपये प्रति मिनट)';

  @override
  String get videoRateRupees => 'वीडियो कॉल दर (रुपये प्रति मिनट)';

  @override
  String get joinCall => 'कॉल में शामिल हों';

  @override
  String get leaveCall => 'कॉल से बाहर निकलें';

  @override
  String get muteMic => 'माइक बंद करें';

  @override
  String get unmuteMic => 'माइक चालू करें';

  @override
  String get cameraOff => 'कैमरा बंद करें';

  @override
  String get cameraOn => 'कैमरा चालू करें';

  @override
  String get callConnecting => 'कॉल जोड़ रहे हैं...';

  @override
  String get callJoined => 'आप कॉल में हैं।';

  @override
  String get callBillingNote => 'शुल्क तभी लगता है जब दोनों कॉल में हों।';

  @override
  String get callFailed =>
      'कॉल नहीं जुड़ सका। माइक और कैमरे की अनुमति तथा इंटरनेट जाँचें।';

  @override
  String get recordingTitle => 'कॉल रिकॉर्डिंग';

  @override
  String get recordingNotice => 'यह कॉल रिकॉर्ड हो सकती है। क्या आप सहमत हैं?';

  @override
  String get recordingAgree => 'सहमत हूँ';

  @override
  String get bookAppointment => 'अपॉइंटमेंट बुक करें';

  @override
  String get myAppointments => 'मेरे अपॉइंटमेंट';

  @override
  String get calendarTitle => 'मेरा कैलेंडर';

  @override
  String get noAppointments => 'अभी कोई अपॉइंटमेंट नहीं है।';

  @override
  String get chooseSlot => 'समय चुनें';

  @override
  String get noSlots => 'अभी कोई खाली समय नहीं है।';

  @override
  String payHold(String amount) {
    return 'अभी $amount रोक कर रखें';
  }

  @override
  String payPrepay(String amount) {
    return 'पूरे समय के $amount पहले दें';
  }

  @override
  String termsCancel(String hours, String percent) {
    return 'समय से $hours घंटे पहले तक रद्द करना मुफ़्त। उसके बाद रोकी गई राशि का $percent% कटता है।';
  }

  @override
  String termsNoShow(String minutes, String percent) {
    return 'समय के $minutes मिनट के भीतर आप नहीं आए तो रोकी गई राशि का $percent% कटता है।';
  }

  @override
  String get confirmBooking => 'बुकिंग पक्की करें';

  @override
  String get reschedule => 'समय बदलें';

  @override
  String get cancelAppointment => 'अपॉइंटमेंट रद्द करें';

  @override
  String cancelAppointmentAsk(String amount) {
    return 'यह अपॉइंटमेंट रद्द करें? कटने वाली राशि: $amount';
  }

  @override
  String get iAmHere => 'मैं आ गया/गई हूँ';

  @override
  String get startSession => 'सत्र शुरू करें';

  @override
  String get openSession => 'सत्र खोलें';

  @override
  String reservedAmount(String amount) {
    return 'रोकी गई राशि: $amount';
  }

  @override
  String chargedFee(String amount) {
    return 'काटा गया शुल्क: $amount';
  }

  @override
  String get apptStatus_booked => 'तय';

  @override
  String get apptStatus_started => 'चालू';

  @override
  String get apptStatus_completed => 'पूरा';

  @override
  String get apptStatus_cancelled => 'रद्द';

  @override
  String get apptStatus_no_show_user => 'ग्राहक नहीं आए';

  @override
  String get apptStatus_no_show_astrologer => 'ज्योतिषी नहीं आए';

  @override
  String get apptStatus_missed => 'भेट नहीं हुई';

  @override
  String prepaidEndsAt(String time) {
    return 'अग्रिम भुगतान वाला सत्र $time पर समाप्त होगा।';
  }

  @override
  String get extendSession => '१० मिनट बढ़ाएँ';

  @override
  String extendAsk(String amount) {
    return '१० मिनट और के लिए वॉलेट से $amount तक कटेंगे। बढ़ाएँ?';
  }

  @override
  String get extendNotAllowed => 'यह सत्र अब बढ़ाया नहीं जा सकता।';

  @override
  String extendWaiting(String minutes) {
    return 'ज्योतिषी की सहमति का इंतज़ार है ($minutes मिनट)।';
  }

  @override
  String extendRequest(String minutes) {
    return 'ग्राहक $minutes मिनट और चाहते हैं।';
  }

  @override
  String get extendClash => 'अगली भेंट तय होने से सत्र बढ़ाया नहीं जा सकता।';

  @override
  String get toBeFilled => 'भरा जाना है';

  @override
  String get ticketAnswered => 'आपके टिकट का उत्तर आ गया है।';

  @override
  String get helpTitle => 'सहायता';

  @override
  String get faqTitle => 'अक्सर पूछे जाने वाले प्रश्न';

  @override
  String get legalTitle => 'शर्तें और नीतियाँ';

  @override
  String get legal_terms => 'उपयोग की शर्तें';

  @override
  String get legal_privacy => 'गोपनीयता नीति';

  @override
  String get legal_refunds => 'रिफ़ंड और रद्दीकरण';

  @override
  String get legal_astrologerTerms => 'ज्योतिषी आचार संहिता';

  @override
  String get legal_disclaimer => 'अस्वीकरण';

  @override
  String get legal_grievance => 'शिकायत निवारण अधिकारी';

  @override
  String get legal_contact => 'संपर्क';

  @override
  String get myTickets => 'मेरे टिकट';

  @override
  String get newTicket => 'नया टिकट';

  @override
  String get noTickets => 'अभी कोई टिकट नहीं।';

  @override
  String get ticketCategory => 'श्रेणी';

  @override
  String get ticketSubject => 'विषय';

  @override
  String get ticketMessage => 'आपका संदेश';

  @override
  String get ticketSend => 'भेजें';

  @override
  String get ticketFromYou => 'आप';

  @override
  String get ticketFromUs => 'सहायता टीम';

  @override
  String get ticketTooShort => 'विषय और संदेश कम से कम 3 अक्षरों के लिखें।';

  @override
  String get ticketCat_account => 'खाता';

  @override
  String get ticketCat_payment => 'भुगतान';

  @override
  String get ticketCat_consultation => 'परामर्श';

  @override
  String get ticketCat_report => 'रिपोर्ट';

  @override
  String get ticketCat_privacy => 'गोपनीयता';

  @override
  String get ticketCat_grievance => 'शिकायत';

  @override
  String get ticketCat_other => 'अन्य';

  @override
  String get ticketStatus_open => 'खुला';

  @override
  String get ticketStatus_answered => 'उत्तर आया';

  @override
  String get ticketStatus_closed => 'बंद';

  @override
  String get askTitle => 'अपनी कुंडली के बारे में पूछें';

  @override
  String get askAutomated =>
      'यह स्वचालित मार्गदर्शन है, ज्योतिषी नहीं। जवाब आपकी कुंडली की गणना से बनता है।';

  @override
  String get askHint => 'अपना सवाल एक-दो वाक्यों में लिखें';

  @override
  String get askSend => 'जवाब देखें';

  @override
  String askRemaining(String count) {
    return 'आज बचे सवाल: $count';
  }

  @override
  String get askLimit => 'आज के सवाल पूरे हो गए। कल फिर पूछें।';

  @override
  String get askChoose => 'आपका सवाल किस विषय का है?';

  @override
  String get askAiConsent => 'जवाब को क्रम से रखने के लिए AI इस्तेमाल करें';

  @override
  String get askAiConsentHelp =>
      'कुंडली के निष्कर्ष और आपके लिखे शब्द AI सेवा (Anthropic) को भेजे जा सकते हैं। जन्म या संपर्क विवरण दिखने पर आपके शब्द नहीं भेजे जाते, पर यह पहचान पूरी तरह सटीक नहीं होती; इसलिए सवाल में निजी विवरण न लिखें।';

  @override
  String get askByAi => 'AI ने क्रम से रखा';

  @override
  String get askByRules => 'कुंडली के नियमों से';

  @override
  String get askAstrologer => 'ज्योतिषी से बात करें';

  @override
  String get askClear => 'पुराने सवाल हटाएँ';

  @override
  String get con_ai_assistant => 'AI से जवाब की क्रमबद्धता';

  @override
  String get con_ai_assistant_help =>
      'कुंडली के निष्कर्ष और आपके लिखे शब्द AI सेवा को भेजना।';

  @override
  String get con_whatsapp => 'WhatsApp पर सूचनाएँ';

  @override
  String get con_whatsapp_help => 'आपके फ़ोन नंबर पर WhatsApp सूचनाएँ भेजना।';

  @override
  String get shareCard => 'तस्वीर के रूप में साझा करें';

  @override
  String get shareChartTitle => 'लग्न कुंडली';

  @override
  String get shareWhat => 'तस्वीर पर क्या दिखाएँ?';

  @override
  String get shareName => 'नाम के साथ';

  @override
  String get shareBirth => 'नाम और जन्म विवरण के साथ';

  @override
  String get referTitle => 'दोस्त को बुलाएँ';

  @override
  String get referHelp =>
      'यह कोड दोस्त को भेजें। नया खाता बनाने के सात दिन के भीतर वे इसे यहाँ लिखें। अभी कोई इनाम नहीं दिया जाता।';

  @override
  String referJoined(String count) {
    return 'आपके कोड से आए: $count';
  }

  @override
  String get referEnter => 'दोस्त का कोड';

  @override
  String get referApply => 'कोड लगाएँ';

  @override
  String get referDone => 'कोड दर्ज हो गया।';

  @override
  String get codeNotAllowed => 'इस खाते पर यह कोड नहीं लग सकता।';

  @override
  String get web_home => 'होम';

  @override
  String get web_tagline =>
      'हिंदी, मराठी और अंग्रेज़ी में मुफ़्त कुंडली और पंचांग';

  @override
  String get web_kundli => 'कुंडली';

  @override
  String get web_kundliIntro =>
      'जन्म की तारीख, समय और स्थान से लग्न, ग्रह स्थिति, नवांश और दशा की गणना होती है। यह जानकारी आत्मचिंतन और सही कदम उठाने के लिए मार्गदर्शन है।';

  @override
  String get web_matching => 'गुण मिलान';

  @override
  String get web_matchingIntro =>
      'अष्टकूट पद्धति में वर्ण, वश्य, तारा, योनि, ग्रह मैत्री, गण, भकूट और नाड़ी इन आठ कूटों के कुल ३६ गुण देखे जाते हैं; साथ में मंगल दोष भी। गुण निर्णय का केवल एक हिस्सा हैं।';

  @override
  String get web_panchang => 'आज का पंचांग';

  @override
  String get web_panchangFor =>
      'पुणे का पंचांग, भारतीय मानक समय। दूसरी जगहों के लिए ऐप देखें।';

  @override
  String get web_horoscope => 'राशिफल';

  @override
  String get web_horoscopeIntro => 'चंद्र राशि के अनुसार आज का राशिफल';

  @override
  String get web_astrologers => 'ज्योतिषी';

  @override
  String web_years(String count) {
    return 'अनुभव: $count वर्ष';
  }

  @override
  String get web_learn => 'सीखें';

  @override
  String get web_openApp => 'ऐप खोलें';

  @override
  String get web_noTracking => 'इन पन्नों पर कोई ट्रैकिंग या कुकी नहीं है।';

  @override
  String get badReferral => 'यह कोड सही नहीं है।';

  @override
  String get shareChartOnly => 'सिर्फ़ कुंडली';

  @override
  String get signInNeeded => 'इसके लिए पहले साइन इन करें।';

  @override
  String get careMessage =>
      'लगता है आप बहुत कठिन समय से गुज़र रहे हैं। आप अकेले नहीं हैं। ऐसे समय कुंडली देखने से ज़्यादा ज़रूरी है किसी से बात करना। अगर आप तुरंत संकट में हैं, तो अभी अपने इलाके की आपातकालीन सेवा से संपर्क करें, या किसी भरोसेमंद व्यक्ति को बताएँ और उनके साथ रहें।';

  @override
  String careHelpline(String helpline) {
    return 'सहायता नंबर: $helpline';
  }

  @override
  String get helplineNeeded => 'पहले सहायता नंबर (ASSISTANT_HELPLINE) भरें।';

  @override
  String get publicListing => 'मेरा नाम सार्वजनिक वेबसाइट पर दिखाएँ';

  @override
  String get publicListingHelp =>
      'नाम, विषय और अनुभव बिना लॉग इन वाले लोगों को भी दिखेंगे।';

  @override
  String get storeTitle => 'दुकान';

  @override
  String get pujaTitle => 'मंदिर की पूजा';

  @override
  String get liveTitle => 'लाइव सत्र';

  @override
  String get storeOrders => 'मेरी ख़रीदारी और मंदिर पूजा के ऑर्डर';

  @override
  String get storeEmpty => 'अभी यहाँ कुछ उपलब्ध नहीं है।';

  @override
  String get storeSoldOut => 'स्टॉक खत्म है';

  @override
  String get storeQty => 'संख्या';

  @override
  String get storePlaces => 'स्थान';

  @override
  String get storeLess => 'घटाएँ';

  @override
  String get storeMore => 'बढ़ाएँ';

  @override
  String get storeSlot => 'समय चुनें';

  @override
  String get storeNoSlot => 'अभी कोई समय उपलब्ध नहीं है।';

  @override
  String get storeAddress => 'भेजने का पता';

  @override
  String get storeDevotee => 'पूजा के लिए विवरण';

  @override
  String get storeName => 'पूरा नाम';

  @override
  String get storePhone => 'मोबाइल नंबर (10 अंक)';

  @override
  String get storeLine1 => 'घर और सड़क';

  @override
  String get storeLine2 => 'इलाका (वैकल्पिक)';

  @override
  String get storeCity => 'शहर या गाँव';

  @override
  String get storeState => 'राज्य';

  @override
  String get storePincode => 'पिन कोड';

  @override
  String get storeNote => 'निर्देश (वैकल्पिक)';

  @override
  String get storeFill => 'कृपया ज़रूरी विवरण भरें।';

  @override
  String get storeTracking => 'ट्रैकिंग नंबर';

  @override
  String get storeCancel => 'ऑर्डर रद्द करें';

  @override
  String get storeCancelAsk => 'क्या इसे रद्द करें? दी गई राशि लौटाई जाएगी।';

  @override
  String get storeReturn => 'सामान लौटाएँ';

  @override
  String get storeReturnReason => 'लौटाने का कारण';

  @override
  String get st_awaiting_payment => 'भुगतान की प्रतीक्षा है';

  @override
  String get st_paid => 'दर्ज हो गया';

  @override
  String get st_shipped => 'भेज दिया';

  @override
  String get st_delivered => 'पहुँच गया';

  @override
  String get st_done => 'पूरा हुआ';

  @override
  String get st_cancelled => 'रद्द';

  @override
  String get st_return_requested => 'लौटाने का अनुरोध';

  @override
  String get st_refunded => 'राशि लौटाई गई';

  @override
  String get storeGoods => 'दुकान का सामान';

  @override
  String get pujaBooking => 'पूजा बुकिंग';

  @override
  String get liveSession => 'लाइव सत्र';

  @override
  String get refundTermsGoods =>
      'भेजने से पहले रद्द करने पर पूरा रिफ़ंड; पहुँचने के बाद तय समय में लौटा सकते हैं।';

  @override
  String get refundTermsPuja => 'पूजा से तय समय पहले रद्द करने पर पूरा रिफ़ंड।';

  @override
  String get refundTermsLive =>
      'सत्र शुरू होने से पहले रद्द करने पर, सत्र रद्द होने पर या समय पर शुरू न होने पर पूरा रिफ़ंड।';

  @override
  String get liveFree => 'मुफ़्त';

  @override
  String get liveRegister => 'स्थान सुरक्षित करें';

  @override
  String get liveJoin => 'सत्र में शामिल हों';

  @override
  String get liveStart => 'सत्र शुरू करें';

  @override
  String get liveEnd => 'सत्र समाप्त करें';

  @override
  String get liveHosting => 'आपके लिए तय सत्र';

  @override
  String get liveNoRecording => 'यह सत्र रिकॉर्ड नहीं किया जाता।';

  @override
  String get liveFull => 'सभी स्थान भर गए';

  @override
  String get liveBooked => 'आपका स्थान सुरक्षित है। ऑर्डर से शामिल हों।';

  @override
  String get outOfStock => 'इतना स्टॉक उपलब्ध नहीं है।';

  @override
  String get slotFull => 'इस समय में स्थान बाकी नहीं है।';

  @override
  String get priceChanged => 'मूल्य बदल गया है। कृपया फिर देखें।';

  @override
  String get badOrder => 'ऑर्डर पूरा नहीं है।';

  @override
  String get addressNeeded => 'पूरा पता भरें।';

  @override
  String get orderState => 'इस चरण पर यह नहीं हो सकता।';

  @override
  String get cancelTooLate => 'रद्द करने का समय निकल चुका है।';

  @override
  String get returnTooLate => 'लौटाने का समय निकल चुका है।';

  @override
  String get alreadyBooked => 'आपका स्थान पहले से सुरक्षित है।';

  @override
  String get ticketNeeded => 'पहले इस सत्र के लिए स्थान सुरक्षित करें।';

  @override
  String get sessionNotLive => 'सत्र अभी शुरू नहीं हुआ या समाप्त हो चुका है।';

  @override
  String get orderPending => 'एक ऑर्डर अभी पूरा होना बाकी है।';

  @override
  String get claimNotAllowed =>
      'पाठ में इलाज, चमत्कार, गारंटी या डर वाले दावे नहीं चलते।';

  @override
  String get badHost => 'स्वीकृत ज्योतिषी चुनें।';

  @override
  String get pastTime => 'भविष्य का समय चुनें।';

  @override
  String get cancelOrderInStore => 'यह खरीद ऐप स्टोर से ही रद्द करें।';

  @override
  String get tooManyOrders =>
      'आपके बिना भुगतान वाले ऑर्डर अधिक हैं। पहले उन्हें पूरा या रद्द करें।';

  @override
  String get storeShippingFee => 'शिपिंग शुल्क';

  @override
  String get couponNotHere =>
      'यहाँ भुगतान ऐप स्टोर से होता है; कूपन नहीं लग सकता।';

  @override
  String get serverTitle => 'सर्वर का पता';

  @override
  String get serverHint =>
      'https:// से शुरू होने वाला पता लिखें। पता बदलने पर दोबारा साइन इन करना होगा।';

  @override
  String get serverSave => 'जाँचें और सहेजें';

  @override
  String get serverNotSet => 'सर्वर का पता नहीं दिया गया है।';

  @override
  String get serverUnreachable =>
      'सर्वर से संपर्क नहीं हो पा रहा है। इंटरनेट और पता जाँचें।';

  @override
  String get serverBadAddress => 'यह https पता नहीं है।';

  @override
  String get bankTitle => 'बैंक खाता (सीधा हस्तांतरण)';

  @override
  String get bankHelp =>
      'आपका भुगतान सीधे बैंक या UPI से भेजा जाता है। खाता संख्या और IFSC, या UPI आईडी दें (दोनों नहीं)। नाम बैंक के अनुसार अंग्रेज़ी अक्षरों में लिखें। आधार न दें।';

  @override
  String get bankChangeNote =>
      'विवरण बदलने पर जाँच होने तक नए परामर्श और भुगतान रुक जाते हैं।';

  @override
  String get bankSavedAlready =>
      'बैंक विवरण दर्ज हैं। बदलने के लिए सब दोबारा भरें।';

  @override
  String get accountHolder => 'खाताधारक का नाम';

  @override
  String get accountNumber => 'खाता संख्या';

  @override
  String get ifscCode => 'IFSC कोड';

  @override
  String get upiId => 'UPI आईडी';

  @override
  String get panNumber => 'PAN (वैकल्पिक)';

  @override
  String get panKept => 'PAN दर्ज है। खाली छोड़ने पर वही रहेगा।';

  @override
  String utrLabel(String utr) {
    return 'UTR: $utr';
  }

  @override
  String get payoutStatus_processing => 'भेजा जा रहा है';

  @override
  String get payoutStatus_failed => 'विफल';

  @override
  String get payoutStatus_held => 'रोका गया';

  @override
  String get bankPayoutsOff => 'बैंक हस्तांतरण से भुगतान अभी बंद हैं।';

  @override
  String get bankDetailsSet =>
      'आपका भुगतान बैंक हस्तांतरण से होता है; गेटवे खाता लागू नहीं।';

  @override
  String get vastuRptTitle => 'वास्तु रिपोर्ट';

  @override
  String get vastuRptProperty => 'संपत्ति का विवरण';

  @override
  String get vastuRptName => 'नाम';

  @override
  String get vastuRptType => 'प्रकार';

  @override
  String get vastuRptAddress => 'पता';

  @override
  String get vastuRptPlace => 'गाँव / शहर';

  @override
  String get vastuRptYear => 'निर्माण का वर्ष';

  @override
  String get vastuRptFloor => 'मंज़िल';

  @override
  String get vastuRptFacing => 'मुख्य दरवाज़े की दिशा';

  @override
  String get vastuRptSummary => 'सारांश';

  @override
  String get vastuRptStrengths => 'अच्छे पक्ष';

  @override
  String get vastuRptLookAt => 'ध्यान देने की बातें';

  @override
  String get vastuRptPlan => 'नक्शा और वास्तुपुरुष मंडल';

  @override
  String get vastuRptNoPlan =>
      'नक्शा नहीं बना है। नक्शा और उत्तर दिशा भरने पर यह भाग बनेगा।';

  @override
  String get vastuRptCompass => 'दिशा माप';

  @override
  String get vastuRptMagnetic => 'चुंबकीय दिशा';

  @override
  String get vastuRptDeclination => 'चुंबकीय विचलन';

  @override
  String get vastuRptTrue => 'वास्तविक दिशा';

  @override
  String get vastuRptNoCompass => 'दिशा माप दर्ज नहीं है।';

  @override
  String get vastuRptChecks => 'वर्ग के अनुसार जाँच';

  @override
  String vastuRptNotChecked(String count) {
    return 'जानकारी न होने से जो नियम नहीं जाँचे गए: $count।';
  }

  @override
  String get vastuRptAyadi => 'आयादि गणना';

  @override
  String vastuRptAyadiNote(String length, String breadth) {
    return 'नक्शे के बाहरी आयत से: लंबाई $length, चौड़ाई $breadth।';
  }

  @override
  String get vastuRptNoStar =>
      'जन्म नक्षत्र से तुलना के लिए मालिक की कुंडली जोड़ें।';

  @override
  String get vastuRptMuhurta => 'मुहूर्त';

  @override
  String get vastuRptNoMuhurta =>
      'इस रिपोर्ट के लिए मुहूर्त नहीं निकाला गया। ऐप के मुहूर्त भाग में तारीखें चुनकर देखें।';

  @override
  String get vastuRptLadder => 'सुझाया गया क्रम';

  @override
  String get vastuRptLadder1 =>
      'पहले बिना खर्च के बदलाव: कौन-सा कमरा किस काम के लिए, फ़र्नीचर की व्यवस्था, जगह साफ़ और खुली रखना।';

  @override
  String get vastuRptLadder2 =>
      'फिर कम खर्च वाले और ढाँचे को न छूने वाले बदलाव।';

  @override
  String get vastuRptLadder3 =>
      'ढाँचे में बदलाव के लिए योग्य वास्तुकार या इंजीनियर से सलाह लें और स्थानीय निर्माण नियम मानें।';

  @override
  String get vastuRptAppendix => 'ग्रंथ संदर्भ';

  @override
  String get vastuRptChapter => 'अध्याय';

  @override
  String get vastuRptVerse => 'श्लोक';

  @override
  String get vastuRptVerified => 'मूल ग्रंथ में जाँचा गया';

  @override
  String get vastuRptTraditional => 'पारंपरिक मार्गदर्शक नियम';

  @override
  String get vastuRptUnit_ft => 'फ़ुट';

  @override
  String get vastuRptUnit_m => 'मीटर';

  @override
  String vastuRptAyadiHasta(String length, String breadth, String cm) {
    return 'गणना पूरे हस्त में: $length × $breadth हस्त (१ हस्त = $cm सेमी)।';
  }

  @override
  String vastuRptAyaMore(String aya, String vyaya) {
    return 'आय ($aya) व्यय ($vyaya) से अधिक है।';
  }

  @override
  String vastuRptAyaNotMore(String aya, String vyaya) {
    return 'आय ($aya) व्यय ($vyaya) से अधिक नहीं है।';
  }

  @override
  String get vastuRptAyaVyaya => 'आय और व्यय';

  @override
  String vastuRptBirthStar(String birth, String house) {
    return 'जन्म नक्षत्र: $birth; घर का नक्षत्र: $house।';
  }

  @override
  String get vastuRptBirthRelation => 'जन्म नक्षत्र से तुलना';

  @override
  String get vastuRptFormulaNote =>
      'ये सूत्र पारंपरिक मान्यता हैं; मूल ग्रंथ में जाँचे नहीं गए।';

  @override
  String vastuRptAyadiCounts(
    String favourable,
    String neutral,
    String attention,
  ) {
    return 'ऊपर की गिनती में आयादि की जाँचें शामिल हैं: अनुकूल $favourable, सामान्य $neutral, ध्यान दें $attention।';
  }

  @override
  String vastuRptAyadiLook(String what) {
    return 'आयादि गणना में ध्यान देने योग्य: $what।';
  }

  @override
  String vastuRptCornerCut(String corner) {
    return '$corner कोना कटा हुआ';
  }

  @override
  String vastuRptCornerExtended(String corner) {
    return '$corner कोना बढ़ा हुआ';
  }

  @override
  String get vastuRptCentre => 'मंडल का मध्य भाग';

  @override
  String get vastuRptMarma => 'मर्म स्थान';

  @override
  String get vastuRptCategory => 'वर्ग';

  @override
  String vastuRptPage(String page) {
    return 'पृष्ठ $page';
  }

  @override
  String get vastuRptMiddle => 'मध्य भाग';

  @override
  String vastuRptNoRuleRooms(String what) {
    return 'इन कमरों के बारे में इस ऐप में ग्रंथों का कोई नियम नहीं है: $what।';
  }

  @override
  String vastuRptSilentRooms(String what) {
    return 'ये कमरे अभी जहाँ हैं, उस जगह के बारे में कोई नियम नहीं है: $what।';
  }

  @override
  String vastuRptSilentTrees(String what) {
    return 'ये पेड़ अभी जहाँ हैं, उस ओर के बारे में कोई नियम नहीं है: $what।';
  }

  @override
  String get vastuRptSubject => 'विषय';

  @override
  String get vastuRptClosing =>
      'घर को साफ़, खुला और खुशहाल रखने में आपकी अपनी देखभाल और मेहनत सबसे अहम है।';

  @override
  String get vastuRptText_brihat_samhita => 'बृहत्संहिता';

  @override
  String get vastuRptText_mayamata => 'मयमत';

  @override
  String get vastuRptText_manasara => 'मानसार';

  @override
  String get vastuRptText_samarangana_sutradhara => 'समरांगण सूत्रधार';

  @override
  String get vastuRptText_muhurta_tradition => 'प्रचलित मुहूर्त परंपरा';

  @override
  String get vastuRptText_modern_convention => 'आधुनिक चलन';

  @override
  String get vastuRptBand_favourable => 'अनुकूल';

  @override
  String get vastuRptBand_neutral => 'सामान्य';

  @override
  String get vastuRptBand_needs_attention => 'ध्यान दें';

  @override
  String get vastuRptBand_not_checked => 'नहीं जाँचा';

  @override
  String get vastuRptType_house => 'घर';

  @override
  String get vastuRptType_flat => 'फ़्लैट';

  @override
  String get vastuRptType_plot => 'भूखंड';

  @override
  String get vastuRptType_shop => 'दुकान';

  @override
  String get vastuRptType_office => 'कार्यालय';

  @override
  String get vastuRptType_factory => 'कारखाना / गोदाम';

  @override
  String get vastuRptDir_N => 'उत्तर';

  @override
  String get vastuRptDir_NE => 'ईशान';

  @override
  String get vastuRptDir_E => 'पूर्व';

  @override
  String get vastuRptDir_SE => 'आग्नेय';

  @override
  String get vastuRptDir_S => 'दक्षिण';

  @override
  String get vastuRptDir_SW => 'नैऋत्य';

  @override
  String get vastuRptDir_W => 'पश्चिम';

  @override
  String get vastuRptDir_NW => 'वायव्य';

  @override
  String get vastuRptCat_site => 'भूमि';

  @override
  String get vastuRptCat_slope => 'ढलान';

  @override
  String get vastuRptCat_soil_test => 'मिट्टी परीक्षा (परंपरागत)';

  @override
  String get vastuRptCat_shape => 'आकार';

  @override
  String get vastuRptCat_mandala => 'मंडल';

  @override
  String get vastuRptCat_entrance => 'मुख्य प्रवेश';

  @override
  String get vastuRptCat_room_placement => 'कमरों की व्यवस्था';

  @override
  String get vastuRptCat_water => 'जल';

  @override
  String get vastuRptCat_trees => 'पेड़';

  @override
  String get vastuRptCat_ayadi => 'आयादि';

  @override
  String get vastuRptCat_muhurta => 'मुहूर्त';

  @override
  String get vastuRptCat_construction_order => 'निर्माण का क्रम';

  @override
  String get vastuPlanNeeded => 'पहले नक्शे की बाहरी रेखा और उत्तर दिशा भरें।';

  @override
  String get vastuOrderWaiting =>
      'भुगतान की पुष्टि की प्रतीक्षा है। यदि आपने भुगतान नहीं किया है, तो कुछ देर बाद फिर से खरीद सकते हैं।';

  @override
  String get vastuVersionConflict =>
      'यह नक्शा कहीं और से बदला गया है। दोबारा खोलकर बदलाव करें।';

  @override
  String get vastuPlaceNeeded => 'पहले इस संपत्ति का स्थान चुनें।';

  @override
  String get vastuLimit =>
      'अधिकतम संपत्तियाँ जुड़ चुकी हैं। नई जोड़ने के लिए कोई एक हटाएँ।';

  @override
  String get vastuImageLimit =>
      'सहेजी गई नक्शा-फ़ाइलों की सीमा पूरी हो गई है। नई जोड़ने के लिए कोई एक हटाएँ।';

  @override
  String get vastuReadings => 'दिशा के माप मेल नहीं खाते। दोबारा मापें।';

  @override
  String get vastuDimensions => 'ये माप काम नहीं आते। बदलकर देखें।';

  @override
  String get vastuSessionClosed =>
      'संपत्ति केवल चालू परामर्श सत्र में ही दिखाई जा सकती है।';

  @override
  String get vastuExpertNeeded => 'वास्तु विशेषज्ञ चुनें।';

  @override
  String get vastuAlreadyShared =>
      'इस सत्र में दूसरी संपत्ति पहले ही दिखाई गई है।';

  @override
  String get vastu => 'वास्तु';

  @override
  String get vastuIntro =>
      'घर, फ़्लैट या दुकान का नक्शा बनाएँ और देखें कि परंपरा के अनुसार क्या मेल खाता है।';

  @override
  String get vastuDisclaimer =>
      'पारंपरिक मार्गदर्शन; इंजीनियरिंग, चिकित्सा, कानूनी या आर्थिक सलाह नहीं और किसी परिणाम का वादा नहीं।';

  @override
  String get vastuAddProperty => 'नई संपत्ति जोड़ें';

  @override
  String get vastuEditProperty => 'संपत्ति की जानकारी बदलें';

  @override
  String get vastuDeleteProperty => 'यह संपत्ति हटाएँ';

  @override
  String get vastuNoProperties =>
      'अभी कोई संपत्ति नहीं है। पहली जोड़कर शुरू करें।';

  @override
  String get vastuSiteGuide => 'ज़मीन का चुनाव और मिट्टी की जाँच';

  @override
  String get vastuType => 'प्रकार';

  @override
  String get vastuType_house => 'घर';

  @override
  String get vastuType_flat => 'फ़्लैट';

  @override
  String get vastuType_plot => 'प्लॉट';

  @override
  String get vastuType_shop => 'दुकान';

  @override
  String get vastuType_office => 'कार्यालय';

  @override
  String get vastuType_factory => 'कारखाना या गोदाम';

  @override
  String get vastuName => 'नाम (जैसे हमारा घर)';

  @override
  String get vastuPlace => 'शहर या स्थान';

  @override
  String get vastuOwner => 'मालिक की प्रोफ़ाइल';

  @override
  String get vastuSpouse => 'जीवनसाथी की प्रोफ़ाइल (वैकल्पिक)';

  @override
  String get vastuNobody => 'चुनी नहीं गई';

  @override
  String get vastuYear => 'निर्माण या नियोजित वर्ष';

  @override
  String get vastuFloorOfHome => 'मंज़िल संख्या (वैकल्पिक)';

  @override
  String get vastuFacing => 'मुख्य दरवाज़े की दिशा';

  @override
  String get vastuNotKnown => 'पता नहीं';

  @override
  String get vastuHistory => 'बदलावों का इतिहास';

  @override
  String get vastuField_type => 'प्रकार';

  @override
  String get vastuField_name => 'नाम';

  @override
  String get vastuField_place => 'स्थान';

  @override
  String get vastuField_lat => 'अक्षांश';

  @override
  String get vastuField_lon => 'देशांतर';

  @override
  String get vastuField_owner_profile_id => 'मालिक की प्रोफ़ाइल';

  @override
  String get vastuField_spouse_profile_id => 'जीवनसाथी की प्रोफ़ाइल';

  @override
  String get vastuField_year => 'वर्ष';

  @override
  String get vastuField_floor => 'मंज़िल';

  @override
  String get vastuField_facing => 'दरवाज़े की दिशा';

  @override
  String get vastuZone_N => 'उत्तर';

  @override
  String get vastuZone_NE => 'उत्तर-पूर्व (ईशान)';

  @override
  String get vastuZone_E => 'पूर्व';

  @override
  String get vastuZone_SE => 'दक्षिण-पूर्व (आग्नेय)';

  @override
  String get vastuZone_S => 'दक्षिण';

  @override
  String get vastuZone_SW => 'दक्षिण-पश्चिम (नैऋत्य)';

  @override
  String get vastuZone_W => 'पश्चिम';

  @override
  String get vastuZone_NW => 'उत्तर-पश्चिम (वायव्य)';

  @override
  String get vastuZone_center => 'मध्य भाग';

  @override
  String get vastuFloor => 'मंज़िल चुनें';

  @override
  String get vastuGroundFloor => 'भूतल';

  @override
  String vastuFloorN(String n) {
    return 'मंज़िल $n';
  }

  @override
  String get vastuTabPlan => 'नक्शा';

  @override
  String get vastuTabCompass => 'दिशा';

  @override
  String get vastuTabMandala => 'मंडल';

  @override
  String get vastuTabChecks => 'जाँच';

  @override
  String get vastuTabAyadi => 'आयादि';

  @override
  String get vastuToolSelect => 'चुनें / खिसकाएँ';

  @override
  String get vastuToolOutline => 'बाहरी रेखा';

  @override
  String get vastuToolRoom => 'कमरा';

  @override
  String get vastuDoor => 'मुख्य दरवाज़ा';

  @override
  String get vastuToolWater => 'पानी';

  @override
  String get vastuToolTree => 'पेड़';

  @override
  String get vastuToolNorth => 'उत्तर दिशा';

  @override
  String get vastuNorthShort => 'उ';

  @override
  String get vastuRectangle => 'आयताकार रेखा';

  @override
  String get vastuFinishOutline => 'रेखा पूरी करें';

  @override
  String get vastuWidth => 'चौड़ाई (बाएँ-दाएँ)';

  @override
  String get vastuDepth => 'गहराई (ऊपर-नीचे)';

  @override
  String get vastuUndo => 'पहले जैसा करें';

  @override
  String get vastuRedo => 'फिर से करें';

  @override
  String get vastuZoomIn => 'बड़ा करें';

  @override
  String get vastuZoomOut => 'छोटा करें';

  @override
  String get vastuFit => 'पूरा नक्शा दिखाएँ';

  @override
  String get vastuSnap => 'ग्रिड पर बैठाएँ';

  @override
  String get vastuDetails => 'स्थल का विवरण';

  @override
  String get vastuRoomList => 'कमरों की सूची';

  @override
  String get vastuUpload => 'नक्शे का चित्र जोड़ें';

  @override
  String get vastuRemoveImage => 'चित्र हटाएँ';

  @override
  String get vastuImageSmaller => 'चित्र छोटा करें';

  @override
  String get vastuImageLarger => 'चित्र बड़ा करें';

  @override
  String get vastuPdfStored =>
      'PDF सहेज ली गई; पृष्ठभूमि के लिए PNG या JPG जोड़ें।';

  @override
  String get vastuBadFile => '५ MB तक की PNG, JPG या PDF फ़ाइल चुनें।';

  @override
  String get vastuSaving => 'सहेजा जा रहा है';

  @override
  String get vastuUnsaved => 'सहेजना बाकी है';

  @override
  String get vastuSaveFailed => 'सहेजा नहीं गया';

  @override
  String get vastuConflict => 'नक्शा कहीं और बदला गया है';

  @override
  String get vastuReload => 'नया रूप लाएँ';

  @override
  String get vastuHintSelect =>
      'कमरे पर टैप करें; खींचकर खिसकाएँ। दो उँगलियों से ज़ूम करें।';

  @override
  String get vastuHintOutline =>
      'कोनों पर क्रम से टैप करें (कम से कम ३), या आयत चुनें।';

  @override
  String get vastuHintRoom => 'खींचकर कमरा बनाएँ या टैप करें।';

  @override
  String get vastuHintPoint => 'सही जगह पर टैप करें।';

  @override
  String vastuHintNorth(String deg) {
    return 'उत्तर दिशा की ओर खींचें ($deg°)।';
  }

  @override
  String get vastuNoRooms => 'अभी कोई कमरा नहीं बनाया।';

  @override
  String vastuPlanSummary(String corners, String rooms, String north) {
    return 'नक्शा: $corners कोने; कमरे: $rooms; उत्तर $north°';
  }

  @override
  String get vastuRoom_entrance => 'प्रवेश';

  @override
  String get vastuRoom_kitchen => 'रसोई';

  @override
  String get vastuRoom_puja => 'पूजा घर';

  @override
  String get vastuRoom_master_bedroom => 'मुख्य शयनकक्ष';

  @override
  String get vastuRoom_bedroom => 'शयनकक्ष';

  @override
  String get vastuRoom_toilet => 'शौचालय';

  @override
  String get vastuRoom_bathroom => 'स्नानघर';

  @override
  String get vastuRoom_living => 'बैठक';

  @override
  String get vastuRoom_dining => 'भोजन कक्ष';

  @override
  String get vastuRoom_store => 'अन्न भंडार';

  @override
  String get vastuRoom_staircase => 'सीढ़ी';

  @override
  String get vastuRoom_overhead_tank => 'ऊपर की पानी की टंकी';

  @override
  String get vastuRoom_underground_tank => 'भूमिगत टंकी या बोरवेल';

  @override
  String get vastuRoom_septic_tank => 'सेप्टिक टैंक';

  @override
  String get vastuRoom_balcony => 'बालकनी';

  @override
  String get vastuRoom_open_space => 'खुली जगह';

  @override
  String get vastuRoom_parking => 'पार्किंग';

  @override
  String get vastuRoom_study => 'अध्ययन कक्ष या कार्यालय';

  @override
  String get vastuRoom_guest_room => 'अतिथि कक्ष';

  @override
  String get vastuRoom_utensil_store => 'बर्तन कक्ष';

  @override
  String get vastuRoom_treasury => 'तिजोरी कक्ष';

  @override
  String get vastuTree_peepal => 'पीपल';

  @override
  String get vastuTree_banyan => 'बरगद';

  @override
  String get vastuTree_udumbara => 'गूलर';

  @override
  String get vastuTree_plaksha => 'पाकड़';

  @override
  String get vastuTree_thorny => 'काँटेदार पेड़';

  @override
  String get vastuTree_milky => 'दूध वाला पेड़';

  @override
  String get vastuTree_fruit => 'फलदार पेड़';

  @override
  String get vastuUnits => 'माप की इकाई';

  @override
  String get vastuUnit_ft => 'फ़ुट';

  @override
  String get vastuUnit_m => 'मीटर';

  @override
  String get vastuUnit_hasta => 'हस्त';

  @override
  String get vastuNorthDegrees => 'नक्शे के ऊपरी भाग से उत्तर (अंश)';

  @override
  String get vastuSlope => 'ज़मीन की ढलान';

  @override
  String get vastuLevel => 'समतल';

  @override
  String get vastuSiteTests => 'स्थल की जाँचें';

  @override
  String get vastuTest_pit_refill => 'गड्ढा भरने की जाँच';

  @override
  String get vastuTest_pit_water => 'पानी की जाँच';

  @override
  String get vastuTest_flower => 'फूल की जाँच';

  @override
  String get vastuTest_soil_colour => 'मिट्टी का रंग';

  @override
  String get vastuTest_soil_smell => 'मिट्टी की गंध';

  @override
  String get vastuResult_surplus => 'मिट्टी बच जाती है';

  @override
  String get vastuResult_equal => 'गड्ढा ठीक भरता है';

  @override
  String get vastuResult_deficit => 'मिट्टी कम पड़ती है';

  @override
  String get vastuResult_full => 'पानी लगभग वैसा ही रहता है';

  @override
  String get vastuResult_partial => 'पानी थोड़ा घटता है';

  @override
  String get vastuResult_dry => 'गड्ढा सूख जाता है';

  @override
  String get vastuResult_fresh => 'फूल ताज़े रहते हैं';

  @override
  String get vastuResult_faded => 'फूल मुरझाते हैं';

  @override
  String get vastuResult_white => 'सफ़ेद';

  @override
  String get vastuResult_red => 'लाल';

  @override
  String get vastuResult_yellow => 'पीला';

  @override
  String get vastuResult_black => 'काला';

  @override
  String get vastuResult_mixed => 'मिला-जुला';

  @override
  String get vastuResult_pleasant => 'सुखद';

  @override
  String get vastuResult_unpleasant => 'अप्रिय';

  @override
  String get vastuObstructions => 'दरवाज़े के सामने क्या है';

  @override
  String get vastuObstruction_tree => 'पेड़';

  @override
  String get vastuObstruction_road => 'सड़क';

  @override
  String get vastuObstruction_corner => 'इमारत का कोना';

  @override
  String get vastuObstruction_well => 'कुआँ';

  @override
  String get vastuObstruction_pillar => 'खंभा';

  @override
  String get vastuObstruction_temple => 'मंदिर';

  @override
  String get vastuObstruction_water_drain => 'पानी की नाली';

  @override
  String get vastuObstruction_mud => 'कीचड़';

  @override
  String get vastuObstruction_crossroad => 'चौराहा';

  @override
  String get vastuDoorFaults => 'दरवाज़े के बारे में देखी बातें';

  @override
  String get vastuDoorFault_self_opening => 'अपने आप खुलता है';

  @override
  String get vastuDoorFault_self_closing => 'अपने आप बंद होता है';

  @override
  String get vastuDoorFault_too_large => 'अनुपात से बड़ा';

  @override
  String get vastuDoorFault_too_low => 'बहुत नीचा';

  @override
  String get vastuDoorFault_door_over_door => 'दरवाज़े के ऊपर दरवाज़ा';

  @override
  String get vastuDoorFault_narrow => 'सँकरा';

  @override
  String get vastuDoorFault_not_closing => 'ठीक से बंद नहीं होता';

  @override
  String get vastuDoorFault_crooked => 'टेढ़ा';

  @override
  String get vastuDoorFault_bent_in => 'अंदर झुका';

  @override
  String get vastuDoorFault_bent_out => 'बाहर झुका';

  @override
  String get vastuDoorFault_centre => 'दीवार के ठीक बीच में';

  @override
  String get vastuObstructionDistance => 'दरवाज़े के सामने की वस्तु की दूरी';

  @override
  String get vastuBuildingHeight => 'इमारत की ऊँचाई';

  @override
  String get vastuCompassHow =>
      'फ़ोन का ऊपरी सिरा नक्शे के ऊपरी भाग की ओर रखें और फ़ोन समतल पकड़ें। दो-तीन जगह नाप लें।';

  @override
  String get vastuFigure8 =>
      'सटीकता के लिए फ़ोन को हवा में आठ के आकार में कुछ बार घुमाएँ।';

  @override
  String get vastuWaiting => 'दिशा-सूचक शुरू हो रहा है';

  @override
  String vastuAccuracy(String deg) {
    return 'अनुमानित सटीकता: ±$deg°';
  }

  @override
  String get vastuMetalWarning =>
      'पास में धातु या बिजली का उपकरण लगता है; थोड़ा हट जाएँ।';

  @override
  String get vastuMetalHint => 'लोहे, फ़्रिज, मोटर और चुंबक से दूर खड़े हों।';

  @override
  String get vastuDegrees => 'दिशा-सूचक के अंश (० से ३६०)';

  @override
  String get vastuDegreesHelp =>
      'नक्शे के ऊपरी भाग की दिशा दिशा-सूचक पर पढ़कर लिखें। या नक्शा टैब में उत्तर का तीर घुमाएँ।';

  @override
  String get vastuBadDegrees => '० से ३६० के बीच अंश लिखें।';

  @override
  String get vastuTakeReading => 'नाप दर्ज करें';

  @override
  String vastuReadingN(String n, String deg) {
    return 'नाप $n: $deg';
  }

  @override
  String get vastuMoreReadings => 'एक और जगह नाप लेने से भरोसा बढ़ता है।';

  @override
  String get vastuCalculate => 'गणना करें';

  @override
  String get vastuDirection => 'दिशा';

  @override
  String vastuMagnetic(String deg) {
    return 'चुंबकीय: $deg';
  }

  @override
  String vastuDeclination(String deg) {
    return 'चुंबकीय विचलन: $deg';
  }

  @override
  String vastuTrue(String deg) {
    return 'वास्तविक दिशा (भौगोलिक): $deg';
  }

  @override
  String vastuSpread(String deg) {
    return 'नापों का अंतर: $deg';
  }

  @override
  String vastuZone8(String zone) {
    return '८ दिशाओं में: $zone';
  }

  @override
  String vastuZone16(String zone) {
    return '१६ दिशाओं में: $zone';
  }

  @override
  String get vastuUseNorthHelp =>
      'फ़ोन नक्शे के ऊपरी भाग की ओर रहा हो तो यह दिशा नक्शे पर लगाएँ।';

  @override
  String get vastuUseNorth => 'नक्शे पर लगाएँ';

  @override
  String get vastuNorthSet => 'नक्शे पर उत्तर दिशा लगा दी गई।';

  @override
  String vastuGrid(String n) {
    return '$n पदों का';
  }

  @override
  String get vastuLayer_grid => 'ग्रिड';

  @override
  String get vastuLayer_deities => 'देवता';

  @override
  String get vastuLayer_brahma => 'ब्रह्मस्थान';

  @override
  String get vastuLayer_marmas => 'मर्म बिंदु';

  @override
  String get vastuLayer_diagonals => 'कर्ण रेखाएँ';

  @override
  String get vastuLayer_rooms => 'कमरे';

  @override
  String get vastuNeedOutline => 'पहले नक्शा टैब में बाहरी रेखा बनाएँ।';

  @override
  String vastuSquare(String row, String col) {
    return 'पंक्ति $row, स्तंभ $col';
  }

  @override
  String get vastuTapSquare =>
      'पद (खाना) का विवरण देखने के लिए टैप करें; दो उँगलियों से बड़ा करें।';

  @override
  String get vastuInSquares => 'किस पद में क्या';

  @override
  String vastuEntrancePada(String pada) {
    return 'मुख्य दरवाज़े का पद (खाना): $pada';
  }

  @override
  String vastuRoomSquares(String room, String count) {
    return '$room: $count पद';
  }

  @override
  String get vastuBand_favourable => 'अनुकूल';

  @override
  String get vastuBand_needs_attention => 'ध्यान दें';

  @override
  String get vastuBand_neutral => 'सामान्य';

  @override
  String get vastuBand_not_checked => 'जाँचा नहीं गया';

  @override
  String get vastuStrengths => 'आपकी संपत्ति की खूबियाँ';

  @override
  String get vastuLookAt => 'इन बातों पर ध्यान दें';

  @override
  String get vastuSteps => 'उपायों का क्रम';

  @override
  String get vastuStep_no_cost => 'बिना खर्च';

  @override
  String get vastuStep_low_cost => 'कम खर्च में';

  @override
  String get vastuStep_professional => 'इंजीनियर या वास्तुकार से सलाह लें';

  @override
  String get vastuCategory_site => 'स्थल';

  @override
  String get vastuCategory_slope => 'ढलान';

  @override
  String get vastuCategory_soil_test => 'मिट्टी की जाँच';

  @override
  String get vastuCategory_shape => 'आकार';

  @override
  String get vastuCategory_mandala => 'मंडल';

  @override
  String get vastuCategory_entrance => 'प्रवेश दरवाज़ा';

  @override
  String get vastuCategory_room_placement => 'कमरों का स्थान';

  @override
  String get vastuCategory_water => 'पानी';

  @override
  String get vastuCategory_trees => 'पेड़';

  @override
  String get vastuCategory_ayadi => 'आयादि';

  @override
  String get vastuCategory_muhurta => 'मुहूर्त';

  @override
  String get vastuCategory_construction_order => 'निर्माण का क्रम';

  @override
  String get vastuFact_north => 'उत्तर दिशा';

  @override
  String get vastuFact_outline => 'बाहरी रेखा';

  @override
  String get vastuFact_rooms => 'कमरे';

  @override
  String get vastuFact_entrance => 'मुख्य दरवाज़ा';

  @override
  String get vastuFact_obstructions => 'दरवाज़े के सामने की चीज़ें';

  @override
  String get vastuFact_door_faults => 'दरवाज़े का निरीक्षण';

  @override
  String get vastuFact_water => 'पानी का स्थान';

  @override
  String get vastuFact_trees => 'पेड़';

  @override
  String get vastuFact_slope_down => 'ज़मीन की ढलान';

  @override
  String get vastuFact_site_tests => 'स्थल की जाँचें';

  @override
  String vastuMissing(String facts) {
    return 'इसके लिए भरें: $facts';
  }

  @override
  String get vastuSource => 'आधार';

  @override
  String get vastuTraditional => 'पारंपरिक मान्यता';

  @override
  String get vastuText_brihat_samhita => 'बृहत्संहिता';

  @override
  String get vastuText_mayamata => 'मयमत';

  @override
  String get vastuText_samarangana_sutradhara => 'समरांगण सूत्रधार';

  @override
  String get vastuText_manasara => 'मानसार';

  @override
  String get vastuText_muhurta_tradition => 'मुहूर्त परंपरा';

  @override
  String get vastuText_open_point => 'अभी तय न हुआ बिंदु';

  @override
  String vastuChapter(String n) {
    return 'अध्याय $n';
  }

  @override
  String vastuVerse(String n) {
    return 'श्लोक $n';
  }

  @override
  String vastuPageNo(String n) {
    return 'पृष्ठ $n';
  }

  @override
  String vastuVariant(String text) {
    return 'दूसरा मत: $text';
  }

  @override
  String get vastuAyadiIntro =>
      'लंबाई और चौड़ाई से पारंपरिक सात आयादि मान देखें।';

  @override
  String get vastuLength => 'लंबाई (बड़ी भुजा)';

  @override
  String get vastuBreadth => 'चौड़ाई';

  @override
  String get vastuStar => 'मालिक का जन्म नक्षत्र';

  @override
  String get vastuStarFromKundli => 'कुंडली से लें';

  @override
  String get vastuFindSizes => 'सही माप खोजें';

  @override
  String get vastuNoSizes =>
      'आसपास के मापों में सभी शर्तें नहीं मिलतीं; थोड़ा अलग आकार आज़माएँ।';

  @override
  String vastuSize(String length, String breadth) {
    return '$length × $breadth';
  }

  @override
  String get vastuSizeNeeded => 'लंबाई और चौड़ाई लिखें।';

  @override
  String get vastuResult => 'परिणाम';

  @override
  String get vastuNoVerdict => 'ग्रंथों में निर्णय नहीं दिया';

  @override
  String get vastuAyaMore => 'आय व्यय से अधिक';

  @override
  String get vastuAyaNotMore => 'आय व्यय से अधिक नहीं; दूसरा माप देखें';

  @override
  String vastuStarRelation(String value) {
    return 'नक्षत्र संबंध: $value';
  }

  @override
  String get vastuAllFavourable => 'सभी शर्तें अनुकूल';

  @override
  String get vastuAyadi_aya => 'आय';

  @override
  String get vastuAyadi_vyaya => 'व्यय';

  @override
  String get vastuAyadi_riksha => 'गृह नक्षत्र';

  @override
  String get vastuAyadi_yoni => 'योनि';

  @override
  String get vastuAyadi_vara => 'वार';

  @override
  String get vastuAyadi_tithi => 'तिथि';

  @override
  String get vastuAyadi_amsha => 'अंश';

  @override
  String get vastuMuhurtaIntro => 'निर्माण के शुभ कार्यों के लिए समय खोजें।';

  @override
  String get vastuMuhurta_bhoomi_puja => 'भूमि पूजन';

  @override
  String get vastuMuhurta_door_fixing => 'दरवाज़ा स्थापना';

  @override
  String get vastuMuhurta_griha_pravesh => 'गृह प्रवेश';

  @override
  String get vastuMuhurta_griha_pravesh_renovation =>
      'नवीनीकरण के बाद गृह प्रवेश';

  @override
  String get vastuReport => 'रिपोर्ट';

  @override
  String get vastuReportHelp => 'नक्शे, दिशा, जाँच और उपायों सहित PDF रिपोर्ट।';

  @override
  String get vastuDownloadReport => 'PDF रिपोर्ट लें';

  @override
  String get vastuShareExpert => 'वास्तु विशेषज्ञ को दिखाएँ';

  @override
  String get vastuShareHelp =>
      'परामर्श के एक सत्र के लिए नक्शा और परिणाम दिखा सकते हैं।';

  @override
  String get vastuNoSession => 'पहले किसी विशेषज्ञ से परामर्श शुरू करें।';

  @override
  String get vastuSession => 'परामर्श सत्र';

  @override
  String get vastuShareConsent =>
      'इस सत्र के विशेषज्ञ को मेरा नक्शा और परिणाम दिखाने की मेरी सहमति है।';

  @override
  String get vastuShared => 'विशेषज्ञ को जानकारी भेज दी।';

  @override
  String get vastuSharedTitle => 'साझा की गई संपत्ति';

  @override
  String get vastuNothingShared =>
      'इस परामर्श के लिए कोई संपत्ति साझा नहीं की गई है।';

  @override
  String get vastuChooseSession => 'परामर्श चुनें';

  @override
  String get vastuExpertNotes => 'विशेषज्ञ की टिप्पणियाँ';

  @override
  String get vastuOutlineSaved => 'बाहरी रेखा पूरी करके सहेज ली।';

  @override
  String get vastuLeaveTitle => 'सहेजे बिना बाहर जाएँ?';

  @override
  String get vastuLeaveAsk =>
      'आपके हाल के बदलाव अभी सहेजे नहीं गए हैं। बाहर जाने पर वे मिट जाएँगे।';

  @override
  String get vastuLeaveYes => 'बाहर जाएँ';

  @override
  String get vastuReloadAsk => 'इस स्क्रीन के बिना सहेजे बदलाव मिट जाएँगे।';

  @override
  String get vastuConflictHelp =>
      'नक्शा कहीं और बदला गया है। यहाँ के आपके बदलाव सहेजे नहीं गए।';

  @override
  String get vastuShowsSaved =>
      'सभी बदलाव सहेजे नहीं गए हैं। यहाँ सहेजा हुआ नक्शा दिखाया गया है।';

  @override
  String get vastuAyadiNote =>
      'ये सूत्र पारंपरिक मान्यता हैं; मूल ग्रंथ में जाँचे नहीं गए।';

  @override
  String vastuPadaName(String side, String n) {
    return '$side ओर, क्रमांक $n';
  }

  @override
  String get vastuZone_NNE => 'उत्तर-ईशान';

  @override
  String get vastuZone_ENE => 'पूर्व-ईशान';

  @override
  String get vastuZone_ESE => 'पूर्व-आग्नेय';

  @override
  String get vastuZone_SSE => 'दक्षिण-आग्नेय';

  @override
  String get vastuZone_SSW => 'दक्षिण-नैऋत्य';

  @override
  String get vastuZone_WSW => 'पश्चिम-नैऋत्य';

  @override
  String get vastuZone_WNW => 'पश्चिम-वायव्य';

  @override
  String get vastuZone_NNW => 'उत्तर-वायव्य';

  @override
  String vastuShortPage(String n) {
    return 'पृ. $n';
  }

  @override
  String get vastuNoRuleTitle => 'जिनके बारे में कुछ नहीं कहा गया';

  @override
  String vastuNoRuleRooms(String rooms) {
    return 'इन कमरों के बारे में कोई नियम नहीं: $rooms';
  }

  @override
  String vastuSilentHere(String name) {
    return '$name: इस स्थान के बारे में कुछ नहीं कहा गया।';
  }

  @override
  String get vastuLengthShorter =>
      'लंबाई यानी बड़ी भुजा। यहाँ लंबाई चौड़ाई से कम दी गई है; जाँच लें कि दोनों माप आपस में बदल तो नहीं गए।';

  @override
  String get vastuEntranceUnclear =>
      'दरवाज़े की जगह अभी नहीं बताई जा सकती: दरवाज़े की दीवार दो दिशाओं के लगभग बीच में है, या दरवाज़ा कोने पर दर्ज है। दरवाज़े का बिंदु और दिशा फिर से जाँचें।';

  @override
  String get vastuHeightRange => 'ऊँचाई ० से ज़्यादा हो और १०००० से अधिक न हो।';

  @override
  String get vastuDistanceRange => 'दूरी ० या उससे ज़्यादा हो, पर १००००० तक।';

  @override
  String get vastuMaxRooms =>
      'एक मंज़िल पर अधिक से अधिक ४० कमरे रख सकते हैं। नया जोड़ने के लिए एक हटाएँ।';

  @override
  String get vastuMaxWater =>
      'एक मंज़िल पर अधिक से अधिक १० पानी के बिंदु रख सकते हैं। नया जोड़ने के लिए एक हटाएँ।';

  @override
  String get vastuMaxTrees =>
      'एक मंज़िल पर अधिक से अधिक ४० पेड़ रख सकते हैं। नया जोड़ने के लिए एक हटाएँ।';

  @override
  String get vastuMaxCorners =>
      'बाहरी रेखा में अधिक से अधिक ६० कोने हो सकते हैं। अब रेखा पूरी करें।';

  @override
  String get vastuOutlineCrosses =>
      'बाहरी रेखा की भुजाएँ एक-दूसरे को काटती हैं। बिना काटे फिर से बनाएँ।';

  @override
  String vastuNotAccepted(String part) {
    return 'सर्वर ने यह हिस्सा स्वीकार नहीं किया: $part। इसे बदलें; फिर नक्शा अपने आप सहेजा जाएगा।';
  }

  @override
  String get vastuPartOther => 'नक्शे की जानकारी';

  @override
  String vastuFloorNotSaved(String floor, String reason) {
    return '$floor: बदलाव सहेजे नहीं गए। $reason';
  }

  @override
  String get vastuFact_entrance_unclear => 'दरवाज़े की अस्पष्ट दिशा';

  @override
  String get myAccount => 'मेरा खाता';

  @override
  String get book_bphs => 'बृहत्पाराशरहोराशास्त्र';

  @override
  String get book_saravali => 'सारावली';

  @override
  String get book_phaladeepika => 'फलदीपिका';

  @override
  String get book_brihat_jataka => 'बृहज्जातक';

  @override
  String get book_chapter => 'अध्याय';

  @override
  String get book_verse => 'श्लोक';

  @override
  String get book_and => 'और';

  @override
  String get loading => 'लोड हो रहा है';

  @override
  String get web_notFound => 'यह पन्ना नहीं मिला।';

  @override
  String get uploadTitle => 'मेरी कुंडली समझाइए';

  @override
  String get uploadIntro =>
      'अगर आपके पास पहले से कुंडली है, तो उसकी फ़ोटो या PDF जोड़ें और आसान भाषा में विवेचन पाएँ। फ़ाइल हमारे सर्वर पर एन्क्रिप्ट करके रखी जाती है, बाहर कहीं नहीं भेजी जाती, और आप उसे कभी भी हटा सकते हैं।';

  @override
  String get uploadChoose => 'फ़ोटो या PDF चुनें (५ MB तक)';

  @override
  String get uploadWithoutFile => 'फ़ाइल जोड़े बिना राशियाँ भरें';

  @override
  String get uploadYourFile => 'आपकी फ़ाइल';

  @override
  String get uploadPage => 'पृष्ठ';

  @override
  String get uploadKnowBirth => 'जन्म विवरण पता है';

  @override
  String get uploadOnlyChart => 'सिर्फ़ कुंडली है';

  @override
  String get uploadBirthIntro =>
      'जन्म तारीख, समय और स्थान देने पर हम कुंडली की गणना खुद करके पूरा विवेचन देते हैं।';

  @override
  String get uploadPrefilled =>
      'आपकी PDF के पाठ से कुछ विवरण भर दिए गए हैं। कृपया हर एक जाँचकर पक्का करें।';

  @override
  String get uploadNoPrefill => 'फ़ाइल में देखकर नीचे विवरण भरें।';

  @override
  String get uploadHour24 => 'घंटा (०-२३)';

  @override
  String get uploadAlsoSigns =>
      'अपनी कुंडली की राशियाँ भी भरें (अंतर देखने के लिए)';

  @override
  String get uploadSignsIntro =>
      'अपनी कुंडली देखकर लग्न राशि और हर ग्रह की राशि चुनें। अंश नहीं चाहिए।';

  @override
  String get uploadSignsOnlyNote =>
      'सिर्फ़ राशियों से समय, दशा और गोचर नहीं बताए जा सकते; स्वभाव, भाव और योग बताए जा सकते हैं।';

  @override
  String get uploadAllSigns => 'लग्न और सभी नौ ग्रहों की राशि चुनें।';

  @override
  String get uploadExplain => 'विवेचन करें';

  @override
  String get uploadMake => 'मेरी कुंडली बनाएँ';

  @override
  String get uploadDiffTitle => 'आपकी कुंडली और हमारी गणना में अंतर';

  @override
  String get uploadDiffNone => 'आपकी भरी राशियाँ हमारी गणना से मेल खाती हैं।';

  @override
  String uploadDiffRow(String point, String yours, String ours) {
    return '$point: आपकी कुंडली में $yours, हमारी गणना में $ours।';
  }

  @override
  String get uploadDiffWhy =>
      'ऐसा अंतर इन कारणों से आ सकता है; इसका मतलब यह नहीं कि कोई एक कुंडली गलत है:';

  @override
  String get uploadWhyTime => 'जन्म समय में थोड़ा अंतर';

  @override
  String get uploadWhyPlace => 'जन्म स्थान अलग लिया जाना';

  @override
  String get uploadWhyDate => 'तारीख अलग होना (जैसे आधी रात के आसपास का जन्म)';

  @override
  String get uploadWhyAyanamsa => 'अलग अयनांश (हम लाहिरी अयनांश लेते हैं)';

  @override
  String get uploadContinue => 'हमारी गणना से कुंडली बनाएँ';

  @override
  String get uploadSaved => 'जोड़ी गई कुंडलियाँ';

  @override
  String get uploadFileOnly => 'सिर्फ़ फ़ाइल';

  @override
  String get uploadReadingTitle => 'आपकी कुंडली का विवेचन';

  @override
  String get uploadBadFile =>
      '५ MB तक और १० पृष्ठ तक की, बिना पासवर्ड वाली PDF, JPG, PNG या WebP फ़ाइल चुनें।';

  @override
  String get uploadLimit => 'फ़ाइलों की सीमा पूरी हो गई है। कोई पुरानी हटाएँ।';

  @override
  String get uploadNodes =>
      'राहु और केतु हमेशा आमने-सामने (सातवीं राशि में) होते हैं। अपनी कुंडली में फिर देखें।';

  @override
  String get uploadMercury =>
      'बुध सूर्य से एक राशि से अधिक दूर नहीं जाता। अपनी कुंडली में फिर देखें।';

  @override
  String get uploadVenus =>
      'शुक्र सूर्य से दो राशि से अधिक दूर नहीं जाता। अपनी कुंडली में फिर देखें।';

  @override
  String get pastHouse1 => 'अपना स्वास्थ्य या व्यक्तित्व';

  @override
  String get pastHouse4 => 'घर, संपत्ति, वाहन या माँ';

  @override
  String get pastHouse5 => 'संतान, शिक्षा या रचनात्मक काम';

  @override
  String get pastHouse5Child => 'पढ़ाई या कला';

  @override
  String get pastHouse7 => 'विवाह या साझेदारी';

  @override
  String get pastHouse7Child => 'मित्रता या साथी';

  @override
  String get pastHouse9 => 'भाग्य का साथ, पिता, उच्च शिक्षा या दूर की यात्रा';

  @override
  String get pastHouse10 => 'नौकरी, व्यवसाय या प्रतिष्ठा';

  @override
  String get pastHouse10Child => 'स्कूल की सफलता या सराहना';

  @override
  String get pastYogakaraka => 'प्रगति का अवसर';

  @override
  String get pastAtmakaraka => 'जीवन की दिशा तय करने वाला अनुभव';

  @override
  String pastQuestion(String topics) {
    return 'कुंडली के अनुसार इस समय इनमें से किसी विषय में महत्वपूर्ण घटना का संकेत है: $topics। क्या ऐसा कुछ हुआ था?';
  }

  @override
  String get pastTitle => 'बीते समय की जाँच';

  @override
  String get pastIntro =>
      'हर समय के लिए हाँ या नहीं बताएँ। याद न हो तो उत्तर न दें। उत्तर हटाने के लिए दोबारा दबाएँ।';

  @override
  String get pastYes => 'हाँ';

  @override
  String get pastNo => 'नहीं';

  @override
  String pastPeriodSpan(String start, String end, String age) {
    return '$start से $end · आयु $age';
  }

  @override
  String get pastNone => 'जाँचने के लिए अभी कोई बीता समय नहीं है।';

  @override
  String get pastNotFlagged =>
      'जन्म समय में थोड़ा अंतर होने पर भी मुख्य निष्कर्ष बदलते नहीं दिखते। आपके उत्तर सहेजे जाते हैं।';

  @override
  String get pastRankTitle => 'उत्तरों से मेल खाते संभावित जन्म समय';

  @override
  String get pastRankNote =>
      'यह केवल अनुमान है। आपका जन्म समय अपने आप नहीं बदलता। पक्का करने के लिए जन्म रिकॉर्ड देखें या ज्योतिषी से पूछें।';

  @override
  String pastNeedMore(String count) {
    return 'अधिक भरोसे के लिए कम से कम $count उत्तर दें।';
  }

  @override
  String pastCandidate(String time, String match) {
    return 'समय $time · मेल $match%';
  }

  @override
  String pastLagnas(String d1, String d9, String d10) {
    return 'लग्न $d1 · नवांश $d9 · दशमांश $d10';
  }

  @override
  String pastAvailable(String charts) {
    return 'मेल खाते समय जिन वर्ग कुंडलियों पर सहमत हैं और इसलिए पढ़ी जा सकती हैं: $charts';
  }

  @override
  String get pastAvailableNone => 'अभी किसी वर्ग कुंडली पर सहमति नहीं है।';

  @override
  String get reportDetailed => 'विस्तृत जन्मपत्रिका';

  @override
  String get reportDetailedAbout =>
      'पूरी पत्रिका: सभी वर्ग कुंडलियाँ, बल, दशा, जैमिनी और भावानुसार विवेचन, संदर्भ सहित।';

  @override
  String get reportComplete => 'संपूर्ण महापत्रिका';

  @override
  String get reportCompleteAbout =>
      'विस्तृत पत्रिका के साथ करियर, आय, विवाह, संपत्ति, आपके प्रश्न और पंद्रह वर्षों की समय-रेखा; लगभग सौ पृष्ठ।';

  @override
  String get dpContents => 'विषय सूची';

  @override
  String get dpWhatTells => 'यह पन्ना क्या बताता है';

  @override
  String get dpSeparateSystem =>
      'यह अलग पद्धति है; पिछले पाराशरी विश्लेषण से अलग पढ़ें।';

  @override
  String get dpSupports => 'पक्ष में';

  @override
  String get dpWeakens => 'विपक्ष में';

  @override
  String get dpNet => 'कुल मिलाकर';

  @override
  String get dpMet => 'सहारा';

  @override
  String get dpPartly => 'मिला-जुला';

  @override
  String get dpNotMet => 'ध्यान दें';

  @override
  String get dpGood => 'अनुकूल';

  @override
  String get dpMixed => 'मिश्रित';

  @override
  String get dpCare => 'ध्यान रखें';

  @override
  String get dpToneGood => 'बलवान';

  @override
  String get dpToneMid => 'मध्यम';

  @override
  String get dpToneLow => 'कम बल';

  @override
  String get dpRefMark => 'आवश्यक न्यूनतम';

  @override
  String get dpSource => 'संदर्भ';

  @override
  String get dpRetro => 'वक्री';

  @override
  String get dpCombust => 'अस्त';

  @override
  String get dpExalted => 'उच्च';

  @override
  String get dpDebilitated => 'नीच';

  @override
  String get dpLagnaShort => 'ल';

  @override
  String get dpChartStyle => 'कुंडली की शैली';

  @override
  String get dpNorth => 'उत्तर भारतीय';

  @override
  String get dpSouth => 'दक्षिण भारतीय';

  @override
  String get dpEast => 'पूर्वी भारतीय';

  @override
  String get dpIncludeKp => 'के.पी. भाग जोड़ें';

  @override
  String get dpIncludeLalKitab => 'लाल किताब भाग जोड़ें';

  @override
  String get dpOpenReport => 'रिपोर्ट पढ़ें';

  @override
  String get dpMore => 'विस्तार से';

  @override
  String get karmaNatureTitle => 'आपका स्वभाव, खूबियाँ और क्षमता';

  @override
  String get karmaCardWhat => 'क्या कमज़ोर है';

  @override
  String get karmaCardWatch => 'क्या ध्यान में रखें';

  @override
  String get karmaCardWhy => 'कुंडली ऐसा क्यों कहती है';

  @override
  String get karmaCardDaily => 'रोज़मर्रा के जीवन में';

  @override
  String get karmaCardReduces => 'क्या घट सकता है या देर से मिल सकता है';

  @override
  String get karmaCardActions => 'आप क्या कर सकते हैं';

  @override
  String get karmaCardPractice => 'सहायक पारंपरिक अभ्यास (वैकल्पिक)';

  @override
  String get karmaCardImproves => 'समय के साथ क्या सुधरता है';

  @override
  String get karmaCardPointer =>
      'इसका पूरा मार्गदर्शन इस रिपोर्ट में पहले दिया गया है।';

  @override
  String get karmaWhyComputed =>
      'आपकी कुंडली की ग्रह-स्थिति की गणना से यह बात सामने आती है।';

  @override
  String karmaWeakPlanet(String planet) {
    return '$planet कमज़ोर है, यानी उसके फल कम, देर से या ज़्यादा प्रयास के बाद मिलते हैं; वे रोके नहीं जाते।';
  }

  @override
  String get karmaConsolidate =>
      'चुनौती भरा: मज़बूती लाने और धीरे-धीरे बढ़ने का समय';

  @override
  String get karmaCondCurrentLevel =>
      'यह तब लागू होता है जब आप मौजूदा स्तर पर टिकें और जल्दबाज़ी में विस्तार न करें।';

  @override
  String get karmaCondOwnRules =>
      'यह तब लागू होता है जब आप अपने तय नियम और लिखित हिसाब निभाते रहें।';

  @override
  String get karmaCondRest =>
      'यह तब लागू होता है जब आप नींद, भोजन और आराम का ध्यान रखें।';

  @override
  String get karmaOffsetNote =>
      'आपकी सहनशक्ति और अनुभव इस सावधानी का काफ़ी बोझ हल्का कर सकते हैं; फिर भी सतर्कता ज़रूरी है।';

  @override
  String get karmaOffsetResilience =>
      'आपकी सँभलने की क्षमता इस सावधानी का काफ़ी बोझ हल्का कर सकती है; फिर भी सतर्कता ज़रूरी है।';

  @override
  String get karmaOffsetTrack =>
      'आपका अनुभव और अब तक का सफ़र इस सावधानी का काफ़ी बोझ हल्का कर सकते हैं; फिर भी सतर्कता ज़रूरी है।';

  @override
  String get karmaResilienceTitle => 'सँभलने की क्षमता';

  @override
  String get karmaResilienceHigh => 'अच्छी';

  @override
  String get karmaResilienceMedium => 'मध्यम';

  @override
  String get karmaResilienceLow => 'सँभालकर बढ़ाने योग्य';

  @override
  String get karmaTrackTitle => 'आपका अब तक का अनुभव';

  @override
  String get karmaTrackNotGiven =>
      'आपने अपने अनुभव की जानकारी नहीं दी है, इसलिए उसके बारे में कुछ माना नहीं गया है।';

  @override
  String karmaExperienceNote(String years) {
    return 'इस अवधि की शुरुआत तक आपके पास लगभग $years साल का अनुभव होगा।';
  }

  @override
  String get karmaNaisargikaTitle => 'वर्तमान नैसर्गिक दशा';

  @override
  String get karmaMaturityTitle => 'ग्रहों की परिपक्वता आयु';

  @override
  String get karmaMaturityNote =>
      'पारंपरिक प्रचलन, इसका बृहत्पाराशर होरा में कोई श्लोक नहीं है।';

  @override
  String get karmaTrackYears => 'इस क्षेत्र में अनुभव (साल, वैकल्पिक)';

  @override
  String get karmaTrackResults => 'अब तक के परिणाम (वैकल्पिक)';

  @override
  String get karmaTrackGood => 'अच्छे';

  @override
  String get karmaTrackMixed => 'मिले-जुले';

  @override
  String get karmaTrackPoor => 'कमज़ोर';

  @override
  String get karmaTrackSystems => 'आपके पास मौजूद व्यवस्थाएँ (वैकल्पिक)';

  @override
  String get karmaTrackSavings => 'बचत';

  @override
  String get karmaTrackRecords => 'लिखित हिसाब';

  @override
  String get karmaTrackRoutine => 'तय दिनचर्या';

  @override
  String get karmaTrackRiskLimit => 'जोखिम की सीमा';

  @override
  String get karmaTrackMentor => 'मार्गदर्शक';

  @override
  String get karmaTrackHardTimes => 'पिछला कठिन समय कैसा रहा? (वैकल्पिक)';

  @override
  String get karmaTrackStronger => 'सँभले और पहले से मज़बूत हुए';

  @override
  String get karmaTrackRecovered => 'सँभल गए';

  @override
  String get karmaTrackRecovering => 'अभी सँभल रहे हैं';

  @override
  String get karmaTrackNoneYet => 'अभी ऐसा समय नहीं आया';

  @override
  String get karmaTrackNote => 'थोड़े में बताएँ (वैकल्पिक)';

  @override
  String get planSeva => 'सेवा';

  @override
  String get planSevaPlus => 'सेवा प्लस';

  @override
  String get planFamily => 'परिवार';

  @override
  String get updateMessage => 'आपकी कुंडली के लिए नया मार्गदर्शन आया है।';

  @override
  String get preDebitNotice => 'आपकी सदस्यता की अगली राशि जल्द ली जाएगी।';

  @override
  String get renewalReminder => 'आपकी वार्षिक सदस्यता जल्द पूरी होने वाली है।';

  @override
  String get paymentReceipt => 'आपके भुगतान की रसीद तैयार है।';

  @override
  String get renewalSkipped => 'अगला नवीनीकरण छोड़ दिया गया है।';

  @override
  String get sampleEnding =>
      'आपका मुफ़्त महीना जल्द पूरा होगा। आगे जारी रखना हो तो कोई योजना चुनें।';

  @override
  String get sampleEnded =>
      'आपका मुफ़्त महीना पूरा हो गया है। आगे जारी रखना हो तो कोई योजना चुनें।';

  @override
  String get questionAnswered => 'आपके प्रश्न का उत्तर तैयार है।';

  @override
  String get memberInvite =>
      'आपको पारिवारिक योजना में शामिल होने का निमंत्रण मिला है।';

  @override
  String get dataDeletionNotice => 'आपकी जानकारी ४८ घंटे बाद हटा दी जाएगी।';

  @override
  String upd_in_preDebit(String amount, String plan, String date) {
    return '$date को $plan प्लान के लिए $amount लिए जाएँगे।';
  }

  @override
  String upd_in_renewal(String plan, String date) {
    return '$plan वार्षिक सदस्यता $date को पूरी होती है।';
  }

  @override
  String upd_in_receipt(String amount, String number) {
    return '$amount की रसीद तैयार है (क्रमांक $number)।';
  }

  @override
  String get upd_inviteWithdraw => 'मेरी सहमति वापस लें';

  @override
  String get upd_inviteWithdrawn =>
      'आपकी सहमति वापस ले ली गई है। इस कुंडली के लिए अब संदेश नहीं बनेंगे।';

  @override
  String get upd_inviteKeep =>
      'सहमति कभी भी वापस लेने के लिए यही लिंक दोबारा खोलें।';

  @override
  String get whatsappQualityLow =>
      'WhatsApp गुणवत्ता कम हो गई है; विपणन संदेश रोक दिए गए हैं।';

  @override
  String get sampleUsed =>
      'मुफ़्त महीना इस खाते में पहले ही इस्तेमाल हो चुका है।';

  @override
  String get skipInStore =>
      'यह सदस्यता Play Store या App Store से है; बदलाव वहीं से करें।';

  @override
  String get nothingToSkip => 'छोड़ने के लिए कोई अगला नवीनीकरण नहीं है।';

  @override
  String get skipRefused =>
      'भुगतान सेवा ने यह नवीनीकरण छोड़ने नहीं दिया। ज़रूरत हो तो सदस्यता रद्द करें।';

  @override
  String get noPlan => 'इसके लिए चालू प्लान चाहिए।';

  @override
  String get questionQuota => 'इस वर्ष के लिखित प्रश्न पूरे हो गए हैं।';

  @override
  String get noFamilyPlan => 'इसके लिए फ़ैमिली प्लान चाहिए।';

  @override
  String get ownProfile => 'यह आपकी अपनी कुंडली है।';

  @override
  String get ageMismatch =>
      'उम्र का चुनाव कुंडली की जन्म तारीख से मेल नहीं खाता।';

  @override
  String get parentNeeded =>
      '१८ वर्ष से कम के सदस्य के लिए अभिभावक का नाम और रिश्ता दें।';

  @override
  String get familyFull => 'फ़ैमिली प्लान में अधिकतम ४ लोग हो सकते हैं।';

  @override
  String get inviteExpired =>
      'यह निमंत्रण लिंक पुराना हो गया है। नया लिंक माँगें।';

  @override
  String get con_email_updates => 'ईमेल पर मार्गदर्शन';

  @override
  String get con_email_updates_help =>
      'आपकी कुंडली के दशा और गोचर बदलावों के संदेश ईमेल से भेजना।';

  @override
  String get con_whatsapp_updates => 'WhatsApp पर मार्गदर्शन';

  @override
  String get con_whatsapp_updates_help =>
      'आपके फ़ोन नंबर पर दशा और गोचर बदलावों के WhatsApp संदेश भेजना। कभी भी STOP लिखकर बंद करें।';

  @override
  String get upd_title => 'मेरा मार्गदर्शन';

  @override
  String get upd_plan => 'मेरा प्लान';

  @override
  String get upd_noPlan => 'अभी कोई प्लान चालू नहीं है।';

  @override
  String upd_sampleRunning(String date) {
    return 'मुफ़्त महीना $date तक चालू है। अपने आप कोई राशि नहीं ली जाएगी।';
  }

  @override
  String get upd_sampleStart => 'एक महीना मुफ़्त आज़माएँ';

  @override
  String get upd_sampleNote =>
      'भुगतान की जानकारी नहीं चाहिए। महीना पूरा होने पर हम पूछेंगे; अपने आप शुल्क नहीं लगता।';

  @override
  String upd_nextDebit(String amount, String date) {
    return 'अगली राशि $amount, $date को (GST सहित)।';
  }

  @override
  String get upd_skip => 'अगला नवीनीकरण छोड़ें';

  @override
  String get upd_skipAsk => 'अगली राशि नहीं ली जाएगी।';

  @override
  String get upd_skipDone => 'अगला नवीनीकरण छोड़ दिया जाएगा।';

  @override
  String upd_questionsLeft(String used, String quota) {
    return 'लिखित प्रश्न: $quota में से $used इस्तेमाल हुए।';
  }

  @override
  String get upd_settings => 'मार्गदर्शन सेटिंग्स';

  @override
  String get upd_family => 'परिवार के सदस्य';

  @override
  String get upd_questions => 'लिखित प्रश्न';

  @override
  String get upd_notice => 'आपकी जानकारी के बारे में सूचना';

  @override
  String get upd_messages => 'संदेश';

  @override
  String get upd_noMessages => 'अभी कोई संदेश नहीं है।';

  @override
  String upd_source(String source) {
    return 'आधार: $source';
  }

  @override
  String get upd_topics => 'विषय';

  @override
  String get upd_channels => 'संदेश कहाँ भेजें';

  @override
  String get upd_ch_app => 'ऐप';

  @override
  String get upd_ch_email => 'ईमेल';

  @override
  String get upd_ch_whatsapp => 'WhatsApp';

  @override
  String get upd_t_career => 'नौकरी और करियर';

  @override
  String get upd_t_business => 'व्यापार और कारोबार';

  @override
  String get upd_t_money => 'धन';

  @override
  String get upd_t_family => 'परिवार';

  @override
  String get upd_t_health_routine => 'सेहत की दिनचर्या';

  @override
  String get upd_t_education => 'शिक्षा';

  @override
  String get upd_t_property => 'संपत्ति';

  @override
  String get upd_maxPerMonth => 'महीने में अधिकतम संदेश';

  @override
  String get upd_mercury => 'बुध वक्री-मार्गी सूचना';

  @override
  String get upd_pause => '३० दिन रोकें';

  @override
  String upd_pausedUntil(String date) {
    return '$date तक संदेश रुके हैं।';
  }

  @override
  String get upd_resume => 'फिर चालू करें';

  @override
  String get upd_deleteData => 'सदस्यता खत्म होने पर मेरा डेटा हटाएँ';

  @override
  String get upd_deleteAsk =>
      '४८ घंटे की सूचना के बाद आपका डेटा हटा दिया जाएगा।';

  @override
  String upd_deleteOn(String date) {
    return 'आपका डेटा $date को हटाया जाएगा।';
  }

  @override
  String get upd_keepMine => 'हटाना रद्द करें';

  @override
  String get upd_memberAdd => 'इस सदस्य के लिए मार्गदर्शन चालू करें';

  @override
  String get upd_memberPermission =>
      'इस व्यक्ति की जानकारी इस्तेमाल करने की अनुमति मेरे पास है।';

  @override
  String get upd_memberMinor => 'सदस्य १८ वर्ष से कम उम्र का है';

  @override
  String get upd_memberContact => 'सदस्य का ईमेल या फ़ोन';

  @override
  String get upd_parentName => 'अभिभावक का नाम';

  @override
  String get upd_parentRelation => 'सदस्य से रिश्ता';

  @override
  String get upd_parentNote =>
      'अभिभावक के रूप में मैं इस बच्चे के लिए सहमति देता/देती हूँ।';

  @override
  String get upd_memberInvited => 'निमंत्रण भेजा; सदस्य की सहमति बाकी है।';

  @override
  String get upd_memberActive => 'मार्गदर्शन चालू है।';

  @override
  String get upd_memberDeclined => 'सदस्य ने मना किया।';

  @override
  String get upd_memberWithdrawn => 'सहमति वापस ली गई।';

  @override
  String get upd_noMembers => 'पहले परिवार के व्यक्ति की कुंडली सहेजें।';

  @override
  String get upd_inviteSent =>
      'निमंत्रण सदस्य के ईमेल या फ़ोन पर भेज दिया गया है।';

  @override
  String upd_inviteBy(String inviter, String about) {
    return '$inviter ने $about की कुंडली के लिए आपको आमंत्रित किया है।';
  }

  @override
  String get upd_sendCode => 'मुझे कोड भेजें';

  @override
  String get upd_codeSent => 'कोड भेज दिया गया है।';

  @override
  String get upd_inviteCode => '6 अंकों का कोड';

  @override
  String get upd_inviteTitle => 'पारिवारिक निमंत्रण';

  @override
  String upd_inviteAgree(String inviter) {
    return 'मेरी कुंडली पर आधारित संदेश बनकर $inviter को भेजे जाएँ, इसकी मैं सहमति देता/देती हूँ।';
  }

  @override
  String get upd_inviteDone => 'धन्यवाद। आपकी सहमति दर्ज हो गई।';

  @override
  String get upd_ask => 'प्रश्न पूछें';

  @override
  String get upd_askHint => 'आपका प्रश्न';

  @override
  String get upd_answerEngine => 'सिस्टम द्वारा लिखा उत्तर';

  @override
  String get upd_answerAstrologer => 'ज्योतिषी द्वारा जाँचा उत्तर';

  @override
  String get upd_answerWaiting => 'उत्तर जाँच में है।';

  @override
  String get upd_answerFailed => 'उत्तर नहीं दिया जा सका।';

  @override
  String get upd_gst => 'दिखाई गई कीमत में GST शामिल है।';

  @override
  String get upd_planSeva_about => 'ऐप और ईमेल पर मार्गदर्शन, मासिक सारांश।';

  @override
  String get upd_planSevaPlus_about =>
      'सेवा के साथ WhatsApp, जन्मदिन वर्षफल, साल में ६ लिखित प्रश्न और मुहूर्त।';

  @override
  String get upd_planFamily_about => 'एक ही खाते में ४ लोगों तक सेवा प्लस।';

  @override
  String get contactNeeded => 'सदस्य का ईमेल पता या फ़ोन नंबर दें।';

  @override
  String get ownContact => 'यह आपका ही ईमेल या फ़ोन है; सदस्य का अपना दें।';

  @override
  String get contactUnreachable => 'इस पते पर अभी संदेश नहीं भेजा जा सका।';

  @override
  String get codeNeeded => 'आपको भेजा गया कोड भरें।';

  @override
  String get cpTitle => 'अधिक जानकारी (वैकल्पिक)';

  @override
  String get cpHelp =>
      'दी गई जानकारी प्रोफ़ाइल में सहेजी जाती है और महापत्रिका आपकी स्थिति के अनुसार लिखी जाती है।';

  @override
  String get cpBadValue => 'यह मान जाँचें';

  @override
  String get cpNotGiven => 'नहीं दिया';

  @override
  String get cpFix => 'अधिक जानकारी में दिखाई गई प्रविष्टियाँ ठीक करें।';

  @override
  String get cpWork => 'शिक्षा और काम';

  @override
  String get cpEducation => 'शिक्षा';

  @override
  String get cpProfession => 'पेशा';

  @override
  String get cpExperience => 'अनुभव (साल)';

  @override
  String get cpRole => 'वर्तमान पद';

  @override
  String get cpEmployer => 'नौकरी, व्यवसाय या दोनों?';

  @override
  String get cpEmployer_job => 'नौकरी';

  @override
  String get cpEmployer_business => 'व्यवसाय';

  @override
  String get cpEmployer_both => 'दोनों';

  @override
  String get cpFamilyBusiness => 'पारिवारिक व्यवसाय (यदि हो)';

  @override
  String get cpBusinessKind => 'व्यवसाय का प्रकार';

  @override
  String get cpBusinessRunBy => 'उसे कौन चलाता है?';

  @override
  String get cpBusinessWish => 'उसमें आपकी इच्छा';

  @override
  String get cpWish_join => 'उससे जुड़ना';

  @override
  String get cpWish_expand => 'उसे बढ़ाना';

  @override
  String get cpWish_no => 'नहीं जुड़ना';

  @override
  String get cpResidence => 'निवास';

  @override
  String get cpCountry => 'निवास का देश';

  @override
  String get cpAbroad => 'विदेश में रहना';

  @override
  String get cpAbroad_living => 'विदेश में रहते हैं';

  @override
  String get cpAbroad_planning => 'जाने की योजना है';

  @override
  String get cpAbroad_no => 'कोई योजना नहीं';

  @override
  String get cpMarital => 'वैवाहिक स्थिति और परिवार';

  @override
  String get cpMarital_single => 'अविवाहित';

  @override
  String get cpMarital_married => 'विवाहित';

  @override
  String get cpMarital_separated => 'अलग रह रहे';

  @override
  String get cpMarital_widowed => 'विधवा / विधुर';

  @override
  String get cpSpouseProfession => 'जीवनसाथी का पेशा';

  @override
  String get cpChildren => 'संतान की संख्या';

  @override
  String get cpChildYears => 'संतान के जन्म वर्ष (अल्पविराम से अलग)';

  @override
  String get cpTrading => 'ट्रेडिंग या निवेश का अनुभव';

  @override
  String get cpTrading_none => 'नहीं';

  @override
  String get cpTrading_learning => 'सीख रहे हैं';

  @override
  String get cpTrading_practising => 'अभ्यास कर रहे हैं';

  @override
  String get cpTrading_active => 'सक्रिय';

  @override
  String get cpTradingYears => 'ट्रेडिंग अनुभव (साल)';

  @override
  String get cpEvents => 'जीवन की पिछली घटनाएँ (अधिकतम ५)';

  @override
  String get cpEventsHelp =>
      'महीना और साल दें; काल-गणना की विधि इन घटनाओं पर जाँची जाती है।';

  @override
  String get cpAddEvent => 'घटना जोड़ें';

  @override
  String get cpBadEvent => 'हर घटना का महीना और साल दें, या पंक्ति हटाएँ।';

  @override
  String get cpEvent_first_job => 'पहली नौकरी';

  @override
  String get cpEvent_job_change => 'नौकरी बदलना';

  @override
  String get cpEvent_marriage => 'विवाह';

  @override
  String get cpEvent_move_abroad => 'विदेश जाना';

  @override
  String get cpEvent_child_birth => 'संतान का जन्म';

  @override
  String get cpEvent_business_start => 'व्यवसाय की शुरुआत';

  @override
  String get cpEvent_property => 'संपत्ति खरीद';

  @override
  String get cpQuestions => 'महापत्रिका के लिए आपके प्रश्न (अधिकतम ५)';

  @override
  String get cpCompare => 'दूसरी रिपोर्ट से तुलना';

  @override
  String get cpCompareHelp =>
      'कहीं और से मिले मान दें; मिलान और अंतर का कारण रिपोर्ट में दिखाया जाता है।';

  @override
  String get cpLagnaSign => 'लग्न राशि';

  @override
  String get cpLagnaDegree => 'लग्न अंश (० से ३० के भीतर)';

  @override
  String get cpNakshatra => 'चंद्र नक्षत्र';

  @override
  String get cpBalanceLord => 'जन्म के समय की महादशा';

  @override
  String get cpNeedLord => 'शेष दशा के लिए ग्रह चुनें।';

  @override
  String get cpYears => 'वर्ष';

  @override
  String get cpMonths => 'महीने';

  @override
  String get cpDays => 'दिन';

  @override
  String get creditBuysRealtime =>
      'यह राशि केवल सीधे परामर्श में लगती है; इससे रिपोर्ट या सदस्यता नहीं खरीदी जा सकती।';

  @override
  String get creditBuysWeb =>
      'यह राशि सीधे परामर्श में, और रिपोर्ट जैसी डिजिटल चीज़ों के लिए केवल वेबसाइट पर लगती है।';

  @override
  String get creditBuysPlay =>
      'यह राशि सीधे परामर्श में, और रिपोर्ट जैसी डिजिटल चीज़ों के लिए एंड्रॉइड व वेबसाइट पर लगती है; आईफ़ोन पर नहीं।';

  @override
  String get sharePdf =>
      'साझा करने के लिए संक्षिप्त प्रति (स्वास्थ्य, विवाह, संतान और आपके प्रश्न छोड़कर)';

  @override
  String get comingLater => 'जल्द आ रहा है';

  @override
  String choosePlanPeriod(String days) {
    return 'चुनें: हर $days दिन';
  }

  @override
  String renewsAt(String days, String amount) {
    return 'रद्द करने तक हर $days दिन पर $amount में नवीनीकरण होता है।';
  }

  @override
  String renewsRegular(String days, String amount) {
    return 'रद्द करने तक हर $days दिन पर नवीनीकरण होता है। इस प्लान की सामान्य कीमत $amount है।';
  }

  @override
  String get seePlans => 'प्लान देखें';

  @override
  String get seeReports => 'रिपोर्ट देखें';

  @override
  String get walletUse =>
      'वॉलेट की राशि चैट, कॉल और वीडियो परामर्श में लगती है। इससे और क्या खरीदा जा सकता है, यह भुगतान से पहले कीमत के विवरण में दिखता है।';

  @override
  String walletNeeded(String amount) {
    return 'आगे बढ़ने के लिए कम से कम $amount जोड़ें।';
  }

  @override
  String walletAddItem(String amount) {
    return 'वॉलेट में $amount जोड़ें';
  }

  @override
  String get walletHistory => 'वॉलेट का लेन-देन';

  @override
  String get walletNoHistory => 'वॉलेट में अभी कोई लेन-देन नहीं है।';

  @override
  String get txnRecharge => 'राशि जोड़ी गई';

  @override
  String get txnSpend => 'खर्च';

  @override
  String get txnHold => 'परामर्श के लिए अलग रखी गई';

  @override
  String get txnRelease => 'परामर्श के बाद वापस आई';

  @override
  String get txnRefund => 'रिफ़ंड';

  @override
  String get txnTakenBack => 'वापस ली गई';

  @override
  String get txnSentForRefund => 'रिफ़ंड के लिए भेजी गई';

  @override
  String get txnAdjustment => 'समायोजन';

  @override
  String get shareInvoice => 'चालान साझा करें';

  @override
  String get copied => 'कॉपी हो गया';

  @override
  String get shareCode => 'कोड साझा करें';

  @override
  String shareCodeText(String code) {
    return 'मेरा रेफ़रल कोड: $code';
  }

  @override
  String get clearFilters => 'सब हटाएँ';

  @override
  String get notOnlineNow => 'अभी तुरंत परामर्श के लिए उपलब्ध नहीं हैं।';

  @override
  String walletDeducts(String amount) {
    return 'हर मिनट $amount आपके वॉलेट से कटते हैं।';
  }

  @override
  String get topUpContinue => 'राशि जोड़कर आगे बढ़ें';

  @override
  String get consentNeededHint =>
      'कुंडली साझा करने के लिए ऊपर की सहमति पर निशान लगाएँ।';

  @override
  String get findAstrologer => 'ज्योतिषी खोजें';

  @override
  String get viewAstrologer => 'ज्योतिषी की प्रोफ़ाइल देखें';

  @override
  String get noOrders => 'आपने अभी कोई ऑर्डर नहीं दिया है।';

  @override
  String get goToShop => 'दुकान पर जाएँ';

  @override
  String get liveEmpty => 'अभी कोई लाइव सत्र तय नहीं है।';

  @override
  String get upd_addKundli => 'कुंडली जोड़ें';

  @override
  String get upd_noQuestions =>
      'आपके खाते में अभी लिखित प्रश्न नहीं हैं। कुछ प्लान में ये मिलते हैं।';

  @override
  String get matchingAdults =>
      'गुण मिलान और विवाह का मुहूर्त केवल १८ वर्ष पूरे कर चुके लोगों के लिए देखा जाता है। जन्मतिथि जाँच लें।';

  @override
  String get p17Ai => 'AI';

  @override
  String get p17NotOpen => 'यह सेवा अभी शुरू नहीं हुई है।';

  @override
  String get p17None => 'अभी कुछ नहीं है।';

  @override
  String get p17Any => 'कोई भी';

  @override
  String get p17Save => 'सहेजें';

  @override
  String get p17Saved => 'सहेज लिया गया।';

  @override
  String get p17Edit => 'बदलें';

  @override
  String get p17Back => 'पिछले चरण पर जाएँ';

  @override
  String get p17Continue => 'आगे बढ़ें';

  @override
  String get p17SaveContinue => 'सहेजकर आगे बढ़ें';

  @override
  String get p17FillRequired => 'कृपया सभी ज़रूरी जानकारी भरें।';

  @override
  String get p17BadTime =>
      'समय घंटा:मिनट में लिखें, और शुरू का समय अंत से पहले हो।';

  @override
  String get p17JoinTitle => 'सेवा साझेदार के रूप में जुड़ें';

  @override
  String get p17JoinIntro =>
      'आप ज्योतिषी, पुरोहित या दोनों के रूप में जुड़ सकते हैं। हर चरण सहेजा जाता है, इसलिए आप रुककर बाद में आगे बढ़ सकते हैं।';

  @override
  String get p17Role_astrologer => 'ज्योतिषी';

  @override
  String get p17Role_purohit => 'पुरोहित';

  @override
  String get p17Both => 'दोनों';

  @override
  String p17Step(String n, String total) {
    return 'चरण $n / $total';
  }

  @override
  String get p17Step_roles => 'भूमिका';

  @override
  String get p17Step_identity => 'आपकी पहचान';

  @override
  String get p17Step_documents => 'बैंक, पैन और अनुबंध';

  @override
  String get p17Step_purohit => 'पुरोहित विवरण';

  @override
  String get p17Step_rites => 'अनुष्ठान और दक्षिणा';

  @override
  String get p17Step_references => 'संदर्भ देने वाले लोग';

  @override
  String get p17Step_temple => 'मंदिर अधिकार पत्र';

  @override
  String get p17Step_areas => 'सेवा क्षेत्र';

  @override
  String get p17Step_hours => 'उपलब्ध समय';

  @override
  String get p17Step_astrologer => 'ज्योतिषी विवरण';

  @override
  String get p17Step_done => 'आवेदन की स्थिति';

  @override
  String get p17DisplayName => 'लोगों को दिखने वाला नाम';

  @override
  String get p17Languages => 'आप किन भाषाओं में सेवा देते हैं?';

  @override
  String get p17Experience => 'अनुभव (वर्ष)';

  @override
  String get p17PhotoLink => 'फ़ोटो का लिंक (वैकल्पिक, https)';

  @override
  String p17Bio(String lang) {
    return 'आपके बारे में ($lang)';
  }

  @override
  String get p17PublicListing => 'सार्वजनिक सूची में मेरा नाम दिखाएँ';

  @override
  String get p17PublicListingHelp =>
      'सहमति के बिना आपका नाम वेबसाइट के ज़िला पन्नों पर नहीं आता।';

  @override
  String get p17ReferredBy => 'किसी का रेफ़रल कोड (वैकल्पिक)';

  @override
  String p17ReferralCode(String code) {
    return 'आपका रेफ़रल कोड: $code';
  }

  @override
  String get p17DocumentsHelp =>
      'भुगतान के लिए बैंक खाता या UPI और पैन चाहिए। यह जानकारी सुरक्षित रखी जाती है और दोबारा नहीं दिखाई जाती।';

  @override
  String get p17AccountName => 'खाताधारक का नाम';

  @override
  String get p17AccountNumber => 'खाता संख्या';

  @override
  String get p17Ifsc => 'IFSC कोड';

  @override
  String get p17Upi => 'UPI आईडी';

  @override
  String get p17Pan => 'पैन';

  @override
  String get p17BankSaved =>
      'बैंक विवरण पहले से सहेजे हैं। बदलना हो तभी दोबारा भरें।';

  @override
  String get p17PanSaved => 'पैन पहले से सहेजा है।';

  @override
  String get p17AgreementSummary =>
      'अनुबंध के अनुसार: कमीशन पहले से दिखाया जाता है, दरें प्रकाशित रहती हैं, उपाय बेचने का दबाव नहीं होता, और ग्राहकों से ऐप के बाहर पैसे नहीं लिए जाते।';

  @override
  String get p17Agree => 'मैंने अनुबंध पढ़ा है और मुझे स्वीकार है।';

  @override
  String get p17Agreed => 'आपने मौजूदा अनुबंध स्वीकार कर लिया है।';

  @override
  String get p17AgreeNeeded => 'आगे बढ़ने के लिए अनुबंध स्वीकार करें।';

  @override
  String p17AgreementVersion(String version) {
    return 'अनुबंध संस्करण $version स्वीकार किया गया है।';
  }

  @override
  String get p17Traditions => 'शाखा / संप्रदाय';

  @override
  String get p17Tradition_rigvedi => 'ऋग्वेदी';

  @override
  String get p17Tradition_yajurvedi => 'यजुर्वेदी';

  @override
  String get p17Tradition_samavedi => 'सामवेदी';

  @override
  String get p17Tradition_atharvavedi => 'अथर्ववेदी';

  @override
  String get p17Tradition_other => 'अन्य';

  @override
  String get p17BasePlace => 'आपका गाँव या शहर';

  @override
  String get p17Radius => 'घर आने की अधिकतम दूरी (किमी; ० मतलब घर नहीं आते)';

  @override
  String get p17OnlineSankalp => 'ऑनलाइन संकल्प करता हूँ';

  @override
  String get p17Accepting => 'अभी नई बुकिंग लेता हूँ';

  @override
  String get p17RitesHelp =>
      'आप जो अनुष्ठान करते हैं उन्हें चुनें। हर अनुष्ठान की दक्षिणा दी गई सीमा में रखें।';

  @override
  String get p17ChooseRite => 'कम से कम एक अनुष्ठान चुनें।';

  @override
  String p17DakshinaRange(String min, String max) {
    return 'दक्षिणा की सीमा: $min से $max';
  }

  @override
  String get p17Dakshina => 'दक्षिणा (₹)';

  @override
  String get p17Samagri => 'सामग्री';

  @override
  String get p17SamagriIncluded => 'सामग्री दक्षिणा में शामिल';

  @override
  String get p17Travel => 'यात्रा खर्च';

  @override
  String get p17Temple => 'मंदिर';

  @override
  String get p17NoTemple => 'कोई मंदिर नहीं';

  @override
  String get p17TempleHelp =>
      'यदि कोई अनुष्ठान किसी नामित मंदिर में होता है, तो न्यास का लिखित अधिकार पत्र जोड़ें। जाँच होने तक मंदिर का नाम नहीं दिखाया जाता। ऐसा न हो तो आगे बढ़ें।';

  @override
  String get p17TempleName => 'मंदिर का नाम';

  @override
  String get p17UploadLetter => 'अधिकार पत्र जोड़ें';

  @override
  String get p17Temple_pending => 'जाँच बाकी';

  @override
  String get p17Temple_verified => 'जाँच हो गई';

  @override
  String get p17Temple_rejected => 'स्वीकार नहीं';

  @override
  String get p17ReferencesHelp =>
      'मंदिर न्यासी, गुरु या नियमित यजमान जैसे लोगों का नाम दें। हमारे कर्मचारी उन्हें फ़ोन करेंगे।';

  @override
  String p17Reference(String n) {
    return 'व्यक्ति $n';
  }

  @override
  String get p17ReferenceRelation => 'उनका आपसे संबंध';

  @override
  String get p17Phone => 'फ़ोन नंबर';

  @override
  String get p17AreasHelp =>
      'जिन ज़िलों या तहसीलों में आप सेवा देते हैं उन्हें जोड़ें।';

  @override
  String get p17AreaSearch => 'गाँव या शहर खोजें';

  @override
  String p17AreaChosen(String district, String state) {
    return 'ज़िला: $district, $state';
  }

  @override
  String get p17Taluka => 'तहसील (वैकल्पिक)';

  @override
  String get p17AddArea => 'क्षेत्र जोड़ें';

  @override
  String get p17HoursHelp =>
      'हर दिन का समय (भारतीय समय) लिखें। खाली छोड़े दिन आप उपलब्ध नहीं माने जाएँगे।';

  @override
  String get p17From => 'से';

  @override
  String get p17To => 'तक';

  @override
  String get p17BlockedDates => 'छुट्टी की तारीखें';

  @override
  String get p17AddDate => 'तारीख जोड़ें';

  @override
  String get p17AstrologerHelp =>
      'पहले ज्योतिषी आवेदन, परीक्षा और दरें पूरी करें। आवेदन के बाद यहाँ सहेजें।';

  @override
  String get p17AstrologerApply => 'ज्योतिषी आवेदन खोलें';

  @override
  String get p17IntroOptIn => 'नए ग्राहकों को परिचय सत्र दें';

  @override
  String get p17IntroOptInHelp =>
      'परिचय सत्र के मिनटों का आपको मानदेय नहीं मिलता; प्लेटफ़ॉर्म भी कुछ नहीं देता।';

  @override
  String get p17InPersonFee => 'प्रत्यक्ष भेंट का शुल्क (₹, वैकल्पिक)';

  @override
  String get p17InPersonFeeHelp =>
      'खाली छोड़ने पर प्रत्यक्ष भेंट नहीं दी जाती।';

  @override
  String get p17OfficeAddress => 'भेंट का पता';

  @override
  String get p17OfficeAddressHelp =>
      'पता बुकिंग का भुगतान होने के बाद ही ग्राहक को दिखता है।';

  @override
  String get p17SaveInPerson => 'भेंट की जानकारी सहेजें';

  @override
  String get p17ApplicationSent =>
      'आपका आवेदन हमारे पास है। जाँच होने पर हर भूमिका की स्थिति यहाँ बदलेगी।';

  @override
  String get p17RoleStatus_applied => 'आवेदन किया है';

  @override
  String get p17RoleStatus_test => 'परीक्षा बाकी';

  @override
  String get p17RoleStatus_checks => 'जाँच जारी';

  @override
  String get p17RoleStatus_interview => 'साक्षात्कार';

  @override
  String get p17RoleStatus_approved => 'स्वीकृत';

  @override
  String get p17RoleStatus_rejected => 'स्वीकृत नहीं';

  @override
  String get p17RoleStatus_suspended => 'अस्थायी रूप से रोका गया';

  @override
  String get p17Dashboard => 'साझेदार डैशबोर्ड';

  @override
  String get p17EditApplication => 'आवेदन और विवरण बदलें';

  @override
  String get p17CommissionTitle => 'कमीशन';

  @override
  String get p17Commission => 'कमीशन';

  @override
  String get p17Kind_session => 'चैट / कॉल सत्र';

  @override
  String get p17Kind_appointment => 'अपॉइंटमेंट';

  @override
  String get p17Kind_in_person => 'प्रत्यक्ष भेंट';

  @override
  String get p17Kind_rite => 'पूजा और अनुष्ठान';

  @override
  String get p17PujaBookings => 'पूजा और भेंट की बुकिंग';

  @override
  String get p17Calendar => 'कैलेंडर';

  @override
  String get p17Earnings => 'कमाई और भुगतान';

  @override
  String get p17Outstanding => 'बकाया राशि';

  @override
  String get p17Paid => 'दी गई राशि';

  @override
  String get p17Documents => 'दस्तावेज़ और अनुबंध';

  @override
  String get p17Kyc => 'पहचान सत्यापन';

  @override
  String get p17Kyc_none => 'अभी शुरू नहीं';

  @override
  String get p17Kyc_pending => 'बाकी';

  @override
  String get p17Kyc_verified => 'पूरा';

  @override
  String get p17Nearby => 'आपके इलाके के ज्योतिषी और पुरोहित';

  @override
  String get p17NearbyTab => 'पास में';

  @override
  String get p17RoleFilter => 'भूमिका';

  @override
  String get p17Rite => 'अनुष्ठान';

  @override
  String p17UpTo(String price) {
    return '$price तक';
  }

  @override
  String get p17Day => 'उपलब्ध दिन';

  @override
  String get p17SortDistance => 'दूरी: पास वाले पहले';

  @override
  String get p17ComingSoon =>
      'इस इलाके में सेवा जल्द शुरू होगी। यदि आप सेवा साझेदार हैं तो जुड़ें।';

  @override
  String p17Km(String km) {
    return '$km किमी';
  }

  @override
  String p17PriceFrom(String price) {
    return '$price से';
  }

  @override
  String get p17Badge_kyc => 'पहचान जाँची गई';

  @override
  String get p17Badge_references => 'संदर्भ जाँचे गए';

  @override
  String get p17Badge_test => 'परीक्षा उत्तीर्ण';

  @override
  String p17IntroOffer(String price, String minutes) {
    return 'परिचय सत्र: $price, $minutes मिनट तक';
  }

  @override
  String p17IntroLeft(String count) {
    return 'आपके बचे परिचय सत्र: $count';
  }

  @override
  String get p17StartIntro => 'परिचय सत्र शुरू करें';

  @override
  String p17AtTemple(String name) {
    return 'मंदिर: $name';
  }

  @override
  String get p17Connect => 'संपर्क और बुकिंग';

  @override
  String get p17ContactAfterBooking =>
      'फ़ोन और पता बुकिंग पक्की होने के बाद ही, ज़रूरत भर दिखाए जाते हैं।';

  @override
  String p17InPerson(String price) {
    return 'प्रत्यक्ष भेंट बुक करें ($price)';
  }

  @override
  String get p17InPersonTitle => 'प्रत्यक्ष भेंट';

  @override
  String p17BookRite(String name) {
    return '$name बुक करें';
  }

  @override
  String get p17BookPuja => 'पूजा या अनुष्ठान बुक करें';

  @override
  String get p17MyBookings => 'मेरी बुकिंग';

  @override
  String get p17NoBookings => 'अभी कोई बुकिंग नहीं है।';

  @override
  String get p17Booking => 'बुकिंग';

  @override
  String get p17FamilyBrings => 'परिवार द्वारा लाई जाने वाली सामग्री';

  @override
  String get p17PurohitBrings => 'पुरोहित लाएँगे';

  @override
  String get p17Mode_home => 'घर पर';

  @override
  String get p17Mode_temple => 'मंदिर में';

  @override
  String get p17Mode_online => 'ऑनलाइन संकल्प';

  @override
  String get p17MuhurtaPlace => 'मुहूर्त के लिए स्थान';

  @override
  String get p17SuggestDates => 'शुभ तारीखें सुझाएँ';

  @override
  String get p17ChooseDate => 'तारीख चुनें';

  @override
  String get p17TimeIndia => 'समय (भारतीय समय)';

  @override
  String get p17Nri => 'मैं भारत के बाहर से बुक कर रहा हूँ';

  @override
  String get p17PayerZone => 'आपका समय क्षेत्र';

  @override
  String get p17FindPurohit => 'पुरोहित खोजें';

  @override
  String get p17NoPurohit =>
      'इस तारीख और इलाके में कोई पुरोहित उपलब्ध नहीं है। दूसरी तारीख देखें।';

  @override
  String get p17AddressLine => 'पता';

  @override
  String get p17AddressLine2 => 'इलाका (वैकल्पिक)';

  @override
  String get p17City => 'शहर या गाँव';

  @override
  String get p17Pincode => 'पिन कोड';

  @override
  String get p17SankalpNames => 'संकल्प के लिए परिवार के नाम';

  @override
  String get p17Gotra => 'गोत्र';

  @override
  String get p17PlatformFee => 'प्लेटफ़ॉर्म सेवा शुल्क';

  @override
  String get p17FeeTax => 'सेवा शुल्क पर GST';

  @override
  String get p17ConsultFee => 'परामर्श शुल्क';

  @override
  String get p17AddressAfterPay => 'भेंट का पता भुगतान के बाद दिखेगा।';

  @override
  String get p17TermsTitle => 'रद्द करना और धनवापसी';

  @override
  String p17TermsAccept(String hours) {
    return 'पुरोहित $hours घंटे में बुकिंग स्वीकार करेंगे; नहीं तो किसी और को भेजी जाएगी या पैसे लौटाए जाएँगे।';
  }

  @override
  String get p17TermsFreeCancel => 'रद्द करने पर पूरी राशि लौटाई जाती है।';

  @override
  String p17TermsCancel(String hours, String percent) {
    return 'अनुष्ठान से $hours घंटे पहले तक रद्द करना निःशुल्क है; उसके बाद $percent% शुल्क कटता है। प्लेटफ़ॉर्म रद्द करे तो उतनी राशि वह देता है।';
  }

  @override
  String p17TermsProof(String hours) {
    return 'ऑनलाइन और विदेश की बुकिंग के लिए $hours घंटे में फ़ोटो या वीडियो प्रमाण दिया जाता है।';
  }

  @override
  String get p17TermsRefund =>
      'अनुष्ठान न हो या प्रमाण न मिले तो पूरी राशि लौटाई जाती है।';

  @override
  String get p17Status_awaiting_payment => 'भुगतान बाकी';

  @override
  String get p17Status_offered => 'स्वीकृति की प्रतीक्षा';

  @override
  String get p17Status_accepted => 'स्वीकार हो गई';

  @override
  String get p17Status_done => 'अनुष्ठान पूरा बताया गया';

  @override
  String get p17Status_completed => 'पूरी';

  @override
  String get p17Status_cancelled => 'रद्द';

  @override
  String get p17Status_refunded => 'राशि लौटाई गई';

  @override
  String get p17Status_disputed => 'शिकायत की जाँच जारी';

  @override
  String get p17FamilyTime => 'परिवार का समय';

  @override
  String get p17PayerTime => 'आपका समय';

  @override
  String get p17When => 'समय';

  @override
  String get p17Place => 'स्थान';

  @override
  String get p17YourShare => 'आपका हिस्सा';

  @override
  String get p17AcceptBy => 'स्वीकार करने की अंतिम घड़ी';

  @override
  String get p17Contact => 'संपर्क';

  @override
  String get p17Proof => 'पूर्णता का प्रमाण';

  @override
  String p17ProofDue(String time) {
    return 'प्रमाण $time तक अपलोड करना है।';
  }

  @override
  String get p17ViewProof => 'प्रमाण देखें';

  @override
  String get p17Video => 'वीडियो अपलोड हो गया है।';

  @override
  String get p17UploadProof => 'फ़ोटो या वीडियो अपलोड करें';

  @override
  String get p17MarkDone => 'अनुष्ठान पूरा हुआ';

  @override
  String get p17ConfirmAsk => 'क्या अनुष्ठान हुआ?';

  @override
  String get p17ConfirmYes => 'हाँ, हुआ';

  @override
  String get p17ConfirmNo => 'नहीं, शिकायत है';

  @override
  String get p17CancelBooking => 'बुकिंग रद्द करें';

  @override
  String get p17CancelAsk => 'क्या यह बुकिंग रद्द करनी है?';

  @override
  String p17CancelRefund(String amount) {
    return 'लौटाई जाने वाली राशि: $amount।';
  }

  @override
  String get p17Rate => 'रेटिंग दें';

  @override
  String get p17SendRating => 'रेटिंग भेजें';

  @override
  String get p17Ancestors => 'पूर्वजों की तिथियाँ';

  @override
  String get p17AncestorsHelp =>
      'दिवंगत परिजनों की जानकारी जोड़ें। श्राद्ध तिथि से ७ दिन और १ दिन पहले याद दिलाया जाएगा।';

  @override
  String get p17AddAncestor => 'पूर्वज जोड़ें';

  @override
  String get p17RemoveAncestor => 'क्या यह प्रविष्टि हटानी है?';

  @override
  String get p17Relation => 'संबंध';

  @override
  String get p17ObservingCity => 'किस शहर में मनाया जाता है';

  @override
  String get p17MonthSystem => 'महीना पद्धति';

  @override
  String get p17Amanta => 'अमांत';

  @override
  String get p17Purnimanta => 'पूर्णिमांत';

  @override
  String get p17KnowDeath => 'निधन की तारीख पता है';

  @override
  String get p17KnowTithi => 'तिथि पता है';

  @override
  String get p17KnowNothing => 'तिथि पता नहीं';

  @override
  String get p17DeathDate => 'निधन की तारीख';

  @override
  String get p17DeathTime => 'निधन का समय (वैकल्पिक)';

  @override
  String get p17DeathPlace => 'निधन का स्थान';

  @override
  String get p17PakshaLabel => 'पक्ष';

  @override
  String get p17TithiLabel => 'तिथि';

  @override
  String get p17MonthLabel => 'चंद्र मास';

  @override
  String get p17Paksha_shukla => 'शुक्ल पक्ष';

  @override
  String get p17Paksha_krishna => 'कृष्ण पक्ष';

  @override
  String get p17Purnima => 'पूर्णिमा';

  @override
  String get p17Amavasya => 'अमावस्या';

  @override
  String get p17Tithi_1 => 'प्रतिपदा';

  @override
  String get p17Tithi_2 => 'द्वितीया';

  @override
  String get p17Tithi_3 => 'तृतीया';

  @override
  String get p17Tithi_4 => 'चतुर्थी';

  @override
  String get p17Tithi_5 => 'पंचमी';

  @override
  String get p17Tithi_6 => 'षष्ठी';

  @override
  String get p17Tithi_7 => 'सप्तमी';

  @override
  String get p17Tithi_8 => 'अष्टमी';

  @override
  String get p17Tithi_9 => 'नवमी';

  @override
  String get p17Tithi_10 => 'दशमी';

  @override
  String get p17Tithi_11 => 'एकादशी';

  @override
  String get p17Tithi_12 => 'द्वादशी';

  @override
  String get p17Tithi_13 => 'त्रयोदशी';

  @override
  String get p17Tithi_14 => 'चतुर्दशी';

  @override
  String get p17LunarMonth_chaitra => 'चैत्र';

  @override
  String get p17LunarMonth_vaishakha => 'वैशाख';

  @override
  String get p17LunarMonth_jyeshtha => 'ज्येष्ठ';

  @override
  String get p17LunarMonth_ashadha => 'आषाढ़';

  @override
  String get p17LunarMonth_shravana => 'श्रावण';

  @override
  String get p17LunarMonth_bhadrapada => 'भाद्रपद';

  @override
  String get p17LunarMonth_ashwina => 'आश्विन';

  @override
  String get p17LunarMonth_kartika => 'कार्तिक';

  @override
  String get p17LunarMonth_margashirsha => 'मार्गशीर्ष';

  @override
  String get p17LunarMonth_pausha => 'पौष';

  @override
  String get p17LunarMonth_magha => 'माघ';

  @override
  String get p17LunarMonth_phalguna => 'फाल्गुन';

  @override
  String get p17Remind => 'याद दिलाएँ';

  @override
  String p17Observed(String month, String tithi, String paksha) {
    return 'श्राद्ध तिथि: $month मास, $tithi, $paksha';
  }

  @override
  String get p17TithiUnknown =>
      'तिथि पता न हो तो सर्वपितृ अमावस्या को श्राद्ध किया जा सकता है।';

  @override
  String get p17NextShraddha => 'अगला श्राद्ध';

  @override
  String get p17PitruPaksha => 'पितृपक्ष का दिन';

  @override
  String get p17SarvaPitru => 'सर्वपितृ अमावस्या';

  @override
  String p17Candidates(String dates) {
    return 'संभावित दिन: $dates';
  }

  @override
  String get p17BookShraddha => 'श्राद्ध के लिए पुरोहित बुक करें';

  @override
  String get p17Board => 'पारिवारिक पंचांग और बोर्ड';

  @override
  String get p17NoMembers =>
      'पारिवारिक बोर्ड के लिए पहले परिजनों की प्रोफ़ाइल जोड़ें।';

  @override
  String get p17ConsentNeeded =>
      'इस सदस्य की अपनी सहमति मिलने पर उनकी जानकारी यहाँ दिखेगी।';

  @override
  String get p17Saturn => 'शनि की स्थिति';

  @override
  String get p17NextChange => 'अगला बदलाव';

  @override
  String get p17NextVrat => 'अगला व्रत';

  @override
  String get p17NextBirthday => 'अगला तिथि जन्मदिन';

  @override
  String get p17FullReport => 'पूरी रिपोर्ट खोलें';

  @override
  String get p17MemberSettings => 'व्रत, त्योहार और शहर चुनें';

  @override
  String get p17Vrats => 'व्रत';

  @override
  String get p17ShowTithiBirthday => 'तिथि के अनुसार जन्मदिन दिखाएँ';

  @override
  String get p17Names => 'नक्षत्र के अनुसार शिशु के नाम';

  @override
  String get p17BabyProfile => 'शिशु की प्रोफ़ाइल';

  @override
  String get p17AllNames => 'सभी नाम';

  @override
  String get p17Boy => 'लड़का';

  @override
  String get p17Girl => 'लड़की';

  @override
  String get p17Unisex => 'दोनों के लिए';

  @override
  String get p17Syllable => 'शुरुआती अक्षर';

  @override
  String get p17Syllables => 'परंपरा के अनुसार अक्षर';

  @override
  String get p17SearchMeaning => 'नाम या अर्थ खोजें';

  @override
  String p17NakshatraLine(String name, String pada) {
    return 'जन्म नक्षत्र: $name, चरण $pada';
  }

  @override
  String get p17Source => 'स्रोत';

  @override
  String get p17BookNaming => 'नामकरण के लिए पुरोहित बुक करें';

  @override
  String get p17SaveShortlist => 'चुने हुए नाम सहेजें';

  @override
  String get p17ShareShortlist => 'परिवार से लिंक द्वारा साझा करें';

  @override
  String get p17CopyLink => 'लिंक कॉपी करें';

  @override
  String get p17Shared => 'लिंक से साझा की गई';

  @override
  String get p17Held => 'जाँच के लिए रोका गया है';

  @override
  String p17TeleManas(String number) {
    return 'टेली-मानस $number पर फ़ोन करें';
  }

  @override
  String p17Emergency(String number) {
    return 'आपातकालीन नंबर $number पर फ़ोन करें';
  }

  @override
  String get p17SecondOpinion => 'दूसरी राय';

  @override
  String get p17SecondOpinionHelp =>
      'किसी और का बताया हुआ दावा लिखें। हर कारक आपकी कुंडली में जाँचा जाएगा।';

  @override
  String get p17Claim => 'क्या बताया गया था?';

  @override
  String get p17Check => 'कुंडली में जाँचें';

  @override
  String get p17Claim_present => 'कुंडली में है';

  @override
  String get p17Claim_not_present => 'कुंडली में नहीं है';

  @override
  String get p17Claim_depends => 'पद्धति पर निर्भर';

  @override
  String get p17Claim_not_checked => 'जाँचा नहीं गया';

  @override
  String get p17Strength_strong => 'प्रबल';

  @override
  String get p17Strength_moderate => 'मध्यम';

  @override
  String get p17Strength_weak => 'हल्का';

  @override
  String p17AskReview(String price) {
    return 'ज्योतिषी से समीक्षा माँगें ($price)';
  }

  @override
  String get p17ReviewAsked => 'समीक्षा माँगी गई है।';

  @override
  String get p17ReviewDone => 'ज्योतिषी की समीक्षा पूरी हो गई है।';

  @override
  String get p17Diary => 'भविष्यवाणी डायरी';

  @override
  String get p17DiaryHelp =>
      'यह डायरी केवल आपकी है। भविष्यवाणी की अवधि पूरी होने पर पूछा जाएगा कि क्या हुआ।';

  @override
  String get p17AddPrediction => 'भविष्यवाणी जोड़ें';

  @override
  String get p17SourceLabel => 'किसने बताया?';

  @override
  String get p17Source_app => 'यह ऐप';

  @override
  String get p17Source_other => 'कोई अन्य ज्योतिषी';

  @override
  String get p17Source_self => 'मैंने स्वयं';

  @override
  String get p17TopicLabel => 'विषय';

  @override
  String get p17Topic_career => 'नौकरी और करियर';

  @override
  String get p17Topic_business => 'व्यवसाय';

  @override
  String get p17Topic_money => 'धन';

  @override
  String get p17Topic_family => 'परिवार';

  @override
  String get p17Topic_health_routine => 'स्वास्थ्य दिनचर्या';

  @override
  String get p17Topic_education => 'शिक्षा';

  @override
  String get p17Topic_property => 'संपत्ति';

  @override
  String get p17Topic_other => 'अन्य';

  @override
  String get p17PredictionText => 'क्या कहा गया?';

  @override
  String get p17Window => 'किस अवधि में होगा?';

  @override
  String get p17AggregateOptIn =>
      'बिना नाम के सामूहिक आँकड़ों में इस प्रविष्टि का उपयोग होने दें';

  @override
  String get p17AppRecord => 'इस ऐप का मार्गदर्शन आपके लिए कैसा रहा';

  @override
  String p17AppRecordLine(String yes, String partly, String no, String open) {
    return 'हाँ: $yes, आंशिक: $partly, नहीं: $no, बाकी: $open';
  }

  @override
  String get p17DidItHappen => 'क्या ऐसा हुआ?';

  @override
  String get p17Outcome_yes => 'हाँ';

  @override
  String get p17Outcome_partly => 'आंशिक रूप से';

  @override
  String get p17Outcome_no => 'नहीं';

  @override
  String p17NoteShraddha(String date) {
    return '$date को श्राद्ध तिथि है।';
  }

  @override
  String p17NoteSarvaPitru(String date) {
    return '$date को सर्वपितृ अमावस्या है।';
  }

  @override
  String p17NoteFamily(String date) {
    return '$date को परिवार का एक विशेष दिन है।';
  }

  @override
  String get p17NotePrediction =>
      'एक भविष्यवाणी की अवधि पूरी हो गई है। क्या हुआ, दर्ज करें।';

  @override
  String get p17SessionCredit => 'व्यक्ति के साथ लाइव सत्रों के लिए राशि';

  @override
  String get p17SessionCreditHelp =>
      'यह राशि केवल ज्योतिषी के साथ लाइव चैट, वॉइस या वीडियो सत्रों में लगती है; रिपोर्ट, सदस्यता या AI में नहीं।';

  @override
  String get badContent => 'दी गई जानकारी जाँचें।';

  @override
  String get careFirst =>
      'अभी हम इसकी ज्योतिषीय जाँच नहीं करते। कृपया किसी भरोसेमंद व्यक्ति से बात करें या Tele-MANAS 14416 पर फोन करें।';

  @override
  String get consentNeeded => 'पहले इस सदस्य की सहमति आवश्यक है।';

  @override
  String get notAvailable => 'यह सेवा अभी उपलब्ध नहीं है।';

  @override
  String get tooMany => 'इससे अधिक नहीं जोड़ सकते। पहले कोई प्रविष्टि हटाएँ।';

  @override
  String get endedBy_introEnded =>
      'परिचय सत्र का समय पूरा होने से सत्र समाप्त हुआ।';

  @override
  String get p17Counsellor => 'परामर्शदाता से बात करें';

  @override
  String get p17AnswerNote => 'टिप्पणी (वैकल्पिक)';

  @override
  String p17Dasha_maha(String planet) {
    return 'महादशा: $planet';
  }

  @override
  String p17Dasha_antar(String planet) {
    return 'अंतर्दशा: $planet';
  }

  @override
  String p17Dasha_pratyantar(String planet) {
    return 'प्रत्यंतर दशा: $planet';
  }

  @override
  String get p17Demand => 'आने वाले मुहूर्त के दिन';

  @override
  String p17DemandLine(String count) {
    return 'आपके ज़िलों की बुकिंग: $count';
  }

  @override
  String get p17SaveVideo => 'वीडियो सहेजें';

  @override
  String p17TermsAcceptAstrologer(String hours) {
    return 'ज्योतिषी $hours घंटे में भेंट स्वीकार करेंगे; नहीं तो पैसे लौटाए जाएँगे।';
  }

  @override
  String get bookingInPerson => 'आमने-सामने परामर्श';

  @override
  String get serviceBooking => 'सेवा बुकिंग';

  @override
  String get sessionCredit => 'ज्योतिषी से सीधे बातचीत के लिए क्रेडिट';

  @override
  String get partnerNotAvailable =>
      'चुने हुए समय पर यह सेवा साथी उपलब्ध नहीं हैं। दूसरा समय या दूसरा साथी चुनें।';

  @override
  String get modeNotOffered => 'यह अनुष्ठान चुने हुए तरीके से नहीं होता।';

  @override
  String get bookingState => 'बुकिंग की मौजूदा स्थिति में यह काम नहीं हो सकता।';

  @override
  String get proofNeeded => 'अनुष्ठान की फ़ोटो या वीडियो अभी नहीं आई है।';

  @override
  String get proofBadFile =>
      'यह फ़ाइल नहीं ली जा सकती। JPG, PNG या MP4 फ़ाइल भेजें।';

  @override
  String get cancelInBookings => 'यह बुकिंग ‘मेरी बुकिंग’ पेज से रद्द करें।';

  @override
  String get bookingOpen =>
      'खाता हटाने से पहले चालू बुकिंग पूरी करें या रद्द करें।';

  @override
  String get partnerMoneyOwed =>
      'आपको मिलने वाली राशि बाकी है। वह मिलने के बाद खाता हटाया जा सकता है।';

  @override
  String get introNotOffered => 'यह ज्योतिषी परिचय सत्र नहीं देते।';

  @override
  String get introUsed => 'आपका परिचय सत्र इस्तेमाल हो चुका है।';

  @override
  String get notPartner => 'आपका सेवा साझेदार पंजीकरण अभी नहीं हुआ है।';

  @override
  String get astrologerApplicationNeeded =>
      'पहले ज्योतिषी के रूप में आवेदन भरें।';

  @override
  String get badRite => 'यह विधि अभी चुनी नहीं जा सकती।';

  @override
  String get badTemple =>
      'केवल वही मंदिर चुन सकते हैं जिसका अधिकार-पत्र जाँचा जा चुका है।';

  @override
  String get badArea => 'सूची से ज़िला और राज्य चुनें।';

  @override
  String get badTradition => 'सूची से परंपरा चुनें।';

  @override
  String get badReferralCode => 'यह रेफ़रल कोड नहीं मिला।';

  @override
  String get tooManyReferences => 'और संदर्भ नहीं जोड़े जा सकते।';

  @override
  String get officeAddressNeeded =>
      'आमने-सामने भेंट के लिए अपने कार्यालय का पता लिखें।';

  @override
  String get partnerStatus => 'आपके सेवा साझेदार आवेदन की स्थिति बदल गई है।';

  @override
  String get web_join => 'सेवा साझेदार बनें';

  @override
  String get web_joinIntro =>
      'ज्योतिषी, पुरोहित या दोनों के रूप में पंजीकरण करें। भारत के किसी भी ज़िले से आवेदन कर सकते हैं; एक ही व्यक्ति दोनों भूमिकाएँ ले सकता है।';

  @override
  String get web_joinWho => 'कौन जुड़ सकता है';

  @override
  String get web_roleAstrologer => 'ज्योतिषी';

  @override
  String get web_rolePurohit => 'पुरोहित';

  @override
  String get web_joinWhoAstrologer =>
      'कुंडली देखकर मार्गदर्शन करने वाले, जो चैट, कॉल या आमने-सामने सलाह देते हैं।';

  @override
  String get web_joinWhoPurohit =>
      'घर, मंदिर या ऑनलाइन संकल्प से धार्मिक विधि कराने वाले।';

  @override
  String get web_joinBenefits => 'आपको क्या मिलेगा';

  @override
  String get web_benefitCustomers =>
      'आपके क्षेत्र के ग्राहक ऐप के ज़रिए आप तक आते हैं।';

  @override
  String get web_benefitPayout => 'कमाई हर सप्ताह बैंक खाते में दी जाती है।';

  @override
  String get web_benefitFixedRates =>
      'दरें पहले से प्रकाशित होती हैं; आप उन्हें तय सीमा के भीतर रखते हैं।';

  @override
  String get web_benefitNoPressure =>
      'उपाय, रत्न या पूजा बेचने का कोई दबाव नहीं है।';

  @override
  String get web_joinCommission => 'प्लेटफ़ॉर्म कमीशन';

  @override
  String get web_commissionSession => 'चैट और कॉल';

  @override
  String get web_commissionAppointment => 'तय समय की भेंट';

  @override
  String get web_commissionInPerson => 'आमने-सामने भेंट';

  @override
  String get web_commissionRite => 'धार्मिक विधि (दक्षिणा पर)';

  @override
  String get web_joinSteps => 'चरण';

  @override
  String get web_stepIdentity =>
      'सभी के लिए एक बार: प्रोफ़ाइल, भाषा, बैंक या UPI, PAN और अनुबंध।';

  @override
  String get web_stepTest => 'तीन कुंडलियों पर कौशल परीक्षा।';

  @override
  String get web_stepInterview => 'छोटा साक्षात्कार, उसके बाद स्वीकृति।';

  @override
  String get web_stepRites =>
      'आप जो विधियाँ कराते हैं, दक्षिणा, क्षेत्र और उपलब्ध समय भरें।';

  @override
  String get web_stepReferences =>
      'दो संदर्भ दें; हमारे कर्मचारी उन्हें फ़ोन करते हैं।';

  @override
  String get web_joinChecks => 'हम क्या जाँचते हैं';

  @override
  String get web_checkKyc => 'पहचान और बैंक विवरण (KYC)।';

  @override
  String get web_checkReferences => 'पुरोहितों के संदर्भ।';

  @override
  String get web_checkTest => 'ज्योतिषियों की कौशल परीक्षा और साक्षात्कार।';

  @override
  String get web_checkTemple =>
      'मंदिर का नाम दिखाने से पहले न्यास का लिखित अधिकार-पत्र।';

  @override
  String get web_joinAgreement => 'अनुबंध का सारांश';

  @override
  String get web_joinAgreementText =>
      'सेवा ऐप के भीतर ही दी जाती है। ग्राहक का फ़ोन नंबर और पता केवल बुकिंग पक्की होने पर और ज़रूरत भर के लिए मिलता है। डराना, गारंटी देना या ऐप के बाहर पैसे माँगना मान्य नहीं है।';

  @override
  String get web_joinFaq => 'आम सवाल';

  @override
  String get web_faqBothQ => 'क्या मैं ज्योतिषी और पुरोहित दोनों हो सकता हूँ?';

  @override
  String get web_faqBothA =>
      'हाँ। पहचान की जाँच एक बार होती है; हर भूमिका की स्वीकृति अलग मिलती है।';

  @override
  String get web_faqResumeQ => 'आवेदन अधूरा छोड़ दूँ तो?';

  @override
  String get web_faqResumeA =>
      'भरी हुई जानकारी सहेजी जाती है; बाद में वहीं से आगे बढ़ सकते हैं।';

  @override
  String get web_joinApply =>
      'आवेदन ऐप में भरें: मेन्यू में “सेवा साझेदार बनें” चुनें।';

  @override
  String web_districtAstrologers(String district) {
    return '$district ज़िले के ज्योतिषी';
  }

  @override
  String web_districtPurohits(String district) {
    return '$district ज़िले के पुरोहित';
  }

  @override
  String get web_nearby => 'आपके इलाके के ज्योतिषी और पुरोहित';

  @override
  String get web_nearbyIntro =>
      'ज़िला चुनें। यहाँ केवल सार्वजनिक सूची के लिए सहमति देने वाले और जाँचे गए साझेदार दिखते हैं; उनका फ़ोन नंबर या पता नहीं दिखता।';

  @override
  String get web_nearbyNone => 'अभी कोई नहीं है।';

  @override
  String get web_comingSoon => 'इस ज़िले में यह सेवा जल्द शुरू होगी।';

  @override
  String get web_badgeKyc => 'पहचान जाँची गई';

  @override
  String get web_badgeReferences => 'संदर्भ जाँचे गए';

  @override
  String get web_badgeTest => 'परीक्षा उत्तीर्ण';

  @override
  String get web_aiLabel => 'AI';

  @override
  String web_dakshinaFrom(String amount) {
    return 'दक्षिणा: ₹$amount';
  }

  @override
  String web_reviewsAvg(String rating, String count) {
    return 'रेटिंग: $rating ($count समीक्षाएँ)';
  }

  @override
  String get p17Month_chaitra => 'चैत्र';

  @override
  String get p17Month_vaishakha => 'वैशाख';

  @override
  String get p17Month_jyeshtha => 'ज्येष्ठ';

  @override
  String get p17Month_ashadha => 'आषाढ़';

  @override
  String get p17Month_shravana => 'श्रावण';

  @override
  String get p17Month_bhadrapada => 'भाद्रपद';

  @override
  String get p17Month_ashwina => 'आश्विन';

  @override
  String get p17Month_kartika => 'कार्तिक';

  @override
  String get p17Month_margashirsha => 'मार्गशीर्ष';

  @override
  String get p17Month_pausha => 'पौष';

  @override
  String get p17Month_magha => 'माघ';

  @override
  String get p17Month_phalguna => 'फाल्गुन';

  @override
  String get p17Note_two_days =>
      'यह तिथि दो दिनों के अपराह्ण काल में आती है। अधिक समय वाला दिन चुना गया है।';

  @override
  String get p17Note_no_day =>
      'यह तिथि किसी भी दिन के निर्धारित समय पर नहीं आती। दोनों संभावित दिन दिखाए गए हैं; परिवार की परंपरा के अनुसार चुनें।';

  @override
  String get p17Note_adhik_month =>
      'इस वर्ष अधिक मास है। श्राद्ध निज मास में रखा गया है।';

  @override
  String get p17Note_adhik_kept =>
      'इस वर्ष अधिक मास है। धर्मसिंधु के अनुसार यह श्राद्ध अधिक मास में ही रखा गया है।';

  @override
  String get p17Note_sarva_pitru_tithi =>
      'पूर्णिमा या चतुर्दशी तिथि का पितृपक्ष श्राद्ध सर्वपितृ अमावस्या को रखा गया है। आपके परिवार की प्रथा अलग हो तो उसे मानें।';

  @override
  String get p17Note_kshaya_month =>
      'इस वर्ष क्षय मास है। कृपया अपने पंचांग से भी दिन देख लें।';

  @override
  String get p17Note_time_unknown =>
      'निधन का समय नहीं दिया गया है, इसलिए दोपहर के समय की तिथि ली गई है।';

  @override
  String get p17Saturn_sade_sati => 'साढ़ेसाती';

  @override
  String get p17Saturn_ashtama_shani => 'अष्टम शनि';

  @override
  String p17DashaChange(String planet) {
    return '$planet अंतर्दशा आरंभ';
  }

  @override
  String get p17TithiBirthday => 'तिथि के अनुसार जन्मदिन';

  @override
  String get p17Shraddha_next => 'वार्षिक श्राद्ध';

  @override
  String get p17Shraddha_pitru_paksha => 'पितृपक्ष का श्राद्ध';

  @override
  String get p17Shraddha_sarva_pitru => 'सर्वपितृ अमावस्या';

  @override
  String get p17NamesTimeNeeded =>
      'नक्षत्र निश्चित करने के लिए जन्म का समय चाहिए।';

  @override
  String get p17NamesPadaUnknown =>
      'जन्म का समय अनुमानित होने से इस नक्षत्र के चारों चरणों के अक्षर दिखाए गए हैं।';

  @override
  String get p17NamesNone =>
      'इस अक्षर के नाम सूची में अभी नहीं हैं। परिवार की परंपरा के अनुसार पास का अक्षर लिया जा सकता है।';

  @override
  String get p17CareTitle => 'आप अकेले नहीं हैं';

  @override
  String get p17CareText =>
      'लगता है कि आप इस समय बहुत कठिन दौर से गुज़र रहे हैं। किसी भरोसेमंद व्यक्ति से आज ही बात करें। Tele-MANAS 14416 पर निःशुल्क, गोपनीय सहायता मिलती है। तुरंत ख़तरा हो तो 112 पर फ़ोन करें।';

  @override
  String get p17CareAstrologer =>
      'ग्राहक कठिन मनःस्थिति में हो सकते हैं। शांति और सावधानी से उत्तर दें, कोई उपाय न बेचें और स्क्रीन पर दिए सहायता कार्ड (14416) की ओर ध्यान दिलाएँ।';

  @override
  String get p17SafetyNote =>
      'ऐप के बाहर किसी को पैसे न दें। उपाय खरीदने का दबाव हो तो शिकायत दर्ज करें।';

  @override
  String get p17So_present_mangal =>
      'आपकी कुंडली में मंगल दोष की स्थिति है: मंगल बताए गए भावों में से एक में है। यह विवाह में स्वभाव का संतुलन रखने का विषय है, किसी घटना की निश्चितता नहीं।';

  @override
  String get p17So_depends_mangal =>
      'मंगल की स्थिति है पर उसे रद्द करने वाले योग भी हैं, या परिणाम जन्म के समय पर निर्भर है। इसलिए यह मानने की पद्धति पर निर्भर है।';

  @override
  String get p17So_absent_mangal =>
      'जाँचे गए भावों के अनुसार आपकी कुंडली में मंगल दोष नहीं मिलता।';

  @override
  String get p17So_present_kalsarpa =>
      'सातों ग्रह राहु-केतु के एक ओर हैं। कालसर्प बाद के समय की धारणा है और यह किसी बुरी घटना को निश्चित नहीं करती।';

  @override
  String get p17So_depends_kalsarpa =>
      'एक-दो ग्रह बाहर हैं या परिणाम जन्म के समय पर निर्भर है। कुछ पद्धतियाँ इसे आंशिक कालसर्प कहती हैं, कुछ नहीं मानतीं।';

  @override
  String get p17So_absent_kalsarpa => 'आपकी कुंडली में कालसर्प योग नहीं मिलता।';

  @override
  String p17So_present_saturn(String name, String start, String end) {
    return 'इस समय $name चल रही है ($start से $end)। इसे धैर्य और नियमित काम का समय माना जाता है; इसमें प्रगति भी हो सकती है।';
  }

  @override
  String get p17So_depends_saturn =>
      'चंद्र राशि जन्म के समय पर निर्भर होने से यह निश्चित नहीं कहा जा सकता।';

  @override
  String p17So_absent_saturn(String name) {
    return 'इस समय आप पर $name नहीं चल रही है।';
  }

  @override
  String p17So_present_yoga(String name) {
    return 'आपकी कुंडली में $name योग है। इसका फल संबंधित ग्रहों के बल और आपके प्रयास पर निर्भर करता है।';
  }

  @override
  String p17So_depends_yoga(String name) {
    return '$name योग की शर्त आंशिक रूप से पूरी होती है, वह भंग होता है, या जन्म के समय पर निर्भर है।';
  }

  @override
  String p17So_absent_yoga(String name) {
    return 'आपकी कुंडली में $name योग नहीं मिलता।';
  }

  @override
  String p17So_present_dasha(String name, String year, String periods) {
    return '$year में आपकी $name महादशा या अंतर्दशा चलती है ($periods)। दशा विषय को सामने लाती है; परिणाम पहले से तय नहीं होता।';
  }

  @override
  String p17So_absent_dasha(String name, String year) {
    return '$year में $name महादशा या अंतर्दशा नहीं चलती।';
  }

  @override
  String get p17So_depends_dasha =>
      'जन्म का समय ज्ञात न होने से दशा निश्चित नहीं बताई जा सकती।';

  @override
  String p17So_present_house(String name, String house) {
    return 'लग्न से गिनने पर $name $houseवें भाव में है।';
  }

  @override
  String p17So_depends_house(String name, String house) {
    return '$name लग्न से $houseवें भाव में नहीं है, पर चंद्र से या भाव चलित में वैसा दिखता है, या जन्म के समय पर निर्भर है।';
  }

  @override
  String p17So_absent_house(String name, String house) {
    return '$name $houseवें भाव में नहीं है।';
  }

  @override
  String get p17So_not_checked =>
      'यह भाग जाँचा नहीं गया: इसमें कोई ऐसा घटक नहीं पहचाना गया जिसे गणना से देखा जा सके। अनुमान नहीं लगाया गया है।';

  @override
  String get p17So_remedy =>
      'महँगा उपाय करना ज़रूरी नहीं है। हर घटक के नीचे दी गई निःशुल्क आदतें आप पहले आज़मा सकते हैं।';

  @override
  String get p17So_remedy_plain => 'महँगा उपाय करना ज़रूरी नहीं है।';

  @override
  String get p17So_method =>
      'यह आपकी कुंडली की गणना पर आधारित है। पद्धति के अनुसार मत भिन्न हो सकते हैं, और कोई फल निश्चित नहीं होता।';

  @override
  String get p17So_practice1 =>
      'रोज़ थोड़ी देर शांत बैठकर दिन का एक छोटा काम तय करके पूरा करें।';

  @override
  String get p17So_practice2 =>
      'सप्ताह में एक बार समय या श्रम देकर किसी की सहायता करें।';

  @override
  String get p17Cite_mangal => 'बाद के मुहूर्त ग्रंथों की परंपरा';

  @override
  String get p17Cite_kalsarpa => 'बाद की परंपरा; प्राचीन होरा ग्रंथों में नहीं';

  @override
  String get p17Cite_saturn => 'गोचर विचार (फलदीपिका अ. २६)';

  @override
  String get p17Cite_dasha =>
      'बृहत् पाराशर होराशास्त्र, विंशोत्तरी दशा (अ. ४६)';

  @override
  String get p17Cite_house => 'बृहत् पाराशर होराशास्त्र, भावविचार (अ. ७)';

  @override
  String get tabSummary => 'सारांश';

  @override
  String get tabChart => 'कुंडली व ग्रह';

  @override
  String get tabDasha => 'दशा और गोचर';

  @override
  String get tabGuidance => 'मार्गदर्शन';

  @override
  String get cardMore => 'विस्तृत मार्गदर्शन';

  @override
  String get cardLess => 'कम दिखाएँ';

  @override
  String get fixHighlighted => 'कृपया चिह्नित जानकारी जाँचें।';

  @override
  String get discardTitle => 'बदलाव छोड़ दें?';

  @override
  String get discardMessage => 'आपके किए बदलाव सहेजे नहीं गए हैं।';

  @override
  String get discard => 'छोड़ दें';

  @override
  String stepOf(String step, String total) {
    return 'चरण $step / $total';
  }

  @override
  String stepOptional(String step, String total) {
    return 'चरण $step / $total · सारी जानकारी वैकल्पिक';
  }

  @override
  String get pickTime => 'समय चुनें';

  @override
  String get questionTooShort => 'कम से कम 3 अक्षर लिखें।';

  @override
  String get enterName => 'नाम लिखें।';

  @override
  String get incomeErrAmount => '0 या उससे बड़ी रकम लिखें।';

  @override
  String get incomeErrReturn => '-100 से 100 के बीच की संख्या लिखें।';

  @override
  String get incomeErrShare => '0 से 100 के बीच की संख्या लिखें।';

  @override
  String get incomeErrMonths => '1 से 120 महीने लिखें।';

  @override
  String get incomeErrMonth => 'महीना चुनें।';

  @override
  String get incomeErrEnd => 'शुरुआत के बाद का महीना चुनें।';

  @override
  String get progressSafeToLeave =>
      'यह पेज बंद कर सकते हैं। कुंडली “मेरी कुंडलियाँ” में दिखेगी।';

  @override
  String get progressSlow => 'सामान्य से अधिक समय लग रहा है।';

  @override
  String get homeFamily => 'परिवार और सेवाएँ';

  @override
  String get homeBuy => 'बुकिंग और ख़रीदारी';

  @override
  String get menuKundli => 'कुंडली और मिलान';

  @override
  String get menuDays => 'मुहूर्त, त्योहार और वास्तु';

  @override
  String get menuFamily => 'परिवार';

  @override
  String get menuExperts => 'पूजा और विशेषज्ञ';

  @override
  String get menuShop => 'रिपोर्ट, प्लान और खरीदारी';

  @override
  String get menuMine => 'मेरा';

  @override
  String get menuAccount => 'खाता';

  @override
  String get menuPreferences => 'पसंद';

  @override
  String get menuPartners => 'ज्योतिषियों और साझेदारों के लिए';

  @override
  String get menuHelp => 'सहायता और गोपनीयता';

  @override
  String get uiChooseRite => 'पूजा चुनें';

  @override
  String get uiAddMember => 'परिवार का सदस्य जोड़ें';

  @override
  String get uiAddProfile => 'प्रोफ़ाइल जोड़ें';

  @override
  String get uiSearchRites => 'पूजा या अनुष्ठान खोजें';

  @override
  String get uiNoRites => 'इस खोज से कोई पूजा या अनुष्ठान मेल नहीं खाता।';

  @override
  String get uiRequired => 'यह जानकारी भरें।';

  @override
  String get uiChooseOne => 'एक विकल्प चुनें।';

  @override
  String get uiStepPlace => 'कैसे और कहाँ';

  @override
  String get uiStepWhen => 'दिन और समय';

  @override
  String get uiStepDetails => 'आपकी जानकारी';

  @override
  String get uiClear => 'मिटाएँ';

  @override
  String uiFiltersActive(String count) {
    return 'फ़िल्टर ($count)';
  }

  @override
  String get uiClearAll => 'सब हटाएँ';

  @override
  String get uiShowResults => 'नतीजे देखें';

  @override
  String uiSelected(String count) {
    return 'चुने हुए नाम: $count';
  }

  @override
  String get uiRemoveShortlist => 'क्या यह चुनी हुई सूची हटाएँ?';

  @override
  String get uiRemovePrediction => 'क्या यह भविष्यवाणी डायरी से हटाएँ?';

  @override
  String get uiEditAncestor => 'पूर्वज की जानकारी बदलें';

  @override
  String get uiPickTime => 'समय चुनें';

  @override
  String get uiCopyToAll => 'पहले भरे दिन का समय सभी दिनों पर लगाएँ';

  @override
  String get uiNotPartner => 'आप अभी सेवा साझेदार के रूप में नहीं जुड़े हैं।';

  @override
  String get changePlace => 'स्थान बदलें';

  @override
  String get nextFestival => 'अगला त्योहार';

  @override
  String festivalsOfYear(String year) {
    return '$year के त्योहार देखें';
  }

  @override
  String get birthPlaceShort => 'जन्म स्थान';

  @override
  String get chooseAmPm => 'AM या PM चुनें।';

  @override
  String get matchFrom => 'विवरण कहाँ से लें';

  @override
  String showAllDays(String count) {
    return 'सभी $count दिन दिखाएँ';
  }

  @override
  String codeSentTo(String who) {
    return '$who पर कोड भेजा गया है।';
  }

  @override
  String get changeEmail => 'ईमेल बदलें';

  @override
  String get changeNumber => 'नंबर बदलें';

  @override
  String get resendCode => 'कोड फिर भेजें';

  @override
  String resendCodeIn(String seconds) {
    return '$seconds सेकंड बाद कोड फिर भेज सकेंगे';
  }

  @override
  String get tooShort => 'कम से कम 3 अक्षर लिखें।';

  @override
  String get vastuBadYear =>
      '1700 से 2200 के बीच का पूरा वर्ष लिखें, या खाली छोड़ें।';

  @override
  String get vastuBadFloor =>
      'मंज़िल -5 से 100 के बीच के पूरे अंक में लिखें, या खाली छोड़ें।';

  @override
  String get vastuMore => 'और विकल्प';

  @override
  String get vastuDrawFirst =>
      'पहले नक्शा बनाएँ। घर की बाहरी रेखा बनाने पर यहाँ जाँच दिखेगी।';

  @override
  String get vastuGoToPlan => 'नक्शा बनाएँ';

  @override
  String get vastuPropertyGone => 'यह जगह नहीं मिली। शायद इसे हटा दिया गया है।';

  @override
  String get vastuAllProperties => 'सभी जगहें देखें';

  @override
  String get vastuFindExpert => 'ज्योतिषी खोजें';

  @override
  String get signInAgain =>
      'आपका साइन-इन समाप्त हो गया है। कृपया फिर से साइन इन करें।';
}
