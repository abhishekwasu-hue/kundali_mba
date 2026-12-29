import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../../api.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../consult/common.dart';
import '../pages.dart';
import 'client.dart';
import 'common.dart';
import 'plan.dart';

/// Hands the PDF to the browser (download) or the phone (share sheet).
final shareReportProvider = Provider<Future<void> Function(Uint8List)>(
  (ref) => (bytes) async {
    await SharePlus.instance.share(
      ShareParams(
        files: [XFile.fromData(bytes, mimeType: 'application/pdf')],
        fileNameOverrides: ['vastu.pdf'],
        downloadFallbackEnabled: true,
      ),
    );
  },
);

class ReportTab extends ConsumerStatefulWidget {
  const ReportTab({super.key, required this.plan});

  /// The floor on the screen: the one a report is bought for, when it has an outline.
  final PlanController plan;

  String get propertyId => plan.propertyId;

  @override
  ConsumerState<ReportTab> createState() => _ReportState();
}

class _ReportState extends ConsumerState<ReportTab> with Busy {
  String? _session;
  bool _consent = false;

  Future<void> _share() async {
    final session = _session;
    if (session == null) return;
    await run(() => ref.read(vastuApiProvider).share(widget.propertyId, session), done: context.l.vastuShared);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return PageBody(
      maxWidth: 700,
      children: [
        if (ref.watch(flagProvider('vastu_report'))) _ReportPdf(plan: widget.plan),
        if (ref.watch(flagProvider('vastu_experts')))
          Panel(
            title: l.vastuShareExpert,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Semantics(container: true, child: Text(l.vastuShareHelp)),
                Loader<List<Json>>(
                  id: widget.propertyId,
                  load: () async => [
                    for (final s in await ref.read(vastuApiProvider).sessions())
                      if (s['as'] != 'astrologer') s,
                  ],
                  builder: (context, sessions) => sessions.isEmpty
                      ? Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Text(l.vastuNoSession),
                            if (consultOpen(ref)) ...[
                              const SizedBox(height: 8),
                              FilledButton.icon(
                                onPressed: () => context.push('/consult'),
                                icon: const Icon(Icons.support_agent_outlined),
                                label: Text(l.vastuFindExpert),
                              ),
                            ],
                          ],
                        )
                      : Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            const SizedBox(height: 8),
                            Pick<String>(
                              label: l.vastuSession,
                              hint: l.vastuChooseSession,
                              options: {
                                for (final s in sessions)
                                  '${s['id']}':
                                      '${s['astrologer_name']}'
                                      '${s['created_at'] == null ? '' : ' · ${formatDate('${s['created_at']}'.substring(0, 10), lang)}'}',
                              },
                              value: _session,
                              onChanged: (v) => setState(() => _session = v),
                            ),
                            const SizedBox(height: 4),
                            CheckboxListTile(
                              key: const ValueKey('shareConsent'),
                              contentPadding: EdgeInsets.zero,
                              controlAffinity: ListTileControlAffinity.leading,
                              value: _consent,
                              onChanged: (v) => setState(() => _consent = v ?? false),
                              title: Text(l.vastuShareConsent),
                            ),
                            Semantics(
                              container: true,
                              child: FilledButton(
                                key: const ValueKey('shareSend'),
                                onPressed: busy || !_consent || _session == null ? null : _share,
                                child: Text(l.vastuShareExpert),
                              ),
                            ),
                          ],
                        ),
                ),
              ],
            ),
          ),
      ],
    );
  }
}

/// The PDF report: downloaded once bought, else bought here through the paid-report orders. The price and whether it
/// is sold at all are the server's; with nothing bought and nothing on sale, nothing is shown.
class _ReportPdf extends ConsumerStatefulWidget {
  const _ReportPdf({required this.plan});

  final PlanController plan;

  @override
  ConsumerState<_ReportPdf> createState() => _ReportPdfState();
}

class _ReportPdfState extends ConsumerState<_ReportPdf> with Busy {
  final _coupon = TextEditingController();
  Map<String, dynamic>? _quote;
  int _balance = 0, _version = 0;

  /// Paid on the payment sheet, not yet confirmed by the server: not offered for sale again meanwhile.
  bool _paid = false;

  @override
  void dispose() {
    _coupon.dispose();
    super.dispose();
  }

  @override
  void onFailure(Object error) {
    final code = error is ApiException ? error.code : '';
    if (code == 'quoteExpired') setState(() => _quote = null);
    if (code == 'reportOrdered') {
      setState(() {
        _quote = null;
        _version++;
      });
    }
    if (code == 'priceUnavailable') {
      setState(() {
        _quote = null;
        _version++;
      });
    }
    super.onFailure(error);
  }

  Future<void> _download() => run(() async {
    final bytes = await ref.read(vastuApiProvider).reportPdf(widget.plan.propertyId, ref.read(settingsProvider).lang);
    await ref.read(shareReportProvider)(bytes);
  });

  Future<void> _price(Object? productId) => run(() async {
    final api = ref.read(apiProvider);
    if (!await confirmAdult(context, api)) return;
    final quote = await api.write('/quotes', {
      'platform': ref.read(platformProvider),
      'product': 'report',
      'product_id': productId,
      'coupon': _coupon.text.trim(),
    });
    var balance = 0;
    try {
      balance = reportCredit(await api.read('/me/wallet', auth: true), ref.read(platformProvider));
    } on ApiException {
      // the wallet button stays away
    }
    if (mounted) {
      setState(() {
        _quote = quote;
        _balance = balance;
      });
    }
  });

  /// [provider] is null when the wallet pays.
  Future<void> _order(PaymentProvider? provider) => run(() async {
    final api = ref.read(apiProvider);
    final plan = widget.plan;
    final quote = _quote!;
    await plan.flush(); // the report is written from what the server holds
    if (!mounted) return;
    late Map<String, dynamic> reply;
    final agreed = await withStorage(context, api, () async {
      reply = await api.order('/vastu/properties/${plan.propertyId}/report/orders', {
        'platform': ref.read(platformProvider),
        'coupon': _coupon.text.trim(),
        'lang': ref.read(settingsProvider).lang,
        if (plan.version > 0 && plan.outline.isNotEmpty) 'floor': plan.floor,
        'quote_id': quote['id'],
        'pay_with': provider == null ? 'wallet' : 'new_payment',
      }, '${provider == null ? 'wallet' : 'vastu'}-${quote['id']}');
    });
    if (!agreed) return;
    await provider?.pay(reply['payment'] as Map<String, dynamic>);
    if (!mounted) return;
    setState(() {
      _quote = null;
      _paid = true;
      _version++;
    });
    if (provider != null) toast(context.l.paymentConfirming);
    context.push('/reports/library').then((_) {
      if (mounted) setState(() => _version++);
    });
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Loader<Json>(
      id: '${widget.plan.propertyId}/$lang/$_version',
      load: () => ref.read(vastuApiProvider).reportOffer(widget.plan.propertyId, lang),
      builder: (context, offer) {
        final orders = jsonList(offer['orders']);
        final price = offer['price_paise'];
        final onSale = offer['on_sale'] == true && price is int;
        // an order whose payment may still arrive: the server knows of it also after this tab was left
        final waiting = offer['waiting'] == true;
        if (orders.isEmpty && !onSale && !_paid && !waiting) return const SizedBox.shrink();
        final quote = _quote;
        final refresh = TextButton.icon(
          onPressed: () => setState(() => _version++),
          icon: const Icon(Icons.refresh),
          label: Text(l.refresh),
        );
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Panel(
              title: l.vastuReport,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(l.vastuReportHelp),
                  const SizedBox(height: 8),
                  if (orders.firstOrNull?['status'] == 'ready')
                    FilledButton.icon(
                      key: const ValueKey('pdf'),
                      onPressed: busy ? null : _download,
                      icon: const Icon(Icons.picture_as_pdf_outlined),
                      label: Text(l.vastuDownloadReport),
                    )
                  else if (orders.isNotEmpty) ...[
                    Text(orders.first['status'] == 'failed' ? l.orderFailed : l.orderPreparing),
                    refresh,
                  ] else if (_paid || waiting) ...[
                    Text(_paid ? l.paymentConfirming : l.vastuOrderWaiting),
                    refresh,
                  ] else ...[
                    Text('${money(price, lang)} · ${l.taxAtCheckout}', style: context.text.titleSmall),
                    const SizedBox(height: 8),
                    if (ref.watch(flagProvider('coupons')))
                      TextField(
                        buildCounter: localCounter,
                        controller: _coupon,
                        maxLength: 32,
                        decoration: InputDecoration(labelText: l.couponOptional),
                        onChanged: (_) {
                          if (_quote != null) setState(() => _quote = null);
                        },
                      ),
                    FilledButton(
                      key: const ValueKey('buyVastu'),
                      onPressed: busy ? null : () => _price(offer['product_id']),
                      child: Text(l.seePrice),
                    ),
                  ],
                ],
              ),
            ),
            if (quote != null && orders.isEmpty && !waiting)
              QuotePanel(
                quote: quote,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    PayStep(quote: quote, onPay: busy ? null : _order),
                    if (_balance >= (quote['total_paise'] as int)) ...[
                      const SizedBox(height: 12),
                      OutlinedButton.icon(
                        onPressed: busy ? null : () => _order(null),
                        icon: const Icon(Icons.account_balance_wallet_outlined),
                        label: Text(l.payFromWallet(money(_balance, lang))),
                      ),
                    ],
                  ],
                ),
              ),
          ],
        );
      },
    );
  }
}
