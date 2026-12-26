import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../l10n/gen/app_localizations.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';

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
  bool _invalid = false;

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
      decoration: InputDecoration(labelText: label, floatingLabelBehavior: FloatingLabelBehavior.always),
      onChanged: (v) => into[key] = v,
    ),
  );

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
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: DataTable(
              columnSpacing: 20,
              columns: [
                for (final h in [l.incomeMonth, l.incomeOpening, l.incomeProfit, l.incomeTaken, l.incomeClosing])
                  DataColumn(label: Text(h)),
              ],
              rows: [
                for (final m in months)
                  DataRow(
                    cells: [
                      DataCell(Text(digits('${m['date']}'.substring(0, 7), lang))),
                      DataCell(Text(money(m['opening']))),
                      DataCell(Text(money(m['profit']))),
                      DataCell(Text(money(m['taken_out']))),
                      DataCell(Text(money(m['closing']))),
                    ],
                  ),
              ],
            ),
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
                        _field(span, 'start', l.incomeFrom, width: 160),
                        _field(span, 'end', l.incomeTo, width: 160),
                        _field(span, 'monthly_return', l.incomeReturn),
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
