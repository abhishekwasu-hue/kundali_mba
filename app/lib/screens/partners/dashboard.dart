import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../consult/appointments.dart' show typeName, when;
import '../money/common.dart';
import '../pages.dart';
import 'booking.dart' show bookingTitle, riteNamesProvider;
import 'common.dart';

/// One dashboard for both roles: bookings, sessions, appointments, earnings, ratings and documents.
class PartnerDashboardScreen extends ConsumerStatefulWidget {
  const PartnerDashboardScreen({super.key});

  @override
  ConsumerState<PartnerDashboardScreen> createState() => _DashboardState();
}

class _DashboardState extends ConsumerState<PartnerDashboardScreen> {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17Dashboard,
      child: PageBody(
        maxWidth: 800,
        children: [
          FlagGate(
            flag: 'partner_signup',
            builder: (context) => AccountGate(
              builder: (context) => Loader<Json>(
                id: '$_version',
                load: () async {
                  try {
                    return await ref.read(apiProvider).read('/partners/me/dashboard', auth: true);
                  } on ApiException catch (e) {
                    // not a partner yet: not a failure, the way to join is offered
                    if (e.status == 404) return <String, dynamic>{};
                    rethrow;
                  }
                },
                builder: (context, d) => d.isEmpty
                    ? Notice(
                        icon: Icons.handshake_outlined,
                        message: l.uiNotPartner,
                        action: l.p17JoinTitle,
                        onAction: () => context.push('/partner/join'),
                      )
                    : _view(context, d, lang),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _view(BuildContext context, Json d, String lang) {
    final l = context.l;
    final roles = (d['roles'] as Map?) ?? const {};
    final commission = (d['commission_bps'] as Map?) ?? const {};
    final earnings = (d['earnings'] as Map?) ?? const {};
    final documents = (d['documents'] as Map?) ?? const {};
    String percent(Object? bps) => '${digits(((bps as int? ?? 0) / 100).round(), lang)}%';
    Widget section(String title, List<Widget> rows) => Panel(
      title: title,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: rows.isEmpty ? [Text(l.p17None)] : rows),
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        section('${(d['partner'] as Map?)?['display_name'] ?? ''}', [
          for (final e in roles.entries)
            ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(lookup(l, 'p17Role_${e.key}')),
              subtitle: Text(
                [
                  lookup(l, 'p17RoleStatus_${(e.value as Map)['status']}'),
                  if ((e.value as Map)['rating'] != null)
                    '★ ${digits((e.value as Map)['rating'] as num, lang)} (${digits((e.value as Map)['rating_count'] as int? ?? 0, lang)})',
                ].join(' · '),
              ),
            ),
          OutlinedButton(onPressed: () => context.push('/partner/join'), child: Text(l.p17EditApplication)),
          if (roles.containsKey('astrologer'))
            OutlinedButton(onPressed: () => context.push('/astrologer'), child: Text(l.dashboard)),
        ]),
        if (roles.containsKey('purohit'))
          Loader<Json>(
            id: 'demand$_version',
            load: () => ref.read(apiProvider).read('/partners/me/demand', auth: true),
            builder: (context, reply) => section(l.p17Demand, [
              for (final day in jsonList(reply['items']))
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(
                    '${formatDate('${day['date']}', lang)} · ${textList(day['rites']).map((k) => ref.watch(riteNamesProvider(lang)).value?[k] ?? k).join(', ')}',
                  ),
                  subtitle: Text(l.p17DemandLine(digits(day['bookings'] as int? ?? 0, lang))),
                ),
            ]),
          ),
        section(l.p17CommissionTitle, [
          for (final e in commission.entries) Text('${lookup(l, 'p17Kind_${e.key}')}: ${percent(e.value)}'),
        ]),
        section(l.p17PujaBookings, [
          for (final b in jsonList(d['bookings']))
            ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(bookingTitle(context, ref, b)),
              subtitle: Text(
                '${when(b['start_at'], lang)} · ${lookup(l, 'p17Status_${b['status']}')} · '
                '${money((b['price'] as Map?)?['dakshina_paise'], lang)} · ${l.p17Commission} ${percent(b['commission_bps'])}',
              ),
              trailing: const Icon(Icons.chevron_right),
              onTap: () async {
                await context.push('/bookings/${b['id']}');
                if (mounted) setState(() => _version++);
              },
            ),
        ]),
        section(l.myAppointments, [
          for (final a in jsonList(d['appointments']))
            Text('${typeName(context, a['type'])} · ${when(a['start_at'], lang)}'),
          if (roles.containsKey('astrologer'))
            TextButton(onPressed: () => context.push('/astrologer/calendar'), child: Text(l.p17Calendar)),
        ]),
        section(l.consultHistory, [
          for (final s in jsonList(d['sessions']))
            ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text('${typeName(context, s['type'])} · ${when(s['created_at'], lang)}'),
              onTap: () => context.push('/consult/session/${s['id']}'),
            ),
        ]),
        section(l.p17Earnings, [
          for (final e in earnings.entries)
            if (e.value != null) ...[
              Text(lookup(l, 'p17Role_${e.key}'), style: context.text.titleSmall),
              Amount(l.p17Outstanding, (e.value as Map)['outstanding_paise']),
              Amount(l.p17Paid, (e.value as Map)['paid_paise']),
              for (final p in jsonList((e.value as Map)['payouts']))
                Text('${when(p['created_at'] ?? p['at'], lang)} · ${money(p['net_paise'] ?? p['amount_paise'], lang)}'),
            ],
        ]),
        section(l.p17Documents, [
          Text('${l.p17Kyc}: ${lookup(l, 'p17Kyc_${documents['kyc_status'] ?? 'none'}')}'),
          if (documents['agreement_version'] != null) Text(l.p17AgreementVersion('${documents['agreement_version']}')),
          for (final t in jsonList(documents['temples']))
            Text('${t['temple_name']}: ${lookup(l, 'p17Temple_${t['status']}')}'),
        ]),
      ],
    );
  }
}
