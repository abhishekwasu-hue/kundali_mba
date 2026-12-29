import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'common.dart';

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

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final open = ref.watch(rechargeOpenProvider);
    final quote = _quote;
    return Shell(
      title: l.wallet,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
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
                        Wrap(
                          spacing: 8,
                          runSpacing: 8,
                          children: [
                            for (final p in rechargePacks)
                              OutlinedButton(onPressed: busy ? null : () => _choose(p), child: Text(money(p, lang))),
                          ],
                        ),
                      ],
                    ),
                  ),
                if (open && quote != null)
                  Reveal(
                    key: ObjectKey(quote),
                    child: QuotePanel(
                      quote: quote,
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
