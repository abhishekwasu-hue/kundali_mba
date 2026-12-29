import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'common.dart';
import 'paged.dart';

/// The amounts offered, in paise. The server has no list of packs; it checks the amount against its own limits.
const rechargePacks = [10000, 20000, 50000, 100000];

class WalletScreen extends ConsumerStatefulWidget {
  const WalletScreen({super.key});

  @override
  ConsumerState<WalletScreen> createState() => _WalletScreenState();
}

class _WalletScreenState extends ConsumerState<WalletScreen> with Busy {
  static const _funding = {'promo': 'creditPromo', 'play': 'creditPlay', 'session_credit': 'session'};
  Map<String, dynamic>? _quote;
  int _version = 0;
  int? _picked;

  /// Money kept only for one-to-one sessions with a person (phones; a browser needs no such split).
  bool _sessionsOnly = false;

  Future<void> _choose(int paise) async {
    final api = ref.read(apiProvider);
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      final quote = await api.write('/quotes', {
        'platform': ref.read(platformProvider),
        'product': _sessionsOnly ? 'session_credit' : 'wallet_recharge',
        'amount_paise': paise,
      });
      if (mounted) setState(() => _quote = quote);
    });
  }

  Future<void> _pay(PaymentProvider provider) async {
    final quote = _quote!;
    await run(() async {
      final intent = await ref.read(apiProvider).order('/me/wallet/recharges', {
        'quote_id': quote['id'],
      }, 'recharge-${quote['id']}');
      await provider.pay(intent);
      // the credit appears once the server has verified the payment
      if (mounted) {
        toast(context.l.paymentConfirming);
        setState(() {
          _quote = null;
          _version++;
        });
      }
    });
  }

  Widget _pack(int paise, bool picked, String lang) {
    final style = picked
        ? OutlinedButton.styleFrom(
            backgroundColor: Theme.of(context).colorScheme.primaryContainer,
            foregroundColor: Theme.of(context).colorScheme.onPrimaryContainer,
          )
        : null;
    return Semantics(
      selected: picked,
      child: OutlinedButton(
        style: style,
        onPressed: busy
            ? null
            : () {
                setState(() => _picked = paise);
                _choose(paise);
              },
        child: Text(money(paise, lang, whole: true)),
      ),
    );
  }

  Widget _entry(BuildContext context, Map<String, dynamic> t, String lang) {
    final l = context.l;
    final amount = t['amount_paise'] as int;
    return ListTile(
      contentPadding: EdgeInsets.zero,
      title: Text(switch (t['kind']) {
        'recharge' => l.txnRecharge,
        'spend' => l.txnSpend,
        'hold' => l.txnHold,
        'release' => l.txnRelease,
        'refund' || 'refund_release' => l.txnRefund,
        'refund_hold' => l.txnSentForRefund,
        'clawback' => l.txnTakenBack,
        'promo_grant' => l.creditPromo,
        _ => l.txnAdjustment,
      }),
      subtitle: Text(longDay(t['at'], lang)),
      trailing: Text('${amount > 0 ? '+' : ''}${money(amount, lang)}', style: context.text.titleMedium),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final open = ref.watch(rechargeOpenProvider);
    final quote = _quote;
    // a screen that needs money for something says how much: /wallet?need=<paise>
    final needed = GoRouter.maybeOf(context) == null
        ? 0
        : int.tryParse(GoRouterState.of(context).uri.queryParameters['need'] ?? '') ?? 0;
    final suggested = needed > 0 ? rechargePacks.where((p) => p >= needed).firstOrNull : null;
    return Shell(
      title: l.wallet,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.walletUse),
                Loader<Map<String, dynamic>>(
                  id: '$_version',
                  load: () => ref.read(apiProvider).read('/me/wallet', auth: true),
                  builder: (context, wallet) => Panel(
                    title: l.walletBalanceTitle,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(money(wallet['balance_paise'], lang), style: context.text.headlineMedium),
                        for (final lot in (wallet['lots'] as List).cast<Map<String, dynamic>>())
                          Padding(
                            padding: const EdgeInsets.only(top: 4),
                            child: Text(
                              '${switch (_funding[lot['funding']]) {
                                'creditPromo' => l.creditPromo,
                                'creditPlay' => l.creditPlay,
                                'session' => l.p17SessionCredit,
                                _ => l.creditAdded,
                              }}: ${money(lot['remaining_paise'], lang)}',
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
                if (open)
                  Panel(
                    title: l.addMoney,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        if (ref.watch(platformProvider) != 'web')
                          SwitchListTile(
                            key: const ValueKey('sessionCredit'),
                            contentPadding: EdgeInsets.zero,
                            title: Text(l.p17SessionCredit),
                            subtitle: Text(l.p17SessionCreditHelp),
                            value: _sessionsOnly,
                            onChanged: (v) => setState(() {
                              _sessionsOnly = v;
                              _quote = null;
                            }),
                          ),
                        if (needed > 0)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 8),
                            child: Text(l.walletNeeded(money(needed, lang)), style: context.text.titleSmall),
                          ),
                        Wrap(
                          spacing: 8,
                          runSpacing: 8,
                          children: [for (final p in rechargePacks) _pack(p, p == (_picked ?? suggested), lang)],
                        ),
                      ],
                    ),
                  ),
                if (open && quote != null)
                  Reveal(
                    key: ObjectKey(quote),
                    child: QuotePanel(
                      quote: quote,
                      item: l.walletAddItem(money(quote['price_paise'], lang, whole: true)),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          if (switch (quote['credit_buys']) {
                                'realtime' => l.creditBuysRealtime,
                                'web' => l.creditBuysWeb,
                                'play' => l.creditBuysPlay,
                                _ => null,
                              }
                              case final String buys)
                            Padding(padding: const EdgeInsets.only(bottom: 12), child: Text(buys)),
                          PayStep(quote: quote, onPay: busy ? null : _pay),
                        ],
                      ),
                    ),
                  ),
                TextButton(onPressed: () => context.push('/invoices'), child: Text(l.invoices)),
                Panel(
                  title: l.walletHistory,
                  child: PagedList(
                    key: ValueKey('history_$_version'),
                    path: '/me/wallet/history',
                    empty: l.walletNoHistory,
                    compact: true,
                    itemBuilder: (context, t) => _entry(context, t, lang),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  @override
  void onFailure(Object error) {
    if (error is ApiException && error.code == 'quoteExpired') setState(() => _quote = null);
    super.onFailure(error);
  }
}
