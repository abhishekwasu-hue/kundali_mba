import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../money/paged.dart';
import '../pages.dart';
import 'common.dart';

/// "2026-12-25T10:30:00Z" in the device's time and the reader's digits.
String when(Object? iso, String lang) {
  final at = DateTime.tryParse('$iso')?.toLocal();
  if (at == null) return '';
  final time = '${at.hour}:${at.minute.toString().padLeft(2, '0')}';
  return '${longDay(iso, lang)} · ${digits(time, lang)}';
}

String typeName(BuildContext context, Object? type) => switch (type) {
  'voice' => context.l.typeVoice,
  'video' => context.l.typeVideo,
  _ => context.l.typeChat,
};

/// Book a slot, or move the appointment [moving] to another one. The terms are shown before anything is reserved.
class BookScreen extends ConsumerStatefulWidget {
  const BookScreen({super.key, required this.astrologerId, this.type = 'chat', this.moving});

  final String astrologerId;
  final String type;
  final String? moving;

  @override
  ConsumerState<BookScreen> createState() => _BookScreenState();
}

class _BookScreenState extends ConsumerState<BookScreen> with Busy {
  String? _start;
  String _pay = 'hold';
  int _version = 0;
  String _key = _newKey();

  static String _newKey() => 'appt-${DateTime.now().microsecondsSinceEpoch}-${Random().nextInt(1 << 30)}';

  /// [rate] is the price per minute on the screen: the server refuses the booking when it is no longer that.
  Future<void> _confirm(Object? rate) => run(() async {
    final api = ref.read(apiProvider);
    if (!await confirmAdult(context, api)) return;
    try {
      if (widget.moving != null) {
        await api.write('/appointments/${widget.moving}/reschedule', {'start': _start});
      } else {
        await api.order('/appointments', {
          'astrologer_id': widget.astrologerId,
          'type': widget.type,
          'start': _start,
          'pay': _pay,
          'platform': ref.read(platformProvider),
          'rate_paise': rate,
        }, _key);
      }
    } on ApiException catch (e) {
      // a refused request may be changed and sent again; only a lost reply keeps the key
      if (e.code != 'offline') _key = _newKey();
      // the new price is fetched and shown before anything is asked again
      if (e.code == 'priceChanged' && mounted) setState(() => _version++);
      rethrow;
    }
    if (mounted) context.pushReplacement('/consult/appointments');
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: widget.moving == null ? l.bookAppointment : l.reschedule,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (!ref.watch(flagProvider('appointments')))
            Notice(icon: Icons.event_busy_outlined, message: l.consultOff)
          else
            AccountGate(
              builder: (context) => Loader<Map<String, dynamic>>(
                id: '${widget.astrologerId}/$_version',
                load: () => ref
                    .read(apiProvider)
                    .read(
                      '/appointments/slots',
                      query: {'astrologer_id': widget.astrologerId, 'type': widget.type},
                      auth: true,
                    ),
                builder: (context, data) => _form(context, data, lang),
              ),
            ),
        ],
      ),
    );
  }

  Widget _form(BuildContext context, Map<String, dynamic> data, String lang) {
    final l = context.l;
    final slots = (data['slots'] as List).cast<String>();
    final pay = data['pay'] as Map<String, dynamic>;
    final terms = data['terms'] as Map<String, dynamic>;
    final days = <String, List<String>>{};
    for (final s in slots) {
      days.putIfAbsent(longDay(s, lang), () => []).add(s);
    }
    String percent(Object? bps) {
      final value = (bps as int) / 100;
      return digits(value == value.roundToDouble() ? value.round() : value, lang);
    }

    if (slots.isEmpty) {
      return Notice(
        icon: Icons.event_busy_outlined,
        message: l.noSlots,
        action: l.viewAstrologer,
        onAction: () => context.pushReplacement('/consult/astrologer/${widget.astrologerId}'),
      );
    }
    return Panel(
      title: '${data['astrologer_name']} · ${typeName(context, data['type'])}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(perMinute(context, data['rate_paise'], lang), style: context.text.titleMedium),
          const SizedBox(height: 8),
          Text(l.chooseSlot, style: context.text.titleSmall),
          for (final entry in days.entries.take(7)) ...[
            const SizedBox(height: 8),
            Text(entry.key),
            Wrap(
              spacing: 8,
              runSpacing: 4,
              children: [
                for (final s in entry.value)
                  ChoiceChip(
                    label: Text(when(s, lang).split(' · ').last),
                    selected: _start == s,
                    onSelected: (_) => setState(() => _start = s),
                  ),
              ],
            ),
          ],
          const Divider(),
          if (widget.moving == null)
            RadioGroup<String>(
              groupValue: _pay,
              onChanged: (v) => setState(() => _pay = v ?? _pay),
              child: Column(
                children: [
                  for (final mode in pay.keys)
                    RadioListTile<String>(
                      contentPadding: EdgeInsets.zero,
                      value: mode,
                      title: Text(
                        mode == 'prepay' ? l.payPrepay(money(pay[mode], lang)) : l.payHold(money(pay[mode], lang)),
                      ),
                    ),
                ],
              ),
            ),
          // a fee of nothing is not worth a sentence
          if ((terms['late_cancel_fee_bps'] as int) > 0)
            Text(l.termsCancel(digits(terms['free_cancel_hours'] as int, lang), percent(terms['late_cancel_fee_bps']))),
          if ((terms['user_no_show_fee_bps'] as int) > 0)
            Text(l.termsNoShow(digits(terms['no_show_minutes'] as int, lang), percent(terms['user_no_show_fee_bps']))),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: _start == null || busy ? null : () => _confirm(data['rate_paise']),
            child: Text(l.confirmBooking),
          ),
          TextButton(onPressed: () => context.push('/wallet'), child: Text(l.topUp)),
        ],
      ),
    );
  }
}

/// The client's appointments, or with [astrologer] the astrologer's calendar. Cancelling works with the module off.
class AppointmentsScreen extends ConsumerStatefulWidget {
  const AppointmentsScreen({super.key, this.astrologer = false});

  final bool astrologer;

  @override
  ConsumerState<AppointmentsScreen> createState() => _AppointmentsScreenState();
}

class _AppointmentsScreenState extends ConsumerState<AppointmentsScreen> with Busy {
  int _version = 0;

  Future<void> _act(Map<String, dynamic> a, String action) => run(() async {
    final reply = await ref.read(apiProvider).write('/appointments/${a['id']}/$action', const {});
    if (!mounted) return;
    setState(() => _version++);
    if (action == 'start') context.push('/consult/session/${reply['session_id']}');
  });

  Future<void> _dispute(Map<String, dynamic> a) async {
    final l = context.l;
    final reason = await askReason(context, l.disputeSession);
    if (reason == null) return;
    await run(() async {
      await ref.read(apiProvider).write('/appointments/${a['id']}/dispute', {'reason': reason});
      if (mounted) setState(() => _version++);
    }, done: l.disputeSent);
  }

  Future<void> _cancel(Map<String, dynamic> a, String lang) async {
    final l = context.l;
    final ask = l.cancelAppointmentAsk(money(a['late_cancel_fee_paise'], lang));
    if (await confirm(context, l.cancelAppointment, ask, l.cancelAppointment)) await _act(a, 'cancel');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: widget.astrologer ? l.calendarTitle : l.myAppointments,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => PagedList(
              key: ValueKey(_version),
              path: '/appointments',
              query: {'as': widget.astrologer ? 'astrologer' : 'user'},
              empty: l.noAppointments,
              emptyAction: !widget.astrologer && consultOpen(ref) ? l.findAstrologer : null,
              onEmptyAction: () => context.push('/consult'),
              itemBuilder: (context, a) => _card(context, a, lang),
            ),
          ),
        ],
      ),
    );
  }

  Widget _card(BuildContext context, Map<String, dynamic> a, String lang) {
    final l = context.l;
    final booked = a['status'] == 'booked';
    final joined = a[widget.astrologer ? 'astrologer_joined' : 'user_joined'] == true;
    final fee = a['fee_paise'] as int? ?? 0;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(when(a['start_at'], lang), style: context.text.titleMedium),
            Text(
              '${widget.astrologer ? '' : '${a['astrologer_name']} · '}${typeName(context, a['type'])} · '
              '${lookup(l, 'apptStatus_${a['status']}')}',
            ),
            if (booked) Text(l.reservedAmount(money(a['held_paise'], lang))),
            if (fee > 0) Text(l.chargedFee(money(fee, lang))),
            if (!widget.astrologer && a['dispute'] != null) Text(disputeText(l, a['dispute'] as Map, lang)),
            Wrap(
              spacing: 8,
              runSpacing: 4,
              children: [
                if (booked)
                  FilledButton(onPressed: busy || joined ? null : () => _act(a, 'join'), child: Text(l.iAmHere)),
                if (booked && widget.astrologer)
                  FilledButton(onPressed: busy ? null : () => _act(a, 'start'), child: Text(l.startSession)),
                if (a['session_id'] != null)
                  OutlinedButton(
                    onPressed: () => context.push('/consult/session/${a['session_id']}'),
                    child: Text(l.openSession),
                  ),
                if (booked && !widget.astrologer)
                  OutlinedButton(
                    onPressed: () =>
                        context.push('/consult/book/${a['astrologer_id']}?type=${a['type']}&moving=${a['id']}'),
                    child: Text(l.reschedule),
                  ),
                if (booked)
                  TextButton(onPressed: busy ? null : () => _cancel(a, lang), child: Text(l.cancelAppointment)),
                if (!widget.astrologer && a['can_dispute'] == true)
                  TextButton(onPressed: busy ? null : () => _dispute(a), child: Text(l.disputeSession)),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
