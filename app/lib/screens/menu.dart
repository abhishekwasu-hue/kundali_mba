import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'consult/common.dart';
import 'free/entry.dart';
import 'money/common.dart';
import 'trust/trust.dart' show quietProvider;

/// One way into a screen.
typedef Entry = ({IconData icon, String title, String path});

/// A heading and its entries, in as many columns as the width allows; nothing at all without entries.
class EntrySection extends StatelessWidget {
  const EntrySection({super.key, required this.title, required this.entries, this.children = const []});

  final String title;
  final List<Entry> entries;

  /// Controls that belong under the same heading, below the entries.
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    if (entries.isEmpty && children.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(4, 8, 4, 4),
            child: Semantics(header: true, child: Text(title, style: context.text.titleMedium)),
          ),
          Card(
            clipBehavior: Clip.antiAlias,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                LayoutBuilder(
                  builder: (context, box) {
                    final columns = box.maxWidth >= 900 ? 3 : (box.maxWidth >= 600 ? 2 : 1);
                    return Wrap(
                      children: [
                        for (final e in entries)
                          SizedBox(
                            width: box.maxWidth / columns,
                            child: ListTile(
                              minTileHeight: 56,
                              leading: Icon(e.icon),
                              title: Text(e.title),
                              trailing: const Icon(Icons.chevron_right),
                              onTap: () => context.push(e.path),
                            ),
                          ),
                      ],
                    );
                  },
                ),
                ...children,
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// What belongs to the person: a module that is off has no entry, unless the account already holds something there.
List<Entry> myEntries(BuildContext context, WidgetRef ref) {
  final l = context.l;
  final held = ref.watch(holdingsProvider).value ?? const <String>{};
  bool on(String flag) => ref.watch(flagProvider(flag));
  final consult = consultOpen(ref);
  final plans = on('subscriptions');
  return [
    if (on('purohit_booking') || held.contains('bookings'))
      (icon: Icons.event_note_outlined, title: l.p17MyBookings, path: '/bookings'),
    if (on('store') || on('puja') || held.contains('orders'))
      (icon: Icons.shopping_bag_outlined, title: l.storeOrders, path: '/store/orders'),
    if (consult || held.contains('consults')) (icon: Icons.history, title: l.consultHistory, path: '/consult/history'),
    if (on('paid_reports') || held.contains('reports'))
      (icon: Icons.library_books_outlined, title: l.myReports, path: '/reports/library'),
    if (held.contains('subscription')) (icon: Icons.autorenew, title: l.mySubscription, path: '/subscription'),
    if (plans || held.contains('subscription'))
      (icon: Icons.notifications_active_outlined, title: l.upd_title, path: '/updates'),
    if (ref.watch(rechargeOpenProvider) || held.contains('wallet'))
      (icon: Icons.account_balance_wallet_outlined, title: l.wallet, path: '/wallet'),
    if (held.contains('invoices')) (icon: Icons.receipt_long_outlined, title: l.invoices, path: '/invoices'),
  ];
}

/// Every module of the home page under a heading of its own.
class HomeMenu extends ConsumerWidget {
  const HomeMenu({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    bool on(String flag) => ref.watch(flagProvider(flag));
    // after words of distress nothing is offered for sale; the orders already placed stay reachable
    final quiet = ref.watch(quietProvider).value ?? false;
    final held = ref.watch(holdingsProvider).value ?? const <String>{};
    final perProfile = ['varshaphal', 'alerts', 'dasha_explorer', 'vargas'].map(on).toList().contains(true);
    final mine = [
      ...myEntries(context, ref),
      if (on('prediction_diary')) (icon: Icons.book_outlined, title: l.p17Diary, path: '/diary'),
    ];
    final mineSection = EntrySection(title: l.menuMine, entries: mine);
    // first for someone who has something there, last for a newcomer
    final mineFirst = held.isNotEmpty;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (mineFirst) mineSection,
        EntrySection(
          title: l.menuKundli,
          entries: [
            if (on('kundli_upload')) (icon: Icons.upload_file, title: l.uploadTitle, path: '/upload'),
            if (on('matching')) (icon: Icons.favorite_border, title: l.matching, path: '/matching'),
            if (on('horoscope')) (icon: Icons.wb_twilight, title: l.horoscope, path: '/horoscope'),
            if (perProfile && on('accounts')) (icon: Icons.people_outline, title: l.profiles, path: '/profiles'),
            if (on('learn')) (icon: Icons.menu_book_outlined, title: l.learn, path: '/learn'),
          ],
        ),
        EntrySection(
          title: l.menuDays,
          entries: [
            if (on('muhurta')) (icon: Icons.event_available_outlined, title: l.muhurta, path: '/muhurta'),
            if (on('calendar')) (icon: Icons.celebration_outlined, title: l.festivals, path: '/festivals'),
            if (on('vastu')) (icon: Icons.home_work_outlined, title: l.vastu, path: '/vastu'),
          ],
        ),
        EntrySection(
          title: l.menuFamily,
          entries: [
            if (on('family_tithi'))
              (icon: Icons.local_florist_outlined, title: l.p17Ancestors, path: '/family/ancestors'),
            if (on('family_board')) (icon: Icons.group_outlined, title: l.p17Board, path: '/family/board'),
            if (on('baby_names')) (icon: Icons.child_care_outlined, title: l.p17Names, path: '/family/names'),
          ],
        ),
        EntrySection(
          title: l.menuExperts,
          entries: [
            if (on('purohit_booking') && !quiet)
              (icon: Icons.temple_hindu_outlined, title: l.p17BookPuja, path: '/rites'),
            if (on('puja') && !quiet) (icon: Icons.local_fire_department_outlined, title: l.pujaTitle, path: '/puja'),
            if (on('area_marketplace')) (icon: Icons.near_me_outlined, title: l.p17Nearby, path: '/nearby'),
            if (consultOpen(ref)) (icon: Icons.forum_outlined, title: l.consultTitle, path: '/consult'),
            if (on('second_opinion'))
              (icon: Icons.fact_check_outlined, title: l.p17SecondOpinion, path: '/second-opinion'),
            if (on('live_sessions')) (icon: Icons.live_tv_outlined, title: l.liveTitle, path: '/live'),
          ],
        ),
        EntrySection(
          title: l.menuShop,
          entries: [
            if (on('paid_reports')) (icon: Icons.description_outlined, title: l.paidReports, path: '/reports'),
            if (on('subscriptions')) (icon: Icons.workspace_premium_outlined, title: l.plans, path: '/plans'),
            if (on('store') && !quiet) (icon: Icons.storefront_outlined, title: l.storeTitle, path: '/store'),
          ],
        ),
        if (!mineFirst) mineSection,
      ],
    );
  }
}

/// Whether the signed-in person has applied as a partner: only they are shown the dashboard.
final isPartnerProvider = FutureProvider.autoDispose<bool>((ref) async {
  final api = ref.watch(apiProvider);
  if (!api.signedIn || !ref.watch(flagProvider('partner_signup'))) return false;
  try {
    return (await api.read('/partners/me', auth: true))['exists'] == true;
  } on ApiException {
    return false;
  }
});
