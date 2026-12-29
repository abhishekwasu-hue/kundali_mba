import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../l10n/gen/app_localizations.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../account.dart';
import '../free/entry.dart';
import '../pages.dart';
import 'common.dart';

class PlansScreen extends ConsumerStatefulWidget {
  const PlansScreen({super.key});

  @override
  ConsumerState<PlansScreen> createState() => _PlansScreenState();
}

/// What can be bought comes first, and the yearly plan before the monthly one (change order 16, S4.6).
List<Map<String, dynamic>> _ordered(List<Map<String, dynamic>> plans) {
  int rank(Map<String, dynamic> p) => (p['on_sale'] == true ? 0 : 2) + ((p['period_days'] as int) > 31 ? 0 : 1);
  return [for (var r = 0; r < 4; r++) ...plans.where((p) => rank(p) == r)];
}

/// What a plan of the subscription service gives; its prices include GST. Null for any other plan.
String? _about(AppLocalizations l, Object? name) => switch (name) {
  'planSeva' => l.upd_planSeva_about,
  'planSevaPlus' => l.upd_planSevaPlus_about,
  'planFamily' => l.upd_planFamily_about,
  _ => null,
};

class _PlansScreenState extends ConsumerState<PlansScreen> with Busy {
  Map<String, dynamic>? _quote;
  final _coupon = TextEditingController();

  @override
  void dispose() {
    _coupon.dispose();
    super.dispose();
  }

  @override
  void onFailure(Object error) {
    if (error is ApiException && error.code == 'quoteExpired') setState(() => _quote = null);
    super.onFailure(error);
  }

  Future<void> _choose(String plan) async {
    final api = ref.read(apiProvider);
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      final quote = await api.write('/quotes', {
        'platform': ref.read(platformProvider),
        'product': 'subscription',
        'product_id': plan,
        'coupon': _coupon.text.trim(),
      });
      if (mounted) setState(() => _quote = quote);
    });
  }

  Future<void> _pay(PaymentProvider provider) async {
    final quote = _quote!;
    await run(() async {
      final reply = await ref.read(apiProvider).order('/subscriptions', {
        'platform': ref.read(platformProvider),
        'plan_id': quote['product_id'],
        'quote_id': quote['id'],
        'coupon': quote['coupon'] ?? '',
      }, 'subscribe-${quote['id']}');
      await provider.pay(reply['payment'] as Map<String, dynamic>);
      if (mounted) {
        toast(context.l.paymentConfirming);
        context.go('/subscription');
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final signedIn = ref.read(apiProvider).signedIn;
    final quote = _quote;
    return Shell(
      title: l.plans,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: '',
            load: () => ref.read(apiProvider).read('/plans'),
            builder: (context, reply) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final plan in _ordered((reply['items'] as List).cast<Map<String, dynamic>>()))
                  Panel(
                    title: lookup(l, '${plan['name']}'),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        if (_about(l, plan['name']) case final about?) Text(about),
                        if (plan['on_sale'] == true) ...[
                          Text(
                            '${money(plan['price_paise'], lang)} · ${l.everyDays(digits(plan['period_days'] as int, lang))}',
                            style: context.text.titleSmall,
                          ),
                          Text(_about(l, plan['name']) == null ? l.taxAtCheckout : l.upd_gst),
                          const SizedBox(height: 8),
                          if (signedIn)
                            FilledButton(
                              key: ValueKey('plan_${plan['id']}'),
                              onPressed: busy ? null : () => _choose('${plan['id']}'),
                              child: Text(l.choosePlan),
                            ),
                        ] else
                          Text(l.priceUnavailable),
                      ],
                    ),
                  ),
              ],
            ),
          ),
          if (signedIn && ref.watch(flagProvider('coupons')))
            TextField(
              controller: _coupon,
              maxLength: 32,
              decoration: InputDecoration(labelText: l.couponOptional),
              onChanged: (_) {
                if (_quote != null) setState(() => _quote = null);
              },
            ),
          if (!signedIn)
            Panel(
              title: l.signInFirst,
              child: SignInForm(onDone: () => setState(() {})),
            ),
          if (quote != null)
            Reveal(
              key: ObjectKey(quote),
              child: QuotePanel(
                quote: quote,
                child: PayStep(quote: quote, onPay: busy ? null : _pay),
              ),
            ),
          if (signedIn) TextButton(onPressed: () => context.push('/subscription'), child: Text(l.mySubscription)),
        ],
      ),
    );
  }
}

/// The running plan and its cancellation. Open with the module off too.
class SubscriptionScreen extends ConsumerStatefulWidget {
  const SubscriptionScreen({super.key});

  @override
  ConsumerState<SubscriptionScreen> createState() => _SubscriptionScreenState();
}

class _SubscriptionScreenState extends ConsumerState<SubscriptionScreen> with Busy {
  static const _status = {
    'active': 'subActive',
    'pending': 'orderAwaitingPayment',
    'cancelled': 'subCancelled',
    'expired': 'subEnded',
    'halted': 'subHalted',
  };
  int _version = 0;

  Future<void> _cancel() async {
    final l = context.l;
    if (!await confirm(context, l.cancelSubscription, l.cancelSubscriptionAsk, l.cancelSubscription)) return;
    final api = ref.read(apiProvider);
    if (await run(() => api.write('/me/subscription/cancel', const {}))) setState(() => _version++);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.mySubscription,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: '$_version',
              load: () => ref.read(apiProvider).read('/me/subscription', auth: true),
              builder: (context, reply) {
                final sub = reply['subscription'] as Map<String, dynamic>?;
                if (sub == null) return Notice(icon: Icons.autorenew, message: l.noSubscription);
                final stopping = sub['cancel_at_period_end'] == true;
                final end = sub['period_end'];
                return Panel(
                  title: lookup(l, itemKey('plan', sub['plan_id'])),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(lookup(l, _status[sub['status']] ?? 'subEnded')),
                      if (end != null && sub['status'] == 'active')
                        Text(stopping ? l.endsOn(day(end, lang)) : l.renewsOn(day(end, lang))),
                      if (sub['status'] == 'active' && !stopping) ...[
                        const SizedBox(height: 12),
                        if (sub['path'] == 'gateway')
                          OutlinedButton(onPressed: busy ? null : _cancel, child: Text(l.cancelSubscription))
                        else
                          Text(l.cancelInStore),
                      ],
                    ],
                  ),
                );
              },
            ),
          ),
          if (ref.watch(flagProvider('subscriptions'))) ...[
            TextButton(onPressed: () => context.push('/plans'), child: Text(l.plans)),
            TextButton(onPressed: () => context.push('/updates'), child: Text(l.upd_title)),
          ],
        ],
      ),
    );
  }
}
