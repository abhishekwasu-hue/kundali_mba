import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:material_ui/material_ui.dart' show GlobalMaterialLocalizations;
import 'package:intl/intl.dart' as intl;

import 'app_localizations_en.dart';
import 'app_localizations_hi.dart';
import 'app_localizations_mr.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'gen/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
    : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegates.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
        delegate,
        ...GlobalMaterialLocalizations.delegates,
      ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('en'),
    Locale('hi'),
    Locale('mr'),
  ];

  /// No description provided for @appName.
  ///
  /// In en, this message translates to:
  /// **'Kundli'**
  String get appName;

  /// No description provided for @promise.
  ///
  /// In en, this message translates to:
  /// **'Your kundli, in your language, with clear guidance for action'**
  String get promise;

  /// No description provided for @createKundli.
  ///
  /// In en, this message translates to:
  /// **'Create free kundli'**
  String get createKundli;

  /// No description provided for @myKundlis.
  ///
  /// In en, this message translates to:
  /// **'My kundlis'**
  String get myKundlis;

  /// No description provided for @home.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get home;

  /// No description provided for @panchang.
  ///
  /// In en, this message translates to:
  /// **'Panchang'**
  String get panchang;

  /// No description provided for @settings.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get settings;

  /// No description provided for @language.
  ///
  /// In en, this message translates to:
  /// **'Language'**
  String get language;

  /// No description provided for @todayPanchang.
  ///
  /// In en, this message translates to:
  /// **'Today\'s panchang'**
  String get todayPanchang;

  /// No description provided for @noKundlis.
  ///
  /// In en, this message translates to:
  /// **'No kundli yet.'**
  String get noKundlis;

  /// No description provided for @offline.
  ///
  /// In en, this message translates to:
  /// **'No connection. Please try again.'**
  String get offline;

  /// No description provided for @somethingWrong.
  ///
  /// In en, this message translates to:
  /// **'Something did not work. Please try again.'**
  String get somethingWrong;

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Try again'**
  String get retry;

  /// No description provided for @next.
  ///
  /// In en, this message translates to:
  /// **'Next'**
  String get next;

  /// No description provided for @back.
  ///
  /// In en, this message translates to:
  /// **'Back'**
  String get back;

  /// No description provided for @cancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel'**
  String get cancel;

  /// No description provided for @open.
  ///
  /// In en, this message translates to:
  /// **'Open'**
  String get open;

  /// No description provided for @remove.
  ///
  /// In en, this message translates to:
  /// **'Remove'**
  String get remove;

  /// No description provided for @stepBirth.
  ///
  /// In en, this message translates to:
  /// **'Birth details'**
  String get stepBirth;

  /// No description provided for @stepWork.
  ///
  /// In en, this message translates to:
  /// **'Work and daily life'**
  String get stepWork;

  /// No description provided for @stepQuestions.
  ///
  /// In en, this message translates to:
  /// **'Your questions'**
  String get stepQuestions;

  /// No description provided for @stepGenerate.
  ///
  /// In en, this message translates to:
  /// **'Language and consent'**
  String get stepGenerate;

  /// No description provided for @fullName.
  ///
  /// In en, this message translates to:
  /// **'Full name'**
  String get fullName;

  /// No description provided for @gender.
  ///
  /// In en, this message translates to:
  /// **'Gender (optional)'**
  String get gender;

  /// No description provided for @male.
  ///
  /// In en, this message translates to:
  /// **'Male'**
  String get male;

  /// No description provided for @female.
  ///
  /// In en, this message translates to:
  /// **'Female'**
  String get female;

  /// No description provided for @preferNot.
  ///
  /// In en, this message translates to:
  /// **'Prefer not to say'**
  String get preferNot;

  /// No description provided for @birthDate.
  ///
  /// In en, this message translates to:
  /// **'Date of birth (day/month/year)'**
  String get birthDate;

  /// No description provided for @birthTime.
  ///
  /// In en, this message translates to:
  /// **'Time of birth (hour:minute)'**
  String get birthTime;

  /// No description provided for @timeAccuracy.
  ///
  /// In en, this message translates to:
  /// **'How accurate is the time?'**
  String get timeAccuracy;

  /// No description provided for @accExact.
  ///
  /// In en, this message translates to:
  /// **'Exact'**
  String get accExact;

  /// No description provided for @accApprox.
  ///
  /// In en, this message translates to:
  /// **'Approximately (±15 min)'**
  String get accApprox;

  /// No description provided for @accUnknown.
  ///
  /// In en, this message translates to:
  /// **'I don\'t know'**
  String get accUnknown;

  /// No description provided for @birthPlace.
  ///
  /// In en, this message translates to:
  /// **'Place of birth (city, town or village)'**
  String get birthPlace;

  /// No description provided for @placeHint.
  ///
  /// In en, this message translates to:
  /// **'Type at least two letters'**
  String get placeHint;

  /// No description provided for @placeNotFound.
  ///
  /// In en, this message translates to:
  /// **'Place not found. Try a nearby town.'**
  String get placeNotFound;

  /// No description provided for @timezone.
  ///
  /// In en, this message translates to:
  /// **'Time zone'**
  String get timezone;

  /// No description provided for @timeStandardAsk.
  ///
  /// In en, this message translates to:
  /// **'Which time standard was used for this birth?'**
  String get timeStandardAsk;

  /// No description provided for @std_ist.
  ///
  /// In en, this message translates to:
  /// **'Indian Standard Time'**
  String get std_ist;

  /// No description provided for @std_war_time.
  ///
  /// In en, this message translates to:
  /// **'War time (+1 hour)'**
  String get std_war_time;

  /// No description provided for @std_bombay_time.
  ///
  /// In en, this message translates to:
  /// **'Bombay Time'**
  String get std_bombay_time;

  /// No description provided for @std_calcutta_time.
  ///
  /// In en, this message translates to:
  /// **'Calcutta Time'**
  String get std_calcutta_time;

  /// No description provided for @std_madras_time.
  ///
  /// In en, this message translates to:
  /// **'Madras Time'**
  String get std_madras_time;

  /// No description provided for @std_local_mean_time.
  ///
  /// In en, this message translates to:
  /// **'Local mean time'**
  String get std_local_mean_time;

  /// No description provided for @std_civil.
  ///
  /// In en, this message translates to:
  /// **'Time before the clock change'**
  String get std_civil;

  /// No description provided for @std_civil_after_change.
  ///
  /// In en, this message translates to:
  /// **'Time after the clock change'**
  String get std_civil_after_change;

  /// No description provided for @yourLagna.
  ///
  /// In en, this message translates to:
  /// **'Your lagna is {sign} ({degree}°)'**
  String yourLagna(String sign, String degree);

  /// No description provided for @timeUnknownNote.
  ///
  /// In en, this message translates to:
  /// **'The birth time is not known. So all houses are counted from the Moon sign, and no lagna, navamsa or dashamsha chart is shown. The nakshatra pada is worked out for 12 noon and is approximate. Dasha needs the birth time, so no current dasha and no dasha dates are given.'**
  String get timeUnknownNote;

  /// No description provided for @timeUnknownDiffers.
  ///
  /// In en, this message translates to:
  /// **'On your birth day these change with the hour: {items}.'**
  String timeUnknownDiffers(String items);

  /// No description provided for @strengthNeedsTime.
  ///
  /// In en, this message translates to:
  /// **'Shadbala and the strong or to-nurture verdicts of the planets depend on the birth time, so they are not given.'**
  String get strengthNeedsTime;

  /// No description provided for @lagnaPoint.
  ///
  /// In en, this message translates to:
  /// **'ascendant'**
  String get lagnaPoint;

  /// No description provided for @timeApproxDiffers.
  ///
  /// In en, this message translates to:
  /// **'Your birth time is approximate. 15 minutes earlier or later, these change: {items}. Please check the time once.'**
  String timeApproxDiffers(String items);

  /// No description provided for @sens_lagna.
  ///
  /// In en, this message translates to:
  /// **'lagna sign'**
  String get sens_lagna;

  /// No description provided for @sens_d9_lagna.
  ///
  /// In en, this message translates to:
  /// **'navamsa (D9) lagna'**
  String get sens_d9_lagna;

  /// No description provided for @sens_d10_lagna.
  ///
  /// In en, this message translates to:
  /// **'dashamsha (D10) lagna'**
  String get sens_d10_lagna;

  /// No description provided for @sens_moon_sign.
  ///
  /// In en, this message translates to:
  /// **'Moon sign'**
  String get sens_moon_sign;

  /// No description provided for @sens_nakshatra.
  ///
  /// In en, this message translates to:
  /// **'nakshatra'**
  String get sens_nakshatra;

  /// No description provided for @sens_pada.
  ///
  /// In en, this message translates to:
  /// **'nakshatra pada'**
  String get sens_pada;

  /// No description provided for @sens_dasha.
  ///
  /// In en, this message translates to:
  /// **'dasha dates'**
  String get sens_dasha;

  /// No description provided for @checkTime.
  ///
  /// In en, this message translates to:
  /// **'Your lagna is close to a sign border. A small time difference changes it. Please check the birth time once.'**
  String get checkTime;

  /// No description provided for @whyWork.
  ///
  /// In en, this message translates to:
  /// **'Your kundli shows possibilities; your daily work decides results. This helps us give practical guidance.'**
  String get whyWork;

  /// No description provided for @mainActivity.
  ///
  /// In en, this message translates to:
  /// **'Current main activity'**
  String get mainActivity;

  /// No description provided for @job_government.
  ///
  /// In en, this message translates to:
  /// **'Job - government'**
  String get job_government;

  /// No description provided for @job_private.
  ///
  /// In en, this message translates to:
  /// **'Job - private'**
  String get job_private;

  /// No description provided for @business.
  ///
  /// In en, this message translates to:
  /// **'Business'**
  String get business;

  /// No description provided for @farming.
  ///
  /// In en, this message translates to:
  /// **'Farming'**
  String get farming;

  /// No description provided for @profession.
  ///
  /// In en, this message translates to:
  /// **'Profession (doctor, lawyer, etc.)'**
  String get profession;

  /// No description provided for @student.
  ///
  /// In en, this message translates to:
  /// **'Student'**
  String get student;

  /// No description provided for @homemaker.
  ///
  /// In en, this message translates to:
  /// **'Homemaker'**
  String get homemaker;

  /// No description provided for @retired.
  ///
  /// In en, this message translates to:
  /// **'Retired'**
  String get retired;

  /// No description provided for @looking.
  ///
  /// In en, this message translates to:
  /// **'Looking for work'**
  String get looking;

  /// No description provided for @other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get other;

  /// No description provided for @jobTitle.
  ///
  /// In en, this message translates to:
  /// **'Field or job title (optional)'**
  String get jobTitle;

  /// No description provided for @hoursPerDay.
  ///
  /// In en, this message translates to:
  /// **'Working hours per day: {n}'**
  String hoursPerDay(String n);

  /// No description provided for @daysPerWeek.
  ///
  /// In en, this message translates to:
  /// **'Days per week: {n}'**
  String daysPerWeek(String n);

  /// No description provided for @workExperience.
  ///
  /// In en, this message translates to:
  /// **'Years of experience in this work: {n}'**
  String workExperience(String n);

  /// No description provided for @incomeTitle.
  ///
  /// In en, this message translates to:
  /// **'Income planning calculator'**
  String get incomeTitle;

  /// No description provided for @incomeOwn.
  ///
  /// In en, this message translates to:
  /// **'This is arithmetic on your own numbers only; it is not a prediction, and no return is taken from the chart.'**
  String get incomeOwn;

  /// No description provided for @incomeAdvice.
  ///
  /// In en, this message translates to:
  /// **'This is not financial or investment advice; an advisory business needs registration with the regulator.'**
  String get incomeAdvice;

  /// No description provided for @incomeCapital.
  ///
  /// In en, this message translates to:
  /// **'Starting capital'**
  String get incomeCapital;

  /// No description provided for @incomeReturn.
  ///
  /// In en, this message translates to:
  /// **'Your average monthly return, %'**
  String get incomeReturn;

  /// No description provided for @incomeReinvest.
  ///
  /// In en, this message translates to:
  /// **'Share of profit reinvested, %'**
  String get incomeReinvest;

  /// No description provided for @incomeTopup.
  ///
  /// In en, this message translates to:
  /// **'Monthly top-up'**
  String get incomeTopup;

  /// No description provided for @incomeMonths.
  ///
  /// In en, this message translates to:
  /// **'Months'**
  String get incomeMonths;

  /// No description provided for @incomeSpans.
  ///
  /// In en, this message translates to:
  /// **'A different return for a period (optional)'**
  String get incomeSpans;

  /// No description provided for @incomeAddSpan.
  ///
  /// In en, this message translates to:
  /// **'Add a period'**
  String get incomeAddSpan;

  /// No description provided for @incomeFrom.
  ///
  /// In en, this message translates to:
  /// **'From month'**
  String get incomeFrom;

  /// No description provided for @incomeTo.
  ///
  /// In en, this message translates to:
  /// **'Up to month'**
  String get incomeTo;

  /// No description provided for @incomeCalculate.
  ///
  /// In en, this message translates to:
  /// **'Calculate'**
  String get incomeCalculate;

  /// No description provided for @incomeCheck.
  ///
  /// In en, this message translates to:
  /// **'Check the numbers: fill every box with a valid value.'**
  String get incomeCheck;

  /// No description provided for @incomeMonth.
  ///
  /// In en, this message translates to:
  /// **'Month'**
  String get incomeMonth;

  /// No description provided for @incomeOpening.
  ///
  /// In en, this message translates to:
  /// **'Opening'**
  String get incomeOpening;

  /// No description provided for @incomeProfit.
  ///
  /// In en, this message translates to:
  /// **'Profit or loss'**
  String get incomeProfit;

  /// No description provided for @incomeTaken.
  ///
  /// In en, this message translates to:
  /// **'Taken out'**
  String get incomeTaken;

  /// No description provided for @incomeClosing.
  ///
  /// In en, this message translates to:
  /// **'Closing'**
  String get incomeClosing;

  /// No description provided for @incomeTotals.
  ///
  /// In en, this message translates to:
  /// **'Left at the end: {closing} · taken out: {taken} · added: {added}'**
  String incomeTotals(String closing, String taken, String added);

  /// No description provided for @responsibilities.
  ///
  /// In en, this message translates to:
  /// **'Main responsibilities (optional)'**
  String get responsibilities;

  /// No description provided for @otherActivities.
  ///
  /// In en, this message translates to:
  /// **'Other regular activities'**
  String get otherActivities;

  /// No description provided for @side_business.
  ///
  /// In en, this message translates to:
  /// **'Side business'**
  String get side_business;

  /// No description provided for @study.
  ///
  /// In en, this message translates to:
  /// **'Study / learning'**
  String get study;

  /// No description provided for @social_work.
  ///
  /// In en, this message translates to:
  /// **'Social work'**
  String get social_work;

  /// No description provided for @sports.
  ///
  /// In en, this message translates to:
  /// **'Sports / fitness'**
  String get sports;

  /// No description provided for @arts.
  ///
  /// In en, this message translates to:
  /// **'Arts'**
  String get arts;

  /// No description provided for @spiritual.
  ///
  /// In en, this message translates to:
  /// **'Spiritual practice'**
  String get spiritual;

  /// No description provided for @family_care.
  ///
  /// In en, this message translates to:
  /// **'Caring for family'**
  String get family_care;

  /// No description provided for @goals.
  ///
  /// In en, this message translates to:
  /// **'Current goals'**
  String get goals;

  /// No description provided for @goal_career.
  ///
  /// In en, this message translates to:
  /// **'Career growth'**
  String get goal_career;

  /// No description provided for @goal_skill.
  ///
  /// In en, this message translates to:
  /// **'New skill'**
  String get goal_skill;

  /// No description provided for @goal_business.
  ///
  /// In en, this message translates to:
  /// **'Business start'**
  String get goal_business;

  /// No description provided for @goal_finance.
  ///
  /// In en, this message translates to:
  /// **'Financial stability'**
  String get goal_finance;

  /// No description provided for @goal_education.
  ///
  /// In en, this message translates to:
  /// **'Education'**
  String get goal_education;

  /// No description provided for @goal_fitness.
  ///
  /// In en, this message translates to:
  /// **'Health and fitness'**
  String get goal_fitness;

  /// No description provided for @goal_family.
  ///
  /// In en, this message translates to:
  /// **'Family harmony'**
  String get goal_family;

  /// No description provided for @goal_peace.
  ///
  /// In en, this message translates to:
  /// **'Inner peace'**
  String get goal_peace;

  /// No description provided for @goalsText.
  ///
  /// In en, this message translates to:
  /// **'More about your goals (optional)'**
  String get goalsText;

  /// No description provided for @wakeTime.
  ///
  /// In en, this message translates to:
  /// **'Wake-up time (optional)'**
  String get wakeTime;

  /// No description provided for @exercise.
  ///
  /// In en, this message translates to:
  /// **'Exercise / yoga habit'**
  String get exercise;

  /// No description provided for @meditation.
  ///
  /// In en, this message translates to:
  /// **'Meditation habit'**
  String get meditation;

  /// No description provided for @habit_none.
  ///
  /// In en, this message translates to:
  /// **'None'**
  String get habit_none;

  /// No description provided for @habit_sometimes.
  ///
  /// In en, this message translates to:
  /// **'Sometimes'**
  String get habit_sometimes;

  /// No description provided for @habit_daily.
  ///
  /// In en, this message translates to:
  /// **'Daily'**
  String get habit_daily;

  /// No description provided for @questionsHelp.
  ///
  /// In en, this message translates to:
  /// **'Each question gets its own detailed section in your kundli.'**
  String get questionsHelp;

  /// No description provided for @addQuestion.
  ///
  /// In en, this message translates to:
  /// **'Add a question'**
  String get addQuestion;

  /// No description provided for @yourQuestion.
  ///
  /// In en, this message translates to:
  /// **'Your question (up to 300 characters)'**
  String get yourQuestion;

  /// No description provided for @examples.
  ///
  /// In en, this message translates to:
  /// **'Examples (tap to use)'**
  String get examples;

  /// No description provided for @cat_career.
  ///
  /// In en, this message translates to:
  /// **'Career'**
  String get cat_career;

  /// No description provided for @cat_money.
  ///
  /// In en, this message translates to:
  /// **'Money'**
  String get cat_money;

  /// No description provided for @cat_education.
  ///
  /// In en, this message translates to:
  /// **'Education'**
  String get cat_education;

  /// No description provided for @cat_family.
  ///
  /// In en, this message translates to:
  /// **'Family'**
  String get cat_family;

  /// No description provided for @cat_marriage.
  ///
  /// In en, this message translates to:
  /// **'Marriage'**
  String get cat_marriage;

  /// No description provided for @cat_health_lifestyle.
  ///
  /// In en, this message translates to:
  /// **'Health and lifestyle'**
  String get cat_health_lifestyle;

  /// No description provided for @cat_business.
  ///
  /// In en, this message translates to:
  /// **'Business'**
  String get cat_business;

  /// No description provided for @cat_other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get cat_other;

  /// No description provided for @ex1.
  ///
  /// In en, this message translates to:
  /// **'What should I do to grow at work?'**
  String get ex1;

  /// No description provided for @ex2.
  ///
  /// In en, this message translates to:
  /// **'How can my savings grow?'**
  String get ex2;

  /// No description provided for @ex3.
  ///
  /// In en, this message translates to:
  /// **'When is a good time for further study?'**
  String get ex3;

  /// No description provided for @ex4.
  ///
  /// In en, this message translates to:
  /// **'How can I keep a happy home?'**
  String get ex4;

  /// No description provided for @ex5.
  ///
  /// In en, this message translates to:
  /// **'How should I prepare for marriage?'**
  String get ex5;

  /// No description provided for @ex6.
  ///
  /// In en, this message translates to:
  /// **'When should I start a new business?'**
  String get ex6;

  /// No description provided for @reportLanguage.
  ///
  /// In en, this message translates to:
  /// **'Report language'**
  String get reportLanguage;

  /// No description provided for @consentAge.
  ///
  /// In en, this message translates to:
  /// **'I am 18 or older.'**
  String get consentAge;

  /// No description provided for @consentStore.
  ///
  /// In en, this message translates to:
  /// **'I agree to the privacy notice for storing my details to prepare the kundli.'**
  String get consentStore;

  /// No description provided for @consentImprove.
  ///
  /// In en, this message translates to:
  /// **'Use my anonymised data to improve the service (optional).'**
  String get consentImprove;

  /// No description provided for @privacyNotice.
  ///
  /// In en, this message translates to:
  /// **'Privacy notice'**
  String get privacyNotice;

  /// No description provided for @disclaimer.
  ///
  /// In en, this message translates to:
  /// **'Guidance for self-reflection and action; not medical, legal or financial advice.'**
  String get disclaimer;

  /// No description provided for @generate.
  ///
  /// In en, this message translates to:
  /// **'Generate my kundli'**
  String get generate;

  /// No description provided for @required.
  ///
  /// In en, this message translates to:
  /// **'This is required.'**
  String get required;

  /// No description provided for @badDate.
  ///
  /// In en, this message translates to:
  /// **'Enter a real date (day/month/year), not after today.'**
  String get badDate;

  /// No description provided for @badTime.
  ///
  /// In en, this message translates to:
  /// **'Enter a real time (for example 07:45).'**
  String get badTime;

  /// No description provided for @needConsent.
  ///
  /// In en, this message translates to:
  /// **'We need your consent to save these details.'**
  String get needConsent;

  /// No description provided for @date_out_of_range.
  ///
  /// In en, this message translates to:
  /// **'We can calculate births from 1850 to 2149 only.'**
  String get date_out_of_range;

  /// No description provided for @reportDateRange.
  ///
  /// In en, this message translates to:
  /// **'The report date must be after the birth, between 1900 and 2100, and within 120 years of the birth.'**
  String get reportDateRange;

  /// No description provided for @reportDate.
  ///
  /// In en, this message translates to:
  /// **'Report for which date? (optional)'**
  String get reportDate;

  /// No description provided for @today.
  ///
  /// In en, this message translates to:
  /// **'Today'**
  String get today;

  /// No description provided for @rateLimited.
  ///
  /// In en, this message translates to:
  /// **'Too many attempts. Please try again later.'**
  String get rateLimited;

  /// No description provided for @stage1.
  ///
  /// In en, this message translates to:
  /// **'Calculating positions'**
  String get stage1;

  /// No description provided for @stage2.
  ///
  /// In en, this message translates to:
  /// **'Studying strengths'**
  String get stage2;

  /// No description provided for @stage3.
  ///
  /// In en, this message translates to:
  /// **'Writing your analysis'**
  String get stage3;

  /// No description provided for @stage4.
  ///
  /// In en, this message translates to:
  /// **'Preparing PDF'**
  String get stage4;

  /// No description provided for @eta.
  ///
  /// In en, this message translates to:
  /// **'Estimated time: {seconds} seconds'**
  String eta(String seconds);

  /// No description provided for @analysisSoon.
  ///
  /// In en, this message translates to:
  /// **'Your detailed analysis will be ready shortly.'**
  String get analysisSoon;

  /// No description provided for @chartSection.
  ///
  /// In en, this message translates to:
  /// **'Charts'**
  String get chartSection;

  /// No description provided for @analysisSection.
  ///
  /// In en, this message translates to:
  /// **'Your analysis'**
  String get analysisSection;

  /// No description provided for @downloadPdf.
  ///
  /// In en, this message translates to:
  /// **'Download PDF'**
  String get downloadPdf;

  /// No description provided for @darkPdf.
  ///
  /// In en, this message translates to:
  /// **'Dark PDF'**
  String get darkPdf;

  /// No description provided for @lagnaChart.
  ///
  /// In en, this message translates to:
  /// **'Lagna chart'**
  String get lagnaChart;

  /// No description provided for @moonChart.
  ///
  /// In en, this message translates to:
  /// **'Moon chart'**
  String get moonChart;

  /// No description provided for @d9Chart.
  ///
  /// In en, this message translates to:
  /// **'Navamsa (D9)'**
  String get d9Chart;

  /// No description provided for @d10Chart.
  ///
  /// In en, this message translates to:
  /// **'Dashamsa (D10)'**
  String get d10Chart;

  /// No description provided for @northIndian.
  ///
  /// In en, this message translates to:
  /// **'North Indian'**
  String get northIndian;

  /// No description provided for @southIndian.
  ///
  /// In en, this message translates to:
  /// **'South Indian'**
  String get southIndian;

  /// No description provided for @markers.
  ///
  /// In en, this message translates to:
  /// **'(R) retrograde, (C) combust, (+) exalted'**
  String get markers;

  /// No description provided for @markRetro.
  ///
  /// In en, this message translates to:
  /// **'R'**
  String get markRetro;

  /// No description provided for @markCombust.
  ///
  /// In en, this message translates to:
  /// **'C'**
  String get markCombust;

  /// No description provided for @markExalted.
  ///
  /// In en, this message translates to:
  /// **'+'**
  String get markExalted;

  /// No description provided for @planetTable.
  ///
  /// In en, this message translates to:
  /// **'Planet table'**
  String get planetTable;

  /// No description provided for @colPlanet.
  ///
  /// In en, this message translates to:
  /// **'Planet'**
  String get colPlanet;

  /// No description provided for @colSign.
  ///
  /// In en, this message translates to:
  /// **'Sign and degree'**
  String get colSign;

  /// No description provided for @colNakshatra.
  ///
  /// In en, this message translates to:
  /// **'Nakshatra-pada'**
  String get colNakshatra;

  /// No description provided for @colHouse.
  ///
  /// In en, this message translates to:
  /// **'House'**
  String get colHouse;

  /// No description provided for @colRules.
  ///
  /// In en, this message translates to:
  /// **'Rules'**
  String get colRules;

  /// No description provided for @colDignity.
  ///
  /// In en, this message translates to:
  /// **'Dignity'**
  String get colDignity;

  /// No description provided for @colStrength.
  ///
  /// In en, this message translates to:
  /// **'Strength'**
  String get colStrength;

  /// No description provided for @strong.
  ///
  /// In en, this message translates to:
  /// **'Strong'**
  String get strong;

  /// No description provided for @toNurture.
  ///
  /// In en, this message translates to:
  /// **'To nurture'**
  String get toNurture;

  /// No description provided for @savChart.
  ///
  /// In en, this message translates to:
  /// **'Sarvashtakavarga points'**
  String get savChart;

  /// No description provided for @total.
  ///
  /// In en, this message translates to:
  /// **'Total'**
  String get total;

  /// No description provided for @legendStrong.
  ///
  /// In en, this message translates to:
  /// **'30 or more: strength'**
  String get legendStrong;

  /// No description provided for @legendMid.
  ///
  /// In en, this message translates to:
  /// **'25 to 29: give attention'**
  String get legendMid;

  /// No description provided for @legendLow.
  ///
  /// In en, this message translates to:
  /// **'Below 25: plan for it'**
  String get legendLow;

  /// No description provided for @shadbalaTitle.
  ///
  /// In en, this message translates to:
  /// **'Shadbala (ratio to required)'**
  String get shadbalaTitle;

  /// No description provided for @houseScores.
  ///
  /// In en, this message translates to:
  /// **'House scores'**
  String get houseScores;

  /// No description provided for @points.
  ///
  /// In en, this message translates to:
  /// **'points'**
  String get points;

  /// No description provided for @yogasTitle.
  ///
  /// In en, this message translates to:
  /// **'Yogas present'**
  String get yogasTitle;

  /// No description provided for @dashaTimeline.
  ///
  /// In en, this message translates to:
  /// **'Dasha timeline, next 10 years'**
  String get dashaTimeline;

  /// No description provided for @pratyantarList.
  ///
  /// In en, this message translates to:
  /// **'Pratyantar periods, next 12 months'**
  String get pratyantarList;

  /// No description provided for @currentPeriod.
  ///
  /// In en, this message translates to:
  /// **'Current period'**
  String get currentPeriod;

  /// No description provided for @transitsTitle.
  ///
  /// In en, this message translates to:
  /// **'Planets today and in the coming months'**
  String get transitsTitle;

  /// No description provided for @fromLagna.
  ///
  /// In en, this message translates to:
  /// **'From lagna'**
  String get fromLagna;

  /// No description provided for @fromMoon.
  ///
  /// In en, this message translates to:
  /// **'From Moon'**
  String get fromMoon;

  /// No description provided for @colMotion.
  ///
  /// In en, this message translates to:
  /// **'Motion'**
  String get colMotion;

  /// No description provided for @colBindus.
  ///
  /// In en, this message translates to:
  /// **'Bindus'**
  String get colBindus;

  /// No description provided for @colHits.
  ///
  /// In en, this message translates to:
  /// **'Natal points touched'**
  String get colHits;

  /// No description provided for @focusScores.
  ///
  /// In en, this message translates to:
  /// **'Why these planets matter now'**
  String get focusScores;

  /// No description provided for @score.
  ///
  /// In en, this message translates to:
  /// **'Score'**
  String get score;

  /// No description provided for @focusScoresAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Focus-planet scores (astrologer only)'**
  String get focusScoresAstrologer;

  /// No description provided for @strengthFactorsAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Planet strength factors (astrologer view)'**
  String get strengthFactorsAstrologer;

  /// No description provided for @scoreFrom.
  ///
  /// In en, this message translates to:
  /// **'Made up of'**
  String get scoreFrom;

  /// No description provided for @score_dasha_mahadasha.
  ///
  /// In en, this message translates to:
  /// **'Mahadasha lord'**
  String get score_dasha_mahadasha;

  /// No description provided for @score_dasha_antardasha.
  ///
  /// In en, this message translates to:
  /// **'Antardasha lord'**
  String get score_dasha_antardasha;

  /// No description provided for @score_dasha_pratyantar.
  ///
  /// In en, this message translates to:
  /// **'Pratyantar dasha lord'**
  String get score_dasha_pratyantar;

  /// No description provided for @score_dasha_antardasha_coming.
  ///
  /// In en, this message translates to:
  /// **'lord of a coming Antardasha'**
  String get score_dasha_antardasha_coming;

  /// No description provided for @score_natal_hit.
  ///
  /// In en, this message translates to:
  /// **'natal points touched'**
  String get score_natal_hit;

  /// No description provided for @score_double_transit.
  ///
  /// In en, this message translates to:
  /// **'double transit'**
  String get score_double_transit;

  /// No description provided for @score_bindus_high.
  ///
  /// In en, this message translates to:
  /// **'high bindus'**
  String get score_bindus_high;

  /// No description provided for @score_bindus_low.
  ///
  /// In en, this message translates to:
  /// **'low bindus'**
  String get score_bindus_low;

  /// No description provided for @score_natal_yoga.
  ///
  /// In en, this message translates to:
  /// **'natal yoga'**
  String get score_natal_yoga;

  /// No description provided for @score_lagna_lord.
  ///
  /// In en, this message translates to:
  /// **'lagna lord'**
  String get score_lagna_lord;

  /// No description provided for @score_slow_planet.
  ///
  /// In en, this message translates to:
  /// **'slow planet'**
  String get score_slow_planet;

  /// No description provided for @hitConjunct.
  ///
  /// In en, this message translates to:
  /// **'joined'**
  String get hitConjunct;

  /// No description provided for @hitAspect.
  ///
  /// In en, this message translates to:
  /// **'aspect'**
  String get hitAspect;

  /// No description provided for @periodContinues.
  ///
  /// In en, this message translates to:
  /// **'continues'**
  String get periodContinues;

  /// No description provided for @houseScoreKey.
  ///
  /// In en, this message translates to:
  /// **'The /10 is not the bindus alone: it also weighs the house lord\'s dignity, placement, strength and Navamsha, and the planets in or aspecting the house.'**
  String get houseScoreKey;

  /// No description provided for @houseScoreKeyNoTime.
  ///
  /// In en, this message translates to:
  /// **'The /10 is not the bindus alone: it also weighs the house lord\'s dignity and placement, and the planets in or aspecting the house.'**
  String get houseScoreKeyNoTime;

  /// No description provided for @saturnNote_sade_sati.
  ///
  /// In en, this message translates to:
  /// **'A Sade Sati phase: a time for patience and planning.'**
  String get saturnNote_sade_sati;

  /// No description provided for @saturnNote_ashtama_shani.
  ///
  /// In en, this message translates to:
  /// **'An Ashtama Shani phase: a time for preparation and discipline.'**
  String get saturnNote_ashtama_shani;

  /// No description provided for @birthDetails.
  ///
  /// In en, this message translates to:
  /// **'Birth details'**
  String get birthDetails;

  /// No description provided for @currentDasha.
  ///
  /// In en, this message translates to:
  /// **'Current dasha'**
  String get currentDasha;

  /// No description provided for @generatedOn.
  ///
  /// In en, this message translates to:
  /// **'Report date'**
  String get generatedOn;

  /// No description provided for @kundliOf.
  ///
  /// In en, this message translates to:
  /// **'Kundli of {name}'**
  String kundliOf(String name);

  /// No description provided for @page.
  ///
  /// In en, this message translates to:
  /// **'Page'**
  String get page;

  /// No description provided for @shortDisclaimer.
  ///
  /// In en, this message translates to:
  /// **'For guidance; not professional advice.'**
  String get shortDisclaimer;

  /// No description provided for @premium.
  ///
  /// In en, this message translates to:
  /// **'Premium'**
  String get premium;

  /// No description provided for @largerText.
  ///
  /// In en, this message translates to:
  /// **'Larger text'**
  String get largerText;

  /// No description provided for @theme.
  ///
  /// In en, this message translates to:
  /// **'Theme'**
  String get theme;

  /// No description provided for @darkTheme.
  ///
  /// In en, this message translates to:
  /// **'Dark'**
  String get darkTheme;

  /// No description provided for @lightTheme.
  ///
  /// In en, this message translates to:
  /// **'Light'**
  String get lightTheme;

  /// No description provided for @signIn.
  ///
  /// In en, this message translates to:
  /// **'Sign in with email'**
  String get signIn;

  /// No description provided for @email.
  ///
  /// In en, this message translates to:
  /// **'Email'**
  String get email;

  /// No description provided for @sendCode.
  ///
  /// In en, this message translates to:
  /// **'Send code'**
  String get sendCode;

  /// No description provided for @code.
  ///
  /// In en, this message translates to:
  /// **'6-digit code'**
  String get code;

  /// No description provided for @verify.
  ///
  /// In en, this message translates to:
  /// **'Verify'**
  String get verify;

  /// No description provided for @signedIn.
  ///
  /// In en, this message translates to:
  /// **'You are signed in.'**
  String get signedIn;

  /// No description provided for @guestNote.
  ///
  /// In en, this message translates to:
  /// **'Guest kundlis are removed from the server after 7 days.'**
  String get guestNote;

  /// No description provided for @deleteData.
  ///
  /// In en, this message translates to:
  /// **'Delete my data'**
  String get deleteData;

  /// No description provided for @deleteConfirm.
  ///
  /// In en, this message translates to:
  /// **'Delete all profiles and reports for good?'**
  String get deleteConfirm;

  /// No description provided for @deleted.
  ///
  /// In en, this message translates to:
  /// **'All your data has been deleted.'**
  String get deleted;

  /// No description provided for @privacyBody.
  ///
  /// In en, this message translates to:
  /// **'We store your name, birth details, work details, questions and report, only to prepare your kundli and show it again.\n\nIf you use Vastu, the address, the place\'s coordinates, the floor plans and their images are stored too.\n\nBirth details and questions are encrypted. Guest data is deleted after 7 days. Account data stays until you delete it.\n\nWhen the report text is written by an AI service (Anthropic\'s Claude), it receives the calculated data, your gender if given, your work, responsibilities, routine and goals, and the questions you typed. Your name is not sent. Names, birth date, time and place, phone numbers and email addresses in what you typed are removed automatically before sending; this is not perfect, so please do not write them there.\n\nThe privacy centre in Settings deletes everything: a guest\'s data at once, a signed-in account after a waiting period in which you can cancel.\n\nSome records, such as invoices and the money ledger, are kept without your personal details. Backups expire within 14 days.\n\nA kundli file you upload, the signs you enter from it and their explanation are stored encrypted. The file is used only to show and explain it to you (the text of a PDF is read on our server to fill in the birth details form); it is not sent to any outside service. You can delete it at any time from the list on the upload page; deleting your account or erasing your stored data removes it too.\n\nContact: {email}'**
  String privacyBody(String email);

  /// No description provided for @dataCredits.
  ///
  /// In en, this message translates to:
  /// **'Places: GeoNames (CC BY 4.0). Time-zone boundaries: OpenStreetMap contributors (ODbL). Ephemeris: NASA JPL DE440.'**
  String get dataCredits;

  /// No description provided for @tapPlanet.
  ///
  /// In en, this message translates to:
  /// **'Tap a planet to learn about it'**
  String get tapPlanet;

  /// No description provided for @about_sun.
  ///
  /// In en, this message translates to:
  /// **'The Sun stands for confidence and leadership.'**
  String get about_sun;

  /// No description provided for @about_moon.
  ///
  /// In en, this message translates to:
  /// **'The Moon stands for the mind and feelings.'**
  String get about_moon;

  /// No description provided for @about_mars.
  ///
  /// In en, this message translates to:
  /// **'Mars stands for courage and action.'**
  String get about_mars;

  /// No description provided for @about_mercury.
  ///
  /// In en, this message translates to:
  /// **'Mercury stands for intellect and communication.'**
  String get about_mercury;

  /// No description provided for @about_jupiter.
  ///
  /// In en, this message translates to:
  /// **'Jupiter stands for wisdom and growth.'**
  String get about_jupiter;

  /// No description provided for @about_venus.
  ///
  /// In en, this message translates to:
  /// **'Venus stands for relationships and art.'**
  String get about_venus;

  /// No description provided for @about_saturn.
  ///
  /// In en, this message translates to:
  /// **'Saturn stands for discipline and perseverance.'**
  String get about_saturn;

  /// No description provided for @about_rahu.
  ///
  /// In en, this message translates to:
  /// **'Rahu stands for new and unusual paths.'**
  String get about_rahu;

  /// No description provided for @about_ketu.
  ///
  /// In en, this message translates to:
  /// **'Ketu stands for reflection and simplicity.'**
  String get about_ketu;

  /// No description provided for @badCode.
  ///
  /// In en, this message translates to:
  /// **'The code is wrong or has expired.'**
  String get badCode;

  /// No description provided for @tooManyQuestions.
  ///
  /// In en, this message translates to:
  /// **'You can ask at most 5 questions.'**
  String get tooManyQuestions;

  /// No description provided for @pickDate.
  ///
  /// In en, this message translates to:
  /// **'Pick from calendar'**
  String get pickDate;

  /// No description provided for @day.
  ///
  /// In en, this message translates to:
  /// **'Day'**
  String get day;

  /// No description provided for @month.
  ///
  /// In en, this message translates to:
  /// **'Month'**
  String get month;

  /// No description provided for @year.
  ///
  /// In en, this message translates to:
  /// **'Year'**
  String get year;

  /// No description provided for @hour.
  ///
  /// In en, this message translates to:
  /// **'Hour'**
  String get hour;

  /// No description provided for @minute.
  ///
  /// In en, this message translates to:
  /// **'Minute'**
  String get minute;

  /// No description provided for @am.
  ///
  /// In en, this message translates to:
  /// **'AM'**
  String get am;

  /// No description provided for @pm.
  ///
  /// In en, this message translates to:
  /// **'PM'**
  String get pm;

  /// No description provided for @use24h.
  ///
  /// In en, this message translates to:
  /// **'24-hour clock'**
  String get use24h;

  /// No description provided for @savedPeople.
  ///
  /// In en, this message translates to:
  /// **'Saved people'**
  String get savedPeople;

  /// No description provided for @fillFrom.
  ///
  /// In en, this message translates to:
  /// **'Fill from a saved person'**
  String get fillFrom;

  /// No description provided for @newForPerson.
  ///
  /// In en, this message translates to:
  /// **'New kundli for this person'**
  String get newForPerson;

  /// No description provided for @status_queued.
  ///
  /// In en, this message translates to:
  /// **'Analysis in progress'**
  String get status_queued;

  /// No description provided for @status_delayed.
  ///
  /// In en, this message translates to:
  /// **'Analysis delayed'**
  String get status_delayed;

  /// No description provided for @status_ready.
  ///
  /// In en, this message translates to:
  /// **'Ready'**
  String get status_ready;

  /// No description provided for @panchangPlace.
  ///
  /// In en, this message translates to:
  /// **'Panchang place'**
  String get panchangPlace;

  /// No description provided for @sunrise.
  ///
  /// In en, this message translates to:
  /// **'Sunrise'**
  String get sunrise;

  /// No description provided for @sunset.
  ///
  /// In en, this message translates to:
  /// **'Sunset'**
  String get sunset;

  /// No description provided for @close.
  ///
  /// In en, this message translates to:
  /// **'Close'**
  String get close;

  /// No description provided for @chartDescription.
  ///
  /// In en, this message translates to:
  /// **'{house}: {sign}. Planets: {planets}'**
  String chartDescription(String house, String sign, String planets);

  /// No description provided for @noPlanets.
  ///
  /// In en, this message translates to:
  /// **'none'**
  String get noPlanets;

  /// No description provided for @kundliReady.
  ///
  /// In en, this message translates to:
  /// **'Your kundli is ready.'**
  String get kundliReady;

  /// No description provided for @openKundli.
  ///
  /// In en, this message translates to:
  /// **'View kundli'**
  String get openKundli;

  /// No description provided for @needLagna.
  ///
  /// In en, this message translates to:
  /// **'Choose the birth place from the list.'**
  String get needLagna;

  /// No description provided for @topic_career.
  ///
  /// In en, this message translates to:
  /// **'Work and career'**
  String get topic_career;

  /// No description provided for @topic_money.
  ///
  /// In en, this message translates to:
  /// **'Money and savings'**
  String get topic_money;

  /// No description provided for @topic_trading.
  ///
  /// In en, this message translates to:
  /// **'Trading and investing'**
  String get topic_trading;

  /// No description provided for @topic_education.
  ///
  /// In en, this message translates to:
  /// **'Study and learning'**
  String get topic_education;

  /// No description provided for @topic_marriage.
  ///
  /// In en, this message translates to:
  /// **'Marriage and partnership'**
  String get topic_marriage;

  /// No description provided for @topic_children.
  ///
  /// In en, this message translates to:
  /// **'Children'**
  String get topic_children;

  /// No description provided for @topic_home.
  ///
  /// In en, this message translates to:
  /// **'Home and property'**
  String get topic_home;

  /// No description provided for @topic_health.
  ///
  /// In en, this message translates to:
  /// **'Health routine'**
  String get topic_health;

  /// No description provided for @topic_travel.
  ///
  /// In en, this message translates to:
  /// **'Travel'**
  String get topic_travel;

  /// No description provided for @topic_spiritual.
  ///
  /// In en, this message translates to:
  /// **'Spiritual practice'**
  String get topic_spiritual;

  /// No description provided for @topic_timing.
  ///
  /// In en, this message translates to:
  /// **'Timing'**
  String get topic_timing;

  /// No description provided for @chooseTopic.
  ///
  /// In en, this message translates to:
  /// **'What is your question about?'**
  String get chooseTopic;

  /// No description provided for @featureOff.
  ///
  /// In en, this message translates to:
  /// **'This feature is not available right now.'**
  String get featureOff;

  /// No description provided for @needPermission.
  ///
  /// In en, this message translates to:
  /// **'Confirm that you have this person\'s permission to keep their details.'**
  String get needPermission;

  /// No description provided for @badIdToken.
  ///
  /// In en, this message translates to:
  /// **'We could not verify the sign-in. Please try again.'**
  String get badIdToken;

  /// No description provided for @recentSignInNeeded.
  ///
  /// In en, this message translates to:
  /// **'For your safety, please sign in once more.'**
  String get recentSignInNeeded;

  /// No description provided for @identityInUse.
  ///
  /// In en, this message translates to:
  /// **'This is already linked to another account.'**
  String get identityInUse;

  /// No description provided for @identityAlreadySet.
  ///
  /// In en, this message translates to:
  /// **'This account already has one linked.'**
  String get identityAlreadySet;

  /// No description provided for @signInFirst.
  ///
  /// In en, this message translates to:
  /// **'Please sign in first.'**
  String get signInFirst;

  /// No description provided for @forbidden.
  ///
  /// In en, this message translates to:
  /// **'You are not allowed to do this.'**
  String get forbidden;

  /// No description provided for @exportReady.
  ///
  /// In en, this message translates to:
  /// **'The copy of your data is ready.'**
  String get exportReady;

  /// No description provided for @deletionScheduled.
  ///
  /// In en, this message translates to:
  /// **'Your account will be deleted on {date}. You can cancel before then.'**
  String deletionScheduled(String date);

  /// No description provided for @signInTitle.
  ///
  /// In en, this message translates to:
  /// **'Sign in'**
  String get signInTitle;

  /// No description provided for @signInWithPhone.
  ///
  /// In en, this message translates to:
  /// **'Sign in with mobile number'**
  String get signInWithPhone;

  /// No description provided for @addPhone.
  ///
  /// In en, this message translates to:
  /// **'Add a mobile number'**
  String get addPhone;

  /// No description provided for @phoneNumber.
  ///
  /// In en, this message translates to:
  /// **'Mobile number with +91'**
  String get phoneNumber;

  /// No description provided for @badPhone.
  ///
  /// In en, this message translates to:
  /// **'Enter a valid mobile number with the country code.'**
  String get badPhone;

  /// No description provided for @badEmail.
  ///
  /// In en, this message translates to:
  /// **'Enter a valid email address.'**
  String get badEmail;

  /// No description provided for @signOut.
  ///
  /// In en, this message translates to:
  /// **'Sign out'**
  String get signOut;

  /// No description provided for @signedInAs.
  ///
  /// In en, this message translates to:
  /// **'Signed in as {who}.'**
  String signedInAs(String who);

  /// No description provided for @acceptNotice.
  ///
  /// In en, this message translates to:
  /// **'I am 18 or older, and I have read and accept the privacy notice.'**
  String get acceptNotice;

  /// No description provided for @needAccept.
  ///
  /// In en, this message translates to:
  /// **'Tick this box to continue.'**
  String get needAccept;

  /// No description provided for @profiles.
  ///
  /// In en, this message translates to:
  /// **'Profiles'**
  String get profiles;

  /// No description provided for @profilesHelp.
  ///
  /// In en, this message translates to:
  /// **'Keep birth details of family and friends here.'**
  String get profilesHelp;

  /// No description provided for @noProfiles.
  ///
  /// In en, this message translates to:
  /// **'No profiles yet.'**
  String get noProfiles;

  /// No description provided for @addProfile.
  ///
  /// In en, this message translates to:
  /// **'Add profile'**
  String get addProfile;

  /// No description provided for @editProfile.
  ///
  /// In en, this message translates to:
  /// **'Edit profile'**
  String get editProfile;

  /// No description provided for @save.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get save;

  /// No description provided for @saved.
  ///
  /// In en, this message translates to:
  /// **'Saved.'**
  String get saved;

  /// No description provided for @relation.
  ///
  /// In en, this message translates to:
  /// **'Relation to you'**
  String get relation;

  /// No description provided for @rel_self.
  ///
  /// In en, this message translates to:
  /// **'Myself'**
  String get rel_self;

  /// No description provided for @rel_spouse.
  ///
  /// In en, this message translates to:
  /// **'Spouse'**
  String get rel_spouse;

  /// No description provided for @rel_child.
  ///
  /// In en, this message translates to:
  /// **'Child'**
  String get rel_child;

  /// No description provided for @rel_parent.
  ///
  /// In en, this message translates to:
  /// **'Parent'**
  String get rel_parent;

  /// No description provided for @rel_sibling.
  ///
  /// In en, this message translates to:
  /// **'Brother or sister'**
  String get rel_sibling;

  /// No description provided for @rel_relative.
  ///
  /// In en, this message translates to:
  /// **'Relative'**
  String get rel_relative;

  /// No description provided for @rel_friend.
  ///
  /// In en, this message translates to:
  /// **'Friend'**
  String get rel_friend;

  /// No description provided for @rel_other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get rel_other;

  /// No description provided for @permission.
  ///
  /// In en, this message translates to:
  /// **'This person has agreed that their details are kept here.'**
  String get permission;

  /// No description provided for @dailyHoroscope.
  ///
  /// In en, this message translates to:
  /// **'Daily horoscope for this person'**
  String get dailyHoroscope;

  /// No description provided for @horoscopeFor.
  ///
  /// In en, this message translates to:
  /// **'Whose daily horoscope to show me'**
  String get horoscopeFor;

  /// No description provided for @nobody.
  ///
  /// In en, this message translates to:
  /// **'Not chosen'**
  String get nobody;

  /// No description provided for @history.
  ///
  /// In en, this message translates to:
  /// **'Earlier changes'**
  String get history;

  /// No description provided for @noHistory.
  ///
  /// In en, this message translates to:
  /// **'The birth details have not been changed yet.'**
  String get noHistory;

  /// No description provided for @changedOn.
  ///
  /// In en, this message translates to:
  /// **'Changed on {date}'**
  String changedOn(String date);

  /// No description provided for @deleteProfile.
  ///
  /// In en, this message translates to:
  /// **'Delete profile'**
  String get deleteProfile;

  /// No description provided for @deleteProfileAsk.
  ///
  /// In en, this message translates to:
  /// **'Delete this profile and its history?'**
  String get deleteProfileAsk;

  /// No description provided for @consents.
  ///
  /// In en, this message translates to:
  /// **'Consents'**
  String get consents;

  /// No description provided for @consentsHelp.
  ///
  /// In en, this message translates to:
  /// **'You can give or withdraw a consent at any time.'**
  String get consentsHelp;

  /// No description provided for @con_privacy.
  ///
  /// In en, this message translates to:
  /// **'Privacy notice'**
  String get con_privacy;

  /// No description provided for @con_privacy_help.
  ///
  /// In en, this message translates to:
  /// **'Your acceptance of how your data is used.'**
  String get con_privacy_help;

  /// No description provided for @con_storage.
  ///
  /// In en, this message translates to:
  /// **'Storing my details'**
  String get con_storage;

  /// No description provided for @con_storage_help.
  ///
  /// In en, this message translates to:
  /// **'Keep my details to prepare the kundli and show it again.'**
  String get con_storage_help;

  /// No description provided for @con_improve.
  ///
  /// In en, this message translates to:
  /// **'Improving the service'**
  String get con_improve;

  /// No description provided for @con_improve_help.
  ///
  /// In en, this message translates to:
  /// **'Use my anonymised data to improve the service.'**
  String get con_improve_help;

  /// No description provided for @con_marketing.
  ///
  /// In en, this message translates to:
  /// **'Offers and news'**
  String get con_marketing;

  /// No description provided for @con_marketing_help.
  ///
  /// In en, this message translates to:
  /// **'Send me messages about new features and offers.'**
  String get con_marketing_help;

  /// No description provided for @privacyCentre.
  ///
  /// In en, this message translates to:
  /// **'Privacy centre'**
  String get privacyCentre;

  /// No description provided for @exportData.
  ///
  /// In en, this message translates to:
  /// **'A copy of my data'**
  String get exportData;

  /// No description provided for @exportHelp.
  ///
  /// In en, this message translates to:
  /// **'Your data and reports in one zip file.'**
  String get exportHelp;

  /// No description provided for @exportAsk.
  ///
  /// In en, this message translates to:
  /// **'Request a copy'**
  String get exportAsk;

  /// No description provided for @exportPreparing.
  ///
  /// In en, this message translates to:
  /// **'The copy is being prepared. Check again in a little while.'**
  String get exportPreparing;

  /// No description provided for @exportFailed.
  ///
  /// In en, this message translates to:
  /// **'The copy could not be made. Please request it again.'**
  String get exportFailed;

  /// No description provided for @exportDownload.
  ///
  /// In en, this message translates to:
  /// **'Check and download'**
  String get exportDownload;

  /// No description provided for @deleteAccount.
  ///
  /// In en, this message translates to:
  /// **'Delete my account'**
  String get deleteAccount;

  /// No description provided for @deleteAccountHelp.
  ///
  /// In en, this message translates to:
  /// **'Your account and all data are removed for good after a few days\' waiting period. You can cancel during that time.'**
  String get deleteAccountHelp;

  /// No description provided for @deleteAccountAsk.
  ///
  /// In en, this message translates to:
  /// **'Ask for your account to be deleted?'**
  String get deleteAccountAsk;

  /// No description provided for @cancelDeletion.
  ///
  /// In en, this message translates to:
  /// **'Cancel deletion'**
  String get cancelDeletion;

  /// No description provided for @deletionCancelled.
  ///
  /// In en, this message translates to:
  /// **'Account deletion cancelled.'**
  String get deletionCancelled;

  /// No description provided for @inbox.
  ///
  /// In en, this message translates to:
  /// **'Inbox'**
  String get inbox;

  /// No description provided for @emptyInbox.
  ///
  /// In en, this message translates to:
  /// **'No messages yet.'**
  String get emptyInbox;

  /// No description provided for @loadMore.
  ///
  /// In en, this message translates to:
  /// **'Show more'**
  String get loadMore;

  /// No description provided for @unread.
  ///
  /// In en, this message translates to:
  /// **'Unread'**
  String get unread;

  /// No description provided for @otherMessage.
  ///
  /// In en, this message translates to:
  /// **'A notice for you.'**
  String get otherMessage;

  /// No description provided for @notificationSettings.
  ///
  /// In en, this message translates to:
  /// **'Notification settings'**
  String get notificationSettings;

  /// No description provided for @nc_account.
  ///
  /// In en, this message translates to:
  /// **'Account and security (always on)'**
  String get nc_account;

  /// No description provided for @nc_reports.
  ///
  /// In en, this message translates to:
  /// **'Reports'**
  String get nc_reports;

  /// No description provided for @nc_horoscope.
  ///
  /// In en, this message translates to:
  /// **'Horoscope'**
  String get nc_horoscope;

  /// No description provided for @nc_alerts.
  ///
  /// In en, this message translates to:
  /// **'Planet alerts'**
  String get nc_alerts;

  /// No description provided for @nc_consultations.
  ///
  /// In en, this message translates to:
  /// **'Consultations'**
  String get nc_consultations;

  /// No description provided for @nc_offers.
  ///
  /// In en, this message translates to:
  /// **'Offers'**
  String get nc_offers;

  /// No description provided for @quietHours.
  ///
  /// In en, this message translates to:
  /// **'Quiet hours'**
  String get quietHours;

  /// No description provided for @quietHelp.
  ///
  /// In en, this message translates to:
  /// **'No phone notifications during these hours.'**
  String get quietHelp;

  /// No description provided for @quietFrom.
  ///
  /// In en, this message translates to:
  /// **'From {time}'**
  String quietFrom(String time);

  /// No description provided for @quietTo.
  ///
  /// In en, this message translates to:
  /// **'To {time}'**
  String quietTo(String time);

  /// No description provided for @needBoxes.
  ///
  /// In en, this message translates to:
  /// **'Both required boxes must be ticked.'**
  String get needBoxes;

  /// No description provided for @storageAsk.
  ///
  /// In en, this message translates to:
  /// **'To show this again, the name and birth details will be kept on our server. Do you agree? You can withdraw this at any time.'**
  String get storageAsk;

  /// No description provided for @agree.
  ///
  /// In en, this message translates to:
  /// **'I agree'**
  String get agree;

  /// No description provided for @unknownNotice.
  ///
  /// In en, this message translates to:
  /// **'The consent notice has changed. Please try again.'**
  String get unknownNotice;

  /// No description provided for @emailSignInNeeded.
  ///
  /// In en, this message translates to:
  /// **'This email already has an account. Please sign in with the emailed code first.'**
  String get emailSignInNeeded;

  /// No description provided for @storageWithdrawn.
  ///
  /// In en, this message translates to:
  /// **'You withdrew consent to store your details. Tap here if you want your saved profiles and kundlis deleted.'**
  String get storageWithdrawn;

  /// No description provided for @withdrawStorageAsk.
  ///
  /// In en, this message translates to:
  /// **'Nothing new will be saved. Keep the profiles and kundlis already saved, or delete them?'**
  String get withdrawStorageAsk;

  /// No description provided for @keepData.
  ///
  /// In en, this message translates to:
  /// **'Keep them'**
  String get keepData;

  /// No description provided for @eraseStored.
  ///
  /// In en, this message translates to:
  /// **'Delete saved data'**
  String get eraseStored;

  /// No description provided for @eraseStoredAsk.
  ///
  /// In en, this message translates to:
  /// **'Delete all saved profiles and kundlis for good?'**
  String get eraseStoredAsk;

  /// No description provided for @profileNeeded.
  ///
  /// In en, this message translates to:
  /// **'Choose a profile first.'**
  String get profileNeeded;

  /// No description provided for @dateRange.
  ///
  /// In en, this message translates to:
  /// **'This date or range is not supported. Please change it.'**
  String get dateRange;

  /// No description provided for @noSunrise.
  ///
  /// In en, this message translates to:
  /// **'The Sun does not rise or set at this place on that day.'**
  String get noSunrise;

  /// No description provided for @birthTimeNeeded.
  ///
  /// In en, this message translates to:
  /// **'This needs the birth time.'**
  String get birthTimeNeeded;

  /// No description provided for @transitAlert.
  ///
  /// In en, this message translates to:
  /// **'A planetary transit change is coming up.'**
  String get transitAlert;

  /// No description provided for @linkExpired.
  ///
  /// In en, this message translates to:
  /// **'This link no longer works. Please download again from the app.'**
  String get linkExpired;

  /// No description provided for @deletePerson.
  ///
  /// In en, this message translates to:
  /// **'Delete person'**
  String get deletePerson;

  /// No description provided for @deletePersonAsk.
  ///
  /// In en, this message translates to:
  /// **'Delete this saved person and their reports kept on this device?'**
  String get deletePersonAsk;

  /// No description provided for @busy.
  ///
  /// In en, this message translates to:
  /// **'The server is busy. Please try again shortly.'**
  String get busy;

  /// No description provided for @freeTools.
  ///
  /// In en, this message translates to:
  /// **'More free tools'**
  String get freeTools;

  /// No description provided for @horoscope.
  ///
  /// In en, this message translates to:
  /// **'Horoscope'**
  String get horoscope;

  /// No description provided for @horoscopeOf.
  ///
  /// In en, this message translates to:
  /// **'For'**
  String get horoscopeOf;

  /// No description provided for @periodDay.
  ///
  /// In en, this message translates to:
  /// **'Today'**
  String get periodDay;

  /// No description provided for @periodWeek.
  ///
  /// In en, this message translates to:
  /// **'Week'**
  String get periodWeek;

  /// No description provided for @periodMonth.
  ///
  /// In en, this message translates to:
  /// **'Month'**
  String get periodMonth;

  /// No description provided for @periodYear.
  ///
  /// In en, this message translates to:
  /// **'Year'**
  String get periodYear;

  /// No description provided for @festivals.
  ///
  /// In en, this message translates to:
  /// **'Festivals'**
  String get festivals;

  /// No description provided for @matching.
  ///
  /// In en, this message translates to:
  /// **'Matching'**
  String get matching;

  /// No description provided for @muhurta.
  ///
  /// In en, this message translates to:
  /// **'Muhurta'**
  String get muhurta;

  /// No description provided for @learn.
  ///
  /// In en, this message translates to:
  /// **'Learn'**
  String get learn;

  /// No description provided for @annualChart.
  ///
  /// In en, this message translates to:
  /// **'Annual chart'**
  String get annualChart;

  /// No description provided for @upcoming.
  ///
  /// In en, this message translates to:
  /// **'Upcoming dates'**
  String get upcoming;

  /// No description provided for @dashaExplorer.
  ///
  /// In en, this message translates to:
  /// **'Dasha timeline'**
  String get dashaExplorer;

  /// No description provided for @chartViewer.
  ///
  /// In en, this message translates to:
  /// **'Divisional charts'**
  String get chartViewer;

  /// No description provided for @profileTools.
  ///
  /// In en, this message translates to:
  /// **'For this person'**
  String get profileTools;

  /// No description provided for @monthView.
  ///
  /// In en, this message translates to:
  /// **'Month view'**
  String get monthView;

  /// No description provided for @previous.
  ///
  /// In en, this message translates to:
  /// **'Previous'**
  String get previous;

  /// No description provided for @nextOne.
  ///
  /// In en, this message translates to:
  /// **'Next'**
  String get nextOne;

  /// No description provided for @tithi.
  ///
  /// In en, this message translates to:
  /// **'Tithi'**
  String get tithi;

  /// No description provided for @nakshatra.
  ///
  /// In en, this message translates to:
  /// **'Nakshatra'**
  String get nakshatra;

  /// No description provided for @yogaName.
  ///
  /// In en, this message translates to:
  /// **'Yoga'**
  String get yogaName;

  /// No description provided for @karana.
  ///
  /// In en, this message translates to:
  /// **'Karana'**
  String get karana;

  /// No description provided for @moonSign.
  ///
  /// In en, this message translates to:
  /// **'Moon sign'**
  String get moonSign;

  /// No description provided for @moonrise.
  ///
  /// In en, this message translates to:
  /// **'Moonrise'**
  String get moonrise;

  /// No description provided for @moonset.
  ///
  /// In en, this message translates to:
  /// **'Moonset'**
  String get moonset;

  /// No description provided for @dayTimings.
  ///
  /// In en, this message translates to:
  /// **'Times of the day'**
  String get dayTimings;

  /// No description provided for @choghadiya.
  ///
  /// In en, this message translates to:
  /// **'Choghadiya'**
  String get choghadiya;

  /// No description provided for @upto.
  ///
  /// In en, this message translates to:
  /// **'until {time}'**
  String upto(String time);

  /// No description provided for @traditionMr.
  ///
  /// In en, this message translates to:
  /// **'Marathi (Amanta)'**
  String get traditionMr;

  /// No description provided for @traditionHi.
  ///
  /// In en, this message translates to:
  /// **'Hindi (Purnimanta)'**
  String get traditionHi;

  /// No description provided for @personGroom.
  ///
  /// In en, this message translates to:
  /// **'First person (groom)'**
  String get personGroom;

  /// No description provided for @personBride.
  ///
  /// In en, this message translates to:
  /// **'Second person (bride)'**
  String get personBride;

  /// No description provided for @useProfile.
  ///
  /// In en, this message translates to:
  /// **'Saved profile'**
  String get useProfile;

  /// No description provided for @typeDetails.
  ///
  /// In en, this message translates to:
  /// **'Enter details'**
  String get typeDetails;

  /// No description provided for @checkMatch.
  ///
  /// In en, this message translates to:
  /// **'Check the match'**
  String get checkMatch;

  /// No description provided for @matchingNoteHeading.
  ///
  /// In en, this message translates to:
  /// **'Please note'**
  String get matchingNoteHeading;

  /// No description provided for @matchingStarUncertain.
  ///
  /// In en, this message translates to:
  /// **'Without an exact birth time the birth star or Moon sign may differ, so this score is approximate. Check the birth time and match again.'**
  String get matchingStarUncertain;

  /// No description provided for @savedMatches.
  ///
  /// In en, this message translates to:
  /// **'Saved matchings'**
  String get savedMatches;

  /// No description provided for @needBothPeople.
  ///
  /// In en, this message translates to:
  /// **'Complete the details of both people.'**
  String get needBothPeople;

  /// No description provided for @deleteItemAsk.
  ///
  /// In en, this message translates to:
  /// **'Delete this item?'**
  String get deleteItemAsk;

  /// No description provided for @muhKind.
  ///
  /// In en, this message translates to:
  /// **'What for'**
  String get muhKind;

  /// No description provided for @muh_marriage.
  ///
  /// In en, this message translates to:
  /// **'Marriage'**
  String get muh_marriage;

  /// No description provided for @muh_griha_pravesh.
  ///
  /// In en, this message translates to:
  /// **'Griha pravesh'**
  String get muh_griha_pravesh;

  /// No description provided for @muh_vehicle.
  ///
  /// In en, this message translates to:
  /// **'Buying a vehicle'**
  String get muh_vehicle;

  /// No description provided for @muh_business_start.
  ///
  /// In en, this message translates to:
  /// **'Starting a business'**
  String get muh_business_start;

  /// No description provided for @muh_naming.
  ///
  /// In en, this message translates to:
  /// **'Naming'**
  String get muh_naming;

  /// No description provided for @muh_travel.
  ///
  /// In en, this message translates to:
  /// **'Travel'**
  String get muh_travel;

  /// No description provided for @muh_property.
  ///
  /// In en, this message translates to:
  /// **'Buying property'**
  String get muh_property;

  /// No description provided for @dateFrom.
  ///
  /// In en, this message translates to:
  /// **'From {date}'**
  String dateFrom(String date);

  /// No description provided for @dateTo.
  ///
  /// In en, this message translates to:
  /// **'To {date}'**
  String dateTo(String date);

  /// No description provided for @forProfiles.
  ///
  /// In en, this message translates to:
  /// **'Check the Moon for (up to 4)'**
  String get forProfiles;

  /// No description provided for @findTimes.
  ///
  /// In en, this message translates to:
  /// **'Find times'**
  String get findTimes;

  /// No description provided for @saveSearch.
  ///
  /// In en, this message translates to:
  /// **'Save this search'**
  String get saveSearch;

  /// No description provided for @savedSearches.
  ///
  /// In en, this message translates to:
  /// **'Saved searches'**
  String get savedSearches;

  /// No description provided for @placeNeeded.
  ///
  /// In en, this message translates to:
  /// **'Choose a place first.'**
  String get placeNeeded;

  /// No description provided for @dashaVimshottari.
  ///
  /// In en, this message translates to:
  /// **'Vimshottari'**
  String get dashaVimshottari;

  /// No description provided for @dashaYogini.
  ///
  /// In en, this message translates to:
  /// **'Yogini'**
  String get dashaYogini;

  /// No description provided for @dashaChar.
  ///
  /// In en, this message translates to:
  /// **'Char'**
  String get dashaChar;

  /// No description provided for @runningNow.
  ///
  /// In en, this message translates to:
  /// **'Running now'**
  String get runningNow;

  /// No description provided for @yogini_mangala.
  ///
  /// In en, this message translates to:
  /// **'Mangala'**
  String get yogini_mangala;

  /// No description provided for @yogini_pingala.
  ///
  /// In en, this message translates to:
  /// **'Pingala'**
  String get yogini_pingala;

  /// No description provided for @yogini_dhanya.
  ///
  /// In en, this message translates to:
  /// **'Dhanya'**
  String get yogini_dhanya;

  /// No description provided for @yogini_bhramari.
  ///
  /// In en, this message translates to:
  /// **'Bhramari'**
  String get yogini_bhramari;

  /// No description provided for @yogini_bhadrika.
  ///
  /// In en, this message translates to:
  /// **'Bhadrika'**
  String get yogini_bhadrika;

  /// No description provided for @yogini_ulka.
  ///
  /// In en, this message translates to:
  /// **'Ulka'**
  String get yogini_ulka;

  /// No description provided for @yogini_siddha.
  ///
  /// In en, this message translates to:
  /// **'Siddha'**
  String get yogini_siddha;

  /// No description provided for @yogini_sankata.
  ///
  /// In en, this message translates to:
  /// **'Sankata'**
  String get yogini_sankata;

  /// No description provided for @chalitChart.
  ///
  /// In en, this message translates to:
  /// **'Bhava chalit'**
  String get chalitChart;

  /// No description provided for @division.
  ///
  /// In en, this message translates to:
  /// **'Division'**
  String get division;

  /// No description provided for @chalitShifted.
  ///
  /// In en, this message translates to:
  /// **'House differs from the sign chart'**
  String get chalitShifted;

  /// No description provided for @placeLabel.
  ///
  /// In en, this message translates to:
  /// **'Place (city, taluka or village)'**
  String get placeLabel;

  /// No description provided for @ageNeeded.
  ///
  /// In en, this message translates to:
  /// **'Please confirm that you are 18 or older to buy.'**
  String get ageNeeded;

  /// No description provided for @priceUnavailable.
  ///
  /// In en, this message translates to:
  /// **'This is not on sale right now.'**
  String get priceUnavailable;

  /// No description provided for @paymentsUnavailable.
  ///
  /// In en, this message translates to:
  /// **'Payments are not available right now. Please try again later.'**
  String get paymentsUnavailable;

  /// No description provided for @paymentPathBlocked.
  ///
  /// In en, this message translates to:
  /// **'This cannot be bought on this device.'**
  String get paymentPathBlocked;

  /// No description provided for @purchaseRefunded.
  ///
  /// In en, this message translates to:
  /// **'This purchase could not be completed. Your money will be returned.'**
  String get purchaseRefunded;

  /// No description provided for @paymentCancelled.
  ///
  /// In en, this message translates to:
  /// **'The payment was not completed.'**
  String get paymentCancelled;

  /// No description provided for @paymentFailed.
  ///
  /// In en, this message translates to:
  /// **'The payment could not be made. Please try again.'**
  String get paymentFailed;

  /// No description provided for @paymentPending.
  ///
  /// In en, this message translates to:
  /// **'The payment is still pending. The purchase appears here once it completes.'**
  String get paymentPending;

  /// No description provided for @paymentConfirming.
  ///
  /// In en, this message translates to:
  /// **'It appears here once the payment is confirmed.'**
  String get paymentConfirming;

  /// No description provided for @quoteExpired.
  ///
  /// In en, this message translates to:
  /// **'The price needs to be checked again. Please try once more.'**
  String get quoteExpired;

  /// No description provided for @badCoupon.
  ///
  /// In en, this message translates to:
  /// **'This coupon code does not apply.'**
  String get badCoupon;

  /// No description provided for @badAmount.
  ///
  /// In en, this message translates to:
  /// **'This amount is not allowed.'**
  String get badAmount;

  /// No description provided for @badSignature.
  ///
  /// In en, this message translates to:
  /// **'The request could not be verified.'**
  String get badSignature;

  /// No description provided for @tryAgain.
  ///
  /// In en, this message translates to:
  /// **'Please try again in a little while.'**
  String get tryAgain;

  /// No description provided for @idempotencyKeyNeeded.
  ///
  /// In en, this message translates to:
  /// **'The request is incomplete. Please update the app.'**
  String get idempotencyKeyNeeded;

  /// No description provided for @idempotencyKeyReused.
  ///
  /// In en, this message translates to:
  /// **'This request was already sent with different details.'**
  String get idempotencyKeyReused;

  /// No description provided for @purchaseNotVerified.
  ///
  /// In en, this message translates to:
  /// **'The purchase could not be verified.'**
  String get purchaseNotVerified;

  /// No description provided for @alreadyProcessed.
  ///
  /// In en, this message translates to:
  /// **'This transaction was already recorded.'**
  String get alreadyProcessed;

  /// No description provided for @refundTooLarge.
  ///
  /// In en, this message translates to:
  /// **'The refund is more than what can be returned.'**
  String get refundTooLarge;

  /// No description provided for @storeRefundOnly.
  ///
  /// In en, this message translates to:
  /// **'This purchase can only be refunded through the app store.'**
  String get storeRefundOnly;

  /// No description provided for @refundPending.
  ///
  /// In en, this message translates to:
  /// **'A refund is still being processed.'**
  String get refundPending;

  /// No description provided for @adjustmentTooLarge.
  ///
  /// In en, this message translates to:
  /// **'The amount is over the limit.'**
  String get adjustmentTooLarge;

  /// No description provided for @walletBalanceLow.
  ///
  /// In en, this message translates to:
  /// **'There is not enough wallet credit for this purchase.'**
  String get walletBalanceLow;

  /// No description provided for @walletBalance.
  ///
  /// In en, this message translates to:
  /// **'Use your wallet credit or ask for a refund before deleting the account.'**
  String get walletBalance;

  /// No description provided for @activeSubscription.
  ///
  /// In en, this message translates to:
  /// **'You already have a running subscription.'**
  String get activeSubscription;

  /// No description provided for @planUnavailable.
  ///
  /// In en, this message translates to:
  /// **'This plan is not available right now.'**
  String get planUnavailable;

  /// No description provided for @cancelInStore.
  ///
  /// In en, this message translates to:
  /// **'Cancel this subscription in the app store.'**
  String get cancelInStore;

  /// No description provided for @reportNotReady.
  ///
  /// In en, this message translates to:
  /// **'The report is not ready yet.'**
  String get reportNotReady;

  /// No description provided for @questionNeeded.
  ///
  /// In en, this message translates to:
  /// **'Write at least one question for this report.'**
  String get questionNeeded;

  /// No description provided for @paymentReceived.
  ///
  /// In en, this message translates to:
  /// **'We have received your payment.'**
  String get paymentReceived;

  /// No description provided for @refundDone.
  ///
  /// In en, this message translates to:
  /// **'Your refund has been sent.'**
  String get refundDone;

  /// No description provided for @reportReady.
  ///
  /// In en, this message translates to:
  /// **'Your report is ready.'**
  String get reportReady;

  /// No description provided for @walletRecharge.
  ///
  /// In en, this message translates to:
  /// **'Wallet recharge'**
  String get walletRecharge;

  /// No description provided for @refundTermsDigital.
  ///
  /// In en, this message translates to:
  /// **'A full refund is given if the report cannot be prepared.'**
  String get refundTermsDigital;

  /// No description provided for @refundTermsSubscription.
  ///
  /// In en, this message translates to:
  /// **'You can cancel at any time; it stays on until the end of the paid period.'**
  String get refundTermsSubscription;

  /// No description provided for @refundTermsWallet.
  ///
  /// In en, this message translates to:
  /// **'Unused credit can be refunded.'**
  String get refundTermsWallet;

  /// No description provided for @reportCareer.
  ///
  /// In en, this message translates to:
  /// **'Career report'**
  String get reportCareer;

  /// No description provided for @reportCareerAbout.
  ///
  /// In en, this message translates to:
  /// **'Detailed guidance on work, money and learning.'**
  String get reportCareerAbout;

  /// No description provided for @reportFamily.
  ///
  /// In en, this message translates to:
  /// **'Family report'**
  String get reportFamily;

  /// No description provided for @reportFamilyAbout.
  ///
  /// In en, this message translates to:
  /// **'Guidance on family, mind and daily routine.'**
  String get reportFamilyAbout;

  /// No description provided for @reportYear.
  ///
  /// In en, this message translates to:
  /// **'Year ahead report'**
  String get reportYear;

  /// No description provided for @reportYearAbout.
  ///
  /// In en, this message translates to:
  /// **'Current transits and a plan for the next twelve months.'**
  String get reportYearAbout;

  /// No description provided for @reportQuestions.
  ///
  /// In en, this message translates to:
  /// **'Questions report'**
  String get reportQuestions;

  /// No description provided for @reportQuestionsAbout.
  ///
  /// In en, this message translates to:
  /// **'Answers to up to five of your questions from your chart.'**
  String get reportQuestionsAbout;

  /// No description provided for @reportVastu.
  ///
  /// In en, this message translates to:
  /// **'Vastu report'**
  String get reportVastu;

  /// No description provided for @planMonthly.
  ///
  /// In en, this message translates to:
  /// **'Monthly plan'**
  String get planMonthly;

  /// No description provided for @planYearly.
  ///
  /// In en, this message translates to:
  /// **'Yearly plan'**
  String get planYearly;

  /// No description provided for @reportPending.
  ///
  /// In en, this message translates to:
  /// **'A report you paid for is not delivered yet. You can delete the account once it is ready or refunded.'**
  String get reportPending;

  /// No description provided for @reportOrdered.
  ///
  /// In en, this message translates to:
  /// **'A report you paid for this property is still being prepared. You can buy another once you have it.'**
  String get reportOrdered;

  /// No description provided for @notYourself.
  ///
  /// In en, this message translates to:
  /// **'You cannot do this on your own account.'**
  String get notYourself;

  /// No description provided for @refundNotPending.
  ///
  /// In en, this message translates to:
  /// **'This refund is not pending.'**
  String get refundNotPending;

  /// No description provided for @paidReports.
  ///
  /// In en, this message translates to:
  /// **'Detailed reports'**
  String get paidReports;

  /// No description provided for @myReports.
  ///
  /// In en, this message translates to:
  /// **'My reports'**
  String get myReports;

  /// No description provided for @orderReport.
  ///
  /// In en, this message translates to:
  /// **'Order this report'**
  String get orderReport;

  /// No description provided for @taxAtCheckout.
  ///
  /// In en, this message translates to:
  /// **'Tax details are shown at the next step'**
  String get taxAtCheckout;

  /// No description provided for @chooseProfile.
  ///
  /// In en, this message translates to:
  /// **'Whose report?'**
  String get chooseProfile;

  /// No description provided for @noProfileForReport.
  ///
  /// In en, this message translates to:
  /// **'First save a profile with birth details for the report.'**
  String get noProfileForReport;

  /// No description provided for @questionShort.
  ///
  /// In en, this message translates to:
  /// **'Each question needs at least 3 characters.'**
  String get questionShort;

  /// No description provided for @couponOptional.
  ///
  /// In en, this message translates to:
  /// **'Coupon code (optional)'**
  String get couponOptional;

  /// No description provided for @seePrice.
  ///
  /// In en, this message translates to:
  /// **'See the price'**
  String get seePrice;

  /// No description provided for @priceSummary.
  ///
  /// In en, this message translates to:
  /// **'Price details'**
  String get priceSummary;

  /// No description provided for @price.
  ///
  /// In en, this message translates to:
  /// **'Price'**
  String get price;

  /// No description provided for @discount.
  ///
  /// In en, this message translates to:
  /// **'Discount'**
  String get discount;

  /// No description provided for @taxIncluded.
  ///
  /// In en, this message translates to:
  /// **'Tax {percent}% (included)'**
  String taxIncluded(String percent);

  /// No description provided for @taxAdded.
  ///
  /// In en, this message translates to:
  /// **'Tax {percent}%'**
  String taxAdded(String percent);

  /// No description provided for @refundTerms.
  ///
  /// In en, this message translates to:
  /// **'Refund terms'**
  String get refundTerms;

  /// No description provided for @paymentsNotYet.
  ///
  /// In en, this message translates to:
  /// **'Payments are not available yet. You have not been charged.'**
  String get paymentsNotYet;

  /// No description provided for @payAmount.
  ///
  /// In en, this message translates to:
  /// **'Pay {amount}'**
  String payAmount(String amount);

  /// No description provided for @payFromWallet.
  ///
  /// In en, this message translates to:
  /// **'Pay from wallet (balance {balance})'**
  String payFromWallet(String balance);

  /// No description provided for @ageTitle.
  ///
  /// In en, this message translates to:
  /// **'Confirm your age'**
  String get ageTitle;

  /// No description provided for @ageAsk.
  ///
  /// In en, this message translates to:
  /// **'You must be 18 or older to buy.'**
  String get ageAsk;

  /// No description provided for @ageYes.
  ///
  /// In en, this message translates to:
  /// **'I am 18 or older'**
  String get ageYes;

  /// No description provided for @noReports.
  ///
  /// In en, this message translates to:
  /// **'No reports ordered yet.'**
  String get noReports;

  /// No description provided for @refresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get refresh;

  /// No description provided for @orderAwaitingPayment.
  ///
  /// In en, this message translates to:
  /// **'Waiting for payment'**
  String get orderAwaitingPayment;

  /// No description provided for @orderPreparing.
  ///
  /// In en, this message translates to:
  /// **'Being prepared'**
  String get orderPreparing;

  /// No description provided for @orderReady.
  ///
  /// In en, this message translates to:
  /// **'Ready'**
  String get orderReady;

  /// No description provided for @orderFailed.
  ///
  /// In en, this message translates to:
  /// **'Could not be prepared'**
  String get orderFailed;

  /// No description provided for @orderRefunded.
  ///
  /// In en, this message translates to:
  /// **'Refunded'**
  String get orderRefunded;

  /// No description provided for @wallet.
  ///
  /// In en, this message translates to:
  /// **'Wallet'**
  String get wallet;

  /// No description provided for @walletBalanceTitle.
  ///
  /// In en, this message translates to:
  /// **'Balance'**
  String get walletBalanceTitle;

  /// No description provided for @addMoney.
  ///
  /// In en, this message translates to:
  /// **'Add money'**
  String get addMoney;

  /// No description provided for @creditPromo.
  ///
  /// In en, this message translates to:
  /// **'Gift credit'**
  String get creditPromo;

  /// No description provided for @creditPlay.
  ///
  /// In en, this message translates to:
  /// **'Added through Google Play'**
  String get creditPlay;

  /// No description provided for @creditAdded.
  ///
  /// In en, this message translates to:
  /// **'Added credit'**
  String get creditAdded;

  /// No description provided for @invoices.
  ///
  /// In en, this message translates to:
  /// **'Invoices'**
  String get invoices;

  /// No description provided for @invoice.
  ///
  /// In en, this message translates to:
  /// **'Tax invoice'**
  String get invoice;

  /// No description provided for @noInvoices.
  ///
  /// In en, this message translates to:
  /// **'No invoices yet.'**
  String get noInvoices;

  /// No description provided for @invoiceNumber.
  ///
  /// In en, this message translates to:
  /// **'Invoice number'**
  String get invoiceNumber;

  /// No description provided for @date.
  ///
  /// In en, this message translates to:
  /// **'Date'**
  String get date;

  /// No description provided for @seller.
  ///
  /// In en, this message translates to:
  /// **'Seller'**
  String get seller;

  /// No description provided for @buyer.
  ///
  /// In en, this message translates to:
  /// **'Buyer'**
  String get buyer;

  /// No description provided for @taxableValue.
  ///
  /// In en, this message translates to:
  /// **'Taxable value'**
  String get taxableValue;

  /// No description provided for @creditNote.
  ///
  /// In en, this message translates to:
  /// **'Credit note'**
  String get creditNote;

  /// No description provided for @refunded.
  ///
  /// In en, this message translates to:
  /// **'Refunded'**
  String get refunded;

  /// No description provided for @plans.
  ///
  /// In en, this message translates to:
  /// **'Plans'**
  String get plans;

  /// No description provided for @everyDays.
  ///
  /// In en, this message translates to:
  /// **'every {days} days'**
  String everyDays(String days);

  /// No description provided for @choosePlan.
  ///
  /// In en, this message translates to:
  /// **'Choose this plan'**
  String get choosePlan;

  /// No description provided for @mySubscription.
  ///
  /// In en, this message translates to:
  /// **'My subscription'**
  String get mySubscription;

  /// No description provided for @noSubscription.
  ///
  /// In en, this message translates to:
  /// **'You have no subscription.'**
  String get noSubscription;

  /// No description provided for @subActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get subActive;

  /// No description provided for @subCancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get subCancelled;

  /// No description provided for @subEnded.
  ///
  /// In en, this message translates to:
  /// **'Ended'**
  String get subEnded;

  /// No description provided for @subHalted.
  ///
  /// In en, this message translates to:
  /// **'Paused because a payment failed'**
  String get subHalted;

  /// No description provided for @renewsOn.
  ///
  /// In en, this message translates to:
  /// **'Renews on {date}'**
  String renewsOn(String date);

  /// No description provided for @endsOn.
  ///
  /// In en, this message translates to:
  /// **'Ends on {date}'**
  String endsOn(String date);

  /// No description provided for @cancelSubscription.
  ///
  /// In en, this message translates to:
  /// **'Cancel subscription'**
  String get cancelSubscription;

  /// No description provided for @cancelSubscriptionAsk.
  ///
  /// In en, this message translates to:
  /// **'Renewal will stop. The plan stays on until the end of the paid period.'**
  String get cancelSubscriptionAsk;

  /// No description provided for @sessionNotRequested.
  ///
  /// In en, this message translates to:
  /// **'This request is no longer open.'**
  String get sessionNotRequested;

  /// No description provided for @sessionNotActive.
  ///
  /// In en, this message translates to:
  /// **'The session is not running right now.'**
  String get sessionNotActive;

  /// No description provided for @badMessage.
  ///
  /// In en, this message translates to:
  /// **'That message could not be sent.'**
  String get badMessage;

  /// No description provided for @notAstrologer.
  ///
  /// In en, this message translates to:
  /// **'This is only for astrologers.'**
  String get notAstrologer;

  /// No description provided for @alreadyApplied.
  ///
  /// In en, this message translates to:
  /// **'You have already applied.'**
  String get alreadyApplied;

  /// No description provided for @badSkill.
  ///
  /// In en, this message translates to:
  /// **'That specialisation name is not valid.'**
  String get badSkill;

  /// No description provided for @contentNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'Contact details, guarantees and claims of cure are not allowed here.'**
  String get contentNotAllowed;

  /// No description provided for @wrongStatus.
  ///
  /// In en, this message translates to:
  /// **'This cannot be done at the current stage.'**
  String get wrongStatus;

  /// No description provided for @badTest.
  ///
  /// In en, this message translates to:
  /// **'Please answer for all three charts.'**
  String get badTest;

  /// No description provided for @agreementNeeded.
  ///
  /// In en, this message translates to:
  /// **'Please read and accept the current agreement.'**
  String get agreementNeeded;

  /// No description provided for @rateOutOfRange.
  ///
  /// In en, this message translates to:
  /// **'The rate must be within the allowed limits.'**
  String get rateOutOfRange;

  /// No description provided for @notApproved.
  ///
  /// In en, this message translates to:
  /// **'This needs approval and completed KYC.'**
  String get notApproved;

  /// No description provided for @badSlot.
  ///
  /// In en, this message translates to:
  /// **'A slot must start before it ends.'**
  String get badSlot;

  /// No description provided for @sessionBusy.
  ///
  /// In en, this message translates to:
  /// **'You or the astrologer already have a session in progress.'**
  String get sessionBusy;

  /// No description provided for @astrologerOffline.
  ///
  /// In en, this message translates to:
  /// **'The astrologer is not online right now.'**
  String get astrologerOffline;

  /// No description provided for @deletionCancelledByStaff.
  ///
  /// In en, this message translates to:
  /// **'The account deletion that our team started has been cancelled.'**
  String get deletionCancelledByStaff;

  /// No description provided for @previewNoticeOutdated.
  ///
  /// In en, this message translates to:
  /// **'The consent text has changed. Please update the app.'**
  String get previewNoticeOutdated;

  /// No description provided for @shareConsentNeeded.
  ///
  /// In en, this message translates to:
  /// **'Your consent is needed to share the chart.'**
  String get shareConsentNeeded;

  /// No description provided for @disputeNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'A dispute can no longer be raised for this session.'**
  String get disputeNotAllowed;

  /// No description provided for @disputeResolved.
  ///
  /// In en, this message translates to:
  /// **'Your dispute has been decided.'**
  String get disputeResolved;

  /// No description provided for @payoutNotPending.
  ///
  /// In en, this message translates to:
  /// **'This payout can no longer be changed.'**
  String get payoutNotPending;

  /// No description provided for @payoutNotReady.
  ///
  /// In en, this message translates to:
  /// **'The payout needs approval and completed KYC.'**
  String get payoutNotReady;

  /// No description provided for @reviewNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'You can review only after a paid session.'**
  String get reviewNotAllowed;

  /// No description provided for @alreadyReviewed.
  ///
  /// In en, this message translates to:
  /// **'You have already reviewed this session.'**
  String get alreadyReviewed;

  /// No description provided for @alreadyReplied.
  ///
  /// In en, this message translates to:
  /// **'You have already replied.'**
  String get alreadyReplied;

  /// No description provided for @summaryNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'A summary cannot be sent now.'**
  String get summaryNotAllowed;

  /// No description provided for @approvalIncomplete.
  ///
  /// In en, this message translates to:
  /// **'The test, interview and agreement must be complete.'**
  String get approvalIncomplete;

  /// No description provided for @badScores.
  ///
  /// In en, this message translates to:
  /// **'Score every criterion within its range.'**
  String get badScores;

  /// No description provided for @badSetting.
  ///
  /// In en, this message translates to:
  /// **'That setting is not valid.'**
  String get badSetting;

  /// No description provided for @sessionOpen.
  ///
  /// In en, this message translates to:
  /// **'End your session before deleting the account.'**
  String get sessionOpen;

  /// No description provided for @disputeOpen.
  ///
  /// In en, this message translates to:
  /// **'The account can be deleted once the dispute is decided.'**
  String get disputeOpen;

  /// No description provided for @earningsPending.
  ///
  /// In en, this message translates to:
  /// **'The account can be deleted after your earnings are paid.'**
  String get earningsPending;

  /// No description provided for @sessionAccepted.
  ///
  /// In en, this message translates to:
  /// **'The astrologer accepted your request.'**
  String get sessionAccepted;

  /// No description provided for @sessionDeclined.
  ///
  /// In en, this message translates to:
  /// **'The astrologer cannot take your request right now.'**
  String get sessionDeclined;

  /// No description provided for @sessionExpired.
  ///
  /// In en, this message translates to:
  /// **'The request was not answered. Nothing was charged.'**
  String get sessionExpired;

  /// No description provided for @sessionEnded.
  ///
  /// In en, this message translates to:
  /// **'The session has ended.'**
  String get sessionEnded;

  /// No description provided for @consultRequest.
  ///
  /// In en, this message translates to:
  /// **'You have a new consultation request.'**
  String get consultRequest;

  /// No description provided for @summaryReady.
  ///
  /// In en, this message translates to:
  /// **'The summary of your session is ready.'**
  String get summaryReady;

  /// No description provided for @payoutPaid.
  ///
  /// In en, this message translates to:
  /// **'Your payout has been sent.'**
  String get payoutPaid;

  /// No description provided for @astrologerStatus.
  ///
  /// In en, this message translates to:
  /// **'The status of your application has changed.'**
  String get astrologerStatus;

  /// No description provided for @interviewScheduled.
  ///
  /// In en, this message translates to:
  /// **'Your interview has been scheduled.'**
  String get interviewScheduled;

  /// No description provided for @summaryTemplateGuidance.
  ///
  /// In en, this message translates to:
  /// **'Today we looked at these topics. Your next steps: …'**
  String get summaryTemplateGuidance;

  /// No description provided for @summaryTemplateFollowUp.
  ///
  /// In en, this message translates to:
  /// **'Before we meet again, try this and note what changes: …'**
  String get summaryTemplateFollowUp;

  /// No description provided for @nothingToSettle.
  ///
  /// In en, this message translates to:
  /// **'There is nothing left to settle.'**
  String get nothingToSettle;

  /// No description provided for @consultTitle.
  ///
  /// In en, this message translates to:
  /// **'Talk to an astrologer'**
  String get consultTitle;

  /// No description provided for @consultHistory.
  ///
  /// In en, this message translates to:
  /// **'My consultations'**
  String get consultHistory;

  /// No description provided for @forAstrologers.
  ///
  /// In en, this message translates to:
  /// **'Work as an astrologer'**
  String get forAstrologers;

  /// No description provided for @consultOff.
  ///
  /// In en, this message translates to:
  /// **'Consultations are not open at the moment.'**
  String get consultOff;

  /// No description provided for @filters.
  ///
  /// In en, this message translates to:
  /// **'Filters'**
  String get filters;

  /// No description provided for @searchName.
  ///
  /// In en, this message translates to:
  /// **'Search by name'**
  String get searchName;

  /// No description provided for @anyLanguage.
  ///
  /// In en, this message translates to:
  /// **'Any language'**
  String get anyLanguage;

  /// No description provided for @anySkill.
  ///
  /// In en, this message translates to:
  /// **'Any subject'**
  String get anySkill;

  /// No description provided for @anyPrice.
  ///
  /// In en, this message translates to:
  /// **'Any rate'**
  String get anyPrice;

  /// No description provided for @upToRate.
  ///
  /// In en, this message translates to:
  /// **'Up to {rate}/min'**
  String upToRate(String rate);

  /// No description provided for @anyRating.
  ///
  /// In en, this message translates to:
  /// **'Any rating'**
  String get anyRating;

  /// No description provided for @ratingAtLeast.
  ///
  /// In en, this message translates to:
  /// **'{stars}★ and up'**
  String ratingAtLeast(String stars);

  /// No description provided for @onlineOnly.
  ///
  /// In en, this message translates to:
  /// **'Online only'**
  String get onlineOnly;

  /// No description provided for @favouritesOnly.
  ///
  /// In en, this message translates to:
  /// **'Favourites'**
  String get favouritesOnly;

  /// No description provided for @sortBy.
  ///
  /// In en, this message translates to:
  /// **'Sort by'**
  String get sortBy;

  /// No description provided for @sortRating.
  ///
  /// In en, this message translates to:
  /// **'Rating'**
  String get sortRating;

  /// No description provided for @sortPriceLow.
  ///
  /// In en, this message translates to:
  /// **'Lowest rate'**
  String get sortPriceLow;

  /// No description provided for @sortPriceHigh.
  ///
  /// In en, this message translates to:
  /// **'Highest rate'**
  String get sortPriceHigh;

  /// No description provided for @sortExperience.
  ///
  /// In en, this message translates to:
  /// **'Experience'**
  String get sortExperience;

  /// No description provided for @noAstrologers.
  ///
  /// In en, this message translates to:
  /// **'No astrologer matches these filters.'**
  String get noAstrologers;

  /// No description provided for @statusOnline.
  ///
  /// In en, this message translates to:
  /// **'Online'**
  String get statusOnline;

  /// No description provided for @statusBusy.
  ///
  /// In en, this message translates to:
  /// **'Busy'**
  String get statusBusy;

  /// No description provided for @statusOffline.
  ///
  /// In en, this message translates to:
  /// **'Offline'**
  String get statusOffline;

  /// No description provided for @verified.
  ///
  /// In en, this message translates to:
  /// **'Verified'**
  String get verified;

  /// No description provided for @perMinute.
  ///
  /// In en, this message translates to:
  /// **'{rate} per minute'**
  String perMinute(String rate);

  /// No description provided for @yearsExperience.
  ///
  /// In en, this message translates to:
  /// **'Experience: {years} years'**
  String yearsExperience(String years);

  /// No description provided for @noRating.
  ///
  /// In en, this message translates to:
  /// **'No ratings yet'**
  String get noRating;

  /// No description provided for @addFavourite.
  ///
  /// In en, this message translates to:
  /// **'Add to favourites'**
  String get addFavourite;

  /// No description provided for @removeFavourite.
  ///
  /// In en, this message translates to:
  /// **'Remove from favourites'**
  String get removeFavourite;

  /// No description provided for @reviews.
  ///
  /// In en, this message translates to:
  /// **'Reviews'**
  String get reviews;

  /// No description provided for @noReviews.
  ///
  /// In en, this message translates to:
  /// **'No reviews yet.'**
  String get noReviews;

  /// No description provided for @replyFromAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Astrologer\'s reply'**
  String get replyFromAstrologer;

  /// No description provided for @availability.
  ///
  /// In en, this message translates to:
  /// **'Available hours (IST)'**
  String get availability;

  /// No description provided for @day0.
  ///
  /// In en, this message translates to:
  /// **'Monday'**
  String get day0;

  /// No description provided for @day1.
  ///
  /// In en, this message translates to:
  /// **'Tuesday'**
  String get day1;

  /// No description provided for @day2.
  ///
  /// In en, this message translates to:
  /// **'Wednesday'**
  String get day2;

  /// No description provided for @day3.
  ///
  /// In en, this message translates to:
  /// **'Thursday'**
  String get day3;

  /// No description provided for @day4.
  ///
  /// In en, this message translates to:
  /// **'Friday'**
  String get day4;

  /// No description provided for @day5.
  ///
  /// In en, this message translates to:
  /// **'Saturday'**
  String get day5;

  /// No description provided for @day6.
  ///
  /// In en, this message translates to:
  /// **'Sunday'**
  String get day6;

  /// No description provided for @skill_vedic.
  ///
  /// In en, this message translates to:
  /// **'Vedic'**
  String get skill_vedic;

  /// No description provided for @skill_kp.
  ///
  /// In en, this message translates to:
  /// **'KP'**
  String get skill_kp;

  /// No description provided for @skill_jaimini.
  ///
  /// In en, this message translates to:
  /// **'Jaimini'**
  String get skill_jaimini;

  /// No description provided for @skill_lal_kitab.
  ///
  /// In en, this message translates to:
  /// **'Lal Kitab'**
  String get skill_lal_kitab;

  /// No description provided for @requestChat.
  ///
  /// In en, this message translates to:
  /// **'Request a chat'**
  String get requestChat;

  /// No description provided for @minimumNeeded.
  ///
  /// In en, this message translates to:
  /// **'Starting needs credit for at least {minutes} minutes ({amount}).'**
  String minimumNeeded(String minutes, String amount);

  /// No description provided for @shareChart.
  ///
  /// In en, this message translates to:
  /// **'Share a kundli'**
  String get shareChart;

  /// No description provided for @shareNone.
  ///
  /// In en, this message translates to:
  /// **'Do not share'**
  String get shareNone;

  /// No description provided for @shareConsent.
  ///
  /// In en, this message translates to:
  /// **'I agree that the astrologer may see these birth details and kundli for this session.'**
  String get shareConsent;

  /// No description provided for @stopSharing.
  ///
  /// In en, this message translates to:
  /// **'Stop sharing'**
  String get stopSharing;

  /// No description provided for @sharedNow.
  ///
  /// In en, this message translates to:
  /// **'Your kundli is visible to the astrologer.'**
  String get sharedNow;

  /// No description provided for @previewConsent.
  ///
  /// In en, this message translates to:
  /// **'I agree that, before accepting, the astrologer may see my question and, if I share a kundli, its lagna, rashi, nakshatra and current dasha. Do not write a name, phone number or birth details in the question; we try to hide them, but cannot guarantee it.'**
  String get previewConsent;

  /// No description provided for @previewTitle.
  ///
  /// In en, this message translates to:
  /// **'About this request'**
  String get previewTitle;

  /// No description provided for @previewNotShared.
  ///
  /// In en, this message translates to:
  /// **'The client has not agreed to show anything before you accept.'**
  String get previewNotShared;

  /// No description provided for @previewSharedNow.
  ///
  /// In en, this message translates to:
  /// **'The astrologer can see your preview.'**
  String get previewSharedNow;

  /// No description provided for @stopPreview.
  ///
  /// In en, this message translates to:
  /// **'Stop showing the preview'**
  String get stopPreview;

  /// No description provided for @consultQuestion.
  ///
  /// In en, this message translates to:
  /// **'Your question (optional)'**
  String get consultQuestion;

  /// No description provided for @waitingForAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Waiting for the astrologer to answer...'**
  String get waitingForAstrologer;

  /// No description provided for @waitingToStart.
  ///
  /// In en, this message translates to:
  /// **'The session starts when both of you are connected.'**
  String get waitingToStart;

  /// No description provided for @sessionPaused.
  ///
  /// In en, this message translates to:
  /// **'The connection dropped. Nothing is charged meanwhile.'**
  String get sessionPaused;

  /// No description provided for @reconnecting.
  ///
  /// In en, this message translates to:
  /// **'Reconnecting...'**
  String get reconnecting;

  /// No description provided for @cancelRequest.
  ///
  /// In en, this message translates to:
  /// **'Cancel request'**
  String get cancelRequest;

  /// No description provided for @acceptRequest.
  ///
  /// In en, this message translates to:
  /// **'Accept'**
  String get acceptRequest;

  /// No description provided for @declineRequest.
  ///
  /// In en, this message translates to:
  /// **'Decline'**
  String get declineRequest;

  /// No description provided for @endSession.
  ///
  /// In en, this message translates to:
  /// **'End session'**
  String get endSession;

  /// No description provided for @endSessionAsk.
  ///
  /// In en, this message translates to:
  /// **'End this session now?'**
  String get endSessionAsk;

  /// No description provided for @billedTime.
  ///
  /// In en, this message translates to:
  /// **'Time'**
  String get billedTime;

  /// No description provided for @runningCost.
  ///
  /// In en, this message translates to:
  /// **'Cost'**
  String get runningCost;

  /// No description provided for @balanceLeft.
  ///
  /// In en, this message translates to:
  /// **'Available'**
  String get balanceLeft;

  /// No description provided for @lowBalance.
  ///
  /// In en, this message translates to:
  /// **'Low balance. About {time} left.'**
  String lowBalance(String time);

  /// No description provided for @topUp.
  ///
  /// In en, this message translates to:
  /// **'Top up'**
  String get topUp;

  /// No description provided for @typingNow.
  ///
  /// In en, this message translates to:
  /// **'Typing...'**
  String get typingNow;

  /// No description provided for @messageHint.
  ///
  /// In en, this message translates to:
  /// **'Write a message'**
  String get messageHint;

  /// No description provided for @sendMessage.
  ///
  /// In en, this message translates to:
  /// **'Send'**
  String get sendMessage;

  /// No description provided for @msgSending.
  ///
  /// In en, this message translates to:
  /// **'Sending'**
  String get msgSending;

  /// No description provided for @msgSent.
  ///
  /// In en, this message translates to:
  /// **'Sent'**
  String get msgSent;

  /// No description provided for @msgDelivered.
  ///
  /// In en, this message translates to:
  /// **'Delivered'**
  String get msgDelivered;

  /// No description provided for @msgRead.
  ///
  /// In en, this message translates to:
  /// **'Read'**
  String get msgRead;

  /// No description provided for @endedBy_userEnded.
  ///
  /// In en, this message translates to:
  /// **'Ended by the user.'**
  String get endedBy_userEnded;

  /// No description provided for @endedBy_astrologerEnded.
  ///
  /// In en, this message translates to:
  /// **'Ended by the astrologer.'**
  String get endedBy_astrologerEnded;

  /// No description provided for @endedBy_balanceExhausted.
  ///
  /// In en, this message translates to:
  /// **'Ended because the balance ran out.'**
  String get endedBy_balanceExhausted;

  /// No description provided for @endedBy_graceExpired.
  ///
  /// In en, this message translates to:
  /// **'Ended because the connection did not return.'**
  String get endedBy_graceExpired;

  /// No description provided for @endedBy_slotEnded.
  ///
  /// In en, this message translates to:
  /// **'Ended at the end of the booked time.'**
  String get endedBy_slotEnded;

  /// No description provided for @endedBy_reservedUsed.
  ///
  /// In en, this message translates to:
  /// **'Ended because the prepaid amount was used up.'**
  String get endedBy_reservedUsed;

  /// No description provided for @endedBy_noAnswer.
  ///
  /// In en, this message translates to:
  /// **'No answer. Nothing was charged.'**
  String get endedBy_noAnswer;

  /// No description provided for @endedBy_cancelled.
  ///
  /// In en, this message translates to:
  /// **'The request was cancelled.'**
  String get endedBy_cancelled;

  /// No description provided for @endedBy_declined.
  ///
  /// In en, this message translates to:
  /// **'The request was declined. Nothing was charged.'**
  String get endedBy_declined;

  /// No description provided for @endedBy_other.
  ///
  /// In en, this message translates to:
  /// **'The session has ended.'**
  String get endedBy_other;

  /// No description provided for @transcript.
  ///
  /// In en, this message translates to:
  /// **'Transcript'**
  String get transcript;

  /// No description provided for @noMessages.
  ///
  /// In en, this message translates to:
  /// **'No messages in this session.'**
  String get noMessages;

  /// No description provided for @summaryTitle.
  ///
  /// In en, this message translates to:
  /// **'Astrologer\'s summary'**
  String get summaryTitle;

  /// No description provided for @noSummary.
  ///
  /// In en, this message translates to:
  /// **'No summary yet.'**
  String get noSummary;

  /// No description provided for @writeSummary.
  ///
  /// In en, this message translates to:
  /// **'Write the summary'**
  String get writeSummary;

  /// No description provided for @sendSummary.
  ///
  /// In en, this message translates to:
  /// **'Send summary'**
  String get sendSummary;

  /// No description provided for @useTemplate.
  ///
  /// In en, this message translates to:
  /// **'Use a template'**
  String get useTemplate;

  /// No description provided for @rateSession.
  ///
  /// In en, this message translates to:
  /// **'Rate this session'**
  String get rateSession;

  /// No description provided for @starsN.
  ///
  /// In en, this message translates to:
  /// **'{stars} stars'**
  String starsN(String stars);

  /// No description provided for @reviewText.
  ///
  /// In en, this message translates to:
  /// **'Review (optional)'**
  String get reviewText;

  /// No description provided for @sendReview.
  ///
  /// In en, this message translates to:
  /// **'Send review'**
  String get sendReview;

  /// No description provided for @reviewSent.
  ///
  /// In en, this message translates to:
  /// **'Your review appears after it is checked.'**
  String get reviewSent;

  /// No description provided for @replyToReview.
  ///
  /// In en, this message translates to:
  /// **'Reply to the review'**
  String get replyToReview;

  /// No description provided for @reportSession.
  ///
  /// In en, this message translates to:
  /// **'Report'**
  String get reportSession;

  /// No description provided for @disputeSession.
  ///
  /// In en, this message translates to:
  /// **'Dispute the charge'**
  String get disputeSession;

  /// No description provided for @reasonLabel.
  ///
  /// In en, this message translates to:
  /// **'Reason (at least 3 characters)'**
  String get reasonLabel;

  /// No description provided for @reportSent.
  ///
  /// In en, this message translates to:
  /// **'Report received.'**
  String get reportSent;

  /// No description provided for @disputeSent.
  ///
  /// In en, this message translates to:
  /// **'Dispute recorded.'**
  String get disputeSent;

  /// No description provided for @disputeStatus_open.
  ///
  /// In en, this message translates to:
  /// **'The dispute is being checked.'**
  String get disputeStatus_open;

  /// No description provided for @disputeStatus_rejected.
  ///
  /// In en, this message translates to:
  /// **'The dispute was decided. No refund was given.'**
  String get disputeStatus_rejected;

  /// No description provided for @disputeStatus_resolved.
  ///
  /// In en, this message translates to:
  /// **'Dispute resolved. Refunded: {amount}'**
  String disputeStatus_resolved(String amount);

  /// No description provided for @blockPerson.
  ///
  /// In en, this message translates to:
  /// **'Block'**
  String get blockPerson;

  /// No description provided for @blockAsk.
  ///
  /// In en, this message translates to:
  /// **'You will not reach each other again. Block?'**
  String get blockAsk;

  /// No description provided for @blocked.
  ///
  /// In en, this message translates to:
  /// **'Blocked.'**
  String get blocked;

  /// No description provided for @chartTab.
  ///
  /// In en, this message translates to:
  /// **'Chart'**
  String get chartTab;

  /// No description provided for @chatTab.
  ///
  /// In en, this message translates to:
  /// **'Chat'**
  String get chatTab;

  /// No description provided for @notesTab.
  ///
  /// In en, this message translates to:
  /// **'Notes'**
  String get notesTab;

  /// No description provided for @notShared.
  ///
  /// In en, this message translates to:
  /// **'No kundli has been shared.'**
  String get notShared;

  /// No description provided for @questionsAsked.
  ///
  /// In en, this message translates to:
  /// **'Questions asked'**
  String get questionsAsked;

  /// No description provided for @findings.
  ///
  /// In en, this message translates to:
  /// **'Findings'**
  String get findings;

  /// No description provided for @privateNotes.
  ///
  /// In en, this message translates to:
  /// **'Private notes (only you see them)'**
  String get privateNotes;

  /// No description provided for @dashboard.
  ///
  /// In en, this message translates to:
  /// **'Astrologer desk'**
  String get dashboard;

  /// No description provided for @applyTitle.
  ///
  /// In en, this message translates to:
  /// **'Astrologer application'**
  String get applyTitle;

  /// No description provided for @displayName.
  ///
  /// In en, this message translates to:
  /// **'Display name'**
  String get displayName;

  /// No description provided for @experienceYears.
  ///
  /// In en, this message translates to:
  /// **'Experience (years)'**
  String get experienceYears;

  /// No description provided for @systemsLabel.
  ///
  /// In en, this message translates to:
  /// **'Systems'**
  String get systemsLabel;

  /// No description provided for @languagesLabel.
  ///
  /// In en, this message translates to:
  /// **'Languages'**
  String get languagesLabel;

  /// No description provided for @skillsLabel.
  ///
  /// In en, this message translates to:
  /// **'Subjects'**
  String get skillsLabel;

  /// No description provided for @sampleWork.
  ///
  /// In en, this message translates to:
  /// **'A sample of your work (at least 20 characters)'**
  String get sampleWork;

  /// No description provided for @submitApplication.
  ///
  /// In en, this message translates to:
  /// **'Send application'**
  String get submitApplication;

  /// No description provided for @checkFields.
  ///
  /// In en, this message translates to:
  /// **'Please complete every field.'**
  String get checkFields;

  /// No description provided for @skillsTest.
  ///
  /// In en, this message translates to:
  /// **'Skills test'**
  String get skillsTest;

  /// No description provided for @testHelp.
  ///
  /// In en, this message translates to:
  /// **'Write your reading of each chart (at least 20 characters).'**
  String get testHelp;

  /// No description provided for @submitTest.
  ///
  /// In en, this message translates to:
  /// **'Send test'**
  String get submitTest;

  /// No description provided for @agreementTitle.
  ///
  /// In en, this message translates to:
  /// **'Agreement'**
  String get agreementTitle;

  /// No description provided for @agreementText.
  ///
  /// In en, this message translates to:
  /// **'I will follow the platform\'s conduct rules: no asking for contact details, no fear, no guaranteed outcomes. (Template: to be reviewed by a lawyer.)'**
  String get agreementText;

  /// No description provided for @acceptAgreement.
  ///
  /// In en, this message translates to:
  /// **'Accept agreement'**
  String get acceptAgreement;

  /// No description provided for @appStatus_applied.
  ///
  /// In en, this message translates to:
  /// **'Application received. Complete the test and agreement.'**
  String get appStatus_applied;

  /// No description provided for @appStatus_test.
  ///
  /// In en, this message translates to:
  /// **'Your test is being reviewed.'**
  String get appStatus_test;

  /// No description provided for @appStatus_interview.
  ///
  /// In en, this message translates to:
  /// **'An interview is scheduled.'**
  String get appStatus_interview;

  /// No description provided for @appStatus_approved.
  ///
  /// In en, this message translates to:
  /// **'You are an approved astrologer.'**
  String get appStatus_approved;

  /// No description provided for @appStatus_rejected.
  ///
  /// In en, this message translates to:
  /// **'Not accepted. You may apply again.'**
  String get appStatus_rejected;

  /// No description provided for @appStatus_suspended.
  ///
  /// In en, this message translates to:
  /// **'Your account is suspended.'**
  String get appStatus_suspended;

  /// No description provided for @interviewAt.
  ///
  /// In en, this message translates to:
  /// **'Interview: {when}'**
  String interviewAt(String when);

  /// No description provided for @payoutSetup.
  ///
  /// In en, this message translates to:
  /// **'Payout account (KYC)'**
  String get payoutSetup;

  /// No description provided for @payoutHelp.
  ///
  /// In en, this message translates to:
  /// **'Identity and bank details go to the payment gateway, not to us.'**
  String get payoutHelp;

  /// No description provided for @phoneLabel.
  ///
  /// In en, this message translates to:
  /// **'Phone (10-13 digits)'**
  String get phoneLabel;

  /// No description provided for @emailAddress.
  ///
  /// In en, this message translates to:
  /// **'Email'**
  String get emailAddress;

  /// No description provided for @kyc_none.
  ///
  /// In en, this message translates to:
  /// **'KYC not started'**
  String get kyc_none;

  /// No description provided for @kyc_pending.
  ///
  /// In en, this message translates to:
  /// **'KYC pending'**
  String get kyc_pending;

  /// No description provided for @kyc_verified.
  ///
  /// In en, this message translates to:
  /// **'KYC verified'**
  String get kyc_verified;

  /// No description provided for @goOnline.
  ///
  /// In en, this message translates to:
  /// **'Available for chats'**
  String get goOnline;

  /// No description provided for @incoming.
  ///
  /// In en, this message translates to:
  /// **'Requests and running sessions'**
  String get incoming;

  /// No description provided for @noIncoming.
  ///
  /// In en, this message translates to:
  /// **'No requests right now.'**
  String get noIncoming;

  /// No description provided for @ratesTitle.
  ///
  /// In en, this message translates to:
  /// **'Your rate'**
  String get ratesTitle;

  /// No description provided for @rateRupees.
  ///
  /// In en, this message translates to:
  /// **'Chat rate (rupees per minute)'**
  String get rateRupees;

  /// No description provided for @profileTitle.
  ///
  /// In en, this message translates to:
  /// **'Public profile'**
  String get profileTitle;

  /// No description provided for @bioIn.
  ///
  /// In en, this message translates to:
  /// **'About you ({language})'**
  String bioIn(String language);

  /// No description provided for @photoLink.
  ///
  /// In en, this message translates to:
  /// **'Photo link, https (optional)'**
  String get photoLink;

  /// No description provided for @addSlot.
  ///
  /// In en, this message translates to:
  /// **'Add hours'**
  String get addSlot;

  /// No description provided for @slotFrom.
  ///
  /// In en, this message translates to:
  /// **'From (HH:MM)'**
  String get slotFrom;

  /// No description provided for @slotTo.
  ///
  /// In en, this message translates to:
  /// **'To (HH:MM)'**
  String get slotTo;

  /// No description provided for @earningsTitle.
  ///
  /// In en, this message translates to:
  /// **'Earnings'**
  String get earningsTitle;

  /// No description provided for @outstanding.
  ///
  /// In en, this message translates to:
  /// **'Outstanding'**
  String get outstanding;

  /// No description provided for @noEarnings.
  ///
  /// In en, this message translates to:
  /// **'No earnings yet.'**
  String get noEarnings;

  /// No description provided for @grossAmount.
  ///
  /// In en, this message translates to:
  /// **'Charged'**
  String get grossAmount;

  /// No description provided for @commissionAmount.
  ///
  /// In en, this message translates to:
  /// **'Commission'**
  String get commissionAmount;

  /// No description provided for @netAmount.
  ///
  /// In en, this message translates to:
  /// **'Your share'**
  String get netAmount;

  /// No description provided for @reversedAmount.
  ///
  /// In en, this message translates to:
  /// **'Reversed'**
  String get reversedAmount;

  /// No description provided for @payoutsTitle.
  ///
  /// In en, this message translates to:
  /// **'Payouts'**
  String get payoutsTitle;

  /// No description provided for @payoutStatus_pending.
  ///
  /// In en, this message translates to:
  /// **'Pending'**
  String get payoutStatus_pending;

  /// No description provided for @payoutStatus_paid.
  ///
  /// In en, this message translates to:
  /// **'Paid'**
  String get payoutStatus_paid;

  /// No description provided for @payoutStatus_reversed.
  ///
  /// In en, this message translates to:
  /// **'Reversed'**
  String get payoutStatus_reversed;

  /// No description provided for @chooseMonth.
  ///
  /// In en, this message translates to:
  /// **'Choose a month'**
  String get chooseMonth;

  /// No description provided for @statementMonth.
  ///
  /// In en, this message translates to:
  /// **'Monthly statement'**
  String get statementMonth;

  /// No description provided for @tdsTcs.
  ///
  /// In en, this message translates to:
  /// **'TDS {tds} · TCS {tcs}'**
  String tdsTcs(String tds, String tcs);

  /// No description provided for @noConsults.
  ///
  /// In en, this message translates to:
  /// **'No consultations yet.'**
  String get noConsults;

  /// No description provided for @disputeWindowOpen.
  ///
  /// In en, this message translates to:
  /// **'Some sessions can still be disputed. Try again after that period ends.'**
  String get disputeWindowOpen;

  /// No description provided for @callsUnavailable.
  ///
  /// In en, this message translates to:
  /// **'Calls are not available right now.'**
  String get callsUnavailable;

  /// No description provided for @notACall.
  ///
  /// In en, this message translates to:
  /// **'This session is not a call.'**
  String get notACall;

  /// No description provided for @recordingConsentNeeded.
  ///
  /// In en, this message translates to:
  /// **'Agree to recording before joining the call.'**
  String get recordingConsentNeeded;

  /// No description provided for @slotTaken.
  ///
  /// In en, this message translates to:
  /// **'That time has already been taken.'**
  String get slotTaken;

  /// No description provided for @slotNotOffered.
  ///
  /// In en, this message translates to:
  /// **'The astrologer does not offer that time.'**
  String get slotNotOffered;

  /// No description provided for @payModeNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'That way of paying is not offered.'**
  String get payModeNotAllowed;

  /// No description provided for @appointmentClosed.
  ///
  /// In en, this message translates to:
  /// **'This appointment can no longer be changed.'**
  String get appointmentClosed;

  /// No description provided for @appointmentNotNow.
  ///
  /// In en, this message translates to:
  /// **'This is only possible around the appointment time.'**
  String get appointmentNotNow;

  /// No description provided for @rescheduleNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'This appointment cannot be moved any more.'**
  String get rescheduleNotAllowed;

  /// No description provided for @userNotHere.
  ///
  /// In en, this message translates to:
  /// **'The client has not arrived yet.'**
  String get userNotHere;

  /// No description provided for @appointmentOpen.
  ///
  /// In en, this message translates to:
  /// **'Cancel or finish your appointment before deleting the account.'**
  String get appointmentOpen;

  /// No description provided for @appointmentBooked.
  ///
  /// In en, this message translates to:
  /// **'An appointment has been booked.'**
  String get appointmentBooked;

  /// No description provided for @appointmentReminder.
  ///
  /// In en, this message translates to:
  /// **'Your appointment is coming up.'**
  String get appointmentReminder;

  /// No description provided for @appointmentCancelled.
  ///
  /// In en, this message translates to:
  /// **'An appointment was cancelled.'**
  String get appointmentCancelled;

  /// No description provided for @appointmentMoved.
  ///
  /// In en, this message translates to:
  /// **'An appointment was moved to a new time.'**
  String get appointmentMoved;

  /// No description provided for @appointmentNoShow.
  ///
  /// In en, this message translates to:
  /// **'A booked appointment did not take place. See the details.'**
  String get appointmentNoShow;

  /// No description provided for @typeChat.
  ///
  /// In en, this message translates to:
  /// **'Chat'**
  String get typeChat;

  /// No description provided for @typeVoice.
  ///
  /// In en, this message translates to:
  /// **'Voice call'**
  String get typeVoice;

  /// No description provided for @typeVideo.
  ///
  /// In en, this message translates to:
  /// **'Video call'**
  String get typeVideo;

  /// No description provided for @requestVoice.
  ///
  /// In en, this message translates to:
  /// **'Ask for a voice call'**
  String get requestVoice;

  /// No description provided for @requestVideo.
  ///
  /// In en, this message translates to:
  /// **'Ask for a video call'**
  String get requestVideo;

  /// No description provided for @voiceRateRupees.
  ///
  /// In en, this message translates to:
  /// **'Voice call rate (rupees per minute)'**
  String get voiceRateRupees;

  /// No description provided for @videoRateRupees.
  ///
  /// In en, this message translates to:
  /// **'Video call rate (rupees per minute)'**
  String get videoRateRupees;

  /// No description provided for @joinCall.
  ///
  /// In en, this message translates to:
  /// **'Join the call'**
  String get joinCall;

  /// No description provided for @leaveCall.
  ///
  /// In en, this message translates to:
  /// **'Leave the call'**
  String get leaveCall;

  /// No description provided for @muteMic.
  ///
  /// In en, this message translates to:
  /// **'Mute'**
  String get muteMic;

  /// No description provided for @unmuteMic.
  ///
  /// In en, this message translates to:
  /// **'Unmute'**
  String get unmuteMic;

  /// No description provided for @cameraOff.
  ///
  /// In en, this message translates to:
  /// **'Camera off'**
  String get cameraOff;

  /// No description provided for @cameraOn.
  ///
  /// In en, this message translates to:
  /// **'Camera on'**
  String get cameraOn;

  /// No description provided for @callConnecting.
  ///
  /// In en, this message translates to:
  /// **'Connecting the call...'**
  String get callConnecting;

  /// No description provided for @callJoined.
  ///
  /// In en, this message translates to:
  /// **'You are on the call.'**
  String get callJoined;

  /// No description provided for @callBillingNote.
  ///
  /// In en, this message translates to:
  /// **'You are charged only while both of you are on the call.'**
  String get callBillingNote;

  /// No description provided for @callFailed.
  ///
  /// In en, this message translates to:
  /// **'The call could not connect. Check the microphone and camera permission and your internet.'**
  String get callFailed;

  /// No description provided for @recordingTitle.
  ///
  /// In en, this message translates to:
  /// **'Call recording'**
  String get recordingTitle;

  /// No description provided for @recordingNotice.
  ///
  /// In en, this message translates to:
  /// **'This call may be recorded. Do you agree?'**
  String get recordingNotice;

  /// No description provided for @recordingAgree.
  ///
  /// In en, this message translates to:
  /// **'I agree'**
  String get recordingAgree;

  /// No description provided for @bookAppointment.
  ///
  /// In en, this message translates to:
  /// **'Book an appointment'**
  String get bookAppointment;

  /// No description provided for @myAppointments.
  ///
  /// In en, this message translates to:
  /// **'My appointments'**
  String get myAppointments;

  /// No description provided for @calendarTitle.
  ///
  /// In en, this message translates to:
  /// **'My calendar'**
  String get calendarTitle;

  /// No description provided for @noAppointments.
  ///
  /// In en, this message translates to:
  /// **'No appointments yet.'**
  String get noAppointments;

  /// No description provided for @chooseSlot.
  ///
  /// In en, this message translates to:
  /// **'Choose a time'**
  String get chooseSlot;

  /// No description provided for @noSlots.
  ///
  /// In en, this message translates to:
  /// **'No free times right now.'**
  String get noSlots;

  /// No description provided for @payHold.
  ///
  /// In en, this message translates to:
  /// **'Hold {amount} now'**
  String payHold(String amount);

  /// No description provided for @payPrepay.
  ///
  /// In en, this message translates to:
  /// **'Prepay the whole slot: {amount}'**
  String payPrepay(String amount);

  /// No description provided for @termsCancel.
  ///
  /// In en, this message translates to:
  /// **'Free cancellation until {hours} hours before. After that {percent}% of the reserved amount is charged.'**
  String termsCancel(String hours, String percent);

  /// No description provided for @termsNoShow.
  ///
  /// In en, this message translates to:
  /// **'If you do not arrive within {minutes} minutes of the time, {percent}% of the reserved amount is charged.'**
  String termsNoShow(String minutes, String percent);

  /// No description provided for @confirmBooking.
  ///
  /// In en, this message translates to:
  /// **'Confirm booking'**
  String get confirmBooking;

  /// No description provided for @reschedule.
  ///
  /// In en, this message translates to:
  /// **'Change time'**
  String get reschedule;

  /// No description provided for @cancelAppointment.
  ///
  /// In en, this message translates to:
  /// **'Cancel appointment'**
  String get cancelAppointment;

  /// No description provided for @cancelAppointmentAsk.
  ///
  /// In en, this message translates to:
  /// **'Cancel this appointment? Charge: {amount}'**
  String cancelAppointmentAsk(String amount);

  /// No description provided for @iAmHere.
  ///
  /// In en, this message translates to:
  /// **'I am here'**
  String get iAmHere;

  /// No description provided for @startSession.
  ///
  /// In en, this message translates to:
  /// **'Start the session'**
  String get startSession;

  /// No description provided for @openSession.
  ///
  /// In en, this message translates to:
  /// **'Open the session'**
  String get openSession;

  /// No description provided for @reservedAmount.
  ///
  /// In en, this message translates to:
  /// **'Reserved: {amount}'**
  String reservedAmount(String amount);

  /// No description provided for @chargedFee.
  ///
  /// In en, this message translates to:
  /// **'Fee charged: {amount}'**
  String chargedFee(String amount);

  /// No description provided for @apptStatus_booked.
  ///
  /// In en, this message translates to:
  /// **'Booked'**
  String get apptStatus_booked;

  /// No description provided for @apptStatus_started.
  ///
  /// In en, this message translates to:
  /// **'Started'**
  String get apptStatus_started;

  /// No description provided for @apptStatus_completed.
  ///
  /// In en, this message translates to:
  /// **'Completed'**
  String get apptStatus_completed;

  /// No description provided for @apptStatus_cancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get apptStatus_cancelled;

  /// No description provided for @apptStatus_no_show_user.
  ///
  /// In en, this message translates to:
  /// **'Client did not come'**
  String get apptStatus_no_show_user;

  /// No description provided for @apptStatus_no_show_astrologer.
  ///
  /// In en, this message translates to:
  /// **'Astrologer did not come'**
  String get apptStatus_no_show_astrologer;

  /// No description provided for @apptStatus_missed.
  ///
  /// In en, this message translates to:
  /// **'Missed'**
  String get apptStatus_missed;

  /// No description provided for @prepaidEndsAt.
  ///
  /// In en, this message translates to:
  /// **'This prepaid session ends at {time}.'**
  String prepaidEndsAt(String time);

  /// No description provided for @extendSession.
  ///
  /// In en, this message translates to:
  /// **'Add 10 minutes'**
  String get extendSession;

  /// No description provided for @extendAsk.
  ///
  /// In en, this message translates to:
  /// **'Up to {amount} will be taken from your wallet for 10 more minutes. Continue?'**
  String extendAsk(String amount);

  /// No description provided for @extendNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'This session can no longer be extended.'**
  String get extendNotAllowed;

  /// No description provided for @extendWaiting.
  ///
  /// In en, this message translates to:
  /// **'Waiting for the astrologer to agree ({minutes} minutes).'**
  String extendWaiting(String minutes);

  /// No description provided for @extendRequest.
  ///
  /// In en, this message translates to:
  /// **'The client asks for {minutes} more minutes.'**
  String extendRequest(String minutes);

  /// No description provided for @extendClash.
  ///
  /// In en, this message translates to:
  /// **'The session cannot be extended: the next appointment is due.'**
  String get extendClash;

  /// No description provided for @toBeFilled.
  ///
  /// In en, this message translates to:
  /// **'to be filled'**
  String get toBeFilled;

  /// No description provided for @ticketAnswered.
  ///
  /// In en, this message translates to:
  /// **'Your ticket has a reply.'**
  String get ticketAnswered;

  /// No description provided for @helpTitle.
  ///
  /// In en, this message translates to:
  /// **'Help and support'**
  String get helpTitle;

  /// No description provided for @faqTitle.
  ///
  /// In en, this message translates to:
  /// **'Frequently asked questions'**
  String get faqTitle;

  /// No description provided for @legalTitle.
  ///
  /// In en, this message translates to:
  /// **'Terms and policies'**
  String get legalTitle;

  /// No description provided for @legal_terms.
  ///
  /// In en, this message translates to:
  /// **'Terms of use'**
  String get legal_terms;

  /// No description provided for @legal_privacy.
  ///
  /// In en, this message translates to:
  /// **'Privacy policy'**
  String get legal_privacy;

  /// No description provided for @legal_refunds.
  ///
  /// In en, this message translates to:
  /// **'Refunds and cancellation'**
  String get legal_refunds;

  /// No description provided for @legal_astrologerTerms.
  ///
  /// In en, this message translates to:
  /// **'Astrologer code of conduct'**
  String get legal_astrologerTerms;

  /// No description provided for @legal_disclaimer.
  ///
  /// In en, this message translates to:
  /// **'Disclaimer'**
  String get legal_disclaimer;

  /// No description provided for @legal_grievance.
  ///
  /// In en, this message translates to:
  /// **'Grievance Officer'**
  String get legal_grievance;

  /// No description provided for @legal_contact.
  ///
  /// In en, this message translates to:
  /// **'Contact'**
  String get legal_contact;

  /// No description provided for @myTickets.
  ///
  /// In en, this message translates to:
  /// **'My tickets'**
  String get myTickets;

  /// No description provided for @newTicket.
  ///
  /// In en, this message translates to:
  /// **'New ticket'**
  String get newTicket;

  /// No description provided for @noTickets.
  ///
  /// In en, this message translates to:
  /// **'No tickets yet.'**
  String get noTickets;

  /// No description provided for @ticketCategory.
  ///
  /// In en, this message translates to:
  /// **'Type'**
  String get ticketCategory;

  /// No description provided for @ticketSubject.
  ///
  /// In en, this message translates to:
  /// **'Subject'**
  String get ticketSubject;

  /// No description provided for @ticketMessage.
  ///
  /// In en, this message translates to:
  /// **'Your message'**
  String get ticketMessage;

  /// No description provided for @ticketSend.
  ///
  /// In en, this message translates to:
  /// **'Send'**
  String get ticketSend;

  /// No description provided for @ticketFromYou.
  ///
  /// In en, this message translates to:
  /// **'You'**
  String get ticketFromYou;

  /// No description provided for @ticketFromUs.
  ///
  /// In en, this message translates to:
  /// **'Support team'**
  String get ticketFromUs;

  /// No description provided for @ticketTooShort.
  ///
  /// In en, this message translates to:
  /// **'Write a subject and a message of at least 3 characters.'**
  String get ticketTooShort;

  /// No description provided for @ticketCat_account.
  ///
  /// In en, this message translates to:
  /// **'Account'**
  String get ticketCat_account;

  /// No description provided for @ticketCat_payment.
  ///
  /// In en, this message translates to:
  /// **'Payment'**
  String get ticketCat_payment;

  /// No description provided for @ticketCat_consultation.
  ///
  /// In en, this message translates to:
  /// **'Consultation'**
  String get ticketCat_consultation;

  /// No description provided for @ticketCat_report.
  ///
  /// In en, this message translates to:
  /// **'Report'**
  String get ticketCat_report;

  /// No description provided for @ticketCat_privacy.
  ///
  /// In en, this message translates to:
  /// **'Privacy'**
  String get ticketCat_privacy;

  /// No description provided for @ticketCat_grievance.
  ///
  /// In en, this message translates to:
  /// **'Grievance'**
  String get ticketCat_grievance;

  /// No description provided for @ticketCat_other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get ticketCat_other;

  /// No description provided for @ticketStatus_open.
  ///
  /// In en, this message translates to:
  /// **'Open'**
  String get ticketStatus_open;

  /// No description provided for @ticketStatus_answered.
  ///
  /// In en, this message translates to:
  /// **'Answered'**
  String get ticketStatus_answered;

  /// No description provided for @ticketStatus_closed.
  ///
  /// In en, this message translates to:
  /// **'Closed'**
  String get ticketStatus_closed;

  /// No description provided for @askTitle.
  ///
  /// In en, this message translates to:
  /// **'Ask about my kundli'**
  String get askTitle;

  /// No description provided for @askAutomated.
  ///
  /// In en, this message translates to:
  /// **'This is automated guidance, not an astrologer. The answer is built from your chart\'s calculations.'**
  String get askAutomated;

  /// No description provided for @askHint.
  ///
  /// In en, this message translates to:
  /// **'Write your question in a sentence or two'**
  String get askHint;

  /// No description provided for @askSend.
  ///
  /// In en, this message translates to:
  /// **'Get the answer'**
  String get askSend;

  /// No description provided for @askRemaining.
  ///
  /// In en, this message translates to:
  /// **'Questions left today: {count}'**
  String askRemaining(String count);

  /// No description provided for @askLimit.
  ///
  /// In en, this message translates to:
  /// **'You have used today\'s questions. Please ask again tomorrow.'**
  String get askLimit;

  /// No description provided for @askChoose.
  ///
  /// In en, this message translates to:
  /// **'Which subject is your question about?'**
  String get askChoose;

  /// No description provided for @askAiConsent.
  ///
  /// In en, this message translates to:
  /// **'Use AI to arrange the answer'**
  String get askAiConsent;

  /// No description provided for @askAiConsentHelp.
  ///
  /// In en, this message translates to:
  /// **'Your chart findings and the words you type may be sent to an AI service (Anthropic). When your words seem to hold birth or contact details they are not sent, but this check is not perfect, so do not put personal details in the question.'**
  String get askAiConsentHelp;

  /// No description provided for @askByAi.
  ///
  /// In en, this message translates to:
  /// **'Arranged by AI'**
  String get askByAi;

  /// No description provided for @askByRules.
  ///
  /// In en, this message translates to:
  /// **'From the chart rules'**
  String get askByRules;

  /// No description provided for @askAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Talk to an astrologer'**
  String get askAstrologer;

  /// No description provided for @askClear.
  ///
  /// In en, this message translates to:
  /// **'Clear past questions'**
  String get askClear;

  /// No description provided for @con_ai_assistant.
  ///
  /// In en, this message translates to:
  /// **'Answers arranged by AI'**
  String get con_ai_assistant;

  /// No description provided for @con_ai_assistant_help.
  ///
  /// In en, this message translates to:
  /// **'Sending your chart findings and the words you type to an AI service.'**
  String get con_ai_assistant_help;

  /// No description provided for @con_whatsapp.
  ///
  /// In en, this message translates to:
  /// **'Messages on WhatsApp'**
  String get con_whatsapp;

  /// No description provided for @con_whatsapp_help.
  ///
  /// In en, this message translates to:
  /// **'Sending notices to your phone number on WhatsApp.'**
  String get con_whatsapp_help;

  /// No description provided for @shareCard.
  ///
  /// In en, this message translates to:
  /// **'Share as a picture'**
  String get shareCard;

  /// No description provided for @shareChartTitle.
  ///
  /// In en, this message translates to:
  /// **'Birth chart'**
  String get shareChartTitle;

  /// No description provided for @shareWhat.
  ///
  /// In en, this message translates to:
  /// **'What should the picture show?'**
  String get shareWhat;

  /// No description provided for @shareName.
  ///
  /// In en, this message translates to:
  /// **'With the name'**
  String get shareName;

  /// No description provided for @shareBirth.
  ///
  /// In en, this message translates to:
  /// **'With name and birth details'**
  String get shareBirth;

  /// No description provided for @referTitle.
  ///
  /// In en, this message translates to:
  /// **'Invite a friend'**
  String get referTitle;

  /// No description provided for @referHelp.
  ///
  /// In en, this message translates to:
  /// **'Send this code to a friend. They enter it here within seven days of opening a new account. No reward is given at present.'**
  String get referHelp;

  /// No description provided for @referJoined.
  ///
  /// In en, this message translates to:
  /// **'Joined with your code: {count}'**
  String referJoined(String count);

  /// No description provided for @referEnter.
  ///
  /// In en, this message translates to:
  /// **'A friend\'s code'**
  String get referEnter;

  /// No description provided for @referApply.
  ///
  /// In en, this message translates to:
  /// **'Use the code'**
  String get referApply;

  /// No description provided for @referDone.
  ///
  /// In en, this message translates to:
  /// **'The code is recorded.'**
  String get referDone;

  /// No description provided for @codeNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'This code cannot be used on this account.'**
  String get codeNotAllowed;

  /// No description provided for @web_home.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get web_home;

  /// No description provided for @web_tagline.
  ///
  /// In en, this message translates to:
  /// **'Free kundli and panchang in Marathi, Hindi and English'**
  String get web_tagline;

  /// No description provided for @web_kundli.
  ///
  /// In en, this message translates to:
  /// **'Kundli'**
  String get web_kundli;

  /// No description provided for @web_kundliIntro.
  ///
  /// In en, this message translates to:
  /// **'The ascendant, planet positions, navamsha and dasha periods are calculated from the date, time and place of birth. The text is guidance for reflection and action.'**
  String get web_kundliIntro;

  /// No description provided for @web_matching.
  ///
  /// In en, this message translates to:
  /// **'Matching'**
  String get web_matching;

  /// No description provided for @web_matchingIntro.
  ///
  /// In en, this message translates to:
  /// **'The Ashtakoota method scores eight factors, Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot and Nadi, out of 36 points, and Mangal dosha is checked too. The score is only one part of a decision.'**
  String get web_matchingIntro;

  /// No description provided for @web_panchang.
  ///
  /// In en, this message translates to:
  /// **'Today\'s panchang'**
  String get web_panchang;

  /// No description provided for @web_panchangFor.
  ///
  /// In en, this message translates to:
  /// **'Panchang for Pune, Indian Standard Time. Use the app for other places.'**
  String get web_panchangFor;

  /// No description provided for @web_horoscope.
  ///
  /// In en, this message translates to:
  /// **'Horoscope'**
  String get web_horoscope;

  /// No description provided for @web_horoscopeIntro.
  ///
  /// In en, this message translates to:
  /// **'Today\'s horoscope by moon sign'**
  String get web_horoscopeIntro;

  /// No description provided for @web_astrologers.
  ///
  /// In en, this message translates to:
  /// **'Astrologers'**
  String get web_astrologers;

  /// No description provided for @web_years.
  ///
  /// In en, this message translates to:
  /// **'Experience: {count} years'**
  String web_years(String count);

  /// No description provided for @web_learn.
  ///
  /// In en, this message translates to:
  /// **'Learn'**
  String get web_learn;

  /// No description provided for @web_openApp.
  ///
  /// In en, this message translates to:
  /// **'Open the app'**
  String get web_openApp;

  /// No description provided for @web_noTracking.
  ///
  /// In en, this message translates to:
  /// **'These pages use no tracking and no cookies.'**
  String get web_noTracking;

  /// No description provided for @badReferral.
  ///
  /// In en, this message translates to:
  /// **'This code is not right.'**
  String get badReferral;

  /// No description provided for @shareChartOnly.
  ///
  /// In en, this message translates to:
  /// **'Chart only'**
  String get shareChartOnly;

  /// No description provided for @signInNeeded.
  ///
  /// In en, this message translates to:
  /// **'Please sign in first.'**
  String get signInNeeded;

  /// No description provided for @careMessage.
  ///
  /// In en, this message translates to:
  /// **'It sounds as if you are going through something very hard. You are not alone. Talking to someone matters more now than a chart. If you are in immediate danger, contact your local emergency services now, or tell someone you trust and stay with them.'**
  String get careMessage;

  /// No description provided for @careHelpline.
  ///
  /// In en, this message translates to:
  /// **'Helpline: {helpline}'**
  String careHelpline(String helpline);

  /// No description provided for @helplineNeeded.
  ///
  /// In en, this message translates to:
  /// **'Set the helpline number (ASSISTANT_HELPLINE) first.'**
  String get helplineNeeded;

  /// No description provided for @publicListing.
  ///
  /// In en, this message translates to:
  /// **'Show me on the public website'**
  String get publicListing;

  /// No description provided for @publicListingHelp.
  ///
  /// In en, this message translates to:
  /// **'Your name, subjects and experience become visible to people who are not signed in.'**
  String get publicListingHelp;

  /// No description provided for @storeTitle.
  ///
  /// In en, this message translates to:
  /// **'Shop'**
  String get storeTitle;

  /// No description provided for @pujaTitle.
  ///
  /// In en, this message translates to:
  /// **'Temple pujas'**
  String get pujaTitle;

  /// No description provided for @liveTitle.
  ///
  /// In en, this message translates to:
  /// **'Live sessions'**
  String get liveTitle;

  /// No description provided for @storeOrders.
  ///
  /// In en, this message translates to:
  /// **'My shop and temple puja orders'**
  String get storeOrders;

  /// No description provided for @storeEmpty.
  ///
  /// In en, this message translates to:
  /// **'Nothing is available here yet.'**
  String get storeEmpty;

  /// No description provided for @storeSoldOut.
  ///
  /// In en, this message translates to:
  /// **'Out of stock'**
  String get storeSoldOut;

  /// No description provided for @storeQty.
  ///
  /// In en, this message translates to:
  /// **'Quantity'**
  String get storeQty;

  /// No description provided for @storePlaces.
  ///
  /// In en, this message translates to:
  /// **'Places'**
  String get storePlaces;

  /// No description provided for @storeLess.
  ///
  /// In en, this message translates to:
  /// **'Fewer'**
  String get storeLess;

  /// No description provided for @storeMore.
  ///
  /// In en, this message translates to:
  /// **'More'**
  String get storeMore;

  /// No description provided for @storeSlot.
  ///
  /// In en, this message translates to:
  /// **'Choose a time'**
  String get storeSlot;

  /// No description provided for @storeNoSlot.
  ///
  /// In en, this message translates to:
  /// **'No time is open right now.'**
  String get storeNoSlot;

  /// No description provided for @storeAddress.
  ///
  /// In en, this message translates to:
  /// **'Delivery address'**
  String get storeAddress;

  /// No description provided for @storeDevotee.
  ///
  /// In en, this message translates to:
  /// **'Details for the puja'**
  String get storeDevotee;

  /// No description provided for @storeName.
  ///
  /// In en, this message translates to:
  /// **'Full name'**
  String get storeName;

  /// No description provided for @storePhone.
  ///
  /// In en, this message translates to:
  /// **'Mobile number (10 digits)'**
  String get storePhone;

  /// No description provided for @storeLine1.
  ///
  /// In en, this message translates to:
  /// **'House and street'**
  String get storeLine1;

  /// No description provided for @storeLine2.
  ///
  /// In en, this message translates to:
  /// **'Area (optional)'**
  String get storeLine2;

  /// No description provided for @storeCity.
  ///
  /// In en, this message translates to:
  /// **'City or village'**
  String get storeCity;

  /// No description provided for @storeState.
  ///
  /// In en, this message translates to:
  /// **'State'**
  String get storeState;

  /// No description provided for @storePincode.
  ///
  /// In en, this message translates to:
  /// **'PIN code'**
  String get storePincode;

  /// No description provided for @storeNote.
  ///
  /// In en, this message translates to:
  /// **'Note (optional)'**
  String get storeNote;

  /// No description provided for @storeFill.
  ///
  /// In en, this message translates to:
  /// **'Please fill in the needed details.'**
  String get storeFill;

  /// No description provided for @storeTracking.
  ///
  /// In en, this message translates to:
  /// **'Tracking number'**
  String get storeTracking;

  /// No description provided for @storeCancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel order'**
  String get storeCancel;

  /// No description provided for @storeCancelAsk.
  ///
  /// In en, this message translates to:
  /// **'Cancel this? Money paid will be returned.'**
  String get storeCancelAsk;

  /// No description provided for @storeReturn.
  ///
  /// In en, this message translates to:
  /// **'Return the item'**
  String get storeReturn;

  /// No description provided for @storeReturnReason.
  ///
  /// In en, this message translates to:
  /// **'Reason for the return'**
  String get storeReturnReason;

  /// No description provided for @st_awaiting_payment.
  ///
  /// In en, this message translates to:
  /// **'Waiting for payment'**
  String get st_awaiting_payment;

  /// No description provided for @st_paid.
  ///
  /// In en, this message translates to:
  /// **'Confirmed'**
  String get st_paid;

  /// No description provided for @st_shipped.
  ///
  /// In en, this message translates to:
  /// **'Shipped'**
  String get st_shipped;

  /// No description provided for @st_delivered.
  ///
  /// In en, this message translates to:
  /// **'Delivered'**
  String get st_delivered;

  /// No description provided for @st_done.
  ///
  /// In en, this message translates to:
  /// **'Completed'**
  String get st_done;

  /// No description provided for @st_cancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get st_cancelled;

  /// No description provided for @st_return_requested.
  ///
  /// In en, this message translates to:
  /// **'Return requested'**
  String get st_return_requested;

  /// No description provided for @st_refunded.
  ///
  /// In en, this message translates to:
  /// **'Refunded'**
  String get st_refunded;

  /// No description provided for @storeGoods.
  ///
  /// In en, this message translates to:
  /// **'Shop goods'**
  String get storeGoods;

  /// No description provided for @pujaBooking.
  ///
  /// In en, this message translates to:
  /// **'Puja booking'**
  String get pujaBooking;

  /// No description provided for @liveSession.
  ///
  /// In en, this message translates to:
  /// **'Live session'**
  String get liveSession;

  /// No description provided for @refundTermsGoods.
  ///
  /// In en, this message translates to:
  /// **'Full refund if cancelled before dispatch; returns are possible within the set period after delivery.'**
  String get refundTermsGoods;

  /// No description provided for @refundTermsPuja.
  ///
  /// In en, this message translates to:
  /// **'Full refund if cancelled before the set time ahead of the puja.'**
  String get refundTermsPuja;

  /// No description provided for @refundTermsLive.
  ///
  /// In en, this message translates to:
  /// **'Full refund if you cancel before the session starts, if it is called off, or if it does not start on time.'**
  String get refundTermsLive;

  /// No description provided for @liveFree.
  ///
  /// In en, this message translates to:
  /// **'Free'**
  String get liveFree;

  /// No description provided for @liveRegister.
  ///
  /// In en, this message translates to:
  /// **'Reserve a place'**
  String get liveRegister;

  /// No description provided for @liveJoin.
  ///
  /// In en, this message translates to:
  /// **'Join the session'**
  String get liveJoin;

  /// No description provided for @liveStart.
  ///
  /// In en, this message translates to:
  /// **'Start the session'**
  String get liveStart;

  /// No description provided for @liveEnd.
  ///
  /// In en, this message translates to:
  /// **'End the session'**
  String get liveEnd;

  /// No description provided for @liveHosting.
  ///
  /// In en, this message translates to:
  /// **'Sessions you host'**
  String get liveHosting;

  /// No description provided for @liveNoRecording.
  ///
  /// In en, this message translates to:
  /// **'This session is not recorded.'**
  String get liveNoRecording;

  /// No description provided for @liveFull.
  ///
  /// In en, this message translates to:
  /// **'Full'**
  String get liveFull;

  /// No description provided for @liveBooked.
  ///
  /// In en, this message translates to:
  /// **'Your place is reserved. Join from your orders.'**
  String get liveBooked;

  /// No description provided for @outOfStock.
  ///
  /// In en, this message translates to:
  /// **'Not enough stock is left.'**
  String get outOfStock;

  /// No description provided for @slotFull.
  ///
  /// In en, this message translates to:
  /// **'No places are left at this time.'**
  String get slotFull;

  /// No description provided for @priceChanged.
  ///
  /// In en, this message translates to:
  /// **'The price has changed. Please check it again.'**
  String get priceChanged;

  /// No description provided for @badOrder.
  ///
  /// In en, this message translates to:
  /// **'The order is not complete.'**
  String get badOrder;

  /// No description provided for @addressNeeded.
  ///
  /// In en, this message translates to:
  /// **'Fill in the full address.'**
  String get addressNeeded;

  /// No description provided for @orderState.
  ///
  /// In en, this message translates to:
  /// **'This cannot be done at this stage.'**
  String get orderState;

  /// No description provided for @cancelTooLate.
  ///
  /// In en, this message translates to:
  /// **'It is too late to cancel.'**
  String get cancelTooLate;

  /// No description provided for @returnTooLate.
  ///
  /// In en, this message translates to:
  /// **'The return period is over.'**
  String get returnTooLate;

  /// No description provided for @alreadyBooked.
  ///
  /// In en, this message translates to:
  /// **'You already have a place.'**
  String get alreadyBooked;

  /// No description provided for @ticketNeeded.
  ///
  /// In en, this message translates to:
  /// **'Reserve a place for this session first.'**
  String get ticketNeeded;

  /// No description provided for @sessionNotLive.
  ///
  /// In en, this message translates to:
  /// **'The session has not started or is over.'**
  String get sessionNotLive;

  /// No description provided for @orderPending.
  ///
  /// In en, this message translates to:
  /// **'An order is still being fulfilled.'**
  String get orderPending;

  /// No description provided for @claimNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'Text may not claim cures, miracles or guarantees, or use fear.'**
  String get claimNotAllowed;

  /// No description provided for @badHost.
  ///
  /// In en, this message translates to:
  /// **'Choose an approved astrologer.'**
  String get badHost;

  /// No description provided for @pastTime.
  ///
  /// In en, this message translates to:
  /// **'Choose a time in the future.'**
  String get pastTime;

  /// No description provided for @cancelOrderInStore.
  ///
  /// In en, this message translates to:
  /// **'Cancel this purchase in the app store.'**
  String get cancelOrderInStore;

  /// No description provided for @tooManyOrders.
  ///
  /// In en, this message translates to:
  /// **'You have too much in unpaid orders. Pay or cancel those first.'**
  String get tooManyOrders;

  /// No description provided for @storeShippingFee.
  ///
  /// In en, this message translates to:
  /// **'Shipping fee'**
  String get storeShippingFee;

  /// No description provided for @couponNotHere.
  ///
  /// In en, this message translates to:
  /// **'Payment here goes through the app store, so coupons cannot be used.'**
  String get couponNotHere;

  /// No description provided for @serverTitle.
  ///
  /// In en, this message translates to:
  /// **'Server address'**
  String get serverTitle;

  /// No description provided for @serverHint.
  ///
  /// In en, this message translates to:
  /// **'Enter an address starting with https://. Changing it signs you out.'**
  String get serverHint;

  /// No description provided for @serverSave.
  ///
  /// In en, this message translates to:
  /// **'Check and save'**
  String get serverSave;

  /// No description provided for @serverNotSet.
  ///
  /// In en, this message translates to:
  /// **'No server address is set.'**
  String get serverNotSet;

  /// No description provided for @serverUnreachable.
  ///
  /// In en, this message translates to:
  /// **'The server cannot be reached. Check your internet and the address.'**
  String get serverUnreachable;

  /// No description provided for @serverBadAddress.
  ///
  /// In en, this message translates to:
  /// **'This is not an https address.'**
  String get serverBadAddress;

  /// No description provided for @bankTitle.
  ///
  /// In en, this message translates to:
  /// **'Bank account (direct transfer)'**
  String get bankTitle;

  /// No description provided for @bankHelp.
  ///
  /// In en, this message translates to:
  /// **'Your payouts are sent straight to your bank or UPI. Give an account number with IFSC, or a UPI ID (not both). Write the name in English letters, as your bank has it. Do not give Aadhaar.'**
  String get bankHelp;

  /// No description provided for @bankChangeNote.
  ///
  /// In en, this message translates to:
  /// **'After a change, new consultations and payouts wait until the details are verified.'**
  String get bankChangeNote;

  /// No description provided for @bankSavedAlready.
  ///
  /// In en, this message translates to:
  /// **'Bank details are on record. To change them, fill in everything again.'**
  String get bankSavedAlready;

  /// No description provided for @accountHolder.
  ///
  /// In en, this message translates to:
  /// **'Account holder name'**
  String get accountHolder;

  /// No description provided for @accountNumber.
  ///
  /// In en, this message translates to:
  /// **'Account number'**
  String get accountNumber;

  /// No description provided for @ifscCode.
  ///
  /// In en, this message translates to:
  /// **'IFSC code'**
  String get ifscCode;

  /// No description provided for @upiId.
  ///
  /// In en, this message translates to:
  /// **'UPI ID'**
  String get upiId;

  /// No description provided for @panNumber.
  ///
  /// In en, this message translates to:
  /// **'PAN (optional)'**
  String get panNumber;

  /// No description provided for @panKept.
  ///
  /// In en, this message translates to:
  /// **'A PAN is on record. Leave empty to keep it.'**
  String get panKept;

  /// No description provided for @utrLabel.
  ///
  /// In en, this message translates to:
  /// **'UTR: {utr}'**
  String utrLabel(String utr);

  /// No description provided for @payoutStatus_processing.
  ///
  /// In en, this message translates to:
  /// **'Being sent'**
  String get payoutStatus_processing;

  /// No description provided for @payoutStatus_failed.
  ///
  /// In en, this message translates to:
  /// **'Failed'**
  String get payoutStatus_failed;

  /// No description provided for @payoutStatus_held.
  ///
  /// In en, this message translates to:
  /// **'Held'**
  String get payoutStatus_held;

  /// No description provided for @bankPayoutsOff.
  ///
  /// In en, this message translates to:
  /// **'Payouts by bank transfer are switched off.'**
  String get bankPayoutsOff;

  /// No description provided for @bankDetailsSet.
  ///
  /// In en, this message translates to:
  /// **'You are paid by bank transfer; a gateway account does not apply.'**
  String get bankDetailsSet;

  /// No description provided for @vastuRptTitle.
  ///
  /// In en, this message translates to:
  /// **'Vastu report'**
  String get vastuRptTitle;

  /// No description provided for @vastuRptProperty.
  ///
  /// In en, this message translates to:
  /// **'Property details'**
  String get vastuRptProperty;

  /// No description provided for @vastuRptName.
  ///
  /// In en, this message translates to:
  /// **'Name'**
  String get vastuRptName;

  /// No description provided for @vastuRptType.
  ///
  /// In en, this message translates to:
  /// **'Type'**
  String get vastuRptType;

  /// No description provided for @vastuRptAddress.
  ///
  /// In en, this message translates to:
  /// **'Address'**
  String get vastuRptAddress;

  /// No description provided for @vastuRptPlace.
  ///
  /// In en, this message translates to:
  /// **'Town / city'**
  String get vastuRptPlace;

  /// No description provided for @vastuRptYear.
  ///
  /// In en, this message translates to:
  /// **'Year built or planned'**
  String get vastuRptYear;

  /// No description provided for @vastuRptFloor.
  ///
  /// In en, this message translates to:
  /// **'Floor'**
  String get vastuRptFloor;

  /// No description provided for @vastuRptFacing.
  ///
  /// In en, this message translates to:
  /// **'Main entrance faces'**
  String get vastuRptFacing;

  /// No description provided for @vastuRptSummary.
  ///
  /// In en, this message translates to:
  /// **'Summary'**
  String get vastuRptSummary;

  /// No description provided for @vastuRptStrengths.
  ///
  /// In en, this message translates to:
  /// **'Strengths'**
  String get vastuRptStrengths;

  /// No description provided for @vastuRptLookAt.
  ///
  /// In en, this message translates to:
  /// **'Things to look at'**
  String get vastuRptLookAt;

  /// No description provided for @vastuRptPlan.
  ///
  /// In en, this message translates to:
  /// **'Plan with the Vastu Purusha Mandala'**
  String get vastuRptPlan;

  /// No description provided for @vastuRptNoPlan.
  ///
  /// In en, this message translates to:
  /// **'No plan is drawn yet. Add the plan and its north to see this part.'**
  String get vastuRptNoPlan;

  /// No description provided for @vastuRptCompass.
  ///
  /// In en, this message translates to:
  /// **'Compass reading'**
  String get vastuRptCompass;

  /// No description provided for @vastuRptMagnetic.
  ///
  /// In en, this message translates to:
  /// **'Magnetic heading'**
  String get vastuRptMagnetic;

  /// No description provided for @vastuRptDeclination.
  ///
  /// In en, this message translates to:
  /// **'Magnetic declination'**
  String get vastuRptDeclination;

  /// No description provided for @vastuRptTrue.
  ///
  /// In en, this message translates to:
  /// **'True heading'**
  String get vastuRptTrue;

  /// No description provided for @vastuRptNoCompass.
  ///
  /// In en, this message translates to:
  /// **'No compass reading is recorded.'**
  String get vastuRptNoCompass;

  /// No description provided for @vastuRptChecks.
  ///
  /// In en, this message translates to:
  /// **'Checks by category'**
  String get vastuRptChecks;

  /// No description provided for @vastuRptNotChecked.
  ///
  /// In en, this message translates to:
  /// **'Rules not checked for missing information: {count}.'**
  String vastuRptNotChecked(String count);

  /// No description provided for @vastuRptAyadi.
  ///
  /// In en, this message translates to:
  /// **'Ayadi calculation'**
  String get vastuRptAyadi;

  /// No description provided for @vastuRptAyadiNote.
  ///
  /// In en, this message translates to:
  /// **'From the outer rectangle of the plan: length {length}, breadth {breadth}.'**
  String vastuRptAyadiNote(String length, String breadth);

  /// No description provided for @vastuRptNoStar.
  ///
  /// In en, this message translates to:
  /// **'Link the owner’s kundli to compare with the birth star.'**
  String get vastuRptNoStar;

  /// No description provided for @vastuRptMuhurta.
  ///
  /// In en, this message translates to:
  /// **'Muhurta'**
  String get vastuRptMuhurta;

  /// No description provided for @vastuRptNoMuhurta.
  ///
  /// In en, this message translates to:
  /// **'No muhurta is listed here. Choose dates in the Muhurta part of the app.'**
  String get vastuRptNoMuhurta;

  /// No description provided for @vastuRptLadder.
  ///
  /// In en, this message translates to:
  /// **'Order of suggestions'**
  String get vastuRptLadder;

  /// No description provided for @vastuRptLadder1.
  ///
  /// In en, this message translates to:
  /// **'First, changes that cost nothing: what each room is used for, where furniture stands, keeping a space clean and open.'**
  String get vastuRptLadder1;

  /// No description provided for @vastuRptLadder2.
  ///
  /// In en, this message translates to:
  /// **'Then low-cost changes that leave the structure as it is.'**
  String get vastuRptLadder2;

  /// No description provided for @vastuRptLadder3.
  ///
  /// In en, this message translates to:
  /// **'For any structural change, consult a qualified architect or engineer and follow local building rules.'**
  String get vastuRptLadder3;

  /// No description provided for @vastuRptAppendix.
  ///
  /// In en, this message translates to:
  /// **'Source citations'**
  String get vastuRptAppendix;

  /// No description provided for @vastuRptChapter.
  ///
  /// In en, this message translates to:
  /// **'chapter'**
  String get vastuRptChapter;

  /// No description provided for @vastuRptVerse.
  ///
  /// In en, this message translates to:
  /// **'verse'**
  String get vastuRptVerse;

  /// No description provided for @vastuRptVerified.
  ///
  /// In en, this message translates to:
  /// **'checked in the source'**
  String get vastuRptVerified;

  /// No description provided for @vastuRptTraditional.
  ///
  /// In en, this message translates to:
  /// **'traditional guideline'**
  String get vastuRptTraditional;

  /// No description provided for @vastuRptUnit_ft.
  ///
  /// In en, this message translates to:
  /// **'ft'**
  String get vastuRptUnit_ft;

  /// No description provided for @vastuRptUnit_m.
  ///
  /// In en, this message translates to:
  /// **'m'**
  String get vastuRptUnit_m;

  /// No description provided for @vastuRptAyadiHasta.
  ///
  /// In en, this message translates to:
  /// **'Counted in whole hasta: {length} × {breadth} hasta (1 hasta = {cm} cm).'**
  String vastuRptAyadiHasta(String length, String breadth, String cm);

  /// No description provided for @vastuRptAyaMore.
  ///
  /// In en, this message translates to:
  /// **'Aya ({aya}) is more than vyaya ({vyaya}).'**
  String vastuRptAyaMore(String aya, String vyaya);

  /// No description provided for @vastuRptAyaNotMore.
  ///
  /// In en, this message translates to:
  /// **'Aya ({aya}) is not more than vyaya ({vyaya}).'**
  String vastuRptAyaNotMore(String aya, String vyaya);

  /// No description provided for @vastuRptAyaVyaya.
  ///
  /// In en, this message translates to:
  /// **'Aya and vyaya'**
  String get vastuRptAyaVyaya;

  /// No description provided for @vastuRptBirthStar.
  ///
  /// In en, this message translates to:
  /// **'Birth star: {birth}; star of the house: {house}.'**
  String vastuRptBirthStar(String birth, String house);

  /// No description provided for @vastuRptBirthRelation.
  ///
  /// In en, this message translates to:
  /// **'Relation to the birth star'**
  String get vastuRptBirthRelation;

  /// No description provided for @vastuRptFormulaNote.
  ///
  /// In en, this message translates to:
  /// **'These formulas are a traditional guideline; they have not been checked in the source text.'**
  String get vastuRptFormulaNote;

  /// No description provided for @vastuRptAyadiCounts.
  ///
  /// In en, this message translates to:
  /// **'The counts above include the Ayadi checks: favourable {favourable}, neutral {neutral}, needs attention {attention}.'**
  String vastuRptAyadiCounts(
    String favourable,
    String neutral,
    String attention,
  );

  /// No description provided for @vastuRptAyadiLook.
  ///
  /// In en, this message translates to:
  /// **'To look at in the Ayadi calculation: {what}.'**
  String vastuRptAyadiLook(String what);

  /// No description provided for @vastuRptCornerCut.
  ///
  /// In en, this message translates to:
  /// **'{corner} corner cut'**
  String vastuRptCornerCut(String corner);

  /// No description provided for @vastuRptCornerExtended.
  ///
  /// In en, this message translates to:
  /// **'{corner} corner extended'**
  String vastuRptCornerExtended(String corner);

  /// No description provided for @vastuRptCentre.
  ///
  /// In en, this message translates to:
  /// **'Centre of the mandala'**
  String get vastuRptCentre;

  /// No description provided for @vastuRptMarma.
  ///
  /// In en, this message translates to:
  /// **'Marma points'**
  String get vastuRptMarma;

  /// No description provided for @vastuRptCategory.
  ///
  /// In en, this message translates to:
  /// **'Category'**
  String get vastuRptCategory;

  /// No description provided for @vastuRptPage.
  ///
  /// In en, this message translates to:
  /// **'p. {page}'**
  String vastuRptPage(String page);

  /// No description provided for @vastuRptMiddle.
  ///
  /// In en, this message translates to:
  /// **'Centre'**
  String get vastuRptMiddle;

  /// No description provided for @vastuRptNoRuleRooms.
  ///
  /// In en, this message translates to:
  /// **'This app has no rule from the texts about these rooms: {what}.'**
  String vastuRptNoRuleRooms(String what);

  /// No description provided for @vastuRptSilentRooms.
  ///
  /// In en, this message translates to:
  /// **'No rule speaks about these rooms where they are now: {what}.'**
  String vastuRptSilentRooms(String what);

  /// No description provided for @vastuRptSilentTrees.
  ///
  /// In en, this message translates to:
  /// **'No rule speaks about these trees where they stand: {what}.'**
  String vastuRptSilentTrees(String what);

  /// No description provided for @vastuRptSubject.
  ///
  /// In en, this message translates to:
  /// **'Subject'**
  String get vastuRptSubject;

  /// No description provided for @vastuRptClosing.
  ///
  /// In en, this message translates to:
  /// **'Your own care and effort matter most in keeping a home clean, open and happy.'**
  String get vastuRptClosing;

  /// No description provided for @vastuRptText_brihat_samhita.
  ///
  /// In en, this message translates to:
  /// **'Brihat Samhita'**
  String get vastuRptText_brihat_samhita;

  /// No description provided for @vastuRptText_mayamata.
  ///
  /// In en, this message translates to:
  /// **'Mayamata'**
  String get vastuRptText_mayamata;

  /// No description provided for @vastuRptText_manasara.
  ///
  /// In en, this message translates to:
  /// **'Manasara'**
  String get vastuRptText_manasara;

  /// No description provided for @vastuRptText_samarangana_sutradhara.
  ///
  /// In en, this message translates to:
  /// **'Samarangana Sutradhara'**
  String get vastuRptText_samarangana_sutradhara;

  /// No description provided for @vastuRptText_muhurta_tradition.
  ///
  /// In en, this message translates to:
  /// **'Muhurta tradition'**
  String get vastuRptText_muhurta_tradition;

  /// No description provided for @vastuRptText_modern_convention.
  ///
  /// In en, this message translates to:
  /// **'Modern convention'**
  String get vastuRptText_modern_convention;

  /// No description provided for @vastuRptBand_favourable.
  ///
  /// In en, this message translates to:
  /// **'Favourable'**
  String get vastuRptBand_favourable;

  /// No description provided for @vastuRptBand_neutral.
  ///
  /// In en, this message translates to:
  /// **'Neutral'**
  String get vastuRptBand_neutral;

  /// No description provided for @vastuRptBand_needs_attention.
  ///
  /// In en, this message translates to:
  /// **'Needs attention'**
  String get vastuRptBand_needs_attention;

  /// No description provided for @vastuRptBand_not_checked.
  ///
  /// In en, this message translates to:
  /// **'Not checked'**
  String get vastuRptBand_not_checked;

  /// No description provided for @vastuRptType_house.
  ///
  /// In en, this message translates to:
  /// **'House'**
  String get vastuRptType_house;

  /// No description provided for @vastuRptType_flat.
  ///
  /// In en, this message translates to:
  /// **'Flat'**
  String get vastuRptType_flat;

  /// No description provided for @vastuRptType_plot.
  ///
  /// In en, this message translates to:
  /// **'Plot'**
  String get vastuRptType_plot;

  /// No description provided for @vastuRptType_shop.
  ///
  /// In en, this message translates to:
  /// **'Shop'**
  String get vastuRptType_shop;

  /// No description provided for @vastuRptType_office.
  ///
  /// In en, this message translates to:
  /// **'Office'**
  String get vastuRptType_office;

  /// No description provided for @vastuRptType_factory.
  ///
  /// In en, this message translates to:
  /// **'Factory / godown'**
  String get vastuRptType_factory;

  /// No description provided for @vastuRptDir_N.
  ///
  /// In en, this message translates to:
  /// **'North'**
  String get vastuRptDir_N;

  /// No description provided for @vastuRptDir_NE.
  ///
  /// In en, this message translates to:
  /// **'North-east'**
  String get vastuRptDir_NE;

  /// No description provided for @vastuRptDir_E.
  ///
  /// In en, this message translates to:
  /// **'East'**
  String get vastuRptDir_E;

  /// No description provided for @vastuRptDir_SE.
  ///
  /// In en, this message translates to:
  /// **'South-east'**
  String get vastuRptDir_SE;

  /// No description provided for @vastuRptDir_S.
  ///
  /// In en, this message translates to:
  /// **'South'**
  String get vastuRptDir_S;

  /// No description provided for @vastuRptDir_SW.
  ///
  /// In en, this message translates to:
  /// **'South-west'**
  String get vastuRptDir_SW;

  /// No description provided for @vastuRptDir_W.
  ///
  /// In en, this message translates to:
  /// **'West'**
  String get vastuRptDir_W;

  /// No description provided for @vastuRptDir_NW.
  ///
  /// In en, this message translates to:
  /// **'North-west'**
  String get vastuRptDir_NW;

  /// No description provided for @vastuRptCat_site.
  ///
  /// In en, this message translates to:
  /// **'Site'**
  String get vastuRptCat_site;

  /// No description provided for @vastuRptCat_slope.
  ///
  /// In en, this message translates to:
  /// **'Slope'**
  String get vastuRptCat_slope;

  /// No description provided for @vastuRptCat_soil_test.
  ///
  /// In en, this message translates to:
  /// **'Soil test (traditional)'**
  String get vastuRptCat_soil_test;

  /// No description provided for @vastuRptCat_shape.
  ///
  /// In en, this message translates to:
  /// **'Shape'**
  String get vastuRptCat_shape;

  /// No description provided for @vastuRptCat_mandala.
  ///
  /// In en, this message translates to:
  /// **'Mandala'**
  String get vastuRptCat_mandala;

  /// No description provided for @vastuRptCat_entrance.
  ///
  /// In en, this message translates to:
  /// **'Entrance'**
  String get vastuRptCat_entrance;

  /// No description provided for @vastuRptCat_room_placement.
  ///
  /// In en, this message translates to:
  /// **'Room placement'**
  String get vastuRptCat_room_placement;

  /// No description provided for @vastuRptCat_water.
  ///
  /// In en, this message translates to:
  /// **'Water'**
  String get vastuRptCat_water;

  /// No description provided for @vastuRptCat_trees.
  ///
  /// In en, this message translates to:
  /// **'Trees'**
  String get vastuRptCat_trees;

  /// No description provided for @vastuRptCat_ayadi.
  ///
  /// In en, this message translates to:
  /// **'Ayadi'**
  String get vastuRptCat_ayadi;

  /// No description provided for @vastuRptCat_muhurta.
  ///
  /// In en, this message translates to:
  /// **'Muhurta'**
  String get vastuRptCat_muhurta;

  /// No description provided for @vastuRptCat_construction_order.
  ///
  /// In en, this message translates to:
  /// **'Order of building'**
  String get vastuRptCat_construction_order;

  /// No description provided for @vastuPlanNeeded.
  ///
  /// In en, this message translates to:
  /// **'First add the outline of the plan and its north.'**
  String get vastuPlanNeeded;

  /// No description provided for @vastuOrderWaiting.
  ///
  /// In en, this message translates to:
  /// **'Waiting for the payment to be confirmed. If you did not pay, you can buy again in a little while.'**
  String get vastuOrderWaiting;

  /// No description provided for @vastuVersionConflict.
  ///
  /// In en, this message translates to:
  /// **'This plan was changed elsewhere. Open it again and make your change.'**
  String get vastuVersionConflict;

  /// No description provided for @vastuPlaceNeeded.
  ///
  /// In en, this message translates to:
  /// **'First choose the place of this property.'**
  String get vastuPlaceNeeded;

  /// No description provided for @vastuLimit.
  ///
  /// In en, this message translates to:
  /// **'The largest number of properties is saved. Remove one to add another.'**
  String get vastuLimit;

  /// No description provided for @vastuImageLimit.
  ///
  /// In en, this message translates to:
  /// **'The limit of saved plan files is reached. Remove one to add another.'**
  String get vastuImageLimit;

  /// No description provided for @vastuReadings.
  ///
  /// In en, this message translates to:
  /// **'The readings do not agree. Please measure again.'**
  String get vastuReadings;

  /// No description provided for @vastuDimensions.
  ///
  /// In en, this message translates to:
  /// **'These measurements cannot be used. Please change them.'**
  String get vastuDimensions;

  /// No description provided for @vastuSessionClosed.
  ///
  /// In en, this message translates to:
  /// **'A property can be shown only in an open consultation.'**
  String get vastuSessionClosed;

  /// No description provided for @vastuExpertNeeded.
  ///
  /// In en, this message translates to:
  /// **'Choose a Vastu expert.'**
  String get vastuExpertNeeded;

  /// No description provided for @vastuAlreadyShared.
  ///
  /// In en, this message translates to:
  /// **'Another property is already shared in this consultation.'**
  String get vastuAlreadyShared;

  /// No description provided for @vastu.
  ///
  /// In en, this message translates to:
  /// **'Vastu'**
  String get vastu;

  /// No description provided for @vastuIntro.
  ///
  /// In en, this message translates to:
  /// **'Draw the plan of your home, flat or shop and see what matches the tradition.'**
  String get vastuIntro;

  /// No description provided for @vastuDisclaimer.
  ///
  /// In en, this message translates to:
  /// **'Traditional guidance; not engineering, medical, legal or financial advice, and no promise of any result.'**
  String get vastuDisclaimer;

  /// No description provided for @vastuAddProperty.
  ///
  /// In en, this message translates to:
  /// **'Add a property'**
  String get vastuAddProperty;

  /// No description provided for @vastuEditProperty.
  ///
  /// In en, this message translates to:
  /// **'Edit property'**
  String get vastuEditProperty;

  /// No description provided for @vastuDeleteProperty.
  ///
  /// In en, this message translates to:
  /// **'Delete this property'**
  String get vastuDeleteProperty;

  /// No description provided for @vastuNoProperties.
  ///
  /// In en, this message translates to:
  /// **'No property yet. Add your first one to begin.'**
  String get vastuNoProperties;

  /// No description provided for @vastuSiteGuide.
  ///
  /// In en, this message translates to:
  /// **'Choosing a site and soil tests'**
  String get vastuSiteGuide;

  /// No description provided for @vastuType.
  ///
  /// In en, this message translates to:
  /// **'Type'**
  String get vastuType;

  /// No description provided for @vastuType_house.
  ///
  /// In en, this message translates to:
  /// **'House'**
  String get vastuType_house;

  /// No description provided for @vastuType_flat.
  ///
  /// In en, this message translates to:
  /// **'Flat'**
  String get vastuType_flat;

  /// No description provided for @vastuType_plot.
  ///
  /// In en, this message translates to:
  /// **'Plot'**
  String get vastuType_plot;

  /// No description provided for @vastuType_shop.
  ///
  /// In en, this message translates to:
  /// **'Shop'**
  String get vastuType_shop;

  /// No description provided for @vastuType_office.
  ///
  /// In en, this message translates to:
  /// **'Office'**
  String get vastuType_office;

  /// No description provided for @vastuType_factory.
  ///
  /// In en, this message translates to:
  /// **'Factory or godown'**
  String get vastuType_factory;

  /// No description provided for @vastuName.
  ///
  /// In en, this message translates to:
  /// **'Name (for example, Our home)'**
  String get vastuName;

  /// No description provided for @vastuPlace.
  ///
  /// In en, this message translates to:
  /// **'City or place'**
  String get vastuPlace;

  /// No description provided for @vastuOwner.
  ///
  /// In en, this message translates to:
  /// **'Owner\'s profile'**
  String get vastuOwner;

  /// No description provided for @vastuSpouse.
  ///
  /// In en, this message translates to:
  /// **'Spouse\'s profile (optional)'**
  String get vastuSpouse;

  /// No description provided for @vastuNobody.
  ///
  /// In en, this message translates to:
  /// **'None chosen'**
  String get vastuNobody;

  /// No description provided for @vastuYear.
  ///
  /// In en, this message translates to:
  /// **'Year built or planned'**
  String get vastuYear;

  /// No description provided for @vastuFloorOfHome.
  ///
  /// In en, this message translates to:
  /// **'Floor number (optional)'**
  String get vastuFloorOfHome;

  /// No description provided for @vastuFacing.
  ///
  /// In en, this message translates to:
  /// **'Main door faces'**
  String get vastuFacing;

  /// No description provided for @vastuNotKnown.
  ///
  /// In en, this message translates to:
  /// **'Not known'**
  String get vastuNotKnown;

  /// No description provided for @vastuHistory.
  ///
  /// In en, this message translates to:
  /// **'Change history'**
  String get vastuHistory;

  /// No description provided for @vastuField_type.
  ///
  /// In en, this message translates to:
  /// **'Type'**
  String get vastuField_type;

  /// No description provided for @vastuField_name.
  ///
  /// In en, this message translates to:
  /// **'Name'**
  String get vastuField_name;

  /// No description provided for @vastuField_place.
  ///
  /// In en, this message translates to:
  /// **'Place'**
  String get vastuField_place;

  /// No description provided for @vastuField_lat.
  ///
  /// In en, this message translates to:
  /// **'Latitude'**
  String get vastuField_lat;

  /// No description provided for @vastuField_lon.
  ///
  /// In en, this message translates to:
  /// **'Longitude'**
  String get vastuField_lon;

  /// No description provided for @vastuField_owner_profile_id.
  ///
  /// In en, this message translates to:
  /// **'Owner\'s profile'**
  String get vastuField_owner_profile_id;

  /// No description provided for @vastuField_spouse_profile_id.
  ///
  /// In en, this message translates to:
  /// **'Spouse\'s profile'**
  String get vastuField_spouse_profile_id;

  /// No description provided for @vastuField_year.
  ///
  /// In en, this message translates to:
  /// **'Year'**
  String get vastuField_year;

  /// No description provided for @vastuField_floor.
  ///
  /// In en, this message translates to:
  /// **'Floor'**
  String get vastuField_floor;

  /// No description provided for @vastuField_facing.
  ///
  /// In en, this message translates to:
  /// **'Door direction'**
  String get vastuField_facing;

  /// No description provided for @vastuZone_N.
  ///
  /// In en, this message translates to:
  /// **'North'**
  String get vastuZone_N;

  /// No description provided for @vastuZone_NE.
  ///
  /// In en, this message translates to:
  /// **'North-east'**
  String get vastuZone_NE;

  /// No description provided for @vastuZone_E.
  ///
  /// In en, this message translates to:
  /// **'East'**
  String get vastuZone_E;

  /// No description provided for @vastuZone_SE.
  ///
  /// In en, this message translates to:
  /// **'South-east'**
  String get vastuZone_SE;

  /// No description provided for @vastuZone_S.
  ///
  /// In en, this message translates to:
  /// **'South'**
  String get vastuZone_S;

  /// No description provided for @vastuZone_SW.
  ///
  /// In en, this message translates to:
  /// **'South-west'**
  String get vastuZone_SW;

  /// No description provided for @vastuZone_W.
  ///
  /// In en, this message translates to:
  /// **'West'**
  String get vastuZone_W;

  /// No description provided for @vastuZone_NW.
  ///
  /// In en, this message translates to:
  /// **'North-west'**
  String get vastuZone_NW;

  /// No description provided for @vastuZone_center.
  ///
  /// In en, this message translates to:
  /// **'Centre'**
  String get vastuZone_center;

  /// No description provided for @vastuFloor.
  ///
  /// In en, this message translates to:
  /// **'Choose floor'**
  String get vastuFloor;

  /// No description provided for @vastuGroundFloor.
  ///
  /// In en, this message translates to:
  /// **'Ground floor'**
  String get vastuGroundFloor;

  /// No description provided for @vastuFloorN.
  ///
  /// In en, this message translates to:
  /// **'Floor {n}'**
  String vastuFloorN(String n);

  /// No description provided for @vastuTabPlan.
  ///
  /// In en, this message translates to:
  /// **'Plan'**
  String get vastuTabPlan;

  /// No description provided for @vastuTabCompass.
  ///
  /// In en, this message translates to:
  /// **'Compass'**
  String get vastuTabCompass;

  /// No description provided for @vastuTabMandala.
  ///
  /// In en, this message translates to:
  /// **'Mandala'**
  String get vastuTabMandala;

  /// No description provided for @vastuTabChecks.
  ///
  /// In en, this message translates to:
  /// **'Checks'**
  String get vastuTabChecks;

  /// No description provided for @vastuTabAyadi.
  ///
  /// In en, this message translates to:
  /// **'Ayadi'**
  String get vastuTabAyadi;

  /// No description provided for @vastuToolSelect.
  ///
  /// In en, this message translates to:
  /// **'Select / move'**
  String get vastuToolSelect;

  /// No description provided for @vastuToolOutline.
  ///
  /// In en, this message translates to:
  /// **'Outline'**
  String get vastuToolOutline;

  /// No description provided for @vastuToolRoom.
  ///
  /// In en, this message translates to:
  /// **'Room'**
  String get vastuToolRoom;

  /// No description provided for @vastuDoor.
  ///
  /// In en, this message translates to:
  /// **'Main door'**
  String get vastuDoor;

  /// No description provided for @vastuToolWater.
  ///
  /// In en, this message translates to:
  /// **'Water'**
  String get vastuToolWater;

  /// No description provided for @vastuToolTree.
  ///
  /// In en, this message translates to:
  /// **'Tree'**
  String get vastuToolTree;

  /// No description provided for @vastuToolNorth.
  ///
  /// In en, this message translates to:
  /// **'North arrow'**
  String get vastuToolNorth;

  /// No description provided for @vastuNorthShort.
  ///
  /// In en, this message translates to:
  /// **'N'**
  String get vastuNorthShort;

  /// No description provided for @vastuRectangle.
  ///
  /// In en, this message translates to:
  /// **'Rectangle outline'**
  String get vastuRectangle;

  /// No description provided for @vastuFinishOutline.
  ///
  /// In en, this message translates to:
  /// **'Finish outline'**
  String get vastuFinishOutline;

  /// No description provided for @vastuWidth.
  ///
  /// In en, this message translates to:
  /// **'Width (across)'**
  String get vastuWidth;

  /// No description provided for @vastuDepth.
  ///
  /// In en, this message translates to:
  /// **'Depth (top to bottom)'**
  String get vastuDepth;

  /// No description provided for @vastuUndo.
  ///
  /// In en, this message translates to:
  /// **'Undo'**
  String get vastuUndo;

  /// No description provided for @vastuRedo.
  ///
  /// In en, this message translates to:
  /// **'Redo'**
  String get vastuRedo;

  /// No description provided for @vastuZoomIn.
  ///
  /// In en, this message translates to:
  /// **'Zoom in'**
  String get vastuZoomIn;

  /// No description provided for @vastuZoomOut.
  ///
  /// In en, this message translates to:
  /// **'Zoom out'**
  String get vastuZoomOut;

  /// No description provided for @vastuFit.
  ///
  /// In en, this message translates to:
  /// **'Show whole plan'**
  String get vastuFit;

  /// No description provided for @vastuSnap.
  ///
  /// In en, this message translates to:
  /// **'Snap to grid'**
  String get vastuSnap;

  /// No description provided for @vastuDetails.
  ///
  /// In en, this message translates to:
  /// **'Site details'**
  String get vastuDetails;

  /// No description provided for @vastuRoomList.
  ///
  /// In en, this message translates to:
  /// **'Room list'**
  String get vastuRoomList;

  /// No description provided for @vastuUpload.
  ///
  /// In en, this message translates to:
  /// **'Add plan image'**
  String get vastuUpload;

  /// No description provided for @vastuRemoveImage.
  ///
  /// In en, this message translates to:
  /// **'Remove image'**
  String get vastuRemoveImage;

  /// No description provided for @vastuImageSmaller.
  ///
  /// In en, this message translates to:
  /// **'Smaller image'**
  String get vastuImageSmaller;

  /// No description provided for @vastuImageLarger.
  ///
  /// In en, this message translates to:
  /// **'Larger image'**
  String get vastuImageLarger;

  /// No description provided for @vastuPdfStored.
  ///
  /// In en, this message translates to:
  /// **'PDF saved; add a PNG or JPG to trace over it.'**
  String get vastuPdfStored;

  /// No description provided for @vastuBadFile.
  ///
  /// In en, this message translates to:
  /// **'Choose a PNG, JPG or PDF file up to 5 MB.'**
  String get vastuBadFile;

  /// No description provided for @vastuSaving.
  ///
  /// In en, this message translates to:
  /// **'Saving'**
  String get vastuSaving;

  /// No description provided for @vastuUnsaved.
  ///
  /// In en, this message translates to:
  /// **'Not saved yet'**
  String get vastuUnsaved;

  /// No description provided for @vastuSaveFailed.
  ///
  /// In en, this message translates to:
  /// **'Not saved'**
  String get vastuSaveFailed;

  /// No description provided for @vastuConflict.
  ///
  /// In en, this message translates to:
  /// **'Plan changed elsewhere'**
  String get vastuConflict;

  /// No description provided for @vastuReload.
  ///
  /// In en, this message translates to:
  /// **'Load latest'**
  String get vastuReload;

  /// No description provided for @vastuHintSelect.
  ///
  /// In en, this message translates to:
  /// **'Tap a room; drag to move. Pinch to zoom.'**
  String get vastuHintSelect;

  /// No description provided for @vastuHintOutline.
  ///
  /// In en, this message translates to:
  /// **'Tap the corners in order (at least 3), or use a rectangle.'**
  String get vastuHintOutline;

  /// No description provided for @vastuHintRoom.
  ///
  /// In en, this message translates to:
  /// **'Drag to draw a room, or tap.'**
  String get vastuHintRoom;

  /// No description provided for @vastuHintPoint.
  ///
  /// In en, this message translates to:
  /// **'Tap the place on the plan.'**
  String get vastuHintPoint;

  /// No description provided for @vastuHintNorth.
  ///
  /// In en, this message translates to:
  /// **'Drag towards north ({deg}°).'**
  String vastuHintNorth(String deg);

  /// No description provided for @vastuNoRooms.
  ///
  /// In en, this message translates to:
  /// **'No rooms drawn yet.'**
  String get vastuNoRooms;

  /// No description provided for @vastuPlanSummary.
  ///
  /// In en, this message translates to:
  /// **'Plan: {corners} corners; rooms: {rooms}; north {north}°'**
  String vastuPlanSummary(String corners, String rooms, String north);

  /// No description provided for @vastuRoom_entrance.
  ///
  /// In en, this message translates to:
  /// **'Entrance'**
  String get vastuRoom_entrance;

  /// No description provided for @vastuRoom_kitchen.
  ///
  /// In en, this message translates to:
  /// **'Kitchen'**
  String get vastuRoom_kitchen;

  /// No description provided for @vastuRoom_puja.
  ///
  /// In en, this message translates to:
  /// **'Puja room'**
  String get vastuRoom_puja;

  /// No description provided for @vastuRoom_master_bedroom.
  ///
  /// In en, this message translates to:
  /// **'Master bedroom'**
  String get vastuRoom_master_bedroom;

  /// No description provided for @vastuRoom_bedroom.
  ///
  /// In en, this message translates to:
  /// **'Bedroom'**
  String get vastuRoom_bedroom;

  /// No description provided for @vastuRoom_toilet.
  ///
  /// In en, this message translates to:
  /// **'Toilet'**
  String get vastuRoom_toilet;

  /// No description provided for @vastuRoom_bathroom.
  ///
  /// In en, this message translates to:
  /// **'Bathroom'**
  String get vastuRoom_bathroom;

  /// No description provided for @vastuRoom_living.
  ///
  /// In en, this message translates to:
  /// **'Living room'**
  String get vastuRoom_living;

  /// No description provided for @vastuRoom_dining.
  ///
  /// In en, this message translates to:
  /// **'Dining'**
  String get vastuRoom_dining;

  /// No description provided for @vastuRoom_store.
  ///
  /// In en, this message translates to:
  /// **'Grain store'**
  String get vastuRoom_store;

  /// No description provided for @vastuRoom_staircase.
  ///
  /// In en, this message translates to:
  /// **'Staircase'**
  String get vastuRoom_staircase;

  /// No description provided for @vastuRoom_overhead_tank.
  ///
  /// In en, this message translates to:
  /// **'Overhead tank'**
  String get vastuRoom_overhead_tank;

  /// No description provided for @vastuRoom_underground_tank.
  ///
  /// In en, this message translates to:
  /// **'Underground tank or borewell'**
  String get vastuRoom_underground_tank;

  /// No description provided for @vastuRoom_septic_tank.
  ///
  /// In en, this message translates to:
  /// **'Septic tank'**
  String get vastuRoom_septic_tank;

  /// No description provided for @vastuRoom_balcony.
  ///
  /// In en, this message translates to:
  /// **'Balcony'**
  String get vastuRoom_balcony;

  /// No description provided for @vastuRoom_open_space.
  ///
  /// In en, this message translates to:
  /// **'Open space'**
  String get vastuRoom_open_space;

  /// No description provided for @vastuRoom_parking.
  ///
  /// In en, this message translates to:
  /// **'Parking'**
  String get vastuRoom_parking;

  /// No description provided for @vastuRoom_study.
  ///
  /// In en, this message translates to:
  /// **'Study or office'**
  String get vastuRoom_study;

  /// No description provided for @vastuRoom_guest_room.
  ///
  /// In en, this message translates to:
  /// **'Guest room'**
  String get vastuRoom_guest_room;

  /// No description provided for @vastuRoom_utensil_store.
  ///
  /// In en, this message translates to:
  /// **'Utensil store'**
  String get vastuRoom_utensil_store;

  /// No description provided for @vastuRoom_treasury.
  ///
  /// In en, this message translates to:
  /// **'Treasury'**
  String get vastuRoom_treasury;

  /// No description provided for @vastuTree_peepal.
  ///
  /// In en, this message translates to:
  /// **'Peepal'**
  String get vastuTree_peepal;

  /// No description provided for @vastuTree_banyan.
  ///
  /// In en, this message translates to:
  /// **'Banyan'**
  String get vastuTree_banyan;

  /// No description provided for @vastuTree_udumbara.
  ///
  /// In en, this message translates to:
  /// **'Udumbara (cluster fig)'**
  String get vastuTree_udumbara;

  /// No description provided for @vastuTree_plaksha.
  ///
  /// In en, this message translates to:
  /// **'Plaksha'**
  String get vastuTree_plaksha;

  /// No description provided for @vastuTree_thorny.
  ///
  /// In en, this message translates to:
  /// **'Thorny tree'**
  String get vastuTree_thorny;

  /// No description provided for @vastuTree_milky.
  ///
  /// In en, this message translates to:
  /// **'Milky tree'**
  String get vastuTree_milky;

  /// No description provided for @vastuTree_fruit.
  ///
  /// In en, this message translates to:
  /// **'Fruit tree'**
  String get vastuTree_fruit;

  /// No description provided for @vastuUnits.
  ///
  /// In en, this message translates to:
  /// **'Unit'**
  String get vastuUnits;

  /// No description provided for @vastuUnit_ft.
  ///
  /// In en, this message translates to:
  /// **'Feet'**
  String get vastuUnit_ft;

  /// No description provided for @vastuUnit_m.
  ///
  /// In en, this message translates to:
  /// **'Metres'**
  String get vastuUnit_m;

  /// No description provided for @vastuUnit_hasta.
  ///
  /// In en, this message translates to:
  /// **'Hasta'**
  String get vastuUnit_hasta;

  /// No description provided for @vastuNorthDegrees.
  ///
  /// In en, this message translates to:
  /// **'North, clockwise from the plan\'s top (degrees)'**
  String get vastuNorthDegrees;

  /// No description provided for @vastuSlope.
  ///
  /// In en, this message translates to:
  /// **'Ground falls towards'**
  String get vastuSlope;

  /// No description provided for @vastuLevel.
  ///
  /// In en, this message translates to:
  /// **'Level'**
  String get vastuLevel;

  /// No description provided for @vastuSiteTests.
  ///
  /// In en, this message translates to:
  /// **'Site tests'**
  String get vastuSiteTests;

  /// No description provided for @vastuTest_pit_refill.
  ///
  /// In en, this message translates to:
  /// **'Pit refill test'**
  String get vastuTest_pit_refill;

  /// No description provided for @vastuTest_pit_water.
  ///
  /// In en, this message translates to:
  /// **'Water test'**
  String get vastuTest_pit_water;

  /// No description provided for @vastuTest_flower.
  ///
  /// In en, this message translates to:
  /// **'Flower test'**
  String get vastuTest_flower;

  /// No description provided for @vastuTest_soil_colour.
  ///
  /// In en, this message translates to:
  /// **'Soil colour'**
  String get vastuTest_soil_colour;

  /// No description provided for @vastuTest_soil_smell.
  ///
  /// In en, this message translates to:
  /// **'Soil smell'**
  String get vastuTest_soil_smell;

  /// No description provided for @vastuResult_surplus.
  ///
  /// In en, this message translates to:
  /// **'Earth left over'**
  String get vastuResult_surplus;

  /// No description provided for @vastuResult_equal.
  ///
  /// In en, this message translates to:
  /// **'Just fills the pit'**
  String get vastuResult_equal;

  /// No description provided for @vastuResult_deficit.
  ///
  /// In en, this message translates to:
  /// **'Earth falls short'**
  String get vastuResult_deficit;

  /// No description provided for @vastuResult_full.
  ///
  /// In en, this message translates to:
  /// **'Level hardly falls'**
  String get vastuResult_full;

  /// No description provided for @vastuResult_partial.
  ///
  /// In en, this message translates to:
  /// **'Falls a little'**
  String get vastuResult_partial;

  /// No description provided for @vastuResult_dry.
  ///
  /// In en, this message translates to:
  /// **'Pit is dry'**
  String get vastuResult_dry;

  /// No description provided for @vastuResult_fresh.
  ///
  /// In en, this message translates to:
  /// **'Flowers stay fresh'**
  String get vastuResult_fresh;

  /// No description provided for @vastuResult_faded.
  ///
  /// In en, this message translates to:
  /// **'Flowers fade'**
  String get vastuResult_faded;

  /// No description provided for @vastuResult_white.
  ///
  /// In en, this message translates to:
  /// **'White'**
  String get vastuResult_white;

  /// No description provided for @vastuResult_red.
  ///
  /// In en, this message translates to:
  /// **'Red'**
  String get vastuResult_red;

  /// No description provided for @vastuResult_yellow.
  ///
  /// In en, this message translates to:
  /// **'Yellow'**
  String get vastuResult_yellow;

  /// No description provided for @vastuResult_black.
  ///
  /// In en, this message translates to:
  /// **'Black'**
  String get vastuResult_black;

  /// No description provided for @vastuResult_mixed.
  ///
  /// In en, this message translates to:
  /// **'Mixed'**
  String get vastuResult_mixed;

  /// No description provided for @vastuResult_pleasant.
  ///
  /// In en, this message translates to:
  /// **'Pleasant'**
  String get vastuResult_pleasant;

  /// No description provided for @vastuResult_unpleasant.
  ///
  /// In en, this message translates to:
  /// **'Unpleasant'**
  String get vastuResult_unpleasant;

  /// No description provided for @vastuObstructions.
  ///
  /// In en, this message translates to:
  /// **'Opposite the main door'**
  String get vastuObstructions;

  /// No description provided for @vastuObstruction_tree.
  ///
  /// In en, this message translates to:
  /// **'Tree'**
  String get vastuObstruction_tree;

  /// No description provided for @vastuObstruction_road.
  ///
  /// In en, this message translates to:
  /// **'Road'**
  String get vastuObstruction_road;

  /// No description provided for @vastuObstruction_corner.
  ///
  /// In en, this message translates to:
  /// **'Building corner'**
  String get vastuObstruction_corner;

  /// No description provided for @vastuObstruction_well.
  ///
  /// In en, this message translates to:
  /// **'Well'**
  String get vastuObstruction_well;

  /// No description provided for @vastuObstruction_pillar.
  ///
  /// In en, this message translates to:
  /// **'Pillar'**
  String get vastuObstruction_pillar;

  /// No description provided for @vastuObstruction_temple.
  ///
  /// In en, this message translates to:
  /// **'Temple'**
  String get vastuObstruction_temple;

  /// No description provided for @vastuObstruction_water_drain.
  ///
  /// In en, this message translates to:
  /// **'Water drain'**
  String get vastuObstruction_water_drain;

  /// No description provided for @vastuObstruction_mud.
  ///
  /// In en, this message translates to:
  /// **'Mud'**
  String get vastuObstruction_mud;

  /// No description provided for @vastuObstruction_crossroad.
  ///
  /// In en, this message translates to:
  /// **'Crossroad'**
  String get vastuObstruction_crossroad;

  /// No description provided for @vastuDoorFaults.
  ///
  /// In en, this message translates to:
  /// **'About the door'**
  String get vastuDoorFaults;

  /// No description provided for @vastuDoorFault_self_opening.
  ///
  /// In en, this message translates to:
  /// **'Opens by itself'**
  String get vastuDoorFault_self_opening;

  /// No description provided for @vastuDoorFault_self_closing.
  ///
  /// In en, this message translates to:
  /// **'Closes by itself'**
  String get vastuDoorFault_self_closing;

  /// No description provided for @vastuDoorFault_too_large.
  ///
  /// In en, this message translates to:
  /// **'Too large'**
  String get vastuDoorFault_too_large;

  /// No description provided for @vastuDoorFault_too_low.
  ///
  /// In en, this message translates to:
  /// **'Too low'**
  String get vastuDoorFault_too_low;

  /// No description provided for @vastuDoorFault_door_over_door.
  ///
  /// In en, this message translates to:
  /// **'A door above a door'**
  String get vastuDoorFault_door_over_door;

  /// No description provided for @vastuDoorFault_narrow.
  ///
  /// In en, this message translates to:
  /// **'Narrow'**
  String get vastuDoorFault_narrow;

  /// No description provided for @vastuDoorFault_not_closing.
  ///
  /// In en, this message translates to:
  /// **'Does not close'**
  String get vastuDoorFault_not_closing;

  /// No description provided for @vastuDoorFault_crooked.
  ///
  /// In en, this message translates to:
  /// **'Crooked'**
  String get vastuDoorFault_crooked;

  /// No description provided for @vastuDoorFault_bent_in.
  ///
  /// In en, this message translates to:
  /// **'Bent inwards'**
  String get vastuDoorFault_bent_in;

  /// No description provided for @vastuDoorFault_bent_out.
  ///
  /// In en, this message translates to:
  /// **'Bent outwards'**
  String get vastuDoorFault_bent_out;

  /// No description provided for @vastuDoorFault_centre.
  ///
  /// In en, this message translates to:
  /// **'Exactly at the centre of the wall'**
  String get vastuDoorFault_centre;

  /// No description provided for @vastuObstructionDistance.
  ///
  /// In en, this message translates to:
  /// **'Distance to the thing opposite'**
  String get vastuObstructionDistance;

  /// No description provided for @vastuBuildingHeight.
  ///
  /// In en, this message translates to:
  /// **'Height of the building'**
  String get vastuBuildingHeight;

  /// No description provided for @vastuCompassHow.
  ///
  /// In en, this message translates to:
  /// **'Hold the phone flat, its top pointing the way the top of your plan points. Read at two or three places.'**
  String get vastuCompassHow;

  /// No description provided for @vastuFigure8.
  ///
  /// In en, this message translates to:
  /// **'For accuracy, move the phone in a figure of 8 a few times.'**
  String get vastuFigure8;

  /// No description provided for @vastuWaiting.
  ///
  /// In en, this message translates to:
  /// **'Starting the compass'**
  String get vastuWaiting;

  /// No description provided for @vastuAccuracy.
  ///
  /// In en, this message translates to:
  /// **'Estimated accuracy: ±{deg}°'**
  String vastuAccuracy(String deg);

  /// No description provided for @vastuMetalWarning.
  ///
  /// In en, this message translates to:
  /// **'Metal or an appliance seems close; move a little away.'**
  String get vastuMetalWarning;

  /// No description provided for @vastuMetalHint.
  ///
  /// In en, this message translates to:
  /// **'Stand away from iron, the fridge, motors and magnets.'**
  String get vastuMetalHint;

  /// No description provided for @vastuDegrees.
  ///
  /// In en, this message translates to:
  /// **'Compass degrees (0 to 360)'**
  String get vastuDegrees;

  /// No description provided for @vastuDegreesHelp.
  ///
  /// In en, this message translates to:
  /// **'Read the direction of the plan\'s top on a compass. Or turn the north arrow in the Plan tab.'**
  String get vastuDegreesHelp;

  /// No description provided for @vastuBadDegrees.
  ///
  /// In en, this message translates to:
  /// **'Enter degrees from 0 to 360.'**
  String get vastuBadDegrees;

  /// No description provided for @vastuTakeReading.
  ///
  /// In en, this message translates to:
  /// **'Take a reading'**
  String get vastuTakeReading;

  /// No description provided for @vastuReadingN.
  ///
  /// In en, this message translates to:
  /// **'Reading {n}: {deg}'**
  String vastuReadingN(String n, String deg);

  /// No description provided for @vastuMoreReadings.
  ///
  /// In en, this message translates to:
  /// **'One more place makes it more reliable.'**
  String get vastuMoreReadings;

  /// No description provided for @vastuCalculate.
  ///
  /// In en, this message translates to:
  /// **'Calculate'**
  String get vastuCalculate;

  /// No description provided for @vastuDirection.
  ///
  /// In en, this message translates to:
  /// **'Direction'**
  String get vastuDirection;

  /// No description provided for @vastuMagnetic.
  ///
  /// In en, this message translates to:
  /// **'Magnetic: {deg}'**
  String vastuMagnetic(String deg);

  /// No description provided for @vastuDeclination.
  ///
  /// In en, this message translates to:
  /// **'Declination: {deg}'**
  String vastuDeclination(String deg);

  /// No description provided for @vastuTrue.
  ///
  /// In en, this message translates to:
  /// **'True direction: {deg}'**
  String vastuTrue(String deg);

  /// No description provided for @vastuSpread.
  ///
  /// In en, this message translates to:
  /// **'Spread of readings: {deg}'**
  String vastuSpread(String deg);

  /// No description provided for @vastuZone8.
  ///
  /// In en, this message translates to:
  /// **'Of 8 directions: {zone}'**
  String vastuZone8(String zone);

  /// No description provided for @vastuZone16.
  ///
  /// In en, this message translates to:
  /// **'Of 16 directions: {zone}'**
  String vastuZone16(String zone);

  /// No description provided for @vastuUseNorthHelp.
  ///
  /// In en, this message translates to:
  /// **'If you pointed the way the plan\'s top points, use this on the plan.'**
  String get vastuUseNorthHelp;

  /// No description provided for @vastuUseNorth.
  ///
  /// In en, this message translates to:
  /// **'Use on the plan'**
  String get vastuUseNorth;

  /// No description provided for @vastuNorthSet.
  ///
  /// In en, this message translates to:
  /// **'North is set on the plan.'**
  String get vastuNorthSet;

  /// No description provided for @vastuGrid.
  ///
  /// In en, this message translates to:
  /// **'{n} squares'**
  String vastuGrid(String n);

  /// No description provided for @vastuLayer_grid.
  ///
  /// In en, this message translates to:
  /// **'Grid'**
  String get vastuLayer_grid;

  /// No description provided for @vastuLayer_deities.
  ///
  /// In en, this message translates to:
  /// **'Deities'**
  String get vastuLayer_deities;

  /// No description provided for @vastuLayer_brahma.
  ///
  /// In en, this message translates to:
  /// **'Brahmasthana'**
  String get vastuLayer_brahma;

  /// No description provided for @vastuLayer_marmas.
  ///
  /// In en, this message translates to:
  /// **'Marma points'**
  String get vastuLayer_marmas;

  /// No description provided for @vastuLayer_diagonals.
  ///
  /// In en, this message translates to:
  /// **'Diagonals'**
  String get vastuLayer_diagonals;

  /// No description provided for @vastuLayer_rooms.
  ///
  /// In en, this message translates to:
  /// **'Rooms'**
  String get vastuLayer_rooms;

  /// No description provided for @vastuNeedOutline.
  ///
  /// In en, this message translates to:
  /// **'Draw the outline in the Plan tab first.'**
  String get vastuNeedOutline;

  /// No description provided for @vastuSquare.
  ///
  /// In en, this message translates to:
  /// **'Row {row}, column {col}'**
  String vastuSquare(String row, String col);

  /// No description provided for @vastuTapSquare.
  ///
  /// In en, this message translates to:
  /// **'Tap a square to see its details; pinch to zoom.'**
  String get vastuTapSquare;

  /// No description provided for @vastuInSquares.
  ///
  /// In en, this message translates to:
  /// **'What falls where'**
  String get vastuInSquares;

  /// No description provided for @vastuEntrancePada.
  ///
  /// In en, this message translates to:
  /// **'Main door square: {pada}'**
  String vastuEntrancePada(String pada);

  /// No description provided for @vastuRoomSquares.
  ///
  /// In en, this message translates to:
  /// **'{room}: {count} squares'**
  String vastuRoomSquares(String room, String count);

  /// No description provided for @vastuBand_favourable.
  ///
  /// In en, this message translates to:
  /// **'Favourable'**
  String get vastuBand_favourable;

  /// No description provided for @vastuBand_needs_attention.
  ///
  /// In en, this message translates to:
  /// **'Needs attention'**
  String get vastuBand_needs_attention;

  /// No description provided for @vastuBand_neutral.
  ///
  /// In en, this message translates to:
  /// **'Neutral'**
  String get vastuBand_neutral;

  /// No description provided for @vastuBand_not_checked.
  ///
  /// In en, this message translates to:
  /// **'Not checked'**
  String get vastuBand_not_checked;

  /// No description provided for @vastuStrengths.
  ///
  /// In en, this message translates to:
  /// **'Strengths of your place'**
  String get vastuStrengths;

  /// No description provided for @vastuLookAt.
  ///
  /// In en, this message translates to:
  /// **'Things to look at'**
  String get vastuLookAt;

  /// No description provided for @vastuSteps.
  ///
  /// In en, this message translates to:
  /// **'Order of steps'**
  String get vastuSteps;

  /// No description provided for @vastuStep_no_cost.
  ///
  /// In en, this message translates to:
  /// **'No cost'**
  String get vastuStep_no_cost;

  /// No description provided for @vastuStep_low_cost.
  ///
  /// In en, this message translates to:
  /// **'Low cost'**
  String get vastuStep_low_cost;

  /// No description provided for @vastuStep_professional.
  ///
  /// In en, this message translates to:
  /// **'Consult an architect or engineer'**
  String get vastuStep_professional;

  /// No description provided for @vastuCategory_site.
  ///
  /// In en, this message translates to:
  /// **'Site'**
  String get vastuCategory_site;

  /// No description provided for @vastuCategory_slope.
  ///
  /// In en, this message translates to:
  /// **'Slope'**
  String get vastuCategory_slope;

  /// No description provided for @vastuCategory_soil_test.
  ///
  /// In en, this message translates to:
  /// **'Soil test'**
  String get vastuCategory_soil_test;

  /// No description provided for @vastuCategory_shape.
  ///
  /// In en, this message translates to:
  /// **'Shape'**
  String get vastuCategory_shape;

  /// No description provided for @vastuCategory_mandala.
  ///
  /// In en, this message translates to:
  /// **'Mandala'**
  String get vastuCategory_mandala;

  /// No description provided for @vastuCategory_entrance.
  ///
  /// In en, this message translates to:
  /// **'Entrance'**
  String get vastuCategory_entrance;

  /// No description provided for @vastuCategory_room_placement.
  ///
  /// In en, this message translates to:
  /// **'Room placement'**
  String get vastuCategory_room_placement;

  /// No description provided for @vastuCategory_water.
  ///
  /// In en, this message translates to:
  /// **'Water'**
  String get vastuCategory_water;

  /// No description provided for @vastuCategory_trees.
  ///
  /// In en, this message translates to:
  /// **'Trees'**
  String get vastuCategory_trees;

  /// No description provided for @vastuCategory_ayadi.
  ///
  /// In en, this message translates to:
  /// **'Ayadi'**
  String get vastuCategory_ayadi;

  /// No description provided for @vastuCategory_muhurta.
  ///
  /// In en, this message translates to:
  /// **'Muhurta'**
  String get vastuCategory_muhurta;

  /// No description provided for @vastuCategory_construction_order.
  ///
  /// In en, this message translates to:
  /// **'Order of building'**
  String get vastuCategory_construction_order;

  /// No description provided for @vastuFact_north.
  ///
  /// In en, this message translates to:
  /// **'north'**
  String get vastuFact_north;

  /// No description provided for @vastuFact_outline.
  ///
  /// In en, this message translates to:
  /// **'outline'**
  String get vastuFact_outline;

  /// No description provided for @vastuFact_rooms.
  ///
  /// In en, this message translates to:
  /// **'rooms'**
  String get vastuFact_rooms;

  /// No description provided for @vastuFact_entrance.
  ///
  /// In en, this message translates to:
  /// **'main door'**
  String get vastuFact_entrance;

  /// No description provided for @vastuFact_obstructions.
  ///
  /// In en, this message translates to:
  /// **'things opposite the door'**
  String get vastuFact_obstructions;

  /// No description provided for @vastuFact_door_faults.
  ///
  /// In en, this message translates to:
  /// **'notes on the door'**
  String get vastuFact_door_faults;

  /// No description provided for @vastuFact_water.
  ///
  /// In en, this message translates to:
  /// **'water place'**
  String get vastuFact_water;

  /// No description provided for @vastuFact_trees.
  ///
  /// In en, this message translates to:
  /// **'trees'**
  String get vastuFact_trees;

  /// No description provided for @vastuFact_slope_down.
  ///
  /// In en, this message translates to:
  /// **'slope of the ground'**
  String get vastuFact_slope_down;

  /// No description provided for @vastuFact_site_tests.
  ///
  /// In en, this message translates to:
  /// **'site tests'**
  String get vastuFact_site_tests;

  /// No description provided for @vastuMissing.
  ///
  /// In en, this message translates to:
  /// **'To check this, add: {facts}'**
  String vastuMissing(String facts);

  /// No description provided for @vastuSource.
  ///
  /// In en, this message translates to:
  /// **'Source'**
  String get vastuSource;

  /// No description provided for @vastuTraditional.
  ///
  /// In en, this message translates to:
  /// **'Traditional guideline'**
  String get vastuTraditional;

  /// No description provided for @vastuText_brihat_samhita.
  ///
  /// In en, this message translates to:
  /// **'Brihat Samhita'**
  String get vastuText_brihat_samhita;

  /// No description provided for @vastuText_mayamata.
  ///
  /// In en, this message translates to:
  /// **'Mayamata'**
  String get vastuText_mayamata;

  /// No description provided for @vastuText_samarangana_sutradhara.
  ///
  /// In en, this message translates to:
  /// **'Samarangana Sutradhara'**
  String get vastuText_samarangana_sutradhara;

  /// No description provided for @vastuText_manasara.
  ///
  /// In en, this message translates to:
  /// **'Manasara'**
  String get vastuText_manasara;

  /// No description provided for @vastuText_muhurta_tradition.
  ///
  /// In en, this message translates to:
  /// **'Muhurta tradition'**
  String get vastuText_muhurta_tradition;

  /// No description provided for @vastuText_open_point.
  ///
  /// In en, this message translates to:
  /// **'Open point'**
  String get vastuText_open_point;

  /// No description provided for @vastuChapter.
  ///
  /// In en, this message translates to:
  /// **'chapter {n}'**
  String vastuChapter(String n);

  /// No description provided for @vastuVerse.
  ///
  /// In en, this message translates to:
  /// **'verse {n}'**
  String vastuVerse(String n);

  /// No description provided for @vastuPageNo.
  ///
  /// In en, this message translates to:
  /// **'page {n}'**
  String vastuPageNo(String n);

  /// No description provided for @vastuVariant.
  ///
  /// In en, this message translates to:
  /// **'Another reading: {text}'**
  String vastuVariant(String text);

  /// No description provided for @vastuAyadiIntro.
  ///
  /// In en, this message translates to:
  /// **'See the seven traditional Ayadi values for a length and breadth.'**
  String get vastuAyadiIntro;

  /// No description provided for @vastuLength.
  ///
  /// In en, this message translates to:
  /// **'Length (longer side)'**
  String get vastuLength;

  /// No description provided for @vastuBreadth.
  ///
  /// In en, this message translates to:
  /// **'Breadth'**
  String get vastuBreadth;

  /// No description provided for @vastuStar.
  ///
  /// In en, this message translates to:
  /// **'Owner\'s birth star'**
  String get vastuStar;

  /// No description provided for @vastuStarFromKundli.
  ///
  /// In en, this message translates to:
  /// **'From the kundli'**
  String get vastuStarFromKundli;

  /// No description provided for @vastuFindSizes.
  ///
  /// In en, this message translates to:
  /// **'Find dimensions'**
  String get vastuFindSizes;

  /// No description provided for @vastuNoSizes.
  ///
  /// In en, this message translates to:
  /// **'No nearby size meets every condition; try a slightly different one.'**
  String get vastuNoSizes;

  /// No description provided for @vastuSize.
  ///
  /// In en, this message translates to:
  /// **'{length} × {breadth}'**
  String vastuSize(String length, String breadth);

  /// No description provided for @vastuSizeNeeded.
  ///
  /// In en, this message translates to:
  /// **'Enter the length and breadth.'**
  String get vastuSizeNeeded;

  /// No description provided for @vastuResult.
  ///
  /// In en, this message translates to:
  /// **'Result'**
  String get vastuResult;

  /// No description provided for @vastuNoVerdict.
  ///
  /// In en, this message translates to:
  /// **'No verdict in the texts'**
  String get vastuNoVerdict;

  /// No description provided for @vastuAyaMore.
  ///
  /// In en, this message translates to:
  /// **'Aya is more than vyaya'**
  String get vastuAyaMore;

  /// No description provided for @vastuAyaNotMore.
  ///
  /// In en, this message translates to:
  /// **'Aya is not more than vyaya; try another size'**
  String get vastuAyaNotMore;

  /// No description provided for @vastuStarRelation.
  ///
  /// In en, this message translates to:
  /// **'Star relation: {value}'**
  String vastuStarRelation(String value);

  /// No description provided for @vastuAllFavourable.
  ///
  /// In en, this message translates to:
  /// **'All conditions are favourable'**
  String get vastuAllFavourable;

  /// No description provided for @vastuAyadi_aya.
  ///
  /// In en, this message translates to:
  /// **'Aya'**
  String get vastuAyadi_aya;

  /// No description provided for @vastuAyadi_vyaya.
  ///
  /// In en, this message translates to:
  /// **'Vyaya'**
  String get vastuAyadi_vyaya;

  /// No description provided for @vastuAyadi_riksha.
  ///
  /// In en, this message translates to:
  /// **'House star'**
  String get vastuAyadi_riksha;

  /// No description provided for @vastuAyadi_yoni.
  ///
  /// In en, this message translates to:
  /// **'Yoni'**
  String get vastuAyadi_yoni;

  /// No description provided for @vastuAyadi_vara.
  ///
  /// In en, this message translates to:
  /// **'Weekday'**
  String get vastuAyadi_vara;

  /// No description provided for @vastuAyadi_tithi.
  ///
  /// In en, this message translates to:
  /// **'Tithi'**
  String get vastuAyadi_tithi;

  /// No description provided for @vastuAyadi_amsha.
  ///
  /// In en, this message translates to:
  /// **'Amsha'**
  String get vastuAyadi_amsha;

  /// No description provided for @vastuMuhurtaIntro.
  ///
  /// In en, this message translates to:
  /// **'Find a time for the auspicious steps of building.'**
  String get vastuMuhurtaIntro;

  /// No description provided for @vastuMuhurta_bhoomi_puja.
  ///
  /// In en, this message translates to:
  /// **'Bhoomi puja'**
  String get vastuMuhurta_bhoomi_puja;

  /// No description provided for @vastuMuhurta_door_fixing.
  ///
  /// In en, this message translates to:
  /// **'Door fixing'**
  String get vastuMuhurta_door_fixing;

  /// No description provided for @vastuMuhurta_griha_pravesh.
  ///
  /// In en, this message translates to:
  /// **'Griha pravesh'**
  String get vastuMuhurta_griha_pravesh;

  /// No description provided for @vastuMuhurta_griha_pravesh_renovation.
  ///
  /// In en, this message translates to:
  /// **'Griha pravesh after renovation'**
  String get vastuMuhurta_griha_pravesh_renovation;

  /// No description provided for @vastuReport.
  ///
  /// In en, this message translates to:
  /// **'Report'**
  String get vastuReport;

  /// No description provided for @vastuReportHelp.
  ///
  /// In en, this message translates to:
  /// **'A PDF report with the plan, direction, checks and steps.'**
  String get vastuReportHelp;

  /// No description provided for @vastuDownloadReport.
  ///
  /// In en, this message translates to:
  /// **'Get the PDF report'**
  String get vastuDownloadReport;

  /// No description provided for @vastuShareExpert.
  ///
  /// In en, this message translates to:
  /// **'Share with a Vastu expert'**
  String get vastuShareExpert;

  /// No description provided for @vastuShareHelp.
  ///
  /// In en, this message translates to:
  /// **'You can show the plan and results for one consultation.'**
  String get vastuShareHelp;

  /// No description provided for @vastuNoSession.
  ///
  /// In en, this message translates to:
  /// **'Start a consultation with an expert first.'**
  String get vastuNoSession;

  /// No description provided for @vastuSession.
  ///
  /// In en, this message translates to:
  /// **'Consultation'**
  String get vastuSession;

  /// No description provided for @vastuShareConsent.
  ///
  /// In en, this message translates to:
  /// **'I agree to show my plan and results to the expert of this consultation.'**
  String get vastuShareConsent;

  /// No description provided for @vastuShared.
  ///
  /// In en, this message translates to:
  /// **'Shared with the expert.'**
  String get vastuShared;

  /// No description provided for @vastuSharedTitle.
  ///
  /// In en, this message translates to:
  /// **'Shared property'**
  String get vastuSharedTitle;

  /// No description provided for @vastuNothingShared.
  ///
  /// In en, this message translates to:
  /// **'No property has been shared for this consultation.'**
  String get vastuNothingShared;

  /// No description provided for @vastuChooseSession.
  ///
  /// In en, this message translates to:
  /// **'Choose a consultation'**
  String get vastuChooseSession;

  /// No description provided for @vastuExpertNotes.
  ///
  /// In en, this message translates to:
  /// **'Expert\'s notes'**
  String get vastuExpertNotes;

  /// No description provided for @vastuOutlineSaved.
  ///
  /// In en, this message translates to:
  /// **'The outline was closed and kept.'**
  String get vastuOutlineSaved;

  /// No description provided for @vastuLeaveTitle.
  ///
  /// In en, this message translates to:
  /// **'Leave without saving?'**
  String get vastuLeaveTitle;

  /// No description provided for @vastuLeaveAsk.
  ///
  /// In en, this message translates to:
  /// **'Your latest changes are not saved yet. They are lost if you leave.'**
  String get vastuLeaveAsk;

  /// No description provided for @vastuLeaveYes.
  ///
  /// In en, this message translates to:
  /// **'Leave'**
  String get vastuLeaveYes;

  /// No description provided for @vastuReloadAsk.
  ///
  /// In en, this message translates to:
  /// **'The changes on this screen that are not saved will be lost.'**
  String get vastuReloadAsk;

  /// No description provided for @vastuConflictHelp.
  ///
  /// In en, this message translates to:
  /// **'This plan was changed elsewhere. Your changes here are not saved.'**
  String get vastuConflictHelp;

  /// No description provided for @vastuShowsSaved.
  ///
  /// In en, this message translates to:
  /// **'Not all changes are saved. This shows the saved plan.'**
  String get vastuShowsSaved;

  /// No description provided for @vastuAyadiNote.
  ///
  /// In en, this message translates to:
  /// **'These formulas are traditional beliefs; they have not been checked in the original text.'**
  String get vastuAyadiNote;

  /// No description provided for @vastuPadaName.
  ///
  /// In en, this message translates to:
  /// **'{side} side, number {n}'**
  String vastuPadaName(String side, String n);

  /// No description provided for @vastuZone_NNE.
  ///
  /// In en, this message translates to:
  /// **'North-north-east'**
  String get vastuZone_NNE;

  /// No description provided for @vastuZone_ENE.
  ///
  /// In en, this message translates to:
  /// **'East-north-east'**
  String get vastuZone_ENE;

  /// No description provided for @vastuZone_ESE.
  ///
  /// In en, this message translates to:
  /// **'East-south-east'**
  String get vastuZone_ESE;

  /// No description provided for @vastuZone_SSE.
  ///
  /// In en, this message translates to:
  /// **'South-south-east'**
  String get vastuZone_SSE;

  /// No description provided for @vastuZone_SSW.
  ///
  /// In en, this message translates to:
  /// **'South-south-west'**
  String get vastuZone_SSW;

  /// No description provided for @vastuZone_WSW.
  ///
  /// In en, this message translates to:
  /// **'West-south-west'**
  String get vastuZone_WSW;

  /// No description provided for @vastuZone_WNW.
  ///
  /// In en, this message translates to:
  /// **'West-north-west'**
  String get vastuZone_WNW;

  /// No description provided for @vastuZone_NNW.
  ///
  /// In en, this message translates to:
  /// **'North-north-west'**
  String get vastuZone_NNW;

  /// No description provided for @vastuShortPage.
  ///
  /// In en, this message translates to:
  /// **'p. {n}'**
  String vastuShortPage(String n);

  /// No description provided for @vastuNoRuleTitle.
  ///
  /// In en, this message translates to:
  /// **'Where nothing is said'**
  String get vastuNoRuleTitle;

  /// No description provided for @vastuNoRuleRooms.
  ///
  /// In en, this message translates to:
  /// **'No rule is about these rooms: {rooms}'**
  String vastuNoRuleRooms(String rooms);

  /// No description provided for @vastuSilentHere.
  ///
  /// In en, this message translates to:
  /// **'{name}: nothing is said about this place.'**
  String vastuSilentHere(String name);

  /// No description provided for @vastuLengthShorter.
  ///
  /// In en, this message translates to:
  /// **'Length means the longer side. Here the length is smaller than the breadth; please check that the two are not swapped.'**
  String get vastuLengthShorter;

  /// No description provided for @vastuEntranceUnclear.
  ///
  /// In en, this message translates to:
  /// **'No place can be given for the door yet: its wall faces almost exactly between two directions, or the door is marked on a corner. Please check the door point and the direction again.'**
  String get vastuEntranceUnclear;

  /// No description provided for @vastuHeightRange.
  ///
  /// In en, this message translates to:
  /// **'The height must be more than 0 and at most 10000.'**
  String get vastuHeightRange;

  /// No description provided for @vastuDistanceRange.
  ///
  /// In en, this message translates to:
  /// **'The distance must be 0 or more and at most 100000.'**
  String get vastuDistanceRange;

  /// No description provided for @vastuMaxRooms.
  ///
  /// In en, this message translates to:
  /// **'A floor can hold at most 40 rooms. Remove one to add another.'**
  String get vastuMaxRooms;

  /// No description provided for @vastuMaxWater.
  ///
  /// In en, this message translates to:
  /// **'A floor can hold at most 10 water points. Remove one to add another.'**
  String get vastuMaxWater;

  /// No description provided for @vastuMaxTrees.
  ///
  /// In en, this message translates to:
  /// **'A floor can hold at most 40 trees. Remove one to add another.'**
  String get vastuMaxTrees;

  /// No description provided for @vastuMaxCorners.
  ///
  /// In en, this message translates to:
  /// **'An outline can have at most 60 corners. Finish the outline now.'**
  String get vastuMaxCorners;

  /// No description provided for @vastuOutlineCrosses.
  ///
  /// In en, this message translates to:
  /// **'The sides of the outline cross each other. Draw it again without crossing lines.'**
  String get vastuOutlineCrosses;

  /// No description provided for @vastuNotAccepted.
  ///
  /// In en, this message translates to:
  /// **'The server did not accept this part: {part}. Change it and the plan will be saved again.'**
  String vastuNotAccepted(String part);

  /// No description provided for @vastuPartOther.
  ///
  /// In en, this message translates to:
  /// **'something in the plan'**
  String get vastuPartOther;

  /// No description provided for @vastuFloorNotSaved.
  ///
  /// In en, this message translates to:
  /// **'{floor}: changes are not saved. {reason}'**
  String vastuFloorNotSaved(String floor, String reason);

  /// No description provided for @vastuFact_entrance_unclear.
  ///
  /// In en, this message translates to:
  /// **'unclear door direction'**
  String get vastuFact_entrance_unclear;

  /// No description provided for @myAccount.
  ///
  /// In en, this message translates to:
  /// **'My account'**
  String get myAccount;

  /// No description provided for @book_bphs.
  ///
  /// In en, this message translates to:
  /// **'BPHS'**
  String get book_bphs;

  /// No description provided for @book_saravali.
  ///
  /// In en, this message translates to:
  /// **'Saravali'**
  String get book_saravali;

  /// No description provided for @book_phaladeepika.
  ///
  /// In en, this message translates to:
  /// **'Phaladeepika'**
  String get book_phaladeepika;

  /// No description provided for @book_brihat_jataka.
  ///
  /// In en, this message translates to:
  /// **'Brihat Jataka'**
  String get book_brihat_jataka;

  /// No description provided for @book_chapter.
  ///
  /// In en, this message translates to:
  /// **'ch.'**
  String get book_chapter;

  /// No description provided for @book_verse.
  ///
  /// In en, this message translates to:
  /// **'v.'**
  String get book_verse;

  /// No description provided for @book_and.
  ///
  /// In en, this message translates to:
  /// **'and'**
  String get book_and;

  /// No description provided for @loading.
  ///
  /// In en, this message translates to:
  /// **'Loading'**
  String get loading;

  /// No description provided for @web_notFound.
  ///
  /// In en, this message translates to:
  /// **'This page was not found.'**
  String get web_notFound;

  /// No description provided for @uploadTitle.
  ///
  /// In en, this message translates to:
  /// **'Explain my kundli'**
  String get uploadTitle;

  /// No description provided for @uploadIntro.
  ///
  /// In en, this message translates to:
  /// **'If you already have a kundli, add its photo or PDF and get it explained in plain words. The file is kept encrypted on our server, is not sent anywhere else, and you can delete it at any time.'**
  String get uploadIntro;

  /// No description provided for @uploadChoose.
  ///
  /// In en, this message translates to:
  /// **'Choose a photo or PDF (up to 5 MB)'**
  String get uploadChoose;

  /// No description provided for @uploadWithoutFile.
  ///
  /// In en, this message translates to:
  /// **'Enter the signs without a file'**
  String get uploadWithoutFile;

  /// No description provided for @uploadYourFile.
  ///
  /// In en, this message translates to:
  /// **'Your file'**
  String get uploadYourFile;

  /// No description provided for @uploadPage.
  ///
  /// In en, this message translates to:
  /// **'Page'**
  String get uploadPage;

  /// No description provided for @uploadKnowBirth.
  ///
  /// In en, this message translates to:
  /// **'I know the birth details'**
  String get uploadKnowBirth;

  /// No description provided for @uploadOnlyChart.
  ///
  /// In en, this message translates to:
  /// **'I only have the chart'**
  String get uploadOnlyChart;

  /// No description provided for @uploadBirthIntro.
  ///
  /// In en, this message translates to:
  /// **'With the birth date, time and place we calculate the chart ourselves and give the full explanation.'**
  String get uploadBirthIntro;

  /// No description provided for @uploadPrefilled.
  ///
  /// In en, this message translates to:
  /// **'Some details were filled in from the text of your PDF. Please check and confirm each one.'**
  String get uploadPrefilled;

  /// No description provided for @uploadNoPrefill.
  ///
  /// In en, this message translates to:
  /// **'Read the details from your file and enter them below.'**
  String get uploadNoPrefill;

  /// No description provided for @uploadHour24.
  ///
  /// In en, this message translates to:
  /// **'Hour (0-23)'**
  String get uploadHour24;

  /// No description provided for @uploadAlsoSigns.
  ///
  /// In en, this message translates to:
  /// **'Also enter the signs from my chart (to see any difference)'**
  String get uploadAlsoSigns;

  /// No description provided for @uploadSignsIntro.
  ///
  /// In en, this message translates to:
  /// **'Looking at your chart, choose the lagna sign and the sign of each planet. No degrees are needed.'**
  String get uploadSignsIntro;

  /// No description provided for @uploadSignsOnlyNote.
  ///
  /// In en, this message translates to:
  /// **'Signs alone cannot tell timing, dasha or transits; they can tell nature, houses and yogas.'**
  String get uploadSignsOnlyNote;

  /// No description provided for @uploadAllSigns.
  ///
  /// In en, this message translates to:
  /// **'Choose a sign for the lagna and all nine planets.'**
  String get uploadAllSigns;

  /// No description provided for @uploadExplain.
  ///
  /// In en, this message translates to:
  /// **'Explain'**
  String get uploadExplain;

  /// No description provided for @uploadMake.
  ///
  /// In en, this message translates to:
  /// **'Make my kundli'**
  String get uploadMake;

  /// No description provided for @uploadDiffTitle.
  ///
  /// In en, this message translates to:
  /// **'Where your chart and our calculation differ'**
  String get uploadDiffTitle;

  /// No description provided for @uploadDiffNone.
  ///
  /// In en, this message translates to:
  /// **'The signs you entered match our calculation.'**
  String get uploadDiffNone;

  /// No description provided for @uploadDiffRow.
  ///
  /// In en, this message translates to:
  /// **'{point}: {yours} in your chart, {ours} in our calculation.'**
  String uploadDiffRow(String point, String yours, String ours);

  /// No description provided for @uploadDiffWhy.
  ///
  /// In en, this message translates to:
  /// **'A difference like this can come from the following; it does not mean either chart is wrong:'**
  String get uploadDiffWhy;

  /// No description provided for @uploadWhyTime.
  ///
  /// In en, this message translates to:
  /// **'a small difference in the birth time'**
  String get uploadWhyTime;

  /// No description provided for @uploadWhyPlace.
  ///
  /// In en, this message translates to:
  /// **'a different birth place'**
  String get uploadWhyPlace;

  /// No description provided for @uploadWhyDate.
  ///
  /// In en, this message translates to:
  /// **'a different date (for example a birth near midnight)'**
  String get uploadWhyDate;

  /// No description provided for @uploadWhyAyanamsa.
  ///
  /// In en, this message translates to:
  /// **'a different ayanamsa (we use Lahiri)'**
  String get uploadWhyAyanamsa;

  /// No description provided for @uploadContinue.
  ///
  /// In en, this message translates to:
  /// **'Make the kundli with our calculation'**
  String get uploadContinue;

  /// No description provided for @uploadSaved.
  ///
  /// In en, this message translates to:
  /// **'Added kundlis'**
  String get uploadSaved;

  /// No description provided for @uploadFileOnly.
  ///
  /// In en, this message translates to:
  /// **'File only'**
  String get uploadFileOnly;

  /// No description provided for @uploadReadingTitle.
  ///
  /// In en, this message translates to:
  /// **'Your kundli explained'**
  String get uploadReadingTitle;

  /// No description provided for @uploadBadFile.
  ///
  /// In en, this message translates to:
  /// **'Choose a PDF (up to 10 pages, no password), JPG, PNG or WebP file up to 5 MB.'**
  String get uploadBadFile;

  /// No description provided for @uploadLimit.
  ///
  /// In en, this message translates to:
  /// **'You have reached the limit. Delete an older one.'**
  String get uploadLimit;

  /// No description provided for @uploadNodes.
  ///
  /// In en, this message translates to:
  /// **'Rahu and Ketu are always in opposite signs. Please look at your chart again.'**
  String get uploadNodes;

  /// No description provided for @uploadMercury.
  ///
  /// In en, this message translates to:
  /// **'Mercury is never more than one sign from the Sun. Please look at your chart again.'**
  String get uploadMercury;

  /// No description provided for @uploadVenus.
  ///
  /// In en, this message translates to:
  /// **'Venus is never more than two signs from the Sun. Please look at your chart again.'**
  String get uploadVenus;

  /// No description provided for @pastHouse1.
  ///
  /// In en, this message translates to:
  /// **'your health or sense of self'**
  String get pastHouse1;

  /// No description provided for @pastHouse4.
  ///
  /// In en, this message translates to:
  /// **'home, property, a vehicle or your mother'**
  String get pastHouse4;

  /// No description provided for @pastHouse5.
  ///
  /// In en, this message translates to:
  /// **'children, learning or creative work'**
  String get pastHouse5;

  /// No description provided for @pastHouse5Child.
  ///
  /// In en, this message translates to:
  /// **'studies or creative talents'**
  String get pastHouse5Child;

  /// No description provided for @pastHouse7.
  ///
  /// In en, this message translates to:
  /// **'marriage or a partnership'**
  String get pastHouse7;

  /// No description provided for @pastHouse7Child.
  ///
  /// In en, this message translates to:
  /// **'friendships or companions'**
  String get pastHouse7Child;

  /// No description provided for @pastHouse9.
  ///
  /// In en, this message translates to:
  /// **'fortune, your father, higher study or a long journey'**
  String get pastHouse9;

  /// No description provided for @pastHouse10.
  ///
  /// In en, this message translates to:
  /// **'work, career or standing'**
  String get pastHouse10;

  /// No description provided for @pastHouse10Child.
  ///
  /// In en, this message translates to:
  /// **'school results or recognition'**
  String get pastHouse10Child;

  /// No description provided for @pastYogakaraka.
  ///
  /// In en, this message translates to:
  /// **'an opportunity to move ahead'**
  String get pastYogakaraka;

  /// No description provided for @pastAtmakaraka.
  ///
  /// In en, this message translates to:
  /// **'an experience that shaped your direction'**
  String get pastAtmakaraka;

  /// No description provided for @pastQuestion.
  ///
  /// In en, this message translates to:
  /// **'The chart points to something notable in this period in one of these: {topics}. Did anything like that happen?'**
  String pastQuestion(String topics);

  /// No description provided for @pastTitle.
  ///
  /// In en, this message translates to:
  /// **'Check past periods'**
  String get pastTitle;

  /// No description provided for @pastIntro.
  ///
  /// In en, this message translates to:
  /// **'Say yes or no for each period. Skip what you do not remember. Tap an answer again to remove it.'**
  String get pastIntro;

  /// No description provided for @pastYes.
  ///
  /// In en, this message translates to:
  /// **'Yes'**
  String get pastYes;

  /// No description provided for @pastNo.
  ///
  /// In en, this message translates to:
  /// **'No'**
  String get pastNo;

  /// No description provided for @pastPeriodSpan.
  ///
  /// In en, this message translates to:
  /// **'{start} to {end} · age {age}'**
  String pastPeriodSpan(String start, String end, String age);

  /// No description provided for @pastNone.
  ///
  /// In en, this message translates to:
  /// **'There is no past period to check yet.'**
  String get pastNone;

  /// No description provided for @pastNotFlagged.
  ///
  /// In en, this message translates to:
  /// **'Your birth time is not marked as sensitive. Your answers are saved.'**
  String get pastNotFlagged;

  /// No description provided for @pastRankTitle.
  ///
  /// In en, this message translates to:
  /// **'Possible birth times that fit your answers'**
  String get pastRankTitle;

  /// No description provided for @pastRankNote.
  ///
  /// In en, this message translates to:
  /// **'This is only an indication. Your birth time is never changed automatically. To be sure, check the birth record or ask an astrologer.'**
  String get pastRankNote;

  /// No description provided for @pastNeedMore.
  ///
  /// In en, this message translates to:
  /// **'Answer at least {count} periods for a firmer result.'**
  String pastNeedMore(String count);

  /// No description provided for @pastCandidate.
  ///
  /// In en, this message translates to:
  /// **'Time {time} · match {match}%'**
  String pastCandidate(String time, String match);

  /// No description provided for @pastLagnas.
  ///
  /// In en, this message translates to:
  /// **'Lagna {d1} · Navamsha {d9} · Dashamsha {d10}'**
  String pastLagnas(String d1, String d9, String d10);

  /// No description provided for @pastAvailable.
  ///
  /// In en, this message translates to:
  /// **'Divisional charts the best-fitting times agree on, so they can be read: {charts}'**
  String pastAvailable(String charts);

  /// No description provided for @pastAvailableNone.
  ///
  /// In en, this message translates to:
  /// **'The best-fitting times do not yet agree on any divisional chart.'**
  String get pastAvailableNone;

  /// No description provided for @reportDetailed.
  ///
  /// In en, this message translates to:
  /// **'Detailed Birth Chart Report'**
  String get reportDetailed;

  /// No description provided for @reportDetailedAbout.
  ///
  /// In en, this message translates to:
  /// **'The full chart: all divisional charts, strengths, dashas, Jaimini and house-by-house reading, with sources.'**
  String get reportDetailedAbout;

  /// No description provided for @reportComplete.
  ///
  /// In en, this message translates to:
  /// **'Complete Birth Chart Report'**
  String get reportComplete;

  /// No description provided for @reportCompleteAbout.
  ///
  /// In en, this message translates to:
  /// **'The detailed chart with career, income, marriage, wealth, your questions and a fifteen year timeline; about a hundred pages.'**
  String get reportCompleteAbout;

  /// No description provided for @dpContents.
  ///
  /// In en, this message translates to:
  /// **'Contents'**
  String get dpContents;

  /// No description provided for @dpWhatTells.
  ///
  /// In en, this message translates to:
  /// **'What this page tells you'**
  String get dpWhatTells;

  /// No description provided for @dpSeparateSystem.
  ///
  /// In en, this message translates to:
  /// **'This is a separate system; read it apart from the Parashari analysis.'**
  String get dpSeparateSystem;

  /// No description provided for @dpSupports.
  ///
  /// In en, this message translates to:
  /// **'Supports'**
  String get dpSupports;

  /// No description provided for @dpWeakens.
  ///
  /// In en, this message translates to:
  /// **'Weakens'**
  String get dpWeakens;

  /// No description provided for @dpNet.
  ///
  /// In en, this message translates to:
  /// **'Net'**
  String get dpNet;

  /// No description provided for @dpMet.
  ///
  /// In en, this message translates to:
  /// **'Supportive'**
  String get dpMet;

  /// No description provided for @dpPartly.
  ///
  /// In en, this message translates to:
  /// **'Both sides'**
  String get dpPartly;

  /// No description provided for @dpNotMet.
  ///
  /// In en, this message translates to:
  /// **'Needs care'**
  String get dpNotMet;

  /// No description provided for @dpGood.
  ///
  /// In en, this message translates to:
  /// **'Favourable'**
  String get dpGood;

  /// No description provided for @dpMixed.
  ///
  /// In en, this message translates to:
  /// **'Mixed'**
  String get dpMixed;

  /// No description provided for @dpCare.
  ///
  /// In en, this message translates to:
  /// **'Take care'**
  String get dpCare;

  /// No description provided for @dpToneGood.
  ///
  /// In en, this message translates to:
  /// **'Strong'**
  String get dpToneGood;

  /// No description provided for @dpToneMid.
  ///
  /// In en, this message translates to:
  /// **'Medium'**
  String get dpToneMid;

  /// No description provided for @dpToneLow.
  ///
  /// In en, this message translates to:
  /// **'Weak'**
  String get dpToneLow;

  /// No description provided for @dpRefMark.
  ///
  /// In en, this message translates to:
  /// **'Required minimum'**
  String get dpRefMark;

  /// No description provided for @dpSource.
  ///
  /// In en, this message translates to:
  /// **'Source'**
  String get dpSource;

  /// No description provided for @dpRetro.
  ///
  /// In en, this message translates to:
  /// **'Retrograde'**
  String get dpRetro;

  /// No description provided for @dpCombust.
  ///
  /// In en, this message translates to:
  /// **'Combust'**
  String get dpCombust;

  /// No description provided for @dpExalted.
  ///
  /// In en, this message translates to:
  /// **'Exalted'**
  String get dpExalted;

  /// No description provided for @dpDebilitated.
  ///
  /// In en, this message translates to:
  /// **'Debilitated'**
  String get dpDebilitated;

  /// No description provided for @dpLagnaShort.
  ///
  /// In en, this message translates to:
  /// **'Asc'**
  String get dpLagnaShort;

  /// No description provided for @dpChartStyle.
  ///
  /// In en, this message translates to:
  /// **'Chart style'**
  String get dpChartStyle;

  /// No description provided for @dpNorth.
  ///
  /// In en, this message translates to:
  /// **'North Indian'**
  String get dpNorth;

  /// No description provided for @dpSouth.
  ///
  /// In en, this message translates to:
  /// **'South Indian'**
  String get dpSouth;

  /// No description provided for @dpEast.
  ///
  /// In en, this message translates to:
  /// **'East Indian'**
  String get dpEast;

  /// No description provided for @dpIncludeKp.
  ///
  /// In en, this message translates to:
  /// **'Include the KP section'**
  String get dpIncludeKp;

  /// No description provided for @dpIncludeLalKitab.
  ///
  /// In en, this message translates to:
  /// **'Include the Lal Kitab section'**
  String get dpIncludeLalKitab;

  /// No description provided for @dpOpenReport.
  ///
  /// In en, this message translates to:
  /// **'Read the report'**
  String get dpOpenReport;

  /// No description provided for @dpMore.
  ///
  /// In en, this message translates to:
  /// **'More detail'**
  String get dpMore;

  /// No description provided for @karmaNatureTitle.
  ///
  /// In en, this message translates to:
  /// **'Your nature, strengths and capacity'**
  String get karmaNatureTitle;

  /// No description provided for @karmaCardWhat.
  ///
  /// In en, this message translates to:
  /// **'What is weak'**
  String get karmaCardWhat;

  /// No description provided for @karmaCardWatch.
  ///
  /// In en, this message translates to:
  /// **'What to watch'**
  String get karmaCardWatch;

  /// No description provided for @karmaCardWhy.
  ///
  /// In en, this message translates to:
  /// **'Why the chart says so'**
  String get karmaCardWhy;

  /// No description provided for @karmaCardDaily.
  ///
  /// In en, this message translates to:
  /// **'In daily life'**
  String get karmaCardDaily;

  /// No description provided for @karmaCardReduces.
  ///
  /// In en, this message translates to:
  /// **'What it can reduce or delay'**
  String get karmaCardReduces;

  /// No description provided for @karmaCardActions.
  ///
  /// In en, this message translates to:
  /// **'What you can do'**
  String get karmaCardActions;

  /// No description provided for @karmaCardPractice.
  ///
  /// In en, this message translates to:
  /// **'Supporting traditional practice (optional)'**
  String get karmaCardPractice;

  /// No description provided for @karmaCardImproves.
  ///
  /// In en, this message translates to:
  /// **'What improves it over time'**
  String get karmaCardImproves;

  /// No description provided for @karmaCardPointer.
  ///
  /// In en, this message translates to:
  /// **'The full guidance for this point appears earlier in this report.'**
  String get karmaCardPointer;

  /// No description provided for @karmaWhyComputed.
  ///
  /// In en, this message translates to:
  /// **'This point comes from the calculation of the planetary positions in your chart.'**
  String get karmaWhyComputed;

  /// No description provided for @karmaWeakPlanet.
  ///
  /// In en, this message translates to:
  /// **'{planet} is weak, which means its results come reduced, late or after more effort; they are not denied.'**
  String karmaWeakPlanet(String planet);

  /// No description provided for @karmaConsolidate.
  ///
  /// In en, this message translates to:
  /// **'Challenging: a period to consolidate and grow slowly'**
  String get karmaConsolidate;

  /// No description provided for @karmaCondCurrentLevel.
  ///
  /// In en, this message translates to:
  /// **'This holds if you keep to your current level and do not expand in a hurry.'**
  String get karmaCondCurrentLevel;

  /// No description provided for @karmaCondOwnRules.
  ///
  /// In en, this message translates to:
  /// **'This holds if you keep following your own rules and written records.'**
  String get karmaCondOwnRules;

  /// No description provided for @karmaCondRest.
  ///
  /// In en, this message translates to:
  /// **'This holds if you look after your sleep, food and rest.'**
  String get karmaCondRest;

  /// No description provided for @karmaOffsetNote.
  ///
  /// In en, this message translates to:
  /// **'Your resilience and experience can offset much of this caution, though the caution still applies.'**
  String get karmaOffsetNote;

  /// No description provided for @karmaOffsetResilience.
  ///
  /// In en, this message translates to:
  /// **'Your resilience can offset much of this caution, though the caution still applies.'**
  String get karmaOffsetResilience;

  /// No description provided for @karmaOffsetTrack.
  ///
  /// In en, this message translates to:
  /// **'Your experience and track record can offset much of this caution, though the caution still applies.'**
  String get karmaOffsetTrack;

  /// No description provided for @karmaResilienceTitle.
  ///
  /// In en, this message translates to:
  /// **'Resilience'**
  String get karmaResilienceTitle;

  /// No description provided for @karmaResilienceHigh.
  ///
  /// In en, this message translates to:
  /// **'High'**
  String get karmaResilienceHigh;

  /// No description provided for @karmaResilienceMedium.
  ///
  /// In en, this message translates to:
  /// **'Medium'**
  String get karmaResilienceMedium;

  /// No description provided for @karmaResilienceLow.
  ///
  /// In en, this message translates to:
  /// **'To be built up with care'**
  String get karmaResilienceLow;

  /// No description provided for @karmaTrackTitle.
  ///
  /// In en, this message translates to:
  /// **'Your track record'**
  String get karmaTrackTitle;

  /// No description provided for @karmaTrackNotGiven.
  ///
  /// In en, this message translates to:
  /// **'You have not given your track record, so nothing has been assumed about it.'**
  String get karmaTrackNotGiven;

  /// No description provided for @karmaExperienceNote.
  ///
  /// In en, this message translates to:
  /// **'By the start of this period you will have about {years} years of practice.'**
  String karmaExperienceNote(String years);

  /// No description provided for @karmaNaisargikaTitle.
  ///
  /// In en, this message translates to:
  /// **'Current natural (naisargika) phase'**
  String get karmaNaisargikaTitle;

  /// No description provided for @karmaMaturityTitle.
  ///
  /// In en, this message translates to:
  /// **'Planet maturity ages'**
  String get karmaMaturityTitle;

  /// No description provided for @karmaMaturityNote.
  ///
  /// In en, this message translates to:
  /// **'Traditional practice — no BPHS verse.'**
  String get karmaMaturityNote;

  /// No description provided for @karmaTrackYears.
  ///
  /// In en, this message translates to:
  /// **'Years in this field (optional)'**
  String get karmaTrackYears;

  /// No description provided for @karmaTrackResults.
  ///
  /// In en, this message translates to:
  /// **'Past results (optional)'**
  String get karmaTrackResults;

  /// No description provided for @karmaTrackGood.
  ///
  /// In en, this message translates to:
  /// **'Good'**
  String get karmaTrackGood;

  /// No description provided for @karmaTrackMixed.
  ///
  /// In en, this message translates to:
  /// **'Mixed'**
  String get karmaTrackMixed;

  /// No description provided for @karmaTrackPoor.
  ///
  /// In en, this message translates to:
  /// **'Poor'**
  String get karmaTrackPoor;

  /// No description provided for @karmaTrackSystems.
  ///
  /// In en, this message translates to:
  /// **'Systems you already have (optional)'**
  String get karmaTrackSystems;

  /// No description provided for @karmaTrackSavings.
  ///
  /// In en, this message translates to:
  /// **'Savings'**
  String get karmaTrackSavings;

  /// No description provided for @karmaTrackRecords.
  ///
  /// In en, this message translates to:
  /// **'Written records'**
  String get karmaTrackRecords;

  /// No description provided for @karmaTrackRoutine.
  ///
  /// In en, this message translates to:
  /// **'Fixed routine'**
  String get karmaTrackRoutine;

  /// No description provided for @karmaTrackRiskLimit.
  ///
  /// In en, this message translates to:
  /// **'Risk limit'**
  String get karmaTrackRiskLimit;

  /// No description provided for @karmaTrackMentor.
  ///
  /// In en, this message translates to:
  /// **'Mentor'**
  String get karmaTrackMentor;

  /// No description provided for @karmaTrackHardTimes.
  ///
  /// In en, this message translates to:
  /// **'How did past hard times go? (optional)'**
  String get karmaTrackHardTimes;

  /// No description provided for @karmaTrackStronger.
  ///
  /// In en, this message translates to:
  /// **'Recovered and grew stronger'**
  String get karmaTrackStronger;

  /// No description provided for @karmaTrackRecovered.
  ///
  /// In en, this message translates to:
  /// **'Recovered'**
  String get karmaTrackRecovered;

  /// No description provided for @karmaTrackRecovering.
  ///
  /// In en, this message translates to:
  /// **'Still recovering'**
  String get karmaTrackRecovering;

  /// No description provided for @karmaTrackNoneYet.
  ///
  /// In en, this message translates to:
  /// **'Not faced one yet'**
  String get karmaTrackNoneYet;

  /// No description provided for @karmaTrackNote.
  ///
  /// In en, this message translates to:
  /// **'Tell us briefly (optional)'**
  String get karmaTrackNote;

  /// No description provided for @planSeva.
  ///
  /// In en, this message translates to:
  /// **'Seva'**
  String get planSeva;

  /// No description provided for @planSevaPlus.
  ///
  /// In en, this message translates to:
  /// **'Seva Plus'**
  String get planSevaPlus;

  /// No description provided for @planFamily.
  ///
  /// In en, this message translates to:
  /// **'Family'**
  String get planFamily;

  /// No description provided for @updateMessage.
  ///
  /// In en, this message translates to:
  /// **'New guidance for your chart is ready.'**
  String get updateMessage;

  /// No description provided for @preDebitNotice.
  ///
  /// In en, this message translates to:
  /// **'The next payment of your plan will be taken soon.'**
  String get preDebitNotice;

  /// No description provided for @renewalReminder.
  ///
  /// In en, this message translates to:
  /// **'Your yearly plan ends soon.'**
  String get renewalReminder;

  /// No description provided for @paymentReceipt.
  ///
  /// In en, this message translates to:
  /// **'The receipt for your payment is ready.'**
  String get paymentReceipt;

  /// No description provided for @renewalSkipped.
  ///
  /// In en, this message translates to:
  /// **'The next renewal will be skipped.'**
  String get renewalSkipped;

  /// No description provided for @sampleEnding.
  ///
  /// In en, this message translates to:
  /// **'Your free month ends soon. Choose a plan if you want to continue.'**
  String get sampleEnding;

  /// No description provided for @sampleEnded.
  ///
  /// In en, this message translates to:
  /// **'Your free month has ended. Choose a plan if you want to continue.'**
  String get sampleEnded;

  /// No description provided for @questionAnswered.
  ///
  /// In en, this message translates to:
  /// **'The answer to your question is ready.'**
  String get questionAnswered;

  /// No description provided for @memberInvite.
  ///
  /// In en, this message translates to:
  /// **'You are invited to join a family plan.'**
  String get memberInvite;

  /// No description provided for @dataDeletionNotice.
  ///
  /// In en, this message translates to:
  /// **'Your data will be deleted after 48 hours.'**
  String get dataDeletionNotice;

  /// No description provided for @upd_in_preDebit.
  ///
  /// In en, this message translates to:
  /// **'{amount} will be taken for the {plan} plan on {date}.'**
  String upd_in_preDebit(String amount, String plan, String date);

  /// No description provided for @upd_in_renewal.
  ///
  /// In en, this message translates to:
  /// **'The yearly {plan} plan ends on {date}.'**
  String upd_in_renewal(String plan, String date);

  /// No description provided for @upd_in_receipt.
  ///
  /// In en, this message translates to:
  /// **'The receipt for {amount} is ready (invoice {number}).'**
  String upd_in_receipt(String amount, String number);

  /// No description provided for @upd_inviteWithdraw.
  ///
  /// In en, this message translates to:
  /// **'Withdraw my consent'**
  String get upd_inviteWithdraw;

  /// No description provided for @upd_inviteWithdrawn.
  ///
  /// In en, this message translates to:
  /// **'Your consent is withdrawn. No more messages will be made for this chart.'**
  String get upd_inviteWithdrawn;

  /// No description provided for @upd_inviteKeep.
  ///
  /// In en, this message translates to:
  /// **'To withdraw your consent at any time, open this same link again.'**
  String get upd_inviteKeep;

  /// No description provided for @whatsappQualityLow.
  ///
  /// In en, this message translates to:
  /// **'WhatsApp quality is low; marketing messages are paused.'**
  String get whatsappQualityLow;

  /// No description provided for @sampleUsed.
  ///
  /// In en, this message translates to:
  /// **'This account has already used its free month.'**
  String get sampleUsed;

  /// No description provided for @skipInStore.
  ///
  /// In en, this message translates to:
  /// **'This plan was bought in the Play Store or App Store; change it there.'**
  String get skipInStore;

  /// No description provided for @nothingToSkip.
  ///
  /// In en, this message translates to:
  /// **'There is no coming renewal to skip.'**
  String get nothingToSkip;

  /// No description provided for @skipRefused.
  ///
  /// In en, this message translates to:
  /// **'The payment service did not accept the skip. You can cancel the plan instead.'**
  String get skipRefused;

  /// No description provided for @noPlan.
  ///
  /// In en, this message translates to:
  /// **'A running plan is needed for this.'**
  String get noPlan;

  /// No description provided for @questionQuota.
  ///
  /// In en, this message translates to:
  /// **'The written questions of this plan year are used up.'**
  String get questionQuota;

  /// No description provided for @noFamilyPlan.
  ///
  /// In en, this message translates to:
  /// **'The family plan is needed for this.'**
  String get noFamilyPlan;

  /// No description provided for @ownProfile.
  ///
  /// In en, this message translates to:
  /// **'This is your own chart.'**
  String get ownProfile;

  /// No description provided for @ageMismatch.
  ///
  /// In en, this message translates to:
  /// **'The age choice does not match the birth date of the chart.'**
  String get ageMismatch;

  /// No description provided for @parentNeeded.
  ///
  /// In en, this message translates to:
  /// **'For a member under 18, give the parent\'s name and relation.'**
  String get parentNeeded;

  /// No description provided for @familyFull.
  ///
  /// In en, this message translates to:
  /// **'The family plan covers at most 4 people.'**
  String get familyFull;

  /// No description provided for @inviteExpired.
  ///
  /// In en, this message translates to:
  /// **'This invitation link has expired. Ask for a new one.'**
  String get inviteExpired;

  /// No description provided for @con_email_updates.
  ///
  /// In en, this message translates to:
  /// **'Guidance by email'**
  String get con_email_updates;

  /// No description provided for @con_email_updates_help.
  ///
  /// In en, this message translates to:
  /// **'Email me about the dasha and transit changes in my chart.'**
  String get con_email_updates_help;

  /// No description provided for @con_whatsapp_updates.
  ///
  /// In en, this message translates to:
  /// **'Guidance on WhatsApp'**
  String get con_whatsapp_updates;

  /// No description provided for @con_whatsapp_updates_help.
  ///
  /// In en, this message translates to:
  /// **'Send WhatsApp messages about dasha and transit changes to my number. Reply STOP to end them at any time.'**
  String get con_whatsapp_updates_help;

  /// No description provided for @upd_title.
  ///
  /// In en, this message translates to:
  /// **'My updates'**
  String get upd_title;

  /// No description provided for @upd_plan.
  ///
  /// In en, this message translates to:
  /// **'My plan'**
  String get upd_plan;

  /// No description provided for @upd_noPlan.
  ///
  /// In en, this message translates to:
  /// **'No plan is running.'**
  String get upd_noPlan;

  /// No description provided for @upd_sampleRunning.
  ///
  /// In en, this message translates to:
  /// **'Your free month runs until {date}. Nothing is charged by itself.'**
  String upd_sampleRunning(String date);

  /// No description provided for @upd_sampleStart.
  ///
  /// In en, this message translates to:
  /// **'Try one month free'**
  String get upd_sampleStart;

  /// No description provided for @upd_sampleNote.
  ///
  /// In en, this message translates to:
  /// **'No payment method is needed. At the end we ask; nothing converts by itself.'**
  String get upd_sampleNote;

  /// No description provided for @upd_nextDebit.
  ///
  /// In en, this message translates to:
  /// **'Next payment {amount} on {date}, GST included.'**
  String upd_nextDebit(String amount, String date);

  /// No description provided for @upd_skip.
  ///
  /// In en, this message translates to:
  /// **'Skip the next renewal'**
  String get upd_skip;

  /// No description provided for @upd_skipAsk.
  ///
  /// In en, this message translates to:
  /// **'The next payment will not be taken.'**
  String get upd_skipAsk;

  /// No description provided for @upd_skipDone.
  ///
  /// In en, this message translates to:
  /// **'The next renewal will be skipped.'**
  String get upd_skipDone;

  /// No description provided for @upd_questionsLeft.
  ///
  /// In en, this message translates to:
  /// **'Written questions: {used} of {quota} used.'**
  String upd_questionsLeft(String used, String quota);

  /// No description provided for @upd_settings.
  ///
  /// In en, this message translates to:
  /// **'Update settings'**
  String get upd_settings;

  /// No description provided for @upd_family.
  ///
  /// In en, this message translates to:
  /// **'Family members'**
  String get upd_family;

  /// No description provided for @upd_questions.
  ///
  /// In en, this message translates to:
  /// **'Written questions'**
  String get upd_questions;

  /// No description provided for @upd_notice.
  ///
  /// In en, this message translates to:
  /// **'Notice about your data'**
  String get upd_notice;

  /// No description provided for @upd_messages.
  ///
  /// In en, this message translates to:
  /// **'Messages'**
  String get upd_messages;

  /// No description provided for @upd_noMessages.
  ///
  /// In en, this message translates to:
  /// **'No messages yet.'**
  String get upd_noMessages;

  /// No description provided for @upd_source.
  ///
  /// In en, this message translates to:
  /// **'Source: {source}'**
  String upd_source(String source);

  /// No description provided for @upd_topics.
  ///
  /// In en, this message translates to:
  /// **'Topics'**
  String get upd_topics;

  /// No description provided for @upd_channels.
  ///
  /// In en, this message translates to:
  /// **'Where to send'**
  String get upd_channels;

  /// No description provided for @upd_ch_app.
  ///
  /// In en, this message translates to:
  /// **'App'**
  String get upd_ch_app;

  /// No description provided for @upd_ch_email.
  ///
  /// In en, this message translates to:
  /// **'Email'**
  String get upd_ch_email;

  /// No description provided for @upd_ch_whatsapp.
  ///
  /// In en, this message translates to:
  /// **'WhatsApp'**
  String get upd_ch_whatsapp;

  /// No description provided for @upd_t_career.
  ///
  /// In en, this message translates to:
  /// **'Career and job'**
  String get upd_t_career;

  /// No description provided for @upd_t_business.
  ///
  /// In en, this message translates to:
  /// **'Trade and business'**
  String get upd_t_business;

  /// No description provided for @upd_t_money.
  ///
  /// In en, this message translates to:
  /// **'Money'**
  String get upd_t_money;

  /// No description provided for @upd_t_family.
  ///
  /// In en, this message translates to:
  /// **'Family'**
  String get upd_t_family;

  /// No description provided for @upd_t_health_routine.
  ///
  /// In en, this message translates to:
  /// **'Health routine'**
  String get upd_t_health_routine;

  /// No description provided for @upd_t_education.
  ///
  /// In en, this message translates to:
  /// **'Education'**
  String get upd_t_education;

  /// No description provided for @upd_t_property.
  ///
  /// In en, this message translates to:
  /// **'Property'**
  String get upd_t_property;

  /// No description provided for @upd_maxPerMonth.
  ///
  /// In en, this message translates to:
  /// **'Most messages in a month'**
  String get upd_maxPerMonth;

  /// No description provided for @upd_mercury.
  ///
  /// In en, this message translates to:
  /// **'Mercury retrograde notices'**
  String get upd_mercury;

  /// No description provided for @upd_pause.
  ///
  /// In en, this message translates to:
  /// **'Pause for 30 days'**
  String get upd_pause;

  /// No description provided for @upd_pausedUntil.
  ///
  /// In en, this message translates to:
  /// **'Messages are paused until {date}.'**
  String upd_pausedUntil(String date);

  /// No description provided for @upd_resume.
  ///
  /// In en, this message translates to:
  /// **'Resume'**
  String get upd_resume;

  /// No description provided for @upd_deleteData.
  ///
  /// In en, this message translates to:
  /// **'Delete my data after my plan ends'**
  String get upd_deleteData;

  /// No description provided for @upd_deleteAsk.
  ///
  /// In en, this message translates to:
  /// **'Your data will be deleted after a 48-hour notice.'**
  String get upd_deleteAsk;

  /// No description provided for @upd_deleteOn.
  ///
  /// In en, this message translates to:
  /// **'Your data will be deleted on {date}.'**
  String upd_deleteOn(String date);

  /// No description provided for @upd_keepMine.
  ///
  /// In en, this message translates to:
  /// **'Cancel the deletion'**
  String get upd_keepMine;

  /// No description provided for @upd_memberAdd.
  ///
  /// In en, this message translates to:
  /// **'Start updates for this member'**
  String get upd_memberAdd;

  /// No description provided for @upd_memberPermission.
  ///
  /// In en, this message translates to:
  /// **'I have this person\'s permission to use their details.'**
  String get upd_memberPermission;

  /// No description provided for @upd_memberMinor.
  ///
  /// In en, this message translates to:
  /// **'The member is under 18'**
  String get upd_memberMinor;

  /// No description provided for @upd_memberContact.
  ///
  /// In en, this message translates to:
  /// **'Member\'s email or phone'**
  String get upd_memberContact;

  /// No description provided for @upd_parentName.
  ///
  /// In en, this message translates to:
  /// **'Parent\'s name'**
  String get upd_parentName;

  /// No description provided for @upd_parentRelation.
  ///
  /// In en, this message translates to:
  /// **'Relation to the member'**
  String get upd_parentRelation;

  /// No description provided for @upd_parentNote.
  ///
  /// In en, this message translates to:
  /// **'As the parent, I consent for this child.'**
  String get upd_parentNote;

  /// No description provided for @upd_memberInvited.
  ///
  /// In en, this message translates to:
  /// **'Invited; waiting for the member\'s consent.'**
  String get upd_memberInvited;

  /// No description provided for @upd_memberActive.
  ///
  /// In en, this message translates to:
  /// **'Updates are on.'**
  String get upd_memberActive;

  /// No description provided for @upd_memberDeclined.
  ///
  /// In en, this message translates to:
  /// **'The member declined.'**
  String get upd_memberDeclined;

  /// No description provided for @upd_memberWithdrawn.
  ///
  /// In en, this message translates to:
  /// **'Consent was withdrawn.'**
  String get upd_memberWithdrawn;

  /// No description provided for @upd_noMembers.
  ///
  /// In en, this message translates to:
  /// **'Save a family member\'s kundli first.'**
  String get upd_noMembers;

  /// No description provided for @upd_inviteSent.
  ///
  /// In en, this message translates to:
  /// **'The invitation was sent to the member\'s email or phone.'**
  String get upd_inviteSent;

  /// No description provided for @upd_inviteBy.
  ///
  /// In en, this message translates to:
  /// **'{inviter} invited you, for the chart of {about}.'**
  String upd_inviteBy(String inviter, String about);

  /// No description provided for @upd_sendCode.
  ///
  /// In en, this message translates to:
  /// **'Send me a code'**
  String get upd_sendCode;

  /// No description provided for @upd_codeSent.
  ///
  /// In en, this message translates to:
  /// **'The code was sent.'**
  String get upd_codeSent;

  /// No description provided for @upd_inviteCode.
  ///
  /// In en, this message translates to:
  /// **'6-digit code'**
  String get upd_inviteCode;

  /// No description provided for @upd_inviteTitle.
  ///
  /// In en, this message translates to:
  /// **'Family invitation'**
  String get upd_inviteTitle;

  /// No description provided for @upd_inviteAgree.
  ///
  /// In en, this message translates to:
  /// **'I consent to messages based on my chart being prepared and sent to {inviter}.'**
  String upd_inviteAgree(String inviter);

  /// No description provided for @upd_inviteDone.
  ///
  /// In en, this message translates to:
  /// **'Thank you. Your consent is recorded.'**
  String get upd_inviteDone;

  /// No description provided for @upd_ask.
  ///
  /// In en, this message translates to:
  /// **'Ask'**
  String get upd_ask;

  /// No description provided for @upd_askHint.
  ///
  /// In en, this message translates to:
  /// **'Your question'**
  String get upd_askHint;

  /// No description provided for @upd_answerEngine.
  ///
  /// In en, this message translates to:
  /// **'Written by the system'**
  String get upd_answerEngine;

  /// No description provided for @upd_answerAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Reviewed by an astrologer'**
  String get upd_answerAstrologer;

  /// No description provided for @upd_answerWaiting.
  ///
  /// In en, this message translates to:
  /// **'The answer is being reviewed.'**
  String get upd_answerWaiting;

  /// No description provided for @upd_answerFailed.
  ///
  /// In en, this message translates to:
  /// **'It could not be answered.'**
  String get upd_answerFailed;

  /// No description provided for @upd_gst.
  ///
  /// In en, this message translates to:
  /// **'Prices shown include GST.'**
  String get upd_gst;

  /// No description provided for @upd_planSeva_about.
  ///
  /// In en, this message translates to:
  /// **'Updates in the app and by email, and a monthly digest.'**
  String get upd_planSeva_about;

  /// No description provided for @upd_planSevaPlus_about.
  ///
  /// In en, this message translates to:
  /// **'Seva plus WhatsApp, birthday varshaphal, 6 written questions a year and muhurta.'**
  String get upd_planSevaPlus_about;

  /// No description provided for @upd_planFamily_about.
  ///
  /// In en, this message translates to:
  /// **'Seva Plus for up to 4 people in one account.'**
  String get upd_planFamily_about;

  /// No description provided for @contactNeeded.
  ///
  /// In en, this message translates to:
  /// **'Enter the member\'s email address or phone number.'**
  String get contactNeeded;

  /// No description provided for @ownContact.
  ///
  /// In en, this message translates to:
  /// **'That is your own email or phone; enter the member\'s own.'**
  String get ownContact;

  /// No description provided for @contactUnreachable.
  ///
  /// In en, this message translates to:
  /// **'We could not send a message to that address now.'**
  String get contactUnreachable;

  /// No description provided for @codeNeeded.
  ///
  /// In en, this message translates to:
  /// **'Enter the code that was sent to you.'**
  String get codeNeeded;

  /// No description provided for @cpTitle.
  ///
  /// In en, this message translates to:
  /// **'More about you (optional)'**
  String get cpTitle;

  /// No description provided for @cpHelp.
  ///
  /// In en, this message translates to:
  /// **'What you give is saved in the profile, and the complete report is written for your situation.'**
  String get cpHelp;

  /// No description provided for @cpBadValue.
  ///
  /// In en, this message translates to:
  /// **'Check this value'**
  String get cpBadValue;

  /// No description provided for @cpNotGiven.
  ///
  /// In en, this message translates to:
  /// **'Not given'**
  String get cpNotGiven;

  /// No description provided for @cpFix.
  ///
  /// In en, this message translates to:
  /// **'Correct the marked entries under More about you.'**
  String get cpFix;

  /// No description provided for @cpWork.
  ///
  /// In en, this message translates to:
  /// **'Education and work'**
  String get cpWork;

  /// No description provided for @cpEducation.
  ///
  /// In en, this message translates to:
  /// **'Education'**
  String get cpEducation;

  /// No description provided for @cpProfession.
  ///
  /// In en, this message translates to:
  /// **'Profession'**
  String get cpProfession;

  /// No description provided for @cpExperience.
  ///
  /// In en, this message translates to:
  /// **'Experience (years)'**
  String get cpExperience;

  /// No description provided for @cpRole.
  ///
  /// In en, this message translates to:
  /// **'Current role'**
  String get cpRole;

  /// No description provided for @cpEmployer.
  ///
  /// In en, this message translates to:
  /// **'Job, business or both?'**
  String get cpEmployer;

  /// No description provided for @cpEmployer_job.
  ///
  /// In en, this message translates to:
  /// **'Job'**
  String get cpEmployer_job;

  /// No description provided for @cpEmployer_business.
  ///
  /// In en, this message translates to:
  /// **'Business'**
  String get cpEmployer_business;

  /// No description provided for @cpEmployer_both.
  ///
  /// In en, this message translates to:
  /// **'Both'**
  String get cpEmployer_both;

  /// No description provided for @cpFamilyBusiness.
  ///
  /// In en, this message translates to:
  /// **'Family business (if any)'**
  String get cpFamilyBusiness;

  /// No description provided for @cpBusinessKind.
  ///
  /// In en, this message translates to:
  /// **'Type of business'**
  String get cpBusinessKind;

  /// No description provided for @cpBusinessRunBy.
  ///
  /// In en, this message translates to:
  /// **'Who runs it?'**
  String get cpBusinessRunBy;

  /// No description provided for @cpBusinessWish.
  ///
  /// In en, this message translates to:
  /// **'Your wish for it'**
  String get cpBusinessWish;

  /// No description provided for @cpWish_join.
  ///
  /// In en, this message translates to:
  /// **'Join it'**
  String get cpWish_join;

  /// No description provided for @cpWish_expand.
  ///
  /// In en, this message translates to:
  /// **'Expand it'**
  String get cpWish_expand;

  /// No description provided for @cpWish_no.
  ///
  /// In en, this message translates to:
  /// **'Not to join'**
  String get cpWish_no;

  /// No description provided for @cpResidence.
  ///
  /// In en, this message translates to:
  /// **'Residence'**
  String get cpResidence;

  /// No description provided for @cpCountry.
  ///
  /// In en, this message translates to:
  /// **'Country of residence'**
  String get cpCountry;

  /// No description provided for @cpAbroad.
  ///
  /// In en, this message translates to:
  /// **'Living abroad'**
  String get cpAbroad;

  /// No description provided for @cpAbroad_living.
  ///
  /// In en, this message translates to:
  /// **'Living abroad now'**
  String get cpAbroad_living;

  /// No description provided for @cpAbroad_planning.
  ///
  /// In en, this message translates to:
  /// **'Planning to'**
  String get cpAbroad_planning;

  /// No description provided for @cpAbroad_no.
  ///
  /// In en, this message translates to:
  /// **'No plan'**
  String get cpAbroad_no;

  /// No description provided for @cpMarital.
  ///
  /// In en, this message translates to:
  /// **'Marital status and family'**
  String get cpMarital;

  /// No description provided for @cpMarital_single.
  ///
  /// In en, this message translates to:
  /// **'Single'**
  String get cpMarital_single;

  /// No description provided for @cpMarital_married.
  ///
  /// In en, this message translates to:
  /// **'Married'**
  String get cpMarital_married;

  /// No description provided for @cpMarital_separated.
  ///
  /// In en, this message translates to:
  /// **'Separated'**
  String get cpMarital_separated;

  /// No description provided for @cpMarital_widowed.
  ///
  /// In en, this message translates to:
  /// **'Widowed'**
  String get cpMarital_widowed;

  /// No description provided for @cpSpouseProfession.
  ///
  /// In en, this message translates to:
  /// **'Spouse\'s profession'**
  String get cpSpouseProfession;

  /// No description provided for @cpChildren.
  ///
  /// In en, this message translates to:
  /// **'Number of children'**
  String get cpChildren;

  /// No description provided for @cpChildYears.
  ///
  /// In en, this message translates to:
  /// **'Children\'s birth years (separated by commas)'**
  String get cpChildYears;

  /// No description provided for @cpTrading.
  ///
  /// In en, this message translates to:
  /// **'Trading or investing experience'**
  String get cpTrading;

  /// No description provided for @cpTrading_none.
  ///
  /// In en, this message translates to:
  /// **'None'**
  String get cpTrading_none;

  /// No description provided for @cpTrading_learning.
  ///
  /// In en, this message translates to:
  /// **'Learning'**
  String get cpTrading_learning;

  /// No description provided for @cpTrading_practising.
  ///
  /// In en, this message translates to:
  /// **'Practising'**
  String get cpTrading_practising;

  /// No description provided for @cpTrading_active.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get cpTrading_active;

  /// No description provided for @cpTradingYears.
  ///
  /// In en, this message translates to:
  /// **'Trading experience (years)'**
  String get cpTradingYears;

  /// No description provided for @cpEvents.
  ///
  /// In en, this message translates to:
  /// **'Past life events (up to 5)'**
  String get cpEvents;

  /// No description provided for @cpEventsHelp.
  ///
  /// In en, this message translates to:
  /// **'Give the month and year; the timing method is checked against these events.'**
  String get cpEventsHelp;

  /// No description provided for @cpAddEvent.
  ///
  /// In en, this message translates to:
  /// **'Add an event'**
  String get cpAddEvent;

  /// No description provided for @cpBadEvent.
  ///
  /// In en, this message translates to:
  /// **'Give the month and year of each event, or remove the row.'**
  String get cpBadEvent;

  /// No description provided for @cpEvent_first_job.
  ///
  /// In en, this message translates to:
  /// **'First job'**
  String get cpEvent_first_job;

  /// No description provided for @cpEvent_job_change.
  ///
  /// In en, this message translates to:
  /// **'Job change'**
  String get cpEvent_job_change;

  /// No description provided for @cpEvent_marriage.
  ///
  /// In en, this message translates to:
  /// **'Marriage'**
  String get cpEvent_marriage;

  /// No description provided for @cpEvent_move_abroad.
  ///
  /// In en, this message translates to:
  /// **'Move abroad'**
  String get cpEvent_move_abroad;

  /// No description provided for @cpEvent_child_birth.
  ///
  /// In en, this message translates to:
  /// **'Birth of a child'**
  String get cpEvent_child_birth;

  /// No description provided for @cpEvent_business_start.
  ///
  /// In en, this message translates to:
  /// **'Business start'**
  String get cpEvent_business_start;

  /// No description provided for @cpEvent_property.
  ///
  /// In en, this message translates to:
  /// **'Property purchase'**
  String get cpEvent_property;

  /// No description provided for @cpQuestions.
  ///
  /// In en, this message translates to:
  /// **'Your questions for the report (up to 5)'**
  String get cpQuestions;

  /// No description provided for @cpCompare.
  ///
  /// In en, this message translates to:
  /// **'Compare with another report'**
  String get cpCompare;

  /// No description provided for @cpCompareHelp.
  ///
  /// In en, this message translates to:
  /// **'Give the values you got elsewhere; the report shows what matches and why anything differs.'**
  String get cpCompareHelp;

  /// No description provided for @cpLagnaSign.
  ///
  /// In en, this message translates to:
  /// **'Lagna sign'**
  String get cpLagnaSign;

  /// No description provided for @cpLagnaDegree.
  ///
  /// In en, this message translates to:
  /// **'Lagna degree (0 to under 30)'**
  String get cpLagnaDegree;

  /// No description provided for @cpNakshatra.
  ///
  /// In en, this message translates to:
  /// **'Moon nakshatra'**
  String get cpNakshatra;

  /// No description provided for @cpBalanceLord.
  ///
  /// In en, this message translates to:
  /// **'Mahadasha at birth'**
  String get cpBalanceLord;

  /// No description provided for @cpNeedLord.
  ///
  /// In en, this message translates to:
  /// **'Choose the planet of the dasha balance.'**
  String get cpNeedLord;

  /// No description provided for @cpYears.
  ///
  /// In en, this message translates to:
  /// **'Years'**
  String get cpYears;

  /// No description provided for @cpMonths.
  ///
  /// In en, this message translates to:
  /// **'Months'**
  String get cpMonths;

  /// No description provided for @cpDays.
  ///
  /// In en, this message translates to:
  /// **'Days'**
  String get cpDays;

  /// No description provided for @creditBuysRealtime.
  ///
  /// In en, this message translates to:
  /// **'This credit pays for live consultations only; it cannot buy reports or subscriptions.'**
  String get creditBuysRealtime;

  /// No description provided for @creditBuysWeb.
  ///
  /// In en, this message translates to:
  /// **'This credit pays for live consultations, and for reports and other digital items on the website only.'**
  String get creditBuysWeb;

  /// No description provided for @creditBuysPlay.
  ///
  /// In en, this message translates to:
  /// **'This credit pays for live consultations, and for reports and other digital items on Android and the website, not on iPhone.'**
  String get creditBuysPlay;

  /// No description provided for @sharePdf.
  ///
  /// In en, this message translates to:
  /// **'Short copy to share (without health, marriage, children and your questions)'**
  String get sharePdf;

  /// No description provided for @comingLater.
  ///
  /// In en, this message translates to:
  /// **'Coming later'**
  String get comingLater;

  /// No description provided for @choosePlanPeriod.
  ///
  /// In en, this message translates to:
  /// **'Choose: every {days} days'**
  String choosePlanPeriod(String days);

  /// No description provided for @renewsAt.
  ///
  /// In en, this message translates to:
  /// **'Renews every {days} days at {amount} until you cancel.'**
  String renewsAt(String days, String amount);

  /// No description provided for @renewsRegular.
  ///
  /// In en, this message translates to:
  /// **'Renews every {days} days until you cancel. The regular price of this plan is {amount}.'**
  String renewsRegular(String days, String amount);

  /// No description provided for @seePlans.
  ///
  /// In en, this message translates to:
  /// **'See plans'**
  String get seePlans;

  /// No description provided for @seeReports.
  ///
  /// In en, this message translates to:
  /// **'See reports'**
  String get seeReports;

  /// No description provided for @walletUse.
  ///
  /// In en, this message translates to:
  /// **'Wallet credit is used for chat, call and video consultations. Before you pay, the price details say what else it can buy.'**
  String get walletUse;

  /// No description provided for @walletNeeded.
  ///
  /// In en, this message translates to:
  /// **'To continue, add at least {amount}.'**
  String walletNeeded(String amount);

  /// No description provided for @walletAddItem.
  ///
  /// In en, this message translates to:
  /// **'Add {amount} to wallet'**
  String walletAddItem(String amount);

  /// No description provided for @walletHistory.
  ///
  /// In en, this message translates to:
  /// **'Wallet history'**
  String get walletHistory;

  /// No description provided for @walletNoHistory.
  ///
  /// In en, this message translates to:
  /// **'No wallet transactions yet.'**
  String get walletNoHistory;

  /// No description provided for @txnRecharge.
  ///
  /// In en, this message translates to:
  /// **'Money added'**
  String get txnRecharge;

  /// No description provided for @txnSpend.
  ///
  /// In en, this message translates to:
  /// **'Spent'**
  String get txnSpend;

  /// No description provided for @txnHold.
  ///
  /// In en, this message translates to:
  /// **'Set aside for a consultation'**
  String get txnHold;

  /// No description provided for @txnRelease.
  ///
  /// In en, this message translates to:
  /// **'Returned after a consultation'**
  String get txnRelease;

  /// No description provided for @txnRefund.
  ///
  /// In en, this message translates to:
  /// **'Refund'**
  String get txnRefund;

  /// No description provided for @txnTakenBack.
  ///
  /// In en, this message translates to:
  /// **'Taken back'**
  String get txnTakenBack;

  /// No description provided for @txnSentForRefund.
  ///
  /// In en, this message translates to:
  /// **'Sent for refund'**
  String get txnSentForRefund;

  /// No description provided for @txnAdjustment.
  ///
  /// In en, this message translates to:
  /// **'Adjustment'**
  String get txnAdjustment;

  /// No description provided for @shareInvoice.
  ///
  /// In en, this message translates to:
  /// **'Share invoice'**
  String get shareInvoice;

  /// No description provided for @copied.
  ///
  /// In en, this message translates to:
  /// **'Copied'**
  String get copied;

  /// No description provided for @shareCode.
  ///
  /// In en, this message translates to:
  /// **'Share code'**
  String get shareCode;

  /// No description provided for @shareCodeText.
  ///
  /// In en, this message translates to:
  /// **'My referral code: {code}'**
  String shareCodeText(String code);

  /// No description provided for @clearFilters.
  ///
  /// In en, this message translates to:
  /// **'Clear all'**
  String get clearFilters;

  /// No description provided for @notOnlineNow.
  ///
  /// In en, this message translates to:
  /// **'Not available for an instant consultation right now.'**
  String get notOnlineNow;

  /// No description provided for @walletDeducts.
  ///
  /// In en, this message translates to:
  /// **'{amount} per minute is taken from your wallet.'**
  String walletDeducts(String amount);

  /// No description provided for @topUpContinue.
  ///
  /// In en, this message translates to:
  /// **'Add money and continue'**
  String get topUpContinue;

  /// No description provided for @consentNeededHint.
  ///
  /// In en, this message translates to:
  /// **'Tick the consent above to share the kundli.'**
  String get consentNeededHint;

  /// No description provided for @findAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Find an astrologer'**
  String get findAstrologer;

  /// No description provided for @viewAstrologer.
  ///
  /// In en, this message translates to:
  /// **'See the astrologer\'s profile'**
  String get viewAstrologer;

  /// No description provided for @noOrders.
  ///
  /// In en, this message translates to:
  /// **'You have no orders yet.'**
  String get noOrders;

  /// No description provided for @goToShop.
  ///
  /// In en, this message translates to:
  /// **'Go to the shop'**
  String get goToShop;

  /// No description provided for @liveEmpty.
  ///
  /// In en, this message translates to:
  /// **'No live sessions are scheduled right now.'**
  String get liveEmpty;

  /// No description provided for @upd_addKundli.
  ///
  /// In en, this message translates to:
  /// **'Add a kundli'**
  String get upd_addKundli;

  /// No description provided for @upd_noQuestions.
  ///
  /// In en, this message translates to:
  /// **'Your account has no written questions now. Some plans include them.'**
  String get upd_noQuestions;

  /// No description provided for @matchingAdults.
  ///
  /// In en, this message translates to:
  /// **'Matching and a marriage muhurta are read only for people who have completed 18 years. Please check the birth date.'**
  String get matchingAdults;

  /// No description provided for @p17Ai.
  ///
  /// In en, this message translates to:
  /// **'AI'**
  String get p17Ai;

  /// No description provided for @p17NotOpen.
  ///
  /// In en, this message translates to:
  /// **'This service is not open yet.'**
  String get p17NotOpen;

  /// No description provided for @p17None.
  ///
  /// In en, this message translates to:
  /// **'Nothing here yet.'**
  String get p17None;

  /// No description provided for @p17Any.
  ///
  /// In en, this message translates to:
  /// **'Any'**
  String get p17Any;

  /// No description provided for @p17Save.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get p17Save;

  /// No description provided for @p17Saved.
  ///
  /// In en, this message translates to:
  /// **'Saved.'**
  String get p17Saved;

  /// No description provided for @p17Edit.
  ///
  /// In en, this message translates to:
  /// **'Edit'**
  String get p17Edit;

  /// No description provided for @p17Back.
  ///
  /// In en, this message translates to:
  /// **'Previous step'**
  String get p17Back;

  /// No description provided for @p17Continue.
  ///
  /// In en, this message translates to:
  /// **'Continue'**
  String get p17Continue;

  /// No description provided for @p17SaveContinue.
  ///
  /// In en, this message translates to:
  /// **'Save and continue'**
  String get p17SaveContinue;

  /// No description provided for @p17FillRequired.
  ///
  /// In en, this message translates to:
  /// **'Please fill in all the required details.'**
  String get p17FillRequired;

  /// No description provided for @p17BadTime.
  ///
  /// In en, this message translates to:
  /// **'Write times as hour:minute, with the start before the end.'**
  String get p17BadTime;

  /// No description provided for @p17JoinTitle.
  ///
  /// In en, this message translates to:
  /// **'Join as a service partner'**
  String get p17JoinTitle;

  /// No description provided for @p17JoinIntro.
  ///
  /// In en, this message translates to:
  /// **'You can join as an astrologer, a purohit or both. Every step is saved, so you can stop and resume later.'**
  String get p17JoinIntro;

  /// No description provided for @p17Role_astrologer.
  ///
  /// In en, this message translates to:
  /// **'Astrologer'**
  String get p17Role_astrologer;

  /// No description provided for @p17Role_purohit.
  ///
  /// In en, this message translates to:
  /// **'Purohit'**
  String get p17Role_purohit;

  /// No description provided for @p17Both.
  ///
  /// In en, this message translates to:
  /// **'Both'**
  String get p17Both;

  /// No description provided for @p17Step.
  ///
  /// In en, this message translates to:
  /// **'Step {n} of {total}'**
  String p17Step(String n, String total);

  /// No description provided for @p17Step_roles.
  ///
  /// In en, this message translates to:
  /// **'Roles'**
  String get p17Step_roles;

  /// No description provided for @p17Step_identity.
  ///
  /// In en, this message translates to:
  /// **'About you'**
  String get p17Step_identity;

  /// No description provided for @p17Step_documents.
  ///
  /// In en, this message translates to:
  /// **'Bank, PAN and agreement'**
  String get p17Step_documents;

  /// No description provided for @p17Step_purohit.
  ///
  /// In en, this message translates to:
  /// **'Purohit details'**
  String get p17Step_purohit;

  /// No description provided for @p17Step_rites.
  ///
  /// In en, this message translates to:
  /// **'Rites and dakshina'**
  String get p17Step_rites;

  /// No description provided for @p17Step_references.
  ///
  /// In en, this message translates to:
  /// **'References'**
  String get p17Step_references;

  /// No description provided for @p17Step_temple.
  ///
  /// In en, this message translates to:
  /// **'Temple authorisation'**
  String get p17Step_temple;

  /// No description provided for @p17Step_areas.
  ///
  /// In en, this message translates to:
  /// **'Service area'**
  String get p17Step_areas;

  /// No description provided for @p17Step_hours.
  ///
  /// In en, this message translates to:
  /// **'Availability'**
  String get p17Step_hours;

  /// No description provided for @p17Step_astrologer.
  ///
  /// In en, this message translates to:
  /// **'Astrologer details'**
  String get p17Step_astrologer;

  /// No description provided for @p17Step_done.
  ///
  /// In en, this message translates to:
  /// **'Your application'**
  String get p17Step_done;

  /// No description provided for @p17DisplayName.
  ///
  /// In en, this message translates to:
  /// **'Name shown to people'**
  String get p17DisplayName;

  /// No description provided for @p17Languages.
  ///
  /// In en, this message translates to:
  /// **'Which languages do you serve in?'**
  String get p17Languages;

  /// No description provided for @p17Experience.
  ///
  /// In en, this message translates to:
  /// **'Experience (years)'**
  String get p17Experience;

  /// No description provided for @p17PhotoLink.
  ///
  /// In en, this message translates to:
  /// **'Photo link (optional, https)'**
  String get p17PhotoLink;

  /// No description provided for @p17Bio.
  ///
  /// In en, this message translates to:
  /// **'About you ({lang})'**
  String p17Bio(String lang);

  /// No description provided for @p17PublicListing.
  ///
  /// In en, this message translates to:
  /// **'Show me in the public listing'**
  String get p17PublicListing;

  /// No description provided for @p17PublicListingHelp.
  ///
  /// In en, this message translates to:
  /// **'Without your consent your name does not appear on the district pages of the website.'**
  String get p17PublicListingHelp;

  /// No description provided for @p17ReferredBy.
  ///
  /// In en, this message translates to:
  /// **'Referral code from someone (optional)'**
  String get p17ReferredBy;

  /// No description provided for @p17ReferralCode.
  ///
  /// In en, this message translates to:
  /// **'Your referral code: {code}'**
  String p17ReferralCode(String code);

  /// No description provided for @p17DocumentsHelp.
  ///
  /// In en, this message translates to:
  /// **'A bank account or UPI and a PAN are needed to pay you. They are stored securely and are not shown again.'**
  String get p17DocumentsHelp;

  /// No description provided for @p17AccountName.
  ///
  /// In en, this message translates to:
  /// **'Account holder\'s name'**
  String get p17AccountName;

  /// No description provided for @p17AccountNumber.
  ///
  /// In en, this message translates to:
  /// **'Account number'**
  String get p17AccountNumber;

  /// No description provided for @p17Ifsc.
  ///
  /// In en, this message translates to:
  /// **'IFSC code'**
  String get p17Ifsc;

  /// No description provided for @p17Upi.
  ///
  /// In en, this message translates to:
  /// **'UPI ID'**
  String get p17Upi;

  /// No description provided for @p17Pan.
  ///
  /// In en, this message translates to:
  /// **'PAN'**
  String get p17Pan;

  /// No description provided for @p17BankSaved.
  ///
  /// In en, this message translates to:
  /// **'Bank details are already saved. Fill them in again only to change them.'**
  String get p17BankSaved;

  /// No description provided for @p17PanSaved.
  ///
  /// In en, this message translates to:
  /// **'The PAN is already saved.'**
  String get p17PanSaved;

  /// No description provided for @p17AgreementSummary.
  ///
  /// In en, this message translates to:
  /// **'Under the agreement the commission is shown beforehand, rates are published, there is no pressure to sell remedies, and no money is taken from customers outside the app.'**
  String get p17AgreementSummary;

  /// No description provided for @p17Agree.
  ///
  /// In en, this message translates to:
  /// **'I have read the agreement and I accept it.'**
  String get p17Agree;

  /// No description provided for @p17Agreed.
  ///
  /// In en, this message translates to:
  /// **'You have accepted the current agreement.'**
  String get p17Agreed;

  /// No description provided for @p17AgreeNeeded.
  ///
  /// In en, this message translates to:
  /// **'Accept the agreement to continue.'**
  String get p17AgreeNeeded;

  /// No description provided for @p17AgreementVersion.
  ///
  /// In en, this message translates to:
  /// **'Agreement version {version} accepted.'**
  String p17AgreementVersion(String version);

  /// No description provided for @p17Traditions.
  ///
  /// In en, this message translates to:
  /// **'Shakha / tradition'**
  String get p17Traditions;

  /// No description provided for @p17Tradition_rigvedi.
  ///
  /// In en, this message translates to:
  /// **'Rigvedi'**
  String get p17Tradition_rigvedi;

  /// No description provided for @p17Tradition_yajurvedi.
  ///
  /// In en, this message translates to:
  /// **'Yajurvedi'**
  String get p17Tradition_yajurvedi;

  /// No description provided for @p17Tradition_samavedi.
  ///
  /// In en, this message translates to:
  /// **'Samavedi'**
  String get p17Tradition_samavedi;

  /// No description provided for @p17Tradition_atharvavedi.
  ///
  /// In en, this message translates to:
  /// **'Atharvavedi'**
  String get p17Tradition_atharvavedi;

  /// No description provided for @p17Tradition_other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get p17Tradition_other;

  /// No description provided for @p17BasePlace.
  ///
  /// In en, this message translates to:
  /// **'Your town or city'**
  String get p17BasePlace;

  /// No description provided for @p17Radius.
  ///
  /// In en, this message translates to:
  /// **'Home-visit radius (km; 0 means no home visits)'**
  String get p17Radius;

  /// No description provided for @p17OnlineSankalp.
  ///
  /// In en, this message translates to:
  /// **'I offer online sankalp'**
  String get p17OnlineSankalp;

  /// No description provided for @p17Accepting.
  ///
  /// In en, this message translates to:
  /// **'I am taking new bookings'**
  String get p17Accepting;

  /// No description provided for @p17RitesHelp.
  ///
  /// In en, this message translates to:
  /// **'Choose the rites you perform. Keep each dakshina within the range shown.'**
  String get p17RitesHelp;

  /// No description provided for @p17ChooseRite.
  ///
  /// In en, this message translates to:
  /// **'Choose at least one rite.'**
  String get p17ChooseRite;

  /// No description provided for @p17DakshinaRange.
  ///
  /// In en, this message translates to:
  /// **'Dakshina range: {min} to {max}'**
  String p17DakshinaRange(String min, String max);

  /// No description provided for @p17Dakshina.
  ///
  /// In en, this message translates to:
  /// **'Dakshina (₹)'**
  String get p17Dakshina;

  /// No description provided for @p17Samagri.
  ///
  /// In en, this message translates to:
  /// **'Samagri'**
  String get p17Samagri;

  /// No description provided for @p17SamagriIncluded.
  ///
  /// In en, this message translates to:
  /// **'Samagri included in the dakshina'**
  String get p17SamagriIncluded;

  /// No description provided for @p17Travel.
  ///
  /// In en, this message translates to:
  /// **'Travel'**
  String get p17Travel;

  /// No description provided for @p17Temple.
  ///
  /// In en, this message translates to:
  /// **'Temple'**
  String get p17Temple;

  /// No description provided for @p17NoTemple.
  ///
  /// In en, this message translates to:
  /// **'No temple'**
  String get p17NoTemple;

  /// No description provided for @p17TempleHelp.
  ///
  /// In en, this message translates to:
  /// **'If a rite is performed at a named temple, add the trust\'s written authorisation. The temple\'s name is not shown until it is checked. Otherwise, continue.'**
  String get p17TempleHelp;

  /// No description provided for @p17TempleName.
  ///
  /// In en, this message translates to:
  /// **'Temple name'**
  String get p17TempleName;

  /// No description provided for @p17UploadLetter.
  ///
  /// In en, this message translates to:
  /// **'Upload the authorisation'**
  String get p17UploadLetter;

  /// No description provided for @p17Temple_pending.
  ///
  /// In en, this message translates to:
  /// **'Being checked'**
  String get p17Temple_pending;

  /// No description provided for @p17Temple_verified.
  ///
  /// In en, this message translates to:
  /// **'Verified'**
  String get p17Temple_verified;

  /// No description provided for @p17Temple_rejected.
  ///
  /// In en, this message translates to:
  /// **'Not accepted'**
  String get p17Temple_rejected;

  /// No description provided for @p17ReferencesHelp.
  ///
  /// In en, this message translates to:
  /// **'Name people such as a temple trustee, a guru or a regular client. Our staff will phone them.'**
  String get p17ReferencesHelp;

  /// No description provided for @p17Reference.
  ///
  /// In en, this message translates to:
  /// **'Reference {n}'**
  String p17Reference(String n);

  /// No description provided for @p17ReferenceRelation.
  ///
  /// In en, this message translates to:
  /// **'How they know you'**
  String get p17ReferenceRelation;

  /// No description provided for @p17Phone.
  ///
  /// In en, this message translates to:
  /// **'Phone number'**
  String get p17Phone;

  /// No description provided for @p17AreasHelp.
  ///
  /// In en, this message translates to:
  /// **'Add the districts or talukas you serve.'**
  String get p17AreasHelp;

  /// No description provided for @p17AreaSearch.
  ///
  /// In en, this message translates to:
  /// **'Search for a town or city'**
  String get p17AreaSearch;

  /// No description provided for @p17AreaChosen.
  ///
  /// In en, this message translates to:
  /// **'District: {district}, {state}'**
  String p17AreaChosen(String district, String state);

  /// No description provided for @p17Taluka.
  ///
  /// In en, this message translates to:
  /// **'Taluka (optional)'**
  String get p17Taluka;

  /// No description provided for @p17AddArea.
  ///
  /// In en, this message translates to:
  /// **'Add area'**
  String get p17AddArea;

  /// No description provided for @p17HoursHelp.
  ///
  /// In en, this message translates to:
  /// **'Give the hours of each day (India time). A day left empty counts as not available.'**
  String get p17HoursHelp;

  /// No description provided for @p17From.
  ///
  /// In en, this message translates to:
  /// **'From'**
  String get p17From;

  /// No description provided for @p17To.
  ///
  /// In en, this message translates to:
  /// **'To'**
  String get p17To;

  /// No description provided for @p17BlockedDates.
  ///
  /// In en, this message translates to:
  /// **'Dates you are away'**
  String get p17BlockedDates;

  /// No description provided for @p17AddDate.
  ///
  /// In en, this message translates to:
  /// **'Add date'**
  String get p17AddDate;

  /// No description provided for @p17AstrologerHelp.
  ///
  /// In en, this message translates to:
  /// **'First complete the astrologer application, test and rates. Save here once you have applied.'**
  String get p17AstrologerHelp;

  /// No description provided for @p17AstrologerApply.
  ///
  /// In en, this message translates to:
  /// **'Open the astrologer application'**
  String get p17AstrologerApply;

  /// No description provided for @p17IntroOptIn.
  ///
  /// In en, this message translates to:
  /// **'Offer intro sessions to new customers'**
  String get p17IntroOptIn;

  /// No description provided for @p17IntroOptInHelp.
  ///
  /// In en, this message translates to:
  /// **'You earn nothing for intro minutes, and the platform pays nothing for them.'**
  String get p17IntroOptInHelp;

  /// No description provided for @p17InPersonFee.
  ///
  /// In en, this message translates to:
  /// **'Fee for a visit at your place (₹, optional)'**
  String get p17InPersonFee;

  /// No description provided for @p17InPersonFeeHelp.
  ///
  /// In en, this message translates to:
  /// **'Leave empty to offer no visits.'**
  String get p17InPersonFeeHelp;

  /// No description provided for @p17OfficeAddress.
  ///
  /// In en, this message translates to:
  /// **'Address for visits'**
  String get p17OfficeAddress;

  /// No description provided for @p17OfficeAddressHelp.
  ///
  /// In en, this message translates to:
  /// **'Customers see the address only after they have paid for the booking.'**
  String get p17OfficeAddressHelp;

  /// No description provided for @p17SaveInPerson.
  ///
  /// In en, this message translates to:
  /// **'Save visit details'**
  String get p17SaveInPerson;

  /// No description provided for @p17ApplicationSent.
  ///
  /// In en, this message translates to:
  /// **'We have your application. The status of each role changes here as it is checked.'**
  String get p17ApplicationSent;

  /// No description provided for @p17RoleStatus_applied.
  ///
  /// In en, this message translates to:
  /// **'Applied'**
  String get p17RoleStatus_applied;

  /// No description provided for @p17RoleStatus_test.
  ///
  /// In en, this message translates to:
  /// **'Test to be taken'**
  String get p17RoleStatus_test;

  /// No description provided for @p17RoleStatus_checks.
  ///
  /// In en, this message translates to:
  /// **'Being checked'**
  String get p17RoleStatus_checks;

  /// No description provided for @p17RoleStatus_interview.
  ///
  /// In en, this message translates to:
  /// **'Interview'**
  String get p17RoleStatus_interview;

  /// No description provided for @p17RoleStatus_approved.
  ///
  /// In en, this message translates to:
  /// **'Approved'**
  String get p17RoleStatus_approved;

  /// No description provided for @p17RoleStatus_rejected.
  ///
  /// In en, this message translates to:
  /// **'Not approved'**
  String get p17RoleStatus_rejected;

  /// No description provided for @p17RoleStatus_suspended.
  ///
  /// In en, this message translates to:
  /// **'Suspended'**
  String get p17RoleStatus_suspended;

  /// No description provided for @p17Dashboard.
  ///
  /// In en, this message translates to:
  /// **'Partner dashboard'**
  String get p17Dashboard;

  /// No description provided for @p17EditApplication.
  ///
  /// In en, this message translates to:
  /// **'Edit application and details'**
  String get p17EditApplication;

  /// No description provided for @p17CommissionTitle.
  ///
  /// In en, this message translates to:
  /// **'Commission'**
  String get p17CommissionTitle;

  /// No description provided for @p17Commission.
  ///
  /// In en, this message translates to:
  /// **'Commission'**
  String get p17Commission;

  /// No description provided for @p17Kind_session.
  ///
  /// In en, this message translates to:
  /// **'Chat and call sessions'**
  String get p17Kind_session;

  /// No description provided for @p17Kind_appointment.
  ///
  /// In en, this message translates to:
  /// **'Appointments'**
  String get p17Kind_appointment;

  /// No description provided for @p17Kind_in_person.
  ///
  /// In en, this message translates to:
  /// **'Visits in person'**
  String get p17Kind_in_person;

  /// No description provided for @p17Kind_rite.
  ///
  /// In en, this message translates to:
  /// **'Pujas and rites'**
  String get p17Kind_rite;

  /// No description provided for @p17PujaBookings.
  ///
  /// In en, this message translates to:
  /// **'Puja and visit bookings'**
  String get p17PujaBookings;

  /// No description provided for @p17Calendar.
  ///
  /// In en, this message translates to:
  /// **'Calendar'**
  String get p17Calendar;

  /// No description provided for @p17Earnings.
  ///
  /// In en, this message translates to:
  /// **'Earnings and payouts'**
  String get p17Earnings;

  /// No description provided for @p17Outstanding.
  ///
  /// In en, this message translates to:
  /// **'To be paid'**
  String get p17Outstanding;

  /// No description provided for @p17Paid.
  ///
  /// In en, this message translates to:
  /// **'Paid out'**
  String get p17Paid;

  /// No description provided for @p17Documents.
  ///
  /// In en, this message translates to:
  /// **'Documents and agreement'**
  String get p17Documents;

  /// No description provided for @p17Kyc.
  ///
  /// In en, this message translates to:
  /// **'Identity check'**
  String get p17Kyc;

  /// No description provided for @p17Kyc_none.
  ///
  /// In en, this message translates to:
  /// **'Not started'**
  String get p17Kyc_none;

  /// No description provided for @p17Kyc_pending.
  ///
  /// In en, this message translates to:
  /// **'Pending'**
  String get p17Kyc_pending;

  /// No description provided for @p17Kyc_verified.
  ///
  /// In en, this message translates to:
  /// **'Verified'**
  String get p17Kyc_verified;

  /// No description provided for @p17Nearby.
  ///
  /// In en, this message translates to:
  /// **'Astrologers and purohits in your area'**
  String get p17Nearby;

  /// No description provided for @p17NearbyTab.
  ///
  /// In en, this message translates to:
  /// **'Nearby'**
  String get p17NearbyTab;

  /// No description provided for @p17RoleFilter.
  ///
  /// In en, this message translates to:
  /// **'Role'**
  String get p17RoleFilter;

  /// No description provided for @p17Rite.
  ///
  /// In en, this message translates to:
  /// **'Rite'**
  String get p17Rite;

  /// No description provided for @p17UpTo.
  ///
  /// In en, this message translates to:
  /// **'Up to {price}'**
  String p17UpTo(String price);

  /// No description provided for @p17Day.
  ///
  /// In en, this message translates to:
  /// **'Available on'**
  String get p17Day;

  /// No description provided for @p17SortDistance.
  ///
  /// In en, this message translates to:
  /// **'Distance: nearest first'**
  String get p17SortDistance;

  /// No description provided for @p17ComingSoon.
  ///
  /// In en, this message translates to:
  /// **'Coming soon in this area. If you are a service partner, please join.'**
  String get p17ComingSoon;

  /// No description provided for @p17Km.
  ///
  /// In en, this message translates to:
  /// **'{km} km'**
  String p17Km(String km);

  /// No description provided for @p17PriceFrom.
  ///
  /// In en, this message translates to:
  /// **'From {price}'**
  String p17PriceFrom(String price);

  /// No description provided for @p17Badge_kyc.
  ///
  /// In en, this message translates to:
  /// **'Identity checked'**
  String get p17Badge_kyc;

  /// No description provided for @p17Badge_references.
  ///
  /// In en, this message translates to:
  /// **'References checked'**
  String get p17Badge_references;

  /// No description provided for @p17Badge_test.
  ///
  /// In en, this message translates to:
  /// **'Test passed'**
  String get p17Badge_test;

  /// No description provided for @p17IntroOffer.
  ///
  /// In en, this message translates to:
  /// **'Intro session: {price}, up to {minutes} minutes'**
  String p17IntroOffer(String price, String minutes);

  /// No description provided for @p17IntroLeft.
  ///
  /// In en, this message translates to:
  /// **'Intro sessions you have left: {count}'**
  String p17IntroLeft(String count);

  /// No description provided for @p17StartIntro.
  ///
  /// In en, this message translates to:
  /// **'Start an intro session'**
  String get p17StartIntro;

  /// No description provided for @p17AtTemple.
  ///
  /// In en, this message translates to:
  /// **'Temple: {name}'**
  String p17AtTemple(String name);

  /// No description provided for @p17Connect.
  ///
  /// In en, this message translates to:
  /// **'Connect and book'**
  String get p17Connect;

  /// No description provided for @p17ContactAfterBooking.
  ///
  /// In en, this message translates to:
  /// **'Phone numbers and addresses are shown only after a confirmed booking, and only what it needs.'**
  String get p17ContactAfterBooking;

  /// No description provided for @p17InPerson.
  ///
  /// In en, this message translates to:
  /// **'Book a visit in person ({price})'**
  String p17InPerson(String price);

  /// No description provided for @p17InPersonTitle.
  ///
  /// In en, this message translates to:
  /// **'Visit in person'**
  String get p17InPersonTitle;

  /// No description provided for @p17BookRite.
  ///
  /// In en, this message translates to:
  /// **'Book {name}'**
  String p17BookRite(String name);

  /// No description provided for @p17BookPuja.
  ///
  /// In en, this message translates to:
  /// **'Book a puja or rite'**
  String get p17BookPuja;

  /// No description provided for @p17MyBookings.
  ///
  /// In en, this message translates to:
  /// **'My bookings'**
  String get p17MyBookings;

  /// No description provided for @p17NoBookings.
  ///
  /// In en, this message translates to:
  /// **'No bookings yet.'**
  String get p17NoBookings;

  /// No description provided for @p17Booking.
  ///
  /// In en, this message translates to:
  /// **'Booking'**
  String get p17Booking;

  /// No description provided for @p17FamilyBrings.
  ///
  /// In en, this message translates to:
  /// **'The family provides'**
  String get p17FamilyBrings;

  /// No description provided for @p17PurohitBrings.
  ///
  /// In en, this message translates to:
  /// **'The purohit brings'**
  String get p17PurohitBrings;

  /// No description provided for @p17Mode_home.
  ///
  /// In en, this message translates to:
  /// **'At home'**
  String get p17Mode_home;

  /// No description provided for @p17Mode_temple.
  ///
  /// In en, this message translates to:
  /// **'At a temple'**
  String get p17Mode_temple;

  /// No description provided for @p17Mode_online.
  ///
  /// In en, this message translates to:
  /// **'Online sankalp'**
  String get p17Mode_online;

  /// No description provided for @p17MuhurtaPlace.
  ///
  /// In en, this message translates to:
  /// **'Place for the muhurta'**
  String get p17MuhurtaPlace;

  /// No description provided for @p17SuggestDates.
  ///
  /// In en, this message translates to:
  /// **'Suggest muhurta dates'**
  String get p17SuggestDates;

  /// No description provided for @p17ChooseDate.
  ///
  /// In en, this message translates to:
  /// **'Choose a date'**
  String get p17ChooseDate;

  /// No description provided for @p17TimeIndia.
  ///
  /// In en, this message translates to:
  /// **'Time (India time)'**
  String get p17TimeIndia;

  /// No description provided for @p17Nri.
  ///
  /// In en, this message translates to:
  /// **'I am booking from outside India'**
  String get p17Nri;

  /// No description provided for @p17PayerZone.
  ///
  /// In en, this message translates to:
  /// **'Your time zone'**
  String get p17PayerZone;

  /// No description provided for @p17FindPurohit.
  ///
  /// In en, this message translates to:
  /// **'Find a purohit'**
  String get p17FindPurohit;

  /// No description provided for @p17NoPurohit.
  ///
  /// In en, this message translates to:
  /// **'No purohit matches this date and area. Please try another date.'**
  String get p17NoPurohit;

  /// No description provided for @p17AddressLine.
  ///
  /// In en, this message translates to:
  /// **'Address'**
  String get p17AddressLine;

  /// No description provided for @p17AddressLine2.
  ///
  /// In en, this message translates to:
  /// **'Locality (optional)'**
  String get p17AddressLine2;

  /// No description provided for @p17City.
  ///
  /// In en, this message translates to:
  /// **'Town or city'**
  String get p17City;

  /// No description provided for @p17Pincode.
  ///
  /// In en, this message translates to:
  /// **'PIN code'**
  String get p17Pincode;

  /// No description provided for @p17SankalpNames.
  ///
  /// In en, this message translates to:
  /// **'Family names for the sankalp'**
  String get p17SankalpNames;

  /// No description provided for @p17Gotra.
  ///
  /// In en, this message translates to:
  /// **'Gotra'**
  String get p17Gotra;

  /// No description provided for @p17PlatformFee.
  ///
  /// In en, this message translates to:
  /// **'Platform service fee'**
  String get p17PlatformFee;

  /// No description provided for @p17FeeTax.
  ///
  /// In en, this message translates to:
  /// **'GST on the service fee'**
  String get p17FeeTax;

  /// No description provided for @p17ConsultFee.
  ///
  /// In en, this message translates to:
  /// **'Consultation fee'**
  String get p17ConsultFee;

  /// No description provided for @p17AddressAfterPay.
  ///
  /// In en, this message translates to:
  /// **'The address is shown after payment.'**
  String get p17AddressAfterPay;

  /// No description provided for @p17TermsTitle.
  ///
  /// In en, this message translates to:
  /// **'Cancellation and refunds'**
  String get p17TermsTitle;

  /// No description provided for @p17TermsAccept.
  ///
  /// In en, this message translates to:
  /// **'The purohit accepts within {hours} hours; otherwise the booking is offered to another or refunded.'**
  String p17TermsAccept(String hours);

  /// No description provided for @p17TermsFreeCancel.
  ///
  /// In en, this message translates to:
  /// **'A cancellation is refunded in full.'**
  String get p17TermsFreeCancel;

  /// No description provided for @p17TermsCancel.
  ///
  /// In en, this message translates to:
  /// **'Cancelling is free until {hours} hours before the rite; after that {percent}% is kept. If the platform cancels, it pays the same charge.'**
  String p17TermsCancel(String hours, String percent);

  /// No description provided for @p17TermsProof.
  ///
  /// In en, this message translates to:
  /// **'For online and overseas bookings a photo or video is provided within {hours} hours.'**
  String p17TermsProof(String hours);

  /// No description provided for @p17TermsRefund.
  ///
  /// In en, this message translates to:
  /// **'If the rite is not performed or the proof is missing, you are refunded in full.'**
  String get p17TermsRefund;

  /// No description provided for @p17Status_awaiting_payment.
  ///
  /// In en, this message translates to:
  /// **'Waiting for payment'**
  String get p17Status_awaiting_payment;

  /// No description provided for @p17Status_offered.
  ///
  /// In en, this message translates to:
  /// **'Waiting to be accepted'**
  String get p17Status_offered;

  /// No description provided for @p17Status_accepted.
  ///
  /// In en, this message translates to:
  /// **'Accepted'**
  String get p17Status_accepted;

  /// No description provided for @p17Status_done.
  ///
  /// In en, this message translates to:
  /// **'Marked as done'**
  String get p17Status_done;

  /// No description provided for @p17Status_completed.
  ///
  /// In en, this message translates to:
  /// **'Completed'**
  String get p17Status_completed;

  /// No description provided for @p17Status_cancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get p17Status_cancelled;

  /// No description provided for @p17Status_refunded.
  ///
  /// In en, this message translates to:
  /// **'Refunded'**
  String get p17Status_refunded;

  /// No description provided for @p17Status_disputed.
  ///
  /// In en, this message translates to:
  /// **'Under review'**
  String get p17Status_disputed;

  /// No description provided for @p17FamilyTime.
  ///
  /// In en, this message translates to:
  /// **'Family\'s time'**
  String get p17FamilyTime;

  /// No description provided for @p17PayerTime.
  ///
  /// In en, this message translates to:
  /// **'Your time'**
  String get p17PayerTime;

  /// No description provided for @p17When.
  ///
  /// In en, this message translates to:
  /// **'When'**
  String get p17When;

  /// No description provided for @p17Place.
  ///
  /// In en, this message translates to:
  /// **'Place'**
  String get p17Place;

  /// No description provided for @p17YourShare.
  ///
  /// In en, this message translates to:
  /// **'Your share'**
  String get p17YourShare;

  /// No description provided for @p17AcceptBy.
  ///
  /// In en, this message translates to:
  /// **'Accept by'**
  String get p17AcceptBy;

  /// No description provided for @p17Contact.
  ///
  /// In en, this message translates to:
  /// **'Contact'**
  String get p17Contact;

  /// No description provided for @p17Proof.
  ///
  /// In en, this message translates to:
  /// **'Proof of completion'**
  String get p17Proof;

  /// No description provided for @p17ProofDue.
  ///
  /// In en, this message translates to:
  /// **'The proof is due by {time}.'**
  String p17ProofDue(String time);

  /// No description provided for @p17ViewProof.
  ///
  /// In en, this message translates to:
  /// **'View proof'**
  String get p17ViewProof;

  /// No description provided for @p17Video.
  ///
  /// In en, this message translates to:
  /// **'A video has been uploaded.'**
  String get p17Video;

  /// No description provided for @p17UploadProof.
  ///
  /// In en, this message translates to:
  /// **'Upload a photo or video'**
  String get p17UploadProof;

  /// No description provided for @p17MarkDone.
  ///
  /// In en, this message translates to:
  /// **'Mark as done'**
  String get p17MarkDone;

  /// No description provided for @p17ConfirmAsk.
  ///
  /// In en, this message translates to:
  /// **'Was the rite performed?'**
  String get p17ConfirmAsk;

  /// No description provided for @p17ConfirmYes.
  ///
  /// In en, this message translates to:
  /// **'Yes, it was'**
  String get p17ConfirmYes;

  /// No description provided for @p17ConfirmNo.
  ///
  /// In en, this message translates to:
  /// **'No, there is a problem'**
  String get p17ConfirmNo;

  /// No description provided for @p17CancelBooking.
  ///
  /// In en, this message translates to:
  /// **'Cancel booking'**
  String get p17CancelBooking;

  /// No description provided for @p17CancelAsk.
  ///
  /// In en, this message translates to:
  /// **'Cancel this booking?'**
  String get p17CancelAsk;

  /// No description provided for @p17CancelRefund.
  ///
  /// In en, this message translates to:
  /// **'You would get back {amount}.'**
  String p17CancelRefund(String amount);

  /// No description provided for @p17Rate.
  ///
  /// In en, this message translates to:
  /// **'Rate the booking'**
  String get p17Rate;

  /// No description provided for @p17SendRating.
  ///
  /// In en, this message translates to:
  /// **'Send rating'**
  String get p17SendRating;

  /// No description provided for @p17Ancestors.
  ///
  /// In en, this message translates to:
  /// **'Ancestors\' tithi'**
  String get p17Ancestors;

  /// No description provided for @p17AncestorsHelp.
  ///
  /// In en, this message translates to:
  /// **'Add family members who have passed away. You are reminded 7 days and 1 day before the shraddha tithi.'**
  String get p17AncestorsHelp;

  /// No description provided for @p17AddAncestor.
  ///
  /// In en, this message translates to:
  /// **'Add an ancestor'**
  String get p17AddAncestor;

  /// No description provided for @p17RemoveAncestor.
  ///
  /// In en, this message translates to:
  /// **'Remove this entry?'**
  String get p17RemoveAncestor;

  /// No description provided for @p17Relation.
  ///
  /// In en, this message translates to:
  /// **'Relation'**
  String get p17Relation;

  /// No description provided for @p17ObservingCity.
  ///
  /// In en, this message translates to:
  /// **'City where it is observed'**
  String get p17ObservingCity;

  /// No description provided for @p17MonthSystem.
  ///
  /// In en, this message translates to:
  /// **'Month system'**
  String get p17MonthSystem;

  /// No description provided for @p17Amanta.
  ///
  /// In en, this message translates to:
  /// **'Amanta'**
  String get p17Amanta;

  /// No description provided for @p17Purnimanta.
  ///
  /// In en, this message translates to:
  /// **'Purnimanta'**
  String get p17Purnimanta;

  /// No description provided for @p17KnowDeath.
  ///
  /// In en, this message translates to:
  /// **'I know the date of death'**
  String get p17KnowDeath;

  /// No description provided for @p17KnowTithi.
  ///
  /// In en, this message translates to:
  /// **'I know the tithi'**
  String get p17KnowTithi;

  /// No description provided for @p17KnowNothing.
  ///
  /// In en, this message translates to:
  /// **'I do not know the tithi'**
  String get p17KnowNothing;

  /// No description provided for @p17DeathDate.
  ///
  /// In en, this message translates to:
  /// **'Date of death'**
  String get p17DeathDate;

  /// No description provided for @p17DeathTime.
  ///
  /// In en, this message translates to:
  /// **'Time of death (optional)'**
  String get p17DeathTime;

  /// No description provided for @p17DeathPlace.
  ///
  /// In en, this message translates to:
  /// **'Place of death'**
  String get p17DeathPlace;

  /// No description provided for @p17PakshaLabel.
  ///
  /// In en, this message translates to:
  /// **'Paksha'**
  String get p17PakshaLabel;

  /// No description provided for @p17TithiLabel.
  ///
  /// In en, this message translates to:
  /// **'Tithi'**
  String get p17TithiLabel;

  /// No description provided for @p17MonthLabel.
  ///
  /// In en, this message translates to:
  /// **'Lunar month'**
  String get p17MonthLabel;

  /// No description provided for @p17Paksha_shukla.
  ///
  /// In en, this message translates to:
  /// **'Shukla paksha'**
  String get p17Paksha_shukla;

  /// No description provided for @p17Paksha_krishna.
  ///
  /// In en, this message translates to:
  /// **'Krishna paksha'**
  String get p17Paksha_krishna;

  /// No description provided for @p17Purnima.
  ///
  /// In en, this message translates to:
  /// **'Purnima'**
  String get p17Purnima;

  /// No description provided for @p17Amavasya.
  ///
  /// In en, this message translates to:
  /// **'Amavasya'**
  String get p17Amavasya;

  /// No description provided for @p17Tithi_1.
  ///
  /// In en, this message translates to:
  /// **'Pratipada'**
  String get p17Tithi_1;

  /// No description provided for @p17Tithi_2.
  ///
  /// In en, this message translates to:
  /// **'Dwitiya'**
  String get p17Tithi_2;

  /// No description provided for @p17Tithi_3.
  ///
  /// In en, this message translates to:
  /// **'Tritiya'**
  String get p17Tithi_3;

  /// No description provided for @p17Tithi_4.
  ///
  /// In en, this message translates to:
  /// **'Chaturthi'**
  String get p17Tithi_4;

  /// No description provided for @p17Tithi_5.
  ///
  /// In en, this message translates to:
  /// **'Panchami'**
  String get p17Tithi_5;

  /// No description provided for @p17Tithi_6.
  ///
  /// In en, this message translates to:
  /// **'Shashthi'**
  String get p17Tithi_6;

  /// No description provided for @p17Tithi_7.
  ///
  /// In en, this message translates to:
  /// **'Saptami'**
  String get p17Tithi_7;

  /// No description provided for @p17Tithi_8.
  ///
  /// In en, this message translates to:
  /// **'Ashtami'**
  String get p17Tithi_8;

  /// No description provided for @p17Tithi_9.
  ///
  /// In en, this message translates to:
  /// **'Navami'**
  String get p17Tithi_9;

  /// No description provided for @p17Tithi_10.
  ///
  /// In en, this message translates to:
  /// **'Dashami'**
  String get p17Tithi_10;

  /// No description provided for @p17Tithi_11.
  ///
  /// In en, this message translates to:
  /// **'Ekadashi'**
  String get p17Tithi_11;

  /// No description provided for @p17Tithi_12.
  ///
  /// In en, this message translates to:
  /// **'Dwadashi'**
  String get p17Tithi_12;

  /// No description provided for @p17Tithi_13.
  ///
  /// In en, this message translates to:
  /// **'Trayodashi'**
  String get p17Tithi_13;

  /// No description provided for @p17Tithi_14.
  ///
  /// In en, this message translates to:
  /// **'Chaturdashi'**
  String get p17Tithi_14;

  /// No description provided for @p17LunarMonth_chaitra.
  ///
  /// In en, this message translates to:
  /// **'Chaitra'**
  String get p17LunarMonth_chaitra;

  /// No description provided for @p17LunarMonth_vaishakha.
  ///
  /// In en, this message translates to:
  /// **'Vaishakha'**
  String get p17LunarMonth_vaishakha;

  /// No description provided for @p17LunarMonth_jyeshtha.
  ///
  /// In en, this message translates to:
  /// **'Jyeshtha'**
  String get p17LunarMonth_jyeshtha;

  /// No description provided for @p17LunarMonth_ashadha.
  ///
  /// In en, this message translates to:
  /// **'Ashadha'**
  String get p17LunarMonth_ashadha;

  /// No description provided for @p17LunarMonth_shravana.
  ///
  /// In en, this message translates to:
  /// **'Shravana'**
  String get p17LunarMonth_shravana;

  /// No description provided for @p17LunarMonth_bhadrapada.
  ///
  /// In en, this message translates to:
  /// **'Bhadrapada'**
  String get p17LunarMonth_bhadrapada;

  /// No description provided for @p17LunarMonth_ashwina.
  ///
  /// In en, this message translates to:
  /// **'Ashwin'**
  String get p17LunarMonth_ashwina;

  /// No description provided for @p17LunarMonth_kartika.
  ///
  /// In en, this message translates to:
  /// **'Kartika'**
  String get p17LunarMonth_kartika;

  /// No description provided for @p17LunarMonth_margashirsha.
  ///
  /// In en, this message translates to:
  /// **'Margashirsha'**
  String get p17LunarMonth_margashirsha;

  /// No description provided for @p17LunarMonth_pausha.
  ///
  /// In en, this message translates to:
  /// **'Pausha'**
  String get p17LunarMonth_pausha;

  /// No description provided for @p17LunarMonth_magha.
  ///
  /// In en, this message translates to:
  /// **'Magha'**
  String get p17LunarMonth_magha;

  /// No description provided for @p17LunarMonth_phalguna.
  ///
  /// In en, this message translates to:
  /// **'Phalguna'**
  String get p17LunarMonth_phalguna;

  /// No description provided for @p17Remind.
  ///
  /// In en, this message translates to:
  /// **'Send reminders'**
  String get p17Remind;

  /// No description provided for @p17Observed.
  ///
  /// In en, this message translates to:
  /// **'Shraddha tithi: {month} month, {tithi}, {paksha}'**
  String p17Observed(String month, String tithi, String paksha);

  /// No description provided for @p17TithiUnknown.
  ///
  /// In en, this message translates to:
  /// **'When the tithi is not known, shraddha can be done on Sarva Pitru Amavasya.'**
  String get p17TithiUnknown;

  /// No description provided for @p17NextShraddha.
  ///
  /// In en, this message translates to:
  /// **'Next shraddha'**
  String get p17NextShraddha;

  /// No description provided for @p17PitruPaksha.
  ///
  /// In en, this message translates to:
  /// **'Pitru Paksha day'**
  String get p17PitruPaksha;

  /// No description provided for @p17SarvaPitru.
  ///
  /// In en, this message translates to:
  /// **'Sarva Pitru Amavasya'**
  String get p17SarvaPitru;

  /// No description provided for @p17Candidates.
  ///
  /// In en, this message translates to:
  /// **'Possible days: {dates}'**
  String p17Candidates(String dates);

  /// No description provided for @p17BookShraddha.
  ///
  /// In en, this message translates to:
  /// **'Book a purohit for shraddha'**
  String get p17BookShraddha;

  /// No description provided for @p17Board.
  ///
  /// In en, this message translates to:
  /// **'Family board'**
  String get p17Board;

  /// No description provided for @p17NoMembers.
  ///
  /// In en, this message translates to:
  /// **'Add your family members\' profiles to see the board.'**
  String get p17NoMembers;

  /// No description provided for @p17ConsentNeeded.
  ///
  /// In en, this message translates to:
  /// **'Details appear here once this member has given their own consent.'**
  String get p17ConsentNeeded;

  /// No description provided for @p17Saturn.
  ///
  /// In en, this message translates to:
  /// **'Saturn'**
  String get p17Saturn;

  /// No description provided for @p17NextChange.
  ///
  /// In en, this message translates to:
  /// **'Next change'**
  String get p17NextChange;

  /// No description provided for @p17NextVrat.
  ///
  /// In en, this message translates to:
  /// **'Next vrat'**
  String get p17NextVrat;

  /// No description provided for @p17NextBirthday.
  ///
  /// In en, this message translates to:
  /// **'Next tithi birthday'**
  String get p17NextBirthday;

  /// No description provided for @p17FullReport.
  ///
  /// In en, this message translates to:
  /// **'Open the full report'**
  String get p17FullReport;

  /// No description provided for @p17MemberSettings.
  ///
  /// In en, this message translates to:
  /// **'Choose vrats, festivals and city'**
  String get p17MemberSettings;

  /// No description provided for @p17Vrats.
  ///
  /// In en, this message translates to:
  /// **'Vrats'**
  String get p17Vrats;

  /// No description provided for @p17ShowTithiBirthday.
  ///
  /// In en, this message translates to:
  /// **'Show the tithi birthday'**
  String get p17ShowTithiBirthday;

  /// No description provided for @p17Names.
  ///
  /// In en, this message translates to:
  /// **'Baby names by nakshatra'**
  String get p17Names;

  /// No description provided for @p17BabyProfile.
  ///
  /// In en, this message translates to:
  /// **'Baby\'s profile'**
  String get p17BabyProfile;

  /// No description provided for @p17AllNames.
  ///
  /// In en, this message translates to:
  /// **'All names'**
  String get p17AllNames;

  /// No description provided for @p17Boy.
  ///
  /// In en, this message translates to:
  /// **'Boy'**
  String get p17Boy;

  /// No description provided for @p17Girl.
  ///
  /// In en, this message translates to:
  /// **'Girl'**
  String get p17Girl;

  /// No description provided for @p17Unisex.
  ///
  /// In en, this message translates to:
  /// **'Either'**
  String get p17Unisex;

  /// No description provided for @p17Syllable.
  ///
  /// In en, this message translates to:
  /// **'Starting syllable'**
  String get p17Syllable;

  /// No description provided for @p17Syllables.
  ///
  /// In en, this message translates to:
  /// **'Traditional syllables'**
  String get p17Syllables;

  /// No description provided for @p17SearchMeaning.
  ///
  /// In en, this message translates to:
  /// **'Search name or meaning'**
  String get p17SearchMeaning;

  /// No description provided for @p17NakshatraLine.
  ///
  /// In en, this message translates to:
  /// **'Birth nakshatra: {name}, pada {pada}'**
  String p17NakshatraLine(String name, String pada);

  /// No description provided for @p17Source.
  ///
  /// In en, this message translates to:
  /// **'Source'**
  String get p17Source;

  /// No description provided for @p17BookNaming.
  ///
  /// In en, this message translates to:
  /// **'Book a purohit for the naming ceremony'**
  String get p17BookNaming;

  /// No description provided for @p17SaveShortlist.
  ///
  /// In en, this message translates to:
  /// **'Save shortlist'**
  String get p17SaveShortlist;

  /// No description provided for @p17ShareShortlist.
  ///
  /// In en, this message translates to:
  /// **'Share with family by link'**
  String get p17ShareShortlist;

  /// No description provided for @p17CopyLink.
  ///
  /// In en, this message translates to:
  /// **'Copy link'**
  String get p17CopyLink;

  /// No description provided for @p17Shared.
  ///
  /// In en, this message translates to:
  /// **'Shared by link'**
  String get p17Shared;

  /// No description provided for @p17Held.
  ///
  /// In en, this message translates to:
  /// **'Held for review'**
  String get p17Held;

  /// No description provided for @p17TeleManas.
  ///
  /// In en, this message translates to:
  /// **'Call Tele-MANAS {number}'**
  String p17TeleManas(String number);

  /// No description provided for @p17Emergency.
  ///
  /// In en, this message translates to:
  /// **'Call emergency {number}'**
  String p17Emergency(String number);

  /// No description provided for @p17SecondOpinion.
  ///
  /// In en, this message translates to:
  /// **'Second opinion'**
  String get p17SecondOpinion;

  /// No description provided for @p17SecondOpinionHelp.
  ///
  /// In en, this message translates to:
  /// **'Write a claim someone else made. Each factor is checked against your chart.'**
  String get p17SecondOpinionHelp;

  /// No description provided for @p17Claim.
  ///
  /// In en, this message translates to:
  /// **'What were you told?'**
  String get p17Claim;

  /// No description provided for @p17Check.
  ///
  /// In en, this message translates to:
  /// **'Check against the chart'**
  String get p17Check;

  /// No description provided for @p17Claim_present.
  ///
  /// In en, this message translates to:
  /// **'Present'**
  String get p17Claim_present;

  /// No description provided for @p17Claim_not_present.
  ///
  /// In en, this message translates to:
  /// **'Not present'**
  String get p17Claim_not_present;

  /// No description provided for @p17Claim_depends.
  ///
  /// In en, this message translates to:
  /// **'Depends on the method'**
  String get p17Claim_depends;

  /// No description provided for @p17Claim_not_checked.
  ///
  /// In en, this message translates to:
  /// **'Not checked'**
  String get p17Claim_not_checked;

  /// No description provided for @p17Strength_strong.
  ///
  /// In en, this message translates to:
  /// **'Strong'**
  String get p17Strength_strong;

  /// No description provided for @p17Strength_moderate.
  ///
  /// In en, this message translates to:
  /// **'Moderate'**
  String get p17Strength_moderate;

  /// No description provided for @p17Strength_weak.
  ///
  /// In en, this message translates to:
  /// **'Weak'**
  String get p17Strength_weak;

  /// No description provided for @p17AskReview.
  ///
  /// In en, this message translates to:
  /// **'Ask an astrologer to review ({price})'**
  String p17AskReview(String price);

  /// No description provided for @p17ReviewAsked.
  ///
  /// In en, this message translates to:
  /// **'A review has been asked for.'**
  String get p17ReviewAsked;

  /// No description provided for @p17ReviewDone.
  ///
  /// In en, this message translates to:
  /// **'The astrologer\'s review is done.'**
  String get p17ReviewDone;

  /// No description provided for @p17Diary.
  ///
  /// In en, this message translates to:
  /// **'Prediction diary'**
  String get p17Diary;

  /// No description provided for @p17DiaryHelp.
  ///
  /// In en, this message translates to:
  /// **'This diary is private. When a prediction\'s window ends you are asked what happened.'**
  String get p17DiaryHelp;

  /// No description provided for @p17AddPrediction.
  ///
  /// In en, this message translates to:
  /// **'Add a prediction'**
  String get p17AddPrediction;

  /// No description provided for @p17SourceLabel.
  ///
  /// In en, this message translates to:
  /// **'Who said it?'**
  String get p17SourceLabel;

  /// No description provided for @p17Source_app.
  ///
  /// In en, this message translates to:
  /// **'This app'**
  String get p17Source_app;

  /// No description provided for @p17Source_other.
  ///
  /// In en, this message translates to:
  /// **'Another astrologer'**
  String get p17Source_other;

  /// No description provided for @p17Source_self.
  ///
  /// In en, this message translates to:
  /// **'Myself'**
  String get p17Source_self;

  /// No description provided for @p17TopicLabel.
  ///
  /// In en, this message translates to:
  /// **'Topic'**
  String get p17TopicLabel;

  /// No description provided for @p17Topic_career.
  ///
  /// In en, this message translates to:
  /// **'Career'**
  String get p17Topic_career;

  /// No description provided for @p17Topic_business.
  ///
  /// In en, this message translates to:
  /// **'Business'**
  String get p17Topic_business;

  /// No description provided for @p17Topic_money.
  ///
  /// In en, this message translates to:
  /// **'Money'**
  String get p17Topic_money;

  /// No description provided for @p17Topic_family.
  ///
  /// In en, this message translates to:
  /// **'Family'**
  String get p17Topic_family;

  /// No description provided for @p17Topic_health_routine.
  ///
  /// In en, this message translates to:
  /// **'Health routine'**
  String get p17Topic_health_routine;

  /// No description provided for @p17Topic_education.
  ///
  /// In en, this message translates to:
  /// **'Education'**
  String get p17Topic_education;

  /// No description provided for @p17Topic_property.
  ///
  /// In en, this message translates to:
  /// **'Property'**
  String get p17Topic_property;

  /// No description provided for @p17Topic_other.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get p17Topic_other;

  /// No description provided for @p17PredictionText.
  ///
  /// In en, this message translates to:
  /// **'What was said?'**
  String get p17PredictionText;

  /// No description provided for @p17Window.
  ///
  /// In en, this message translates to:
  /// **'When should it happen?'**
  String get p17Window;

  /// No description provided for @p17AggregateOptIn.
  ///
  /// In en, this message translates to:
  /// **'Let this entry count, without my name, in overall figures'**
  String get p17AggregateOptIn;

  /// No description provided for @p17AppRecord.
  ///
  /// In en, this message translates to:
  /// **'How this app\'s guidance worked for you'**
  String get p17AppRecord;

  /// No description provided for @p17AppRecordLine.
  ///
  /// In en, this message translates to:
  /// **'Yes: {yes}, partly: {partly}, no: {no}, open: {open}'**
  String p17AppRecordLine(String yes, String partly, String no, String open);

  /// No description provided for @p17DidItHappen.
  ///
  /// In en, this message translates to:
  /// **'Did it happen?'**
  String get p17DidItHappen;

  /// No description provided for @p17Outcome_yes.
  ///
  /// In en, this message translates to:
  /// **'Yes'**
  String get p17Outcome_yes;

  /// No description provided for @p17Outcome_partly.
  ///
  /// In en, this message translates to:
  /// **'Partly'**
  String get p17Outcome_partly;

  /// No description provided for @p17Outcome_no.
  ///
  /// In en, this message translates to:
  /// **'No'**
  String get p17Outcome_no;

  /// No description provided for @p17NoteShraddha.
  ///
  /// In en, this message translates to:
  /// **'The shraddha tithi is on {date}.'**
  String p17NoteShraddha(String date);

  /// No description provided for @p17NoteSarvaPitru.
  ///
  /// In en, this message translates to:
  /// **'Sarva Pitru Amavasya is on {date}.'**
  String p17NoteSarvaPitru(String date);

  /// No description provided for @p17NoteFamily.
  ///
  /// In en, this message translates to:
  /// **'A family date falls on {date}.'**
  String p17NoteFamily(String date);

  /// No description provided for @p17NotePrediction.
  ///
  /// In en, this message translates to:
  /// **'A prediction\'s window has ended. Record what happened.'**
  String get p17NotePrediction;

  /// No description provided for @p17SessionCredit.
  ///
  /// In en, this message translates to:
  /// **'Money for live sessions with a person'**
  String get p17SessionCredit;

  /// No description provided for @p17SessionCreditHelp.
  ///
  /// In en, this message translates to:
  /// **'This money can only pay for live chat, voice or video with an astrologer, never for reports, subscriptions or AI.'**
  String get p17SessionCreditHelp;

  /// No description provided for @badContent.
  ///
  /// In en, this message translates to:
  /// **'Please check what you entered.'**
  String get badContent;

  /// No description provided for @careFirst.
  ///
  /// In en, this message translates to:
  /// **'We will not check this astrologically just now. Please talk to someone you trust, or call Tele-MANAS on 14416.'**
  String get careFirst;

  /// No description provided for @consentNeeded.
  ///
  /// In en, this message translates to:
  /// **'This member\'s consent is needed first.'**
  String get consentNeeded;

  /// No description provided for @notAvailable.
  ///
  /// In en, this message translates to:
  /// **'This is not available just now.'**
  String get notAvailable;

  /// No description provided for @tooMany.
  ///
  /// In en, this message translates to:
  /// **'No more can be added. Please remove one first.'**
  String get tooMany;

  /// No description provided for @endedBy_introEnded.
  ///
  /// In en, this message translates to:
  /// **'Ended because the intro session time was over.'**
  String get endedBy_introEnded;

  /// No description provided for @p17Counsellor.
  ///
  /// In en, this message translates to:
  /// **'Talk to a counsellor'**
  String get p17Counsellor;

  /// No description provided for @p17AnswerNote.
  ///
  /// In en, this message translates to:
  /// **'Note (optional)'**
  String get p17AnswerNote;

  /// No description provided for @p17Dasha_maha.
  ///
  /// In en, this message translates to:
  /// **'Mahadasha: {planet}'**
  String p17Dasha_maha(String planet);

  /// No description provided for @p17Dasha_antar.
  ///
  /// In en, this message translates to:
  /// **'Antardasha: {planet}'**
  String p17Dasha_antar(String planet);

  /// No description provided for @p17Dasha_pratyantar.
  ///
  /// In en, this message translates to:
  /// **'Pratyantar dasha: {planet}'**
  String p17Dasha_pratyantar(String planet);

  /// No description provided for @p17Demand.
  ///
  /// In en, this message translates to:
  /// **'Coming muhurta days'**
  String get p17Demand;

  /// No description provided for @p17DemandLine.
  ///
  /// In en, this message translates to:
  /// **'Bookings in your districts: {count}'**
  String p17DemandLine(String count);

  /// No description provided for @p17SaveVideo.
  ///
  /// In en, this message translates to:
  /// **'Save the video'**
  String get p17SaveVideo;

  /// No description provided for @p17TermsAcceptAstrologer.
  ///
  /// In en, this message translates to:
  /// **'The astrologer accepts within {hours} hours; otherwise you are refunded.'**
  String p17TermsAcceptAstrologer(String hours);

  /// No description provided for @bookingInPerson.
  ///
  /// In en, this message translates to:
  /// **'In-person consultation'**
  String get bookingInPerson;

  /// No description provided for @serviceBooking.
  ///
  /// In en, this message translates to:
  /// **'Service booking'**
  String get serviceBooking;

  /// No description provided for @sessionCredit.
  ///
  /// In en, this message translates to:
  /// **'Credit for one-to-one sessions with an astrologer'**
  String get sessionCredit;

  /// No description provided for @partnerNotAvailable.
  ///
  /// In en, this message translates to:
  /// **'This service partner is not available at that time. Choose another time or another partner.'**
  String get partnerNotAvailable;

  /// No description provided for @modeNotOffered.
  ///
  /// In en, this message translates to:
  /// **'This rite is not offered in that way.'**
  String get modeNotOffered;

  /// No description provided for @bookingState.
  ///
  /// In en, this message translates to:
  /// **'This cannot be done in the booking\'s present state.'**
  String get bookingState;

  /// No description provided for @proofNeeded.
  ///
  /// In en, this message translates to:
  /// **'The photo or video of the rite has not arrived yet.'**
  String get proofNeeded;

  /// No description provided for @proofBadFile.
  ///
  /// In en, this message translates to:
  /// **'This file cannot be accepted. Send a JPG, PNG or MP4 file.'**
  String get proofBadFile;

  /// No description provided for @cancelInBookings.
  ///
  /// In en, this message translates to:
  /// **'Cancel this from your bookings page.'**
  String get cancelInBookings;

  /// No description provided for @bookingOpen.
  ///
  /// In en, this message translates to:
  /// **'Complete or cancel your open bookings before deleting the account.'**
  String get bookingOpen;

  /// No description provided for @partnerMoneyOwed.
  ///
  /// In en, this message translates to:
  /// **'There is money still owed to you. The account can be deleted after it is paid.'**
  String get partnerMoneyOwed;

  /// No description provided for @introNotOffered.
  ///
  /// In en, this message translates to:
  /// **'This astrologer does not offer an introductory session.'**
  String get introNotOffered;

  /// No description provided for @introUsed.
  ///
  /// In en, this message translates to:
  /// **'You have already used your introductory session.'**
  String get introUsed;

  /// No description provided for @notPartner.
  ///
  /// In en, this message translates to:
  /// **'You have not registered as a service partner yet.'**
  String get notPartner;

  /// No description provided for @astrologerApplicationNeeded.
  ///
  /// In en, this message translates to:
  /// **'Please fill in the astrologer application first.'**
  String get astrologerApplicationNeeded;

  /// No description provided for @badRite.
  ///
  /// In en, this message translates to:
  /// **'This rite cannot be chosen at present.'**
  String get badRite;

  /// No description provided for @badTemple.
  ///
  /// In en, this message translates to:
  /// **'Only a temple whose authorisation has been verified can be chosen.'**
  String get badTemple;

  /// No description provided for @badArea.
  ///
  /// In en, this message translates to:
  /// **'Please choose a district and state from the list.'**
  String get badArea;

  /// No description provided for @badTradition.
  ///
  /// In en, this message translates to:
  /// **'Please choose a tradition from the list.'**
  String get badTradition;

  /// No description provided for @badReferralCode.
  ///
  /// In en, this message translates to:
  /// **'This referral code was not found.'**
  String get badReferralCode;

  /// No description provided for @tooManyReferences.
  ///
  /// In en, this message translates to:
  /// **'No more references can be added.'**
  String get tooManyReferences;

  /// No description provided for @officeAddressNeeded.
  ///
  /// In en, this message translates to:
  /// **'Please enter your office address for in-person consultations.'**
  String get officeAddressNeeded;

  /// No description provided for @partnerStatus.
  ///
  /// In en, this message translates to:
  /// **'The status of your service partner application has changed.'**
  String get partnerStatus;

  /// No description provided for @web_join.
  ///
  /// In en, this message translates to:
  /// **'Join as a service partner'**
  String get web_join;

  /// No description provided for @web_joinIntro.
  ///
  /// In en, this message translates to:
  /// **'Register as an astrologer, a purohit or both. You can apply from any district in India, and one person can take both roles.'**
  String get web_joinIntro;

  /// No description provided for @web_joinWho.
  ///
  /// In en, this message translates to:
  /// **'Who can join'**
  String get web_joinWho;

  /// No description provided for @web_roleAstrologer.
  ///
  /// In en, this message translates to:
  /// **'Astrologer'**
  String get web_roleAstrologer;

  /// No description provided for @web_rolePurohit.
  ///
  /// In en, this message translates to:
  /// **'Purohit'**
  String get web_rolePurohit;

  /// No description provided for @web_joinWhoAstrologer.
  ///
  /// In en, this message translates to:
  /// **'People who read a kundli and give guidance by chat, call or in person.'**
  String get web_joinWhoAstrologer;

  /// No description provided for @web_joinWhoPurohit.
  ///
  /// In en, this message translates to:
  /// **'People who perform religious rites at homes, at temples or through an online sankalp.'**
  String get web_joinWhoPurohit;

  /// No description provided for @web_joinBenefits.
  ///
  /// In en, this message translates to:
  /// **'What you get'**
  String get web_joinBenefits;

  /// No description provided for @web_benefitCustomers.
  ///
  /// In en, this message translates to:
  /// **'Customers in your area reach you through the app.'**
  String get web_benefitCustomers;

  /// No description provided for @web_benefitPayout.
  ///
  /// In en, this message translates to:
  /// **'Your earnings are paid to your bank account every week.'**
  String get web_benefitPayout;

  /// No description provided for @web_benefitFixedRates.
  ///
  /// In en, this message translates to:
  /// **'Rates are published in advance, and you set yours within the stated limits.'**
  String get web_benefitFixedRates;

  /// No description provided for @web_benefitNoPressure.
  ///
  /// In en, this message translates to:
  /// **'There is no pressure to sell remedies, gems or pujas.'**
  String get web_benefitNoPressure;

  /// No description provided for @web_joinCommission.
  ///
  /// In en, this message translates to:
  /// **'Platform commission'**
  String get web_joinCommission;

  /// No description provided for @web_commissionSession.
  ///
  /// In en, this message translates to:
  /// **'Chat and calls'**
  String get web_commissionSession;

  /// No description provided for @web_commissionAppointment.
  ///
  /// In en, this message translates to:
  /// **'Appointments'**
  String get web_commissionAppointment;

  /// No description provided for @web_commissionInPerson.
  ///
  /// In en, this message translates to:
  /// **'In-person consultation'**
  String get web_commissionInPerson;

  /// No description provided for @web_commissionRite.
  ///
  /// In en, this message translates to:
  /// **'Rites (on the dakshina)'**
  String get web_commissionRite;

  /// No description provided for @web_joinSteps.
  ///
  /// In en, this message translates to:
  /// **'Steps'**
  String get web_joinSteps;

  /// No description provided for @web_stepIdentity.
  ///
  /// In en, this message translates to:
  /// **'Once for every role: profile, languages, bank or UPI, PAN and the agreement.'**
  String get web_stepIdentity;

  /// No description provided for @web_stepTest.
  ///
  /// In en, this message translates to:
  /// **'A skills test on three charts.'**
  String get web_stepTest;

  /// No description provided for @web_stepInterview.
  ///
  /// In en, this message translates to:
  /// **'A short interview, then approval.'**
  String get web_stepInterview;

  /// No description provided for @web_stepRites.
  ///
  /// In en, this message translates to:
  /// **'Enter the rites you perform, your dakshina, your area and your hours.'**
  String get web_stepRites;

  /// No description provided for @web_stepReferences.
  ///
  /// In en, this message translates to:
  /// **'Give two references; our staff telephone them.'**
  String get web_stepReferences;

  /// No description provided for @web_joinChecks.
  ///
  /// In en, this message translates to:
  /// **'What we check'**
  String get web_joinChecks;

  /// No description provided for @web_checkKyc.
  ///
  /// In en, this message translates to:
  /// **'Identity and bank details (KYC).'**
  String get web_checkKyc;

  /// No description provided for @web_checkReferences.
  ///
  /// In en, this message translates to:
  /// **'References of purohits.'**
  String get web_checkReferences;

  /// No description provided for @web_checkTest.
  ///
  /// In en, this message translates to:
  /// **'The skills test and interview of astrologers.'**
  String get web_checkTest;

  /// No description provided for @web_checkTemple.
  ///
  /// In en, this message translates to:
  /// **'The trust\'s written authorisation before a temple\'s name is shown.'**
  String get web_checkTemple;

  /// No description provided for @web_joinAgreement.
  ///
  /// In en, this message translates to:
  /// **'Agreement in brief'**
  String get web_joinAgreement;

  /// No description provided for @web_joinAgreementText.
  ///
  /// In en, this message translates to:
  /// **'Service is given through the app. A customer\'s phone number and address are shared only after a booking is confirmed, and only what the visit needs. Frightening customers, promising results or asking for money outside the app is not allowed.'**
  String get web_joinAgreementText;

  /// No description provided for @web_joinFaq.
  ///
  /// In en, this message translates to:
  /// **'Questions often asked'**
  String get web_joinFaq;

  /// No description provided for @web_faqBothQ.
  ///
  /// In en, this message translates to:
  /// **'Can I be both an astrologer and a purohit?'**
  String get web_faqBothQ;

  /// No description provided for @web_faqBothA.
  ///
  /// In en, this message translates to:
  /// **'Yes. The identity check is done once, and each role is approved separately.'**
  String get web_faqBothA;

  /// No description provided for @web_faqResumeQ.
  ///
  /// In en, this message translates to:
  /// **'What if I stop halfway?'**
  String get web_faqResumeQ;

  /// No description provided for @web_faqResumeA.
  ///
  /// In en, this message translates to:
  /// **'What you have filled in is saved, and you can continue from there later.'**
  String get web_faqResumeA;

  /// No description provided for @web_joinApply.
  ///
  /// In en, this message translates to:
  /// **'Apply in the app: choose “Join as a service partner” in the menu.'**
  String get web_joinApply;

  /// No description provided for @web_districtAstrologers.
  ///
  /// In en, this message translates to:
  /// **'Astrologers in {district} district'**
  String web_districtAstrologers(String district);

  /// No description provided for @web_districtPurohits.
  ///
  /// In en, this message translates to:
  /// **'Purohits in {district} district'**
  String web_districtPurohits(String district);

  /// No description provided for @web_nearby.
  ///
  /// In en, this message translates to:
  /// **'Astrologers and purohits in your area'**
  String get web_nearby;

  /// No description provided for @web_nearbyIntro.
  ///
  /// In en, this message translates to:
  /// **'Choose a district. Only checked partners who agreed to a public listing appear here; no phone number or address is shown.'**
  String get web_nearbyIntro;

  /// No description provided for @web_nearbyNone.
  ///
  /// In en, this message translates to:
  /// **'Nobody yet.'**
  String get web_nearbyNone;

  /// No description provided for @web_comingSoon.
  ///
  /// In en, this message translates to:
  /// **'This service is coming soon to this district.'**
  String get web_comingSoon;

  /// No description provided for @web_badgeKyc.
  ///
  /// In en, this message translates to:
  /// **'Identity checked'**
  String get web_badgeKyc;

  /// No description provided for @web_badgeReferences.
  ///
  /// In en, this message translates to:
  /// **'References checked'**
  String get web_badgeReferences;

  /// No description provided for @web_badgeTest.
  ///
  /// In en, this message translates to:
  /// **'Test passed'**
  String get web_badgeTest;

  /// No description provided for @web_aiLabel.
  ///
  /// In en, this message translates to:
  /// **'AI'**
  String get web_aiLabel;

  /// No description provided for @web_dakshinaFrom.
  ///
  /// In en, this message translates to:
  /// **'Dakshina: ₹{amount}'**
  String web_dakshinaFrom(String amount);

  /// No description provided for @web_reviewsAvg.
  ///
  /// In en, this message translates to:
  /// **'Rating: {rating} ({count} reviews)'**
  String web_reviewsAvg(String rating, String count);

  /// No description provided for @p17Month_chaitra.
  ///
  /// In en, this message translates to:
  /// **'Chaitra'**
  String get p17Month_chaitra;

  /// No description provided for @p17Month_vaishakha.
  ///
  /// In en, this message translates to:
  /// **'Vaishakha'**
  String get p17Month_vaishakha;

  /// No description provided for @p17Month_jyeshtha.
  ///
  /// In en, this message translates to:
  /// **'Jyeshtha'**
  String get p17Month_jyeshtha;

  /// No description provided for @p17Month_ashadha.
  ///
  /// In en, this message translates to:
  /// **'Ashadha'**
  String get p17Month_ashadha;

  /// No description provided for @p17Month_shravana.
  ///
  /// In en, this message translates to:
  /// **'Shravana'**
  String get p17Month_shravana;

  /// No description provided for @p17Month_bhadrapada.
  ///
  /// In en, this message translates to:
  /// **'Bhadrapada'**
  String get p17Month_bhadrapada;

  /// No description provided for @p17Month_ashwina.
  ///
  /// In en, this message translates to:
  /// **'Ashwina'**
  String get p17Month_ashwina;

  /// No description provided for @p17Month_kartika.
  ///
  /// In en, this message translates to:
  /// **'Kartika'**
  String get p17Month_kartika;

  /// No description provided for @p17Month_margashirsha.
  ///
  /// In en, this message translates to:
  /// **'Margashirsha'**
  String get p17Month_margashirsha;

  /// No description provided for @p17Month_pausha.
  ///
  /// In en, this message translates to:
  /// **'Pausha'**
  String get p17Month_pausha;

  /// No description provided for @p17Month_magha.
  ///
  /// In en, this message translates to:
  /// **'Magha'**
  String get p17Month_magha;

  /// No description provided for @p17Month_phalguna.
  ///
  /// In en, this message translates to:
  /// **'Phalguna'**
  String get p17Month_phalguna;

  /// No description provided for @p17Note_two_days.
  ///
  /// In en, this message translates to:
  /// **'This tithi falls in the afternoon (Aparahna) of two days. The day it covers longer is chosen.'**
  String get p17Note_two_days;

  /// No description provided for @p17Note_no_day.
  ///
  /// In en, this message translates to:
  /// **'This tithi does not reach the set time of day on either day. Both possible days are shown; please follow your family\'s custom.'**
  String get p17Note_no_day;

  /// No description provided for @p17Note_adhik_month.
  ///
  /// In en, this message translates to:
  /// **'This year has an extra (Adhika) month. The day is kept in the regular (Nija) month.'**
  String get p17Note_adhik_month;

  /// No description provided for @p17Note_adhik_kept.
  ///
  /// In en, this message translates to:
  /// **'This year has an extra (Adhika) month. By the Dharmasindhu this day is kept in the extra month itself.'**
  String get p17Note_adhik_kept;

  /// No description provided for @p17Note_sarva_pitru_tithi.
  ///
  /// In en, this message translates to:
  /// **'For a Purnima or Chaturdashi tithi the Pitru Paksha day is kept on Sarva Pitru Amavasya. If your family\'s custom differs, please follow it.'**
  String get p17Note_sarva_pitru_tithi;

  /// No description provided for @p17Note_kshaya_month.
  ///
  /// In en, this message translates to:
  /// **'This year has a lost (Kshaya) month. Please check the day with your own almanac as well.'**
  String get p17Note_kshaya_month;

  /// No description provided for @p17Note_time_unknown.
  ///
  /// In en, this message translates to:
  /// **'The time of death was not given, so the tithi at midday is used.'**
  String get p17Note_time_unknown;

  /// No description provided for @p17Saturn_sade_sati.
  ///
  /// In en, this message translates to:
  /// **'Sade Sati'**
  String get p17Saturn_sade_sati;

  /// No description provided for @p17Saturn_ashtama_shani.
  ///
  /// In en, this message translates to:
  /// **'Ashtama Shani'**
  String get p17Saturn_ashtama_shani;

  /// No description provided for @p17DashaChange.
  ///
  /// In en, this message translates to:
  /// **'{planet} antardasha begins'**
  String p17DashaChange(String planet);

  /// No description provided for @p17TithiBirthday.
  ///
  /// In en, this message translates to:
  /// **'Tithi birthday'**
  String get p17TithiBirthday;

  /// No description provided for @p17Shraddha_next.
  ///
  /// In en, this message translates to:
  /// **'Annual shraddha'**
  String get p17Shraddha_next;

  /// No description provided for @p17Shraddha_pitru_paksha.
  ///
  /// In en, this message translates to:
  /// **'Pitru Paksha shraddha'**
  String get p17Shraddha_pitru_paksha;

  /// No description provided for @p17Shraddha_sarva_pitru.
  ///
  /// In en, this message translates to:
  /// **'Sarva Pitru Amavasya'**
  String get p17Shraddha_sarva_pitru;

  /// No description provided for @p17NamesTimeNeeded.
  ///
  /// In en, this message translates to:
  /// **'The birth time is needed to fix the nakshatra.'**
  String get p17NamesTimeNeeded;

  /// No description provided for @p17NamesPadaUnknown.
  ///
  /// In en, this message translates to:
  /// **'The birth time is not certain, so the syllables of all four quarters of this nakshatra are shown.'**
  String get p17NamesPadaUnknown;

  /// No description provided for @p17NamesNone.
  ///
  /// In en, this message translates to:
  /// **'The list has no name with this syllable yet. Families often choose a nearby sound by their custom.'**
  String get p17NamesNone;

  /// No description provided for @p17CareTitle.
  ///
  /// In en, this message translates to:
  /// **'You are not alone'**
  String get p17CareTitle;

  /// No description provided for @p17CareText.
  ///
  /// In en, this message translates to:
  /// **'It sounds as if you are going through a very hard time. Please talk today to someone you trust. Tele-MANAS on 14416 gives free, confidential support. If you are in immediate danger, call 112.'**
  String get p17CareText;

  /// No description provided for @p17CareAstrologer.
  ///
  /// In en, this message translates to:
  /// **'The customer may be in distress. Reply calmly and with care, offer nothing for sale, and point them to the help card (14416) on their screen.'**
  String get p17CareAstrologer;

  /// No description provided for @p17SafetyNote.
  ///
  /// In en, this message translates to:
  /// **'Never pay anyone outside the app; report any pressure to buy remedies.'**
  String get p17SafetyNote;

  /// No description provided for @p17So_present_mangal.
  ///
  /// In en, this message translates to:
  /// **'Your chart has the Mangal placement: Mars stands in one of the listed houses. It speaks of balancing temperament in marriage and does not make any event certain.'**
  String get p17So_present_mangal;

  /// No description provided for @p17So_depends_mangal.
  ///
  /// In en, this message translates to:
  /// **'The placement is there, but conditions that cancel it are also present, or the result turns on the birth time. So it depends on the method used.'**
  String get p17So_depends_mangal;

  /// No description provided for @p17So_absent_mangal.
  ///
  /// In en, this message translates to:
  /// **'By the houses checked, your chart does not show Mangal dosha.'**
  String get p17So_absent_mangal;

  /// No description provided for @p17So_present_kalsarpa.
  ///
  /// In en, this message translates to:
  /// **'All seven planets lie on one side of Rahu and Ketu. Kalsarpa is a later idea and does not make any bad event certain.'**
  String get p17So_present_kalsarpa;

  /// No description provided for @p17So_depends_kalsarpa.
  ///
  /// In en, this message translates to:
  /// **'One or two planets are outside, or the result turns on the birth time. Some methods call this partial Kalsarpa and others do not.'**
  String get p17So_depends_kalsarpa;

  /// No description provided for @p17So_absent_kalsarpa.
  ///
  /// In en, this message translates to:
  /// **'Your chart does not show Kalsarpa yoga.'**
  String get p17So_absent_kalsarpa;

  /// No description provided for @p17So_present_saturn.
  ///
  /// In en, this message translates to:
  /// **'{name} is running now ({start} to {end}). It is read as a time for patience and steady work, and progress is possible within it.'**
  String p17So_present_saturn(String name, String start, String end);

  /// No description provided for @p17So_depends_saturn.
  ///
  /// In en, this message translates to:
  /// **'The Moon sign depends on the birth time, so this cannot be stated firmly.'**
  String get p17So_depends_saturn;

  /// No description provided for @p17So_absent_saturn.
  ///
  /// In en, this message translates to:
  /// **'{name} is not running for you at present.'**
  String p17So_absent_saturn(String name);

  /// No description provided for @p17So_present_yoga.
  ///
  /// In en, this message translates to:
  /// **'Your chart has {name} yoga. What it gives depends on the strength of its planets and on your own effort.'**
  String p17So_present_yoga(String name);

  /// No description provided for @p17So_depends_yoga.
  ///
  /// In en, this message translates to:
  /// **'The conditions of {name} yoga are cancelled in part, or the result turns on the birth time.'**
  String p17So_depends_yoga(String name);

  /// No description provided for @p17So_absent_yoga.
  ///
  /// In en, this message translates to:
  /// **'Your chart does not show {name} yoga.'**
  String p17So_absent_yoga(String name);

  /// No description provided for @p17So_present_dasha.
  ///
  /// In en, this message translates to:
  /// **'Your {name} mahadasha or antardasha runs in {year} ({periods}). A period brings its subjects forward; the outcome is not fixed.'**
  String p17So_present_dasha(String name, String year, String periods);

  /// No description provided for @p17So_absent_dasha.
  ///
  /// In en, this message translates to:
  /// **'{name} mahadasha or antardasha does not run in {year}.'**
  String p17So_absent_dasha(String name, String year);

  /// No description provided for @p17So_depends_dasha.
  ///
  /// In en, this message translates to:
  /// **'Without the birth time the periods cannot be stated firmly.'**
  String get p17So_depends_dasha;

  /// No description provided for @p17So_present_house.
  ///
  /// In en, this message translates to:
  /// **'Counted from the ascendant, {name} is in house {house}.'**
  String p17So_present_house(String name, String house);

  /// No description provided for @p17So_depends_house.
  ///
  /// In en, this message translates to:
  /// **'{name} is not in house {house} from the ascendant, but it is so from the Moon or in the Bhava Chalit, or it turns on the birth time.'**
  String p17So_depends_house(String name, String house);

  /// No description provided for @p17So_absent_house.
  ///
  /// In en, this message translates to:
  /// **'{name} is not in house {house}.'**
  String p17So_absent_house(String name, String house);

  /// No description provided for @p17So_not_checked.
  ///
  /// In en, this message translates to:
  /// **'This part was not checked: it names nothing the calculation can test. We have not guessed.'**
  String get p17So_not_checked;

  /// No description provided for @p17So_remedy.
  ///
  /// In en, this message translates to:
  /// **'A costly remedy is not necessary. You can first try the free practices given under each factor.'**
  String get p17So_remedy;

  /// No description provided for @p17So_remedy_plain.
  ///
  /// In en, this message translates to:
  /// **'A costly remedy is not necessary.'**
  String get p17So_remedy_plain;

  /// No description provided for @p17So_method.
  ///
  /// In en, this message translates to:
  /// **'This rests on the calculation of your chart. Methods can differ, and no result is certain.'**
  String get p17So_method;

  /// No description provided for @p17So_practice1.
  ///
  /// In en, this message translates to:
  /// **'Each day, sit quietly for a while, then choose one small task and finish it.'**
  String get p17So_practice1;

  /// No description provided for @p17So_practice2.
  ///
  /// In en, this message translates to:
  /// **'Once a week, help someone with your time or effort.'**
  String get p17So_practice2;

  /// No description provided for @p17Cite_mangal.
  ///
  /// In en, this message translates to:
  /// **'Tradition of the later muhurta texts'**
  String get p17Cite_mangal;

  /// No description provided for @p17Cite_kalsarpa.
  ///
  /// In en, this message translates to:
  /// **'Later tradition; not found in the early hora texts'**
  String get p17Cite_kalsarpa;

  /// No description provided for @p17Cite_saturn.
  ///
  /// In en, this message translates to:
  /// **'Transit rules (Phaladeepika ch. 26)'**
  String get p17Cite_saturn;

  /// No description provided for @p17Cite_dasha.
  ///
  /// In en, this message translates to:
  /// **'Brihat Parashara Hora Shastra, Vimshottari dasha (ch. 46)'**
  String get p17Cite_dasha;

  /// No description provided for @p17Cite_house.
  ///
  /// In en, this message translates to:
  /// **'Brihat Parashara Hora Shastra, the houses (ch. 7)'**
  String get p17Cite_house;

  /// No description provided for @tabSummary.
  ///
  /// In en, this message translates to:
  /// **'Summary'**
  String get tabSummary;

  /// No description provided for @tabChart.
  ///
  /// In en, this message translates to:
  /// **'Chart and planets'**
  String get tabChart;

  /// No description provided for @tabDasha.
  ///
  /// In en, this message translates to:
  /// **'Dasha and transits'**
  String get tabDasha;

  /// No description provided for @tabGuidance.
  ///
  /// In en, this message translates to:
  /// **'Guidance'**
  String get tabGuidance;

  /// No description provided for @cardMore.
  ///
  /// In en, this message translates to:
  /// **'Full guidance'**
  String get cardMore;

  /// No description provided for @cardLess.
  ///
  /// In en, this message translates to:
  /// **'Show less'**
  String get cardLess;

  /// No description provided for @fixHighlighted.
  ///
  /// In en, this message translates to:
  /// **'Please check the highlighted details.'**
  String get fixHighlighted;

  /// No description provided for @discardTitle.
  ///
  /// In en, this message translates to:
  /// **'Discard changes?'**
  String get discardTitle;

  /// No description provided for @discardMessage.
  ///
  /// In en, this message translates to:
  /// **'Your changes have not been saved.'**
  String get discardMessage;

  /// No description provided for @discard.
  ///
  /// In en, this message translates to:
  /// **'Discard'**
  String get discard;

  /// No description provided for @stepOf.
  ///
  /// In en, this message translates to:
  /// **'Step {step} of {total}'**
  String stepOf(String step, String total);

  /// No description provided for @stepOptional.
  ///
  /// In en, this message translates to:
  /// **'Step {step} of {total} · everything here is optional'**
  String stepOptional(String step, String total);

  /// No description provided for @pickTime.
  ///
  /// In en, this message translates to:
  /// **'Pick a time'**
  String get pickTime;

  /// No description provided for @questionTooShort.
  ///
  /// In en, this message translates to:
  /// **'Write at least 3 letters.'**
  String get questionTooShort;

  /// No description provided for @enterName.
  ///
  /// In en, this message translates to:
  /// **'Enter the name.'**
  String get enterName;

  /// No description provided for @incomeErrAmount.
  ///
  /// In en, this message translates to:
  /// **'Enter an amount of 0 or more.'**
  String get incomeErrAmount;

  /// No description provided for @incomeErrReturn.
  ///
  /// In en, this message translates to:
  /// **'Enter a number from -100 to 100.'**
  String get incomeErrReturn;

  /// No description provided for @incomeErrShare.
  ///
  /// In en, this message translates to:
  /// **'Enter a number from 0 to 100.'**
  String get incomeErrShare;

  /// No description provided for @incomeErrMonths.
  ///
  /// In en, this message translates to:
  /// **'Enter 1 to 120 months.'**
  String get incomeErrMonths;

  /// No description provided for @incomeErrMonth.
  ///
  /// In en, this message translates to:
  /// **'Choose a month.'**
  String get incomeErrMonth;

  /// No description provided for @incomeErrEnd.
  ///
  /// In en, this message translates to:
  /// **'Choose a month after the start.'**
  String get incomeErrEnd;

  /// No description provided for @progressSafeToLeave.
  ///
  /// In en, this message translates to:
  /// **'You can leave this page. The kundli will be in My kundlis.'**
  String get progressSafeToLeave;

  /// No description provided for @progressSlow.
  ///
  /// In en, this message translates to:
  /// **'This is taking longer than usual.'**
  String get progressSlow;

  /// No description provided for @homeFamily.
  ///
  /// In en, this message translates to:
  /// **'Family and services'**
  String get homeFamily;

  /// No description provided for @homeBuy.
  ///
  /// In en, this message translates to:
  /// **'Booking and buying'**
  String get homeBuy;

  /// No description provided for @menuKundli.
  ///
  /// In en, this message translates to:
  /// **'Kundli and matching'**
  String get menuKundli;

  /// No description provided for @menuDays.
  ///
  /// In en, this message translates to:
  /// **'Muhurta, festivals and home'**
  String get menuDays;

  /// No description provided for @menuFamily.
  ///
  /// In en, this message translates to:
  /// **'Family'**
  String get menuFamily;

  /// No description provided for @menuExperts.
  ///
  /// In en, this message translates to:
  /// **'Puja and experts'**
  String get menuExperts;

  /// No description provided for @menuShop.
  ///
  /// In en, this message translates to:
  /// **'Reports, plans and shop'**
  String get menuShop;

  /// No description provided for @menuMine.
  ///
  /// In en, this message translates to:
  /// **'Mine'**
  String get menuMine;

  /// No description provided for @menuAccount.
  ///
  /// In en, this message translates to:
  /// **'Account'**
  String get menuAccount;

  /// No description provided for @menuPreferences.
  ///
  /// In en, this message translates to:
  /// **'Preferences'**
  String get menuPreferences;

  /// No description provided for @menuPartners.
  ///
  /// In en, this message translates to:
  /// **'For astrologers and partners'**
  String get menuPartners;

  /// No description provided for @menuHelp.
  ///
  /// In en, this message translates to:
  /// **'Help and privacy'**
  String get menuHelp;

  /// No description provided for @uiChooseRite.
  ///
  /// In en, this message translates to:
  /// **'Choose a puja'**
  String get uiChooseRite;

  /// No description provided for @uiAddMember.
  ///
  /// In en, this message translates to:
  /// **'Add a family member'**
  String get uiAddMember;

  /// No description provided for @uiAddProfile.
  ///
  /// In en, this message translates to:
  /// **'Add a profile'**
  String get uiAddProfile;

  /// No description provided for @uiSearchRites.
  ///
  /// In en, this message translates to:
  /// **'Search pujas and rites'**
  String get uiSearchRites;

  /// No description provided for @uiNoRites.
  ///
  /// In en, this message translates to:
  /// **'No puja or rite matches this search.'**
  String get uiNoRites;

  /// No description provided for @uiRequired.
  ///
  /// In en, this message translates to:
  /// **'Fill this in.'**
  String get uiRequired;

  /// No description provided for @uiChooseOne.
  ///
  /// In en, this message translates to:
  /// **'Choose one.'**
  String get uiChooseOne;

  /// No description provided for @uiStepPlace.
  ///
  /// In en, this message translates to:
  /// **'How and where'**
  String get uiStepPlace;

  /// No description provided for @uiStepWhen.
  ///
  /// In en, this message translates to:
  /// **'Day and time'**
  String get uiStepWhen;

  /// No description provided for @uiStepDetails.
  ///
  /// In en, this message translates to:
  /// **'Your details'**
  String get uiStepDetails;

  /// No description provided for @uiClear.
  ///
  /// In en, this message translates to:
  /// **'Clear'**
  String get uiClear;

  /// No description provided for @uiFiltersActive.
  ///
  /// In en, this message translates to:
  /// **'Filters ({count})'**
  String uiFiltersActive(String count);

  /// No description provided for @uiClearAll.
  ///
  /// In en, this message translates to:
  /// **'Clear all'**
  String get uiClearAll;

  /// No description provided for @uiShowResults.
  ///
  /// In en, this message translates to:
  /// **'Show results'**
  String get uiShowResults;

  /// No description provided for @uiSelected.
  ///
  /// In en, this message translates to:
  /// **'Selected: {count}'**
  String uiSelected(String count);

  /// No description provided for @uiRemoveShortlist.
  ///
  /// In en, this message translates to:
  /// **'Remove this shortlist?'**
  String get uiRemoveShortlist;

  /// No description provided for @uiRemovePrediction.
  ///
  /// In en, this message translates to:
  /// **'Remove this prediction from the diary?'**
  String get uiRemovePrediction;

  /// No description provided for @uiEditAncestor.
  ///
  /// In en, this message translates to:
  /// **'Edit ancestor\'s details'**
  String get uiEditAncestor;

  /// No description provided for @uiPickTime.
  ///
  /// In en, this message translates to:
  /// **'Choose a time'**
  String get uiPickTime;

  /// No description provided for @uiCopyToAll.
  ///
  /// In en, this message translates to:
  /// **'Copy the first filled day to all days'**
  String get uiCopyToAll;

  /// No description provided for @uiNotPartner.
  ///
  /// In en, this message translates to:
  /// **'You have not joined as a service partner yet.'**
  String get uiNotPartner;

  /// No description provided for @changePlace.
  ///
  /// In en, this message translates to:
  /// **'Change place'**
  String get changePlace;

  /// No description provided for @nextFestival.
  ///
  /// In en, this message translates to:
  /// **'Next festival'**
  String get nextFestival;

  /// No description provided for @festivalsOfYear.
  ///
  /// In en, this message translates to:
  /// **'See the festivals of {year}'**
  String festivalsOfYear(String year);

  /// No description provided for @birthPlaceShort.
  ///
  /// In en, this message translates to:
  /// **'Place of birth'**
  String get birthPlaceShort;

  /// No description provided for @chooseAmPm.
  ///
  /// In en, this message translates to:
  /// **'Choose AM or PM.'**
  String get chooseAmPm;

  /// No description provided for @matchFrom.
  ///
  /// In en, this message translates to:
  /// **'Where to take the details from'**
  String get matchFrom;

  /// No description provided for @showAllDays.
  ///
  /// In en, this message translates to:
  /// **'Show all {count} days'**
  String showAllDays(String count);

  /// No description provided for @codeSentTo.
  ///
  /// In en, this message translates to:
  /// **'A code was sent to {who}.'**
  String codeSentTo(String who);

  /// No description provided for @changeEmail.
  ///
  /// In en, this message translates to:
  /// **'Change email'**
  String get changeEmail;

  /// No description provided for @changeNumber.
  ///
  /// In en, this message translates to:
  /// **'Change number'**
  String get changeNumber;

  /// No description provided for @resendCode.
  ///
  /// In en, this message translates to:
  /// **'Send the code again'**
  String get resendCode;

  /// No description provided for @resendCodeIn.
  ///
  /// In en, this message translates to:
  /// **'You can send the code again in {seconds} s'**
  String resendCodeIn(String seconds);

  /// No description provided for @tooShort.
  ///
  /// In en, this message translates to:
  /// **'Write at least 3 characters.'**
  String get tooShort;

  /// No description provided for @vastuBadYear.
  ///
  /// In en, this message translates to:
  /// **'Enter a year from 1700 to 2200, or leave it empty.'**
  String get vastuBadYear;

  /// No description provided for @vastuBadFloor.
  ///
  /// In en, this message translates to:
  /// **'Enter a floor from -5 to 100, or leave it empty.'**
  String get vastuBadFloor;

  /// No description provided for @vastuMore.
  ///
  /// In en, this message translates to:
  /// **'More'**
  String get vastuMore;

  /// No description provided for @vastuDrawFirst.
  ///
  /// In en, this message translates to:
  /// **'Draw the plan first. What we see appears here once the outline is drawn.'**
  String get vastuDrawFirst;

  /// No description provided for @vastuGoToPlan.
  ///
  /// In en, this message translates to:
  /// **'Draw the plan'**
  String get vastuGoToPlan;

  /// No description provided for @vastuPropertyGone.
  ///
  /// In en, this message translates to:
  /// **'This property was not found. It may have been deleted.'**
  String get vastuPropertyGone;

  /// No description provided for @vastuAllProperties.
  ///
  /// In en, this message translates to:
  /// **'See all properties'**
  String get vastuAllProperties;

  /// No description provided for @vastuFindExpert.
  ///
  /// In en, this message translates to:
  /// **'Find an astrologer'**
  String get vastuFindExpert;

  /// No description provided for @signInAgain.
  ///
  /// In en, this message translates to:
  /// **'You have been signed out. Please sign in again.'**
  String get signInAgain;
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['en', 'hi', 'mr'].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'en':
      return AppLocalizationsEn();
    case 'hi':
      return AppLocalizationsHi();
    case 'mr':
      return AppLocalizationsMr();
  }

  throw FlutterError(
    'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
    'an issue with the localizations generation tool. Please file an issue '
    'on GitHub with a reproducible sample app and the gen-l10n configuration '
    'that was used.',
  );
}
