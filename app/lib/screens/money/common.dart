import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../trust/trust.dart' show quietProvider;
import '../../api.dart';
import '../../generated/strings.g.dart';
import '../consult/common.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../account.dart';
import '../free/entry.dart';

/// The services paid for from the wallet.
const rechargeFlags = ['consult_chat', 'consult_voice', 'consult_video'];

final rechargeOpenProvider = Provider<bool>((ref) => rechargeFlags.any((f) => ref.watch(flagProvider(f))));

/// What the account already holds. It stays reachable with the module switched off. A guest holds nothing.
final holdingsProvider = FutureProvider.autoDispose<Set<String>>((ref) async {
  final api = ref.watch(apiProvider);
  if (!api.signedIn) return {};
  Future<bool> has(String path, bool Function(Map<String, dynamic>) found) async {
    try {
      return found(await api.read(path, auth: true));
    } on ApiException {
      return false;
    }
  }

  bool items(Map<String, dynamic> r) => (r['items'] as List? ?? const []).isNotEmpty;
  final held = await Future.wait([
    has('/me/invoices', items),
    has('/reports/orders', items),
    has('/me/subscription', (r) => r['subscription'] != null),
    has('/me/wallet', (r) => (r['balance_paise'] as int? ?? 0) > 0),
    has('/sessions', items),
    has('/store/orders', items),
    has('/bookings?as=user', items),
  ]);
  return {
    for (final (i, name) in ['invoices', 'reports', 'subscription', 'wallet', 'consults', 'orders', 'bookings'].indexed)
      if (held[i]) name,
  };
});

/// Rupees in the reader's digits, grouped the Indian way (1,00,000). [whole] leaves out a zero paise part.
String money(Object? paise, String lang, {bool whole = false}) {
  final value = paise as int? ?? 0;
  final sign = value < 0 ? '-' : '';
  final amount = value.abs();
  var rupees = '${amount ~/ 100}';
  if (rupees.length > 3) {
    final head = rupees.substring(0, rupees.length - 3).replaceAll(RegExp(r'\B(?=(\d{2})+$)'), ',');
    rupees = '$head,${rupees.substring(rupees.length - 3)}';
  }
  final rest = whole && amount % 100 == 0 ? '' : '.${'${amount % 100}'.padLeft(2, '0')}';
  return '$sign₹${digits('$rupees$rest', lang)}';
}

/// A server time as "29 December 2026" on the reader's clock.
String longDay(Object? iso, String lang) {
  final at = DateTime.tryParse('$iso')?.toLocal();
  return at == null ? '$iso' : formatDate(at.toIso8601String(), lang);
}

/// Cards side by side where there is room for them, one under the other on a phone.
class CardGrid extends StatelessWidget {
  const CardGrid({super.key, required this.children});

  final List<Widget> children;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final columns = box.maxWidth >= 900 ? 3 : (box.maxWidth >= 620 ? 2 : 1);
      final width = (box.maxWidth - 8 * (columns - 1)) / columns;
      return Wrap(
        spacing: 8,
        children: [for (final child in children) SizedBox(width: width, child: child)],
      );
    },
  );
}

/// 'career' -> the string key 'reportCareer'; used where the server sends only an id.
String itemKey(String kind, Object? id) {
  final s = '$id';
  return s.isEmpty ? kind : '$kind${s[0].toUpperCase()}${s.substring(1)}';
}

/// The entries to money screens: nothing for a module that is off, unless the account already holds something there.
class MoneyLinks extends ConsumerWidget {
  const MoneyLinks({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final held = ref.watch(holdingsProvider).value ?? const <String>{};
    final reports = ref.watch(flagProvider('paid_reports'));
    final plans = ref.watch(flagProvider('subscriptions'));
    final recharge = ref.watch(rechargeOpenProvider);
    final consult = consultOpen(ref);
    final store = ref.watch(flagProvider('store'));
    final puja = ref.watch(flagProvider('puja'));
    // after words of distress nothing is offered for sale; the orders already placed stay reachable
    final quiet = ref.watch(quietProvider).value ?? false;
    final live = ref.watch(flagProvider('live_sessions'));
    final entries = [
      if (store && !quiet) (Icons.storefront_outlined, l.storeTitle, '/store'),
      if (puja && !quiet) (Icons.temple_hindu_outlined, l.pujaTitle, '/puja'),
      if (live) (Icons.live_tv_outlined, l.liveTitle, '/live'),
      if (store || puja || held.contains('orders')) (Icons.shopping_bag_outlined, l.storeOrders, '/store/orders'),
      if (consult) (Icons.forum_outlined, l.consultTitle, '/consult'),
      if (consult || held.contains('consults')) (Icons.history, l.consultHistory, '/consult/history'),
      if (reports) (Icons.menu_book_outlined, l.paidReports, '/reports'),
      if (reports || held.contains('reports')) (Icons.library_books_outlined, l.myReports, '/reports/library'),
      if (plans) (Icons.workspace_premium_outlined, l.plans, '/plans'),
      if (held.contains('subscription')) (Icons.autorenew, l.mySubscription, '/subscription'),
      if (plans || held.contains('subscription')) (Icons.notifications_active_outlined, l.upd_title, '/updates'),
      if (recharge || held.contains('wallet')) (Icons.account_balance_wallet_outlined, l.wallet, '/wallet'),
      if (held.contains('bookings')) (Icons.event_note_outlined, l.p17MyBookings, '/bookings'),
      if (held.contains('invoices')) (Icons.receipt_long_outlined, l.invoices, '/invoices'),
    ];
    if (entries.isEmpty) return const SizedBox.shrink();
    return Panel(
      child: Column(
        children: [
          for (final (icon, title, path) in entries)
            ListTile(
              leading: Icon(icon),
              title: Text(title),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push(path),
            ),
        ],
      ),
    );
  }
}

/// Buying needs an account. Shows the sign-in form until there is one.
class AccountGate extends ConsumerStatefulWidget {
  const AccountGate({super.key, required this.builder});

  final WidgetBuilder builder;

  @override
  ConsumerState<AccountGate> createState() => _AccountGateState();
}

class _AccountGateState extends ConsumerState<AccountGate> {
  @override
  Widget build(BuildContext context) => ref.read(apiProvider).signedIn
      ? widget.builder(context)
      : Panel(
          title: context.l.signInFirst,
          child: SignInForm(onDone: () => setState(() {})),
        );
}

/// Asks a signed-in person once to confirm being 18 or older. False when they did not.
Future<bool> confirmAdult(BuildContext context, Api api) async {
  if ((await api.me())['age_confirmed'] == true) return true;
  if (!context.mounted) return false;
  final l = context.l;
  if (!await confirm(context, l.ageTitle, l.ageAsk, l.ageYes)) return false;
  await api.patchMe({'age_confirmed': true});
  return true;
}

/// The server's quote: price, tax, total and refund terms, all shown before anything is paid.
class QuotePanel extends ConsumerWidget {
  const QuotePanel({super.key, required this.quote, required this.child, this.item, this.period, this.renewal});

  final Map<String, dynamic> quote;

  /// What is being bought, for how long, and how it renews, in the server's words and numbers.
  final String? item, period, renewal;

  /// The pay step.
  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget row(String label, String value, {bool bold = false}) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Expanded(child: Text(label, style: bold ? context.text.titleMedium : null)),
          const SizedBox(width: 12),
          Text(value, style: bold ? context.text.titleMedium : null),
        ],
      ),
    );
    final rate = (quote['tax_rate_bps'] as int? ?? 0) / 100;
    final percent = digits(rate == rate.roundToDouble() ? rate.toInt() : rate, lang);
    final discount = quote['discount_paise'] as int? ?? 0;
    return Panel(
      title: l.priceSummary,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (item != null) Text(item!, key: const ValueKey('quoteItem'), style: context.text.titleMedium),
          if (period != null) Text(period!),
          if (item != null) const Divider(),
          row(l.price, money(quote['price_paise'], lang)),
          if (discount > 0) row(l.discount, money(-discount, lang)),
          row(
            quote['tax_inclusive'] == true ? l.taxIncluded(percent) : l.taxAdded(percent),
            money(quote['tax_paise'], lang),
          ),
          const Divider(),
          row(l.total, money(quote['total_paise'], lang), bold: true),
          const SizedBox(height: 8),
          Text(l.refundTerms, style: context.text.titleSmall),
          Text(lookup(l, '${quote['refund_terms']}')),
          const SizedBox(height: 16),
          if (renewal != null) ...[
            Text(renewal!, key: const ValueKey('quoteRenewal'), style: context.text.titleSmall),
            const SizedBox(height: 8),
          ],
          child,
        ],
      ),
    );
  }
}

/// The pay button for the quote's path, or the plain statement that this path cannot take money yet.
class PayStep extends ConsumerWidget {
  const PayStep({super.key, required this.quote, required this.onPay});

  final Map<String, dynamic> quote;
  final ValueChanged<PaymentProvider>? onPay;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final path = '${quote['path']}';
    final provider = providerFor(ref.watch(paymentProvidersProvider), quote, ref.watch(platformProvider));
    if (provider == null) {
      return Row(
        children: [
          const Icon(Icons.info_outline),
          const SizedBox(width: 8),
          Expanded(child: Text(path == 'blocked' ? l.paymentPathBlocked : l.paymentsNotYet)),
        ],
      );
    }
    return FilledButton(
      onPressed: onPay == null ? null : () => onPay!(provider),
      child: Text(l.payAmount(money(quote['total_paise'], lang))),
    );
  }
}

/// The credit of `/me/wallet` that may pay for a report on this platform (the server's money rules); an older
/// server says only the whole balance.
int reportCredit(Map<String, dynamic> wallet, String platform) {
  final usable = (wallet['usable'] as Map<String, dynamic>?)?['report'] as Map<String, dynamic>?;
  return (usable == null ? wallet['balance_paise'] : usable[platform]) as int? ?? 0;
}
