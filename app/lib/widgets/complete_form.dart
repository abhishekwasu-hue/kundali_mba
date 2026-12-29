import 'package:material_ui/material_ui.dart';

import '../complete_model.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import 'common.dart';

/// The collapsible, wholly optional details of the complete patrika. It edits [form] (see [completeForm]) in place.
class CompleteDetails extends StatefulWidget {
  const CompleteDetails({super.key, required this.form, required this.lang, this.onChanged});

  final Map<String, dynamic> form;
  final String lang;
  final VoidCallback? onChanged;

  @override
  State<CompleteDetails> createState() => _CompleteDetailsState();
}

class _CompleteDetailsState extends State<CompleteDetails> {
  int _version = 0;

  Map<String, dynamic> get f => widget.form;
  List<dynamic> get _events => f['events'] as List<dynamic>;
  List<dynamic> get _questions => f['questions'] as List<dynamic>;

  void _set(VoidCallback change) {
    setState(change);
    widget.onChanged?.call();
  }

  Widget _field(
    String name,
    String label, {
    Map<dynamic, dynamic>? target,
    int maxLength = 100,
    bool number = false,
    bool bad = false,
    double? width,
  }) => SizedBox(
    width: width,
    child: Padding(
      padding: const EdgeInsets.only(top: 8),
      child: TextFormField(
        key: ValueKey('cp_$name$_version'),
        initialValue: '${(target ?? f)[name] ?? ''}',
        maxLength: maxLength,
        keyboardType: number ? TextInputType.number : null,
        decoration: InputDecoration(labelText: label, errorText: bad ? context.l.cpBadValue : null, counterText: ''),
        onChanged: (v) => _set(() => (target ?? f)[name] = v),
      ),
    ),
  );

  Widget _heading(String text) => Padding(
    padding: const EdgeInsets.only(top: 16, bottom: 8),
    child: Semantics(header: true, child: Text(text, style: context.text.titleSmall)),
  );

  /// Chips of an optional choice: tapping the chosen one again leaves it out.
  Widget _chips(String name, List<String> options, String prefix) => Wrap(
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final o in options)
        ChoiceChip(
          key: ValueKey('cp_${name}_$o'),
          label: Text(lookup(context.l, '$prefix$o')),
          selected: f[name] == o,
          onSelected: (on) => _set(() => f[name] = on ? o : null),
        ),
    ],
  );

  Widget _select<T>(String name, String label, Map<T, String> options) => Padding(
    padding: const EdgeInsets.only(top: 8),
    child: DropdownButtonFormField<T?>(
      key: ValueKey('cp_$name$_version'),
      initialValue: f[name] as T?,
      isExpanded: true,
      decoration: InputDecoration(labelText: label),
      items: [
        DropdownMenuItem<T?>(value: null, child: Text(context.l.cpNotGiven)),
        for (final MapEntry(:key, :value) in options.entries) DropdownMenuItem<T?>(value: key, child: Text(value)),
      ],
      onChanged: (v) => _set(() => f[name] = v),
    ),
  );

  List<Widget> _eventRows(Set<String> problems) {
    final l = context.l;
    return [
      for (final (i, event) in _events.cast<Map>().indexed)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Wrap(
            spacing: 8,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              SizedBox(
                width: 260,
                child: DropdownButtonFormField<String>(
                  key: ValueKey('cp_event_$i$_version'),
                  initialValue: event['kind'] as String,
                  isExpanded: true,
                  items: [
                    for (final k in completeEventKinds)
                      DropdownMenuItem(value: k, child: Text(lookup(l, 'cpEvent_$k'))),
                  ],
                  onChanged: (v) => _set(() => event['kind'] = v),
                ),
              ),
              _field('month', l.month, target: event, maxLength: 2, number: true, width: 100),
              _field('year', l.year, target: event, maxLength: 4, number: true, width: 110),
              IconButton(
                tooltip: l.remove,
                icon: const Icon(Icons.delete_outline),
                onPressed: () => _set(() {
                  _events.removeAt(i);
                  _version++;
                }),
              ),
            ],
          ),
        ),
      if (problems.contains('events')) Text(l.cpBadEvent, style: TextStyle(color: context.tokens.attention)),
      if (_events.length < completeMaxRows)
        Align(
          alignment: AlignmentDirectional.centerStart,
          child: TextButton.icon(
            key: const ValueKey('cp_add_event'),
            onPressed: () => _set(() => _events.add({'kind': completeEventKinds.first, 'month': '', 'year': ''})),
            icon: const Icon(Icons.add),
            label: Text(l.cpAddEvent),
          ),
        ),
    ];
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = widget.lang;
    final problems = completeProblems(f);
    bool bad(String name) => problems.contains(name);
    return ExpansionTile(
      key: const ValueKey('cp_details'),
      tilePadding: EdgeInsets.zero,
      maintainState: true,
      expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
      title: Text(l.cpTitle),
      subtitle: Text(l.cpHelp),
      children: [
        _heading(l.cpWork),
        _field('education', l.cpEducation),
        _field('profession', l.cpProfession),
        _field('experience_years', l.cpExperience, number: true, maxLength: 2, bad: bad('experience_years')),
        _field('current_role', l.cpRole),
        _heading(l.cpEmployer),
        _chips('employer_type', const ['job', 'business', 'both'], 'cpEmployer_'),
        _heading(l.cpFamilyBusiness),
        _field('business_kind', l.cpBusinessKind),
        _field('business_run_by', l.cpBusinessRunBy),
        _heading(l.cpBusinessWish),
        _chips('business_wish', const ['join', 'expand', 'no'], 'cpWish_'),
        _heading(l.cpResidence),
        _field('country', l.cpCountry, maxLength: 60),
        _heading(l.cpAbroad),
        _chips('abroad', const ['living', 'planning', 'no'], 'cpAbroad_'),
        _heading(l.cpMarital),
        _chips('marital_status', const ['single', 'married', 'separated', 'widowed'], 'cpMarital_'),
        _field('spouse_profession', l.cpSpouseProfession),
        _field('children_count', l.cpChildren, number: true, maxLength: 2, bad: bad('children_count')),
        _field('children_birth_years', l.cpChildYears, bad: bad('children_birth_years')),
        _heading(l.cpTrading),
        _chips('trading', const ['none', 'learning', 'practising', 'active'], 'cpTrading_'),
        _field('trading_years', l.cpTradingYears, number: true, maxLength: 2, bad: bad('trading_years')),
        _heading(l.cpEvents),
        Text(l.cpEventsHelp, style: context.text.bodySmall),
        ..._eventRows(problems),
        _heading(l.cpQuestions),
        for (var i = 0; i < _questions.length; i++)
          Padding(
            padding: const EdgeInsets.only(top: 8),
            child: TextFormField(
              buildCounter: localCounter,
              key: ValueKey('cp_question_$i$_version'),
              initialValue: '${_questions[i]}',
              maxLength: 300,
              minLines: 1,
              maxLines: 4,
              decoration: InputDecoration(
                labelText: l.yourQuestion,
                suffixIcon: IconButton(
                  tooltip: l.remove,
                  icon: const Icon(Icons.delete_outline),
                  onPressed: () => _set(() {
                    _questions.removeAt(i);
                    _version++;
                  }),
                ),
              ),
              onChanged: (v) => _set(() => _questions[i] = v),
            ),
          ),
        if (_questions.length < completeMaxRows)
          Align(
            alignment: AlignmentDirectional.centerStart,
            child: TextButton.icon(
              key: const ValueKey('cp_add_question'),
              onPressed: () => _set(() => _questions.add('')),
              icon: const Icon(Icons.add),
              label: Text(l.addQuestion),
            ),
          ),
        _heading(l.cpCompare),
        Text(l.cpCompareHelp, style: context.text.bodySmall),
        _select<int>('lagna_sign', l.cpLagnaSign, {for (var i = 0; i < 12; i++) i: signName(i, lang)}),
        _field('lagna_degree', l.cpLagnaDegree, number: true, maxLength: 7, bad: bad('lagna_degree')),
        _select<int>('moon_nakshatra', l.cpNakshatra, {for (var i = 0; i < 27; i++) i: nakshatraName(i, lang)}),
        _select<String>('balance_lord', l.cpBalanceLord, {
          for (final p in const ['sun', 'moon', 'mars', 'mercury', 'jupiter', 'venus', 'saturn', 'rahu', 'ketu'])
            p: planetName(p, lang),
        }),
        if (bad('balance_lord')) Text(l.cpNeedLord, style: TextStyle(color: context.tokens.attention)),
        Wrap(
          spacing: 8,
          children: [
            _field('balance_years', l.cpYears, number: true, maxLength: 2, width: 110, bad: bad('balance_years')),
            _field('balance_months', l.cpMonths, number: true, maxLength: 2, width: 110, bad: bad('balance_months')),
            _field('balance_days', l.cpDays, number: true, maxLength: 2, width: 110, bad: bad('balance_days')),
          ],
        ),
      ],
    );
  }
}
