import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../account.dart';
import 'client.dart';

const zones8 = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
const propertyTypes = ['house', 'flat', 'plot', 'shop', 'office', 'factory'];

/// The text of a data id, e.g. `vk(context, 'vastuRoom', 'kitchen')`; the id itself when there is no text.
String vk(BuildContext context, String group, Object? id) {
  final text = lookup(context.l, '${group}_$id');
  return text == context.l.somethingWrong ? '$id' : text;
}

String zoneName(BuildContext context, Object? zone) => vk(context, 'vastuZone', zone);

/// A number as typed in either digit system.
double? number(String text) => double.tryParse(westernDigits(text.trim()).replaceAll(',', '.'));

String num1(num value, String lang) =>
    digits(value == value.roundToDouble() ? value.toInt() : value.toStringAsFixed(1), lang);

/// The module's switch, the sign-in it needs and its disclaimer, on every Vastu screen.
class VastuPage extends ConsumerWidget {
  const VastuPage({super.key, required this.title, required this.builder, this.back = '/vastu'});

  final String title;
  final WidgetBuilder builder;
  final String back;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final on = ref.watch(flagProvider('vastu'));
    return Shell(
      title: title,
      back: back,
      child: Column(
        children: [
          Expanded(
            child: on
                ? _Gate(builder: builder)
                : ref.watch(metaProvider).isLoading
                ? const Skeleton(rows: 3)
                : Notice(icon: Icons.home_work_outlined, message: context.l.featureOff),
          ),
          const VastuDisclaimer(),
        ],
      ),
    );
  }
}

/// Buying and keeping need an account: the sign-in form, as a page like the others, until there is one.
class _Gate extends ConsumerStatefulWidget {
  const _Gate({required this.builder});

  final WidgetBuilder builder;

  @override
  ConsumerState<_Gate> createState() => _GateState();
}

class _GateState extends ConsumerState<_Gate> {
  @override
  Widget build(BuildContext context) => ref.read(apiProvider).signedIn
      ? widget.builder(context)
      : PageBody(
          maxWidth: 700,
          children: [
            Panel(
              title: context.l.signInFirst,
              child: SignInForm(onDone: () => setState(() {})),
            ),
          ],
        );
}

/// Traditional guidance only; kept small so that it never crowds the page.
class VastuDisclaimer extends StatelessWidget {
  const VastuDisclaimer({super.key});

  @override
  Widget build(BuildContext context) => ConstrainedBox(
    constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * .14),
    child: SingleChildScrollView(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 4, 16, 6),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Icon(Icons.info_outline, size: 16),
            const SizedBox(width: 6),
            Expanded(child: Text(context.l.vastuDisclaimer, style: context.text.bodySmall)),
          ],
        ),
      ),
    ),
  );
}

/// favourable / neutral / needs_attention / not_checked, as icon, words and colour together.
({IconData icon, Color color, String label}) bandStyle(BuildContext context, String band) {
  final t = context.tokens;
  final l = context.l;
  return switch (band) {
    'favourable' => (icon: Icons.check_circle_outline, color: t.strength, label: l.vastuBand_favourable),
    'needs_attention' => (icon: Icons.error_outline, color: t.attention, label: l.vastuBand_needs_attention),
    'neutral' => (icon: Icons.circle_outlined, color: t.textMuted, label: l.vastuBand_neutral),
    _ => (icon: Icons.help_outline, color: t.textMuted, label: l.vastuBand_not_checked),
  };
}

class BandTag extends StatelessWidget {
  const BandTag(this.band, {super.key, this.text});

  final String band;
  final String? text;

  @override
  Widget build(BuildContext context) {
    final s = bandStyle(context, band);
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(s.icon, color: s.color, size: 20),
        const SizedBox(width: 6),
        Flexible(
          child: Text(text ?? s.label, style: context.text.labelMedium?.copyWith(color: s.color)),
        ),
      ],
    );
  }
}

/// Where a rule comes from, behind an expander.
class Citation extends ConsumerWidget {
  const Citation({super.key, required this.basis, this.sourceType, this.about});

  final Json basis;
  final String? sourceType;

  /// The rule the source belongs to, where the screen does not already show it above.
  final String? about;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final verified = basis['verified'] == true && sourceType != 'modern';
    final variants = [
      for (final v in jsonList(basis['variants']))
        if (v['internal'] != true)
          if (asJson(v['says'])[lang] case final String says)
            if (says.isNotEmpty)
              // an unverified reading is a traditional guideline: no book, verse or page is named for it
              v['verified'] == false
                  ? '${l.vastuTraditional}: $says'
                  : l.vastuVariant(
                      '${vk(context, 'vastuText', v['text'])} ${digits(v['ref'] ?? '', lang)}'
                      '${v['pages'] == null ? '' : ', ${l.vastuShortPage(digits(v['pages'], lang))}'}: $says',
                    ),
    ];
    final where = [
      vk(context, 'vastuText', basis['text']),
      if (basis['chapter'] != null) l.vastuChapter(digits('${basis['chapter']}', lang)),
      if (basis['verse'] != null) l.vastuVerse(digits('${basis['verse']}', lang)),
      if (basis['page'] != null) l.vastuPageNo(digits('${basis['page']}', lang)),
    ].join(', ');
    return ExpansionTile(
      tilePadding: EdgeInsets.zero,
      childrenPadding: const EdgeInsets.only(bottom: 8),
      expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
      title: Text(about == null ? l.vastuSource : '${l.vastuSource}: $about', style: context.text.labelMedium),
      children: [
        Text(verified ? where : l.vastuTraditional, style: context.text.bodySmall),
        if (verified && lang == 'en' && basis['quote'] is String)
          Text('“${basis['quote']}”', style: context.text.bodySmall),
        for (final line in variants) Text(line, style: context.text.bodySmall),
      ],
    );
  }
}

/// A labelled drop-down that does not overflow with long labels or large text.
class Pick<T> extends StatelessWidget {
  const Pick({
    super.key,
    required this.label,
    required this.options,
    required this.value,
    required this.onChanged,
    this.hint,
  });

  /// Shown while nothing is chosen.
  final String? hint;

  final String label;
  final Map<T, String> options;
  final T? value;
  final ValueChanged<T?> onChanged;

  @override
  // merged, so that a screen reader says the label with the chosen value
  Widget build(BuildContext context) => MergeSemantics(
    child: InputDecorator(
      decoration: InputDecoration(labelText: label),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<T>(
          isExpanded: true,
          itemHeight: null,
          hint: hint == null ? null : Text(hint!),
          value: options.containsKey(value) ? value : null,
          items: [for (final e in options.entries) DropdownMenuItem<T>(value: e.key, child: Text(e.value))],
          onChanged: onChanged,
        ),
      ),
    ),
  );
}
