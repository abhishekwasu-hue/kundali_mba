import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../../api.dart';
import '../../charts/doc_chart.dart';
import '../../complete_model.dart';
import '../../generated/strings.g.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../../widgets/complete_form.dart';
import '../account.dart';
import '../free/entry.dart';
import '../pages.dart';
import 'common.dart';
import 'paged.dart';

/// Hands a finished PDF to the browser (download) or the phone (share sheet).
final savePdfProvider = Provider<Future<void> Function(Uint8List, String)>(
  (ref) => (bytes, name) async {
    await SharePlus.instance.share(
      ShareParams(
        files: [XFile.fromData(bytes, mimeType: 'application/pdf')],
        fileNameOverrides: [name],
        downloadFallbackEnabled: true,
      ),
    );
  },
);

class CatalogueScreen extends ConsumerWidget {
  const CatalogueScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.paidReports,
      child: PageBody(
        maxWidth: 1000,
        children: [
          Loader<Map<String, dynamic>>(
            id: '',
            load: () => ref.read(apiProvider).read('/reports/catalogue'),
            builder: (context, reply) {
              final items = (reply['items'] as List).cast<Map<String, dynamic>>();
              final later = items.where((i) => i['on_sale'] != true).toList();
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  CardGrid(
                    children: [
                      for (final item in items.where((i) => i['on_sale'] == true))
                        Panel(
                          title: lookup(l, '${item['name']}'),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              Text(lookup(l, '${item['about']}')),
                              const SizedBox(height: 12),
                              Text(money(item['price_paise'], lang, whole: true), style: context.text.titleMedium),
                              Text(l.taxAtCheckout, style: context.text.bodySmall),
                              const SizedBox(height: 8),
                              FilledButton(
                                key: ValueKey('buy_${item['id']}'),
                                onPressed: () => context.push('/reports/order/${item['id']}'),
                                child: Text(l.orderReport),
                              ),
                            ],
                          ),
                        ),
                    ],
                  ),
                  if (later.isNotEmpty)
                    Panel(
                      title: l.comingLater,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(l.priceUnavailable),
                          for (final item in later) Text('• ${lookup(l, '${item['name']}')}'),
                        ],
                      ),
                    ),
                ],
              );
            },
          ),
          TextButton(onPressed: () => context.push('/reports/library'), child: Text(l.myReports)),
        ],
      ),
    );
  }
}

class OrderScreen extends ConsumerStatefulWidget {
  const OrderScreen({super.key, required this.reportId});

  final String reportId;

  @override
  ConsumerState<OrderScreen> createState() => _OrderScreenState();
}

class _OrderScreenState extends ConsumerState<OrderScreen> {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l, reportId = widget.reportId;
    return Shell(
      title: lookup(l, itemKey('report', reportId)) == l.somethingWrong
          ? l.paidReports
          : lookup(l, itemKey('report', reportId)),
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<(Map<String, dynamic>, List<Map<String, dynamic>>, int)>(
              id: '$reportId$_version',
              load: () async {
                final api = ref.read(apiProvider);
                final items = ((await api.read('/reports/catalogue'))['items'] as List).cast<Map<String, dynamic>>();
                final item = items.firstWhere(
                  (i) => i['id'] == reportId,
                  orElse: () => throw ApiException('not found', 404),
                );
                final wallet = await api.read('/me/wallet', auth: true);
                return (item, await api.profiles(), reportCredit(wallet, ref.read(platformProvider)));
              },
              builder: (context, data) => _OrderForm(
                key: ValueKey(_version),
                item: data.$1,
                profiles: data.$2,
                balance: data.$3,
                onAddProfile: () async {
                  await context.push('/profiles/new');
                  if (mounted) setState(() => _version++);
                },
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _OrderForm extends ConsumerStatefulWidget {
  const _OrderForm({
    super.key,
    required this.item,
    required this.profiles,
    required this.balance,
    required this.onAddProfile,
  });

  final VoidCallback onAddProfile;

  final Map<String, dynamic> item;
  final List<Map<String, dynamic>> profiles;
  final int balance;

  @override
  ConsumerState<_OrderForm> createState() => _OrderFormState();
}

class _OrderFormState extends ConsumerState<_OrderForm> with Busy {
  late String? _profile = widget.profiles.firstOrNull?['id'] as String?;
  final _questions = [TextEditingController()];
  final _coupon = TextEditingController();
  Map<String, dynamic>? _quote;

  /// What the price was asked for. An order is sent once for each price, so another choice needs a new one.
  String _quotedFor = '';
  String get _choices => jsonEncode([_profile, _asked, _coupon.text.trim(), _style, _kp, _lalkitab]);
  String _style = 'north';
  bool _kp = true, _lalkitab = true;
  bool get _complete => widget.item['id'] == 'complete';
  bool get _patrika => _complete || widget.item['id'] == 'detailed';

  /// The optional details of the complete patrika, as typed, for each profile looked at.
  final _details = <String, Map<String, dynamic>>{};

  Map<String, dynamic> get _chosen => widget.profiles.firstWhere((p) => p['id'] == _profile);
  Map<String, dynamic> get _form => _details.putIfAbsent(_profile!, () => completeForm(_chosen['complete']));
  int get _max => widget.item['max_questions'] as int? ?? 0;

  @override
  void dispose() {
    for (final c in [..._questions, _coupon]) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  void onFailure(Object error) {
    if (error is ApiException && error.code == 'quoteExpired') setState(() => _quote = null);
    super.onFailure(error);
  }

  List<String> get _asked => [
    for (final c in _questions)
      if (_max > 0 && c.text.trim().isNotEmpty) c.text.trim(),
  ];

  /// Null when the order is complete, otherwise what is missing.
  String? get _missing {
    final l = context.l;
    if (_profile == null) return l.chooseProfile;
    if (_max > 0 && _asked.isEmpty) return l.questionNeeded;
    if (_asked.any((q) => q.length < 3)) return l.questionShort;
    if (_complete && completeProblems(_form).isNotEmpty) return l.cpFix;
    return null;
  }

  /// The details typed here belong to the profile: the report is written from what is saved there. False when the
  /// person did not agree to keeping them.
  Future<bool> _saveDetails(Api api) async {
    if (!_complete) return true;
    final profile = _chosen, details = completeOf(_form);
    if (jsonEncode(details) == jsonEncode(completeOf(completeForm(profile['complete'])))) return true;
    final saved = await withStorage(
      context,
      api,
      () => api.writeProfile(_profile, {...profileBody(profile), 'complete': details}),
    );
    if (saved) profile['complete'] = details;
    return saved;
  }

  Future<void> _price() async {
    if (_missing case final missing?) return toast(missing);
    final api = ref.read(apiProvider), choices = _choices;
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      if (!await _saveDetails(api) || !mounted) return;
      final quote = await api.write('/quotes', {
        'platform': ref.read(platformProvider),
        'product': 'report',
        'product_id': widget.item['id'],
        'coupon': _coupon.text.trim(),
      });
      _quotedFor = choices;
      if (mounted) setState(() => _quote = quote);
    });
  }

  /// [provider] is null when the wallet pays.
  Future<void> _order(PaymentProvider? provider) async {
    if (_missing case final missing?) return toast(missing);
    if (_quotedFor != _choices) {
      final shown = jsonEncode({..._quote!}..removeWhere((k, _) => k == 'id' || k == 'expires_at'));
      setState(() => _quote = null);
      await _price();
      if (!mounted || _quote == null) return;
      // another price is shown first; the person presses again
      if (jsonEncode({..._quote!}..removeWhere((k, _) => k == 'id' || k == 'expires_at')) != shown) return;
    }
    final quote = _quote!;
    await run(() async {
      final api = ref.read(apiProvider);
      if (!await _saveDetails(api) || !mounted) return;
      final reply = await api.order('/reports/orders', {
        'platform': ref.read(platformProvider),
        'report_id': widget.item['id'],
        'profile_ids': [_profile],
        'questions': [
          for (final q in _asked) {'text': q},
        ],
        'coupon': _coupon.text.trim(),
        if (_patrika) ...{'chart_style': _style, 'kp': _kp, 'lalkitab': _lalkitab},
        'lang': ref.read(settingsProvider).lang,
        'quote_id': quote['id'],
        'pay_with': provider == null ? 'wallet' : 'new_payment',
      }, '${provider == null ? 'wallet' : 'report'}-${quote['id']}');
      await provider?.pay(reply['payment'] as Map<String, dynamic>);
      if (mounted) {
        if (provider != null) toast(context.l.paymentConfirming);
        context.go('/reports/library');
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final quote = _quote;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Panel(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (widget.profiles.isEmpty) ...[
                Text(l.noProfileForReport),
                const SizedBox(height: 8),
                OutlinedButton(onPressed: widget.onAddProfile, child: Text(l.profiles)),
              ] else
                DropdownButtonFormField<String>(
                  initialValue: _profile,
                  isExpanded: true,
                  itemHeight: null, // a long name takes a second line instead of being cut
                  decoration: InputDecoration(labelText: l.chooseProfile),
                  items: [
                    for (final p in widget.profiles) DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                  ],
                  onChanged: (v) => setState(() => _profile = v),
                ),
              if (_max > 0) ...[
                for (var i = 0; i < _questions.length; i++)
                  Padding(
                    padding: const EdgeInsets.only(top: 12),
                    child: TextField(
                      buildCounter: localCounter,
                      controller: _questions[i],
                      maxLength: 300,
                      minLines: 1,
                      maxLines: 4,
                      decoration: InputDecoration(labelText: l.yourQuestion),
                    ),
                  ),
                if (_questions.length < _max)
                  TextButton.icon(
                    onPressed: () => setState(() => _questions.add(TextEditingController())),
                    icon: const Icon(Icons.add),
                    label: Text(l.addQuestion),
                  ),
              ],
              if (_complete && _profile != null) ...[
                const SizedBox(height: 12),
                CompleteDetails(
                  key: ValueKey('details_$_profile'),
                  form: _form,
                  lang: lang,
                  onChanged: () => setState(() {}),
                ),
              ],
              if (_patrika) ...[
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: _style,
                  isExpanded: true,
                  decoration: InputDecoration(labelText: l.dpChartStyle),
                  items: [
                    for (final s in chartStyles)
                      DropdownMenuItem(
                        value: s,
                        child: Text(switch (s) {
                          'south' => l.dpSouth,
                          'east' => l.dpEast,
                          _ => l.dpNorth,
                        }),
                      ),
                  ],
                  onChanged: (v) => _style = v!,
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(l.dpIncludeKp),
                  value: _kp,
                  onChanged: (v) => setState(() => _kp = v),
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(l.dpIncludeLalKitab),
                  value: _lalkitab,
                  onChanged: (v) => setState(() => _lalkitab = v),
                ),
              ],
              const SizedBox(height: 12),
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
              const SizedBox(height: 8),
              FilledButton(onPressed: busy || widget.profiles.isEmpty ? null : _price, child: Text(l.seePrice)),
            ],
          ),
        ),
        if (quote != null)
          Reveal(
            key: ObjectKey(quote),
            child: QuotePanel(
              quote: quote,
              item: lookup(l, '${widget.item['name']}'),
              period: _profile == null ? null : '${_chosen['name']}',
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  PayStep(quote: quote, onPay: busy ? null : _order),
                  if (widget.balance >= (quote['total_paise'] as int)) ...[
                    const SizedBox(height: 12),
                    OutlinedButton.icon(
                      onPressed: busy ? null : () => _order(null),
                      icon: const Icon(Icons.account_balance_wallet_outlined),
                      label: Text(l.payFromWallet(money(widget.balance, lang))),
                    ),
                  ],
                ],
              ),
            ),
          ),
      ],
    );
  }
}

/// Every report this account ordered, with the PDF of the finished ones. Open with the module off too.
class LibraryScreen extends ConsumerStatefulWidget {
  const LibraryScreen({super.key});

  @override
  ConsumerState<LibraryScreen> createState() => _LibraryScreenState();
}

class _LibraryScreenState extends ConsumerState<LibraryScreen> with Busy {
  static const _status = {
    'awaiting_payment': 'orderAwaitingPayment',
    'queued': 'orderPreparing',
    'ready': 'orderReady',
    'failed': 'orderFailed',
    'refunded': 'orderRefunded',
  };
  int _version = 0;

  Future<void> _pdf(Map<String, dynamic> order) => run(() async {
    // a PDF is for reading on paper too: light, whatever the app's theme
    final bytes = await ref.read(apiProvider).download('/reports/orders/${order['id']}/pdf', query: {'theme': 'light'});
    await ref.read(savePdfProvider)(bytes, 'report-${order['report_id']}.pdf');
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.myReports,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (!ref.read(apiProvider).signedIn)
            Panel(
              title: l.signInFirst,
              child: SignInForm(onDone: () => setState(() => _version++)),
            )
          else ...[
            Align(
              alignment: AlignmentDirectional.centerEnd,
              child: TextButton.icon(
                onPressed: () => setState(() => _version++),
                icon: const Icon(Icons.refresh),
                label: Text(l.refresh),
              ),
            ),
            PagedList(
              key: ValueKey(_version),
              path: '/reports/orders',
              empty: l.noReports,
              emptyAction: ref.watch(flagProvider('paid_reports')) ? l.seeReports : null,
              onEmptyAction: () => context.push('/reports'),
              pending: (o) => const {'queued', 'awaiting_payment'}.contains(o['status']),
              itemBuilder: (context, o) => Panel(
                title: lookup(l, itemKey('report', o['report_id'])),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text('${longDay(o['created_at'], lang)} · ${lookup(l, _status[o['status']] ?? 'somethingWrong')}'),
                    if (o['status'] == 'ready') ...[
                      const SizedBox(height: 8),
                      if (o['report_id'] == 'detailed' || o['report_id'] == 'complete') ...[
                        OutlinedButton.icon(
                          key: ValueKey('read_${o['id']}'),
                          onPressed: () => context.push('/reports/document/${o['id']}'),
                          icon: const Icon(Icons.menu_book_outlined),
                          label: Text(l.dpOpenReport),
                        ),
                        const SizedBox(height: 8),
                      ],
                      FilledButton.icon(
                        onPressed: busy ? null : () => _pdf(o),
                        icon: const Icon(Icons.picture_as_pdf_outlined),
                        label: Text(l.downloadPdf),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
