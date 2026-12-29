import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../l10n/gen/app_localizations.dart';
import '../../names.dart';
import '../free/entry.dart';
import '../../widgets/common.dart';
import '../money/common.dart';

/// The kinds of live consultation and their switches.
const consultTypes = {'chat': 'consult_chat', 'voice': 'consult_voice', 'video': 'consult_video'};

/// Any of them, or booking: the screens that lead to a consultation.
bool consultOpen(WidgetRef ref) =>
    [...consultTypes.values, 'appointments'].map((f) => ref.watch(flagProvider(f))).toList().contains(true);

const consultSkills = [
  'vedic',
  'kp',
  'jaimini',
  'lal_kitab',
  'career',
  'money',
  'business',
  'education',
  'marriage',
  'family',
  'health_lifestyle',
];
const systems = ['vedic', 'kp', 'jaimini', 'lal_kitab'];

String skillName(BuildContext context, String id) {
  final key = systems.contains(id) ? 'skill_$id' : 'cat_$id';
  final text = lookup(context.l, key);
  return text == context.l.somethingWrong ? id : text;
}

String dayName(BuildContext context, int weekday) => lookup(context.l, 'day$weekday');

/// 75 -> "1:15", in the reader's digits.
String clockText(int seconds, String lang) =>
    digits('${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}', lang);

String perMinute(BuildContext context, Object? paise, String lang) => context.l.perMinute(money(paise, lang));

/// Stars and count, or that there are none yet.
String ratingText(BuildContext context, Map<String, dynamic> a, String lang) => a['rating'] == null
    ? context.l.noRating
    : '★ ${digits(a['rating'] as num, lang)} (${digits(a['rating_count'] as int, lang)})';

/// A status in words with an icon, so it does not depend on colour.
class StatusChip extends StatelessWidget {
  const StatusChip(this.status, {super.key});

  final String status;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final (icon, text) = switch (status) {
      'online' => (Icons.circle, l.statusOnline),
      'busy' => (Icons.schedule, l.statusBusy),
      _ => (Icons.circle_outlined, l.statusOffline),
    };
    return Row(mainAxisSize: MainAxisSize.min, children: [Icon(icon, size: 14), const SizedBox(width: 4), Text(text)]);
  }
}

/// Chips to pick any number of values.
class ChipPicker extends StatelessWidget {
  const ChipPicker({
    super.key,
    required this.label,
    required this.options,
    required this.selected,
    required this.name,
    required this.onChanged,
  });

  final String label;
  final List<String> options;
  final Set<String> selected;
  final String Function(String) name;
  final VoidCallback onChanged;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(label, style: context.text.titleSmall),
      Wrap(
        spacing: 8,
        runSpacing: 4,
        children: [
          for (final o in options)
            FilterChip(
              label: Text(name(o)),
              selected: selected.contains(o),
              onSelected: (on) {
                on ? selected.add(o) : selected.remove(o);
                onChanged();
              },
            ),
        ],
      ),
      const SizedBox(height: 8),
    ],
  );
}

/// Asks for a short reason; null when the person gave none.
Future<String?> askReason(BuildContext context, String title, {int min = 3}) => showDialog<String>(
  context: context,
  builder: (dialog) {
    var text = '';
    return StatefulBuilder(
      builder: (context, setState) => AlertDialog(
        title: Text(title),
        content: TextField(
          buildCounter: localCounter,
          autofocus: true,
          maxLength: 500,
          maxLines: 3,
          decoration: InputDecoration(labelText: context.l.reasonLabel),
          onChanged: (v) => setState(() => text = v.trim()),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialog), child: Text(context.l.cancel)),
          FilledButton(
            onPressed: text.length < min ? null : () => Navigator.pop(dialog, text),
            child: Text(context.l.sendMessage),
          ),
        ],
      ),
    );
  },
);

/// Where a dispute stands; decided with no refund is decided too.
String disputeText(AppLocalizations l, Map<dynamic, dynamic> dispute, String lang) => switch (dispute['status']) {
  'open' => l.disputeStatus_open,
  'rejected' => l.disputeStatus_rejected,
  _ => l.disputeStatus_resolved(money(dispute['refund_paise'], lang)),
};
