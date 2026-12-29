import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../l10n/gen/app_localizations.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/data_rows.dart';

/// A number as a person types it: Devanagari digits and thousands separators are accepted.
double? parseAmount(String text) {
  final plain = text.replaceAllMapped(RegExp('[०-९]'), (m) => '${m[0]!.codeUnitAt(0) - 0x0966}');
  final value = double.tryParse(plain.replaceAll(',', '').trim());
  return value != null && value.isFinite ? value : null; // "NaN" and "Infinity" cannot be sent
}

/// Whole units with Indian digit grouping: 1234567 -> 12,34,567.
String grouped(num value) {
  final digits = value.round().abs().toString();
  final cut = digits.length > 3 ? digits.length - 3 : 0;
  final head = digits.substring(0, cut).replaceAllMapped(RegExp(r'\B(?=(\d\d)+$)'), (_) => ',');
  final body = cut == 0 ? digits : '$head,${digits.substring(cut)}';
  return value.round() < 0 ? '-$body' : body;
}

/// "2027-04" as the first day of that month, or null.
String? parseMonth(String text) {
  final plain = text.replaceAllMapped(RegExp('[०-९]'), (m) => '${m[0]!.codeUnitAt(0) - 0x0966}').trim();
  final found = RegExp(r'^(\d{4})-(\d{1,2})$').firstMatch(plain);
  if (found == null) return null;
  final month = int.parse(found[2]!);
  return month < 1 || month > 12 ? null : '${found[1]}-${found[2]!.padLeft(2, '0')}-01';
}

/// Change order 13, C4.3: a month by month projection over the user's own capital, returns and reinvested share.
/// The server does the arithmetic; nothing comes from the chart and nothing is stored.
class IncomePlanScreen extends ConsumerStatefulWidget {
  const IncomePlanScreen({super.key});

  @override
  ConsumerState<IncomePlanScreen> createState() => _IncomePlanScreenState();
}

class _IncomePlanScreenState extends ConsumerState<IncomePlanScreen> with Busy {
  final _values = <String, String>{
    'capital': '',
    'monthly_return': '',
    'reinvest_share': '50',
    'monthly_topup': '0',
    'months': '36',
  };
  final _spans = <Map<String, String>>[];
  Map<String, dynamic>? _plan;
  bool _invalid = false, _tried = false;

  /// What is wrong with one box, once Calculate has been pressed.
  String? _problem(Map<String, String> into, String key) {
    if (!_tried) return null;
    final l = context.l;
    if (key == 'start' || key == 'end') {
      final month = parseMonth(into[key] ?? '');
      if (month == null) return l.incomeErrMonth;
      final start = parseMonth(into['start'] ?? '');
      return key == 'end' && start != null && month.compareTo(start) <= 0 ? l.incomeErrEnd : null;
    }
    final n = parseAmount(into[key] ?? '');
    return switch (key) {
      'capital' || 'monthly_topup' => n == null || n < 0 ? l.incomeErrAmount : null,
      'monthly_return' => n == null || n.abs() > 100 ? l.incomeErrReturn : null,
      'reinvest_share' => n == null || n < 0 || n > 100 ? l.incomeErrShare : null,
      _ => n == null || n.round() < 1 || n.round() > 120 ? l.incomeErrMonths : null,
    };
  }

  /// What is sent, or null when a box does not hold a usable value.
  Map<String, dynamic>? _request() {
    final n = {for (final e in _values.entries) e.key: parseAmount(e.value)};
    if (n.values.any((v) => v == null)) return null;
    final months = n['months']!.round();
    if (n['capital']! < 0 || n['monthly_topup']! < 0 || months < 1 || months > 120) return null;
    if (n['monthly_return']!.abs() > 100 || n['reinvest_share']! < 0 || n['reinvest_share']! > 100) return null;
    final scenarios = <Map<String, dynamic>>[];
    for (final span in _spans) {
      final start = parseMonth(span['start'] ?? '');
      final end = parseMonth(span['end'] ?? '');
      final rate = parseAmount(span['monthly_return'] ?? '');
      if (start == null || end == null || rate == null || rate.abs() > 100 || end.compareTo(start) <= 0) return null;
      scenarios.add({'start': start, 'end': end, 'monthly_return': rate / 100});
    }
    final now = DateTime.now();
    return {
      'capital': n['capital'],
      'monthly_return': n['monthly_return']! / 100,
      'reinvest_share': n['reinvest_share']! / 100,
      'monthly_topup': n['monthly_topup'],
      'months': months,
      'start': '${now.year}-${'${now.month}'.padLeft(2, '0')}-01',
      'scenarios': scenarios,
    };
  }

  Future<void> _calculate() async {
    final body = _request();
    setState(() {
      _tried = true;
      _invalid = body == null;
      if (body == null) _plan = null;
    });
    if (body == null) return;
    await run(() async {
      final plan = await ref.read(apiProvider).incomePlan(body);
      if (mounted) setState(() => _plan = plan);
    });
  }

  Widget _field(Map<String, String> into, String key, String label, {double width = 260}) => SizedBox(
    width: width,
    child: TextFormField(
      key: ValueKey('income-$key-${identityHashCode(into)}'),
      initialValue: into[key],
      keyboardType: const TextInputType.numberWithOptions(decimal: true, signed: true),
      decoration: InputDecoration(
        labelText: label,
        errorText: _problem(into, key),
        errorMaxLines: 3,
        floatingLabelBehavior: FloatingLabelBehavior.always,
      ),
      onChanged: (v) {
        into[key] = v;
        if (_tried) setState(() {});
      },
    ),
  );

  /// A month picked by name, for ten years ahead; nobody has to type a date.
  Widget _month(Map<String, String> into, String key, String label, String lang) {
    final now = DateTime.now();
    return SizedBox(
      width: 260,
      child: DropdownButtonFormField<String>(
        key: ValueKey('income-$key-${identityHashCode(into)}'),
        initialValue: into[key],
        isExpanded: true,
        menuMaxHeight: 360,
        decoration: InputDecoration(labelText: label, errorText: _problem(into, key), errorMaxLines: 3),
        items: [
          for (var i = 0; i <= 120; i++)
            if (DateTime(now.year, now.month + i) case final m)
              DropdownMenuItem(
                value: '${m.year}-${'${m.month}'.padLeft(2, '0')}',
                child: Text('${term('months', m.month, lang)} ${digits(m.year, lang)}'),
              ),
        ],
        onChanged: (v) => setState(() => into[key] = v!),
      ),
    );
  }

  Widget _result(BuildContext context, AppLocalizations l, String lang) {
    String money(Object? v) => digits(grouped(v as num), lang);
    final totals = _plan!['totals'] as Map<String, dynamic>;
    final months = (_plan!['months'] as List).cast<Map<String, dynamic>>();
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            l.incomeTotals(money(totals['closing']), money(totals['taken_out']), money(totals['added'])),
            style: context.text.titleMedium,
          ),
          const SizedBox(height: 8),
          ResponsiveTable(
            head: [l.incomeMonth, l.incomeOpening, l.incomeProfit, l.incomeTaken, l.incomeClosing],
            rows: [
              for (final m in months)
                [
                  if (DateTime.parse('${m['date']}') case final date)
                    '${term('months', date.month, lang)} ${digits(date.year, lang)}',
                  money(m['opening']),
                  money(m['profit']),
                  money(m['taken_out']),
                  money(m['closing']),
                ],
            ],
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      tab: 1,
      back: '/kundlis',
      title: l.incomeTitle,
      child: PageBody(
        maxWidth: 900,
        children: [
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(l.incomeOwn),
                const SizedBox(height: 16),
                Wrap(
                  spacing: 12,
                  runSpacing: 16,
                  children: [
                    _field(_values, 'capital', l.incomeCapital),
                    _field(_values, 'monthly_return', l.incomeReturn),
                    _field(_values, 'reinvest_share', l.incomeReinvest),
                    _field(_values, 'monthly_topup', l.incomeTopup),
                    _field(_values, 'months', l.incomeMonths),
                  ],
                ),
                const SizedBox(height: 16),
                Text(l.incomeSpans, style: context.text.titleSmall),
                for (final span in _spans)
                  Padding(
                    padding: const EdgeInsets.only(top: 12),
                    child: Wrap(
                      spacing: 12,
                      runSpacing: 12,
                      children: [
                        _month(span, 'start', l.incomeFrom, lang),
                        _month(span, 'end', l.incomeTo, lang),
                        _field(span, 'monthly_return', l.incomeReturn),
                        TextButton.icon(
                          onPressed: () => setState(() => _spans.remove(span)),
                          icon: const Icon(Icons.delete_outline),
                          label: Text(l.remove),
                        ),
                      ],
                    ),
                  ),
                if (_spans.length < 12)
                  TextButton.icon(
                    onPressed: () => setState(() => _spans.add({})),
                    icon: const Icon(Icons.add),
                    label: Text(l.incomeAddSpan),
                  ),
                if (_invalid)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Text(l.incomeCheck, style: TextStyle(color: context.tokens.attention)),
                  ),
                FilledButton(onPressed: busy ? null : _calculate, child: Text(l.incomeCalculate)),
              ],
            ),
          ),
          if (_plan != null) _result(context, l, lang),
          Text(l.incomeAdvice, style: context.text.bodySmall),
        ],
      ),
    );
  }
}
