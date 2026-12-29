import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../payments.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'consult/call.dart';
import 'free/entry.dart';
import 'money/common.dart';
import 'pages.dart';
import 'trust/trust.dart' show quietProvider;

typedef Json = Map<String, dynamic>;

List<Json> _list(Object? value) => (value as List? ?? const []).cast<Json>();

/// '29 December 2026 · 10:00' on the reader's clock, in the reader's digits.
String when(Object? iso, String lang) {
  final at = DateTime.tryParse('$iso')?.toLocal();
  if (at == null) return '';
  String two(int n) => n.toString().padLeft(2, '0');
  return '${longDay(iso, lang)} · ${digits('${two(at.hour)}:${two(at.minute)}', lang)}';
}

/// Pays an order that is already made. When that does not succeed the order may still be open (it can be paid from
/// My orders), so the reader is told how it stands on the server, and taken there.
Future<void> _payOrder(BuildContext context, Api api, PaymentProvider provider, Json reply) async {
  try {
    await provider.pay(reply['payment'] as Json);
  } on ApiException catch (error) {
    var paid = false;
    try {
      paid = (await api.read('/store/orders/${(reply['order'] as Json)['id']}', auth: true))['status'] == 'paid';
    } on ApiException {
      // not reachable just now: My orders reads it again
    }
    if (!context.mounted) return;
    final messenger = ScaffoldMessenger.of(context);
    final text = paid ? context.l.paymentConfirming : context.message(error);
    context.go('/store/orders');
    messenger.showSnackBar(SnackBar(content: Text(text)));
    return;
  }
  if (!context.mounted) return;
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.l.paymentConfirming)));
  context.go('/store/orders');
}

/// Goods, or puja booking. Prices, stock and places are the server's.
class StoreScreen extends ConsumerWidget {
  const StoreScreen({super.key, this.puja = false});

  final bool puja;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: puja ? l.pujaTitle : l.storeTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Json>(
            id: '$puja$lang',
            load: () =>
                ref.read(apiProvider).read('/store/items', query: {'lang': lang, 'kind': puja ? 'puja' : 'physical'}),
            builder: (context, reply) => _Cart(items: _list(reply['items']), puja: puja),
          ),
          TextButton(onPressed: () => context.push('/store/orders'), child: Text(l.storeOrders)),
        ],
      ),
    );
  }
}

class _Cart extends ConsumerStatefulWidget {
  const _Cart({required this.items, required this.puja});

  final List<Json> items;
  final bool puja;

  @override
  ConsumerState<_Cart> createState() => _CartState();
}

class _CartState extends ConsumerState<_Cart> with Busy {
  static const _fields = ['name', 'phone', 'line1', 'line2', 'city', 'state', 'pincode', 'note'];
  final _qty = <String, int>{};
  final _address = {for (final f in _fields) f: TextEditingController()};
  String? _slot;
  Json? _quote;

  /// One per price shown: a retry repeats the same order, a later purchase is a new one.
  String _key = '';

  @override
  void dispose() {
    for (final c in _address.values) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  void onFailure(Object error) {
    // a new price is asked for, and with it a new order
    if (error is ApiException && const {'priceChanged', 'orderState'}.contains(error.code)) {
      setState(() => _quote = null);
    }
    super.onFailure(error);
  }

  Json _cart() => {
    'platform': ref.read(platformProvider),
    'lang': ref.read(settingsProvider).lang,
    if (widget.puja) 'slot_id': _slot,
    if (widget.puja) 'places': _qty['places'] ?? 1,
    if (!widget.puja)
      'lines': [
        for (final e in _qty.entries)
          if (e.value > 0) {'item_id': e.key, 'qty': e.value},
      ],
  };

  bool get _chosen => widget.puja ? _slot != null : _qty.values.any((q) => q > 0);

  void _change(String key, int value) => setState(() {
    _qty[key] = value;
    _quote = null;
  });

  Future<void> _price() async {
    final api = ref.read(apiProvider);
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      final quote = await api.write('/store/price', _cart());
      if (mounted) {
        setState(() {
          _quote = quote;
          _key = 'store-${DateTime.now().microsecondsSinceEpoch}';
        });
      }
    });
  }

  Future<void> _order(PaymentProvider provider) async {
    final l = context.l;
    final needed = widget.puja ? ['name', 'phone'] : ['name', 'phone', 'line1', 'city', 'state', 'pincode'];
    if (needed.any((f) => _address[f]!.text.trim().isEmpty)) return toast(l.storeFill);
    await run(() async {
      final body = {
        ..._cart(),
        'address': {for (final e in _address.entries) e.key: e.value.text.trim()},
        'expected_total_paise': _quote!['total_paise'],
      };
      final api = ref.read(apiProvider);
      final reply = await api.order('/store/orders', body, _key);
      if (mounted) await _payOrder(context, api, provider, reply);
    });
  }

  Widget _stepper(String key, int min, int max, String label) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final value = _qty[key] ?? min;
    return Row(
      children: [
        Expanded(child: Text(label)),
        IconButton(
          tooltip: l.storeLess,
          onPressed: value > min ? () => _change(key, value - 1) : null,
          icon: const Icon(Icons.remove_circle_outline),
        ),
        Text(digits('$value', lang), key: ValueKey('qty_$key'), style: context.text.titleMedium),
        IconButton(
          tooltip: l.storeMore,
          onPressed: value < max ? () => _change(key, value + 1) : null,
          icon: const Icon(Icons.add_circle_outline),
        ),
      ],
    );
  }

  Widget _item(Json item) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final slots = _list(item['slots']);
    return Panel(
      title: '${item['name']}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('${item['about']}'),
          const SizedBox(height: 8),
          Text('${money(item['price_paise'], lang)} · ${l.taxAtCheckout}', style: context.text.titleSmall),
          if (!widget.puja)
            item['available'] == true ? _stepper('${item['id']}', 0, 10, l.storeQty) : Text(l.storeSoldOut)
          else if (slots.isEmpty)
            Text(l.storeNoSlot)
          else ...[
            const SizedBox(height: 8),
            Text(l.storeSlot),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final s in slots)
                  ChoiceChip(
                    key: ValueKey('slot_${s['id']}'),
                    label: Text(when(s['starts_at'], lang)),
                    selected: _slot == s['id'],
                    onSelected: (s['left'] as int) > 0
                        ? (_) => setState(() {
                            _slot = '${s['id']}';
                            _quote = null;
                          })
                        : null,
                  ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    if (widget.items.isEmpty) {
      return Notice(
        icon: Icons.storefront_outlined,
        message: l.storeEmpty,
        action: l.home,
        onAction: () => context.go('/'),
      );
    }
    final labels = {
      'name': l.storeName,
      'phone': l.storePhone,
      'line1': l.storeLine1,
      'line2': l.storeLine2,
      'city': l.storeCity,
      'state': l.storeState,
      'pincode': l.storePincode,
      'note': l.storeNote,
    };
    final shown = widget.puja ? ['name', 'phone', 'note'] : _fields;
    final quote = _quote;
    // what the price is for, in the server's names
    final bought = [
      for (final item in widget.items)
        if (widget.puja)
          if (_list(item['slots']).any((s) => s['id'] == _slot)) '${item['name']}' else ...[]
        else if ((_qty['${item['id']}'] ?? 0) > 0)
          '${item['name']} × ${digits('${_qty['${item['id']}']}', ref.read(settingsProvider).lang)}',
    ].join(', ');
    final slot = [
      for (final item in widget.items)
        for (final s in _list(item['slots']))
          if (s['id'] == _slot) s,
    ].firstOrNull;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final item in widget.items) _item(item),
        if (_chosen)
          AccountGate(
            builder: (context) => Panel(
              title: widget.puja ? l.storeDevotee : l.storeAddress,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (widget.puja) _stepper('places', 1, 10, l.storePlaces),
                  for (final f in shown)
                    Padding(
                      padding: const EdgeInsets.only(top: 12),
                      child: TextField(
                        key: ValueKey('address_$f'),
                        controller: _address[f],
                        decoration: InputDecoration(labelText: labels[f]),
                        keyboardType: f == 'phone' || f == 'pincode' ? TextInputType.number : null,
                        inputFormatters: f == 'phone' || f == 'pincode'
                            ? [
                                FilteringTextInputFormatter.digitsOnly,
                                LengthLimitingTextInputFormatter(f == 'phone' ? 10 : 6),
                              ]
                            : [LengthLimitingTextInputFormatter(f == 'note' ? 200 : 80)],
                      ),
                    ),
                  const SizedBox(height: 12),
                  FilledButton(onPressed: busy ? null : _price, child: Text(l.seePrice)),
                ],
              ),
            ),
          ),
        if (quote != null && (quote['shipping_paise'] ?? 0) > 0)
          Text('${l.storeShippingFee}: ${money(quote['shipping_paise'], ref.read(settingsProvider).lang)}'),
        if (quote != null)
          Reveal(
            key: ObjectKey(quote),
            child: QuotePanel(
              quote: quote,
              item: bought,
              period: slot == null
                  ? null
                  : '${when(slot['starts_at'], ref.read(settingsProvider).lang)} · '
                        '${l.storePlaces}: ${digits('${_qty['places'] ?? 1}', ref.read(settingsProvider).lang)}',
              child: PayStep(quote: quote, onPay: busy ? null : _order),
            ),
          ),
      ],
    );
  }
}

/// Goods orders, puja bookings and live tickets. Open with the modules off too.
class StoreOrdersScreen extends ConsumerStatefulWidget {
  const StoreOrdersScreen({super.key});

  @override
  ConsumerState<StoreOrdersScreen> createState() => _StoreOrdersState();
}

class _StoreOrdersState extends ConsumerState<StoreOrdersScreen> with Busy {
  int _version = 0;

  /// The same order, with the gateway order it already has.
  Future<void> _resume(Json order, PaymentProvider provider) async {
    await run(() async {
      try {
        final reply = await ref.read(apiProvider).write('/store/orders/${order['id']}/pay', const {});
        await provider.pay(reply['payment'] as Json);
        if (mounted) toast(context.l.paymentConfirming);
      } finally {
        if (mounted) setState(() => _version++);
      }
    });
  }

  Future<void> _cancel(Json order) async {
    final l = context.l;
    if (!await confirm(context, l.storeCancel, l.storeCancelAsk, l.storeCancel)) return;
    await run(() async {
      await ref.read(apiProvider).write('/store/orders/${order['id']}/cancel', const {});
      if (mounted) setState(() => _version++);
    });
  }

  Future<void> _return(Json order) async {
    final l = context.l;
    final reason = TextEditingController();
    final sent = await showDialog<bool>(
      context: context,
      builder: (dialog) => AlertDialog(
        title: Text(l.storeReturn),
        content: TextField(
          buildCounter: localCounter,
          key: const ValueKey('returnReason'),
          controller: reason,
          maxLength: 300,
          decoration: InputDecoration(labelText: l.storeReturnReason),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialog, false), child: Text(l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(dialog, true), child: Text(l.storeReturn)),
        ],
      ),
    );
    final text = reason.text.trim();
    if (sent != true || !mounted) return;
    await run(() async {
      await ref.read(apiProvider).write('/store/orders/${order['id']}/return', {'reason': text});
      if (mounted) setState(() => _version++);
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.storeOrders,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Json>(
              id: '$_version',
              load: () => ref.read(apiProvider).read('/store/orders', auth: true),
              builder: (context, reply) {
                final items = _list(reply['items']);
                if (items.isEmpty) {
                  // nothing is offered for sale after words of distress
                  final shop = ref.watch(flagProvider('store')) && !(ref.watch(quietProvider).value ?? false);
                  return Notice(
                    icon: Icons.shopping_bag_outlined,
                    message: l.noOrders,
                    action: shop ? l.goToShop : l.home,
                    onAction: () => shop ? context.push('/store') : context.go('/'),
                  );
                }
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (final order in items)
                      Panel(
                        title: [for (final line in _list(order['lines'])) '${line['name']}'].join(', '),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Text(lookup(l, 'st_${order['status']}')),
                            Text(money(order['price_paise'], lang)),
                            if (order['starts_at'] != null) Text(when(order['starts_at'], lang)),
                            if ('${order['tracking']}'.isNotEmpty) Text('${l.storeTracking}: ${order['tracking']}'),
                            if (order['live_id'] != null && order['status'] == 'paid')
                              LiveJoin(liveId: '${order['live_id']}'),
                            if (order['can_pay'] == true)
                              if (providerFor(ref.watch(paymentProvidersProvider), {
                                    'path': 'gateway',
                                    'product': order['product'],
                                  }, ref.watch(platformProvider))
                                  case final provider?)
                                FilledButton(
                                  onPressed: busy ? null : () => _resume(order, provider),
                                  child: Text(l.payAmount(money(order['pay_paise'], lang))),
                                ),
                            if (order['can_cancel'] == true)
                              TextButton(onPressed: busy ? null : () => _cancel(order), child: Text(l.storeCancel)),
                            if (order['can_return'] == true)
                              TextButton(onPressed: busy ? null : () => _return(order), child: Text(l.storeReturn)),
                          ],
                        ),
                      ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

class LiveScreen extends ConsumerStatefulWidget {
  const LiveScreen({super.key});

  @override
  ConsumerState<LiveScreen> createState() => _LiveScreenState();
}

class _LiveScreenState extends ConsumerState<LiveScreen> with Busy {
  int _version = 0;

  /// One per booking attempt: a retry repeats it, a booking after a cancellation is a new one.
  final _keys = <String, String>{};

  /// [provider] is null for a free session.
  Future<void> _book(Json session, PaymentProvider? provider) async {
    final api = ref.read(apiProvider);
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      final total = (session['quote'] as Json?)?['total_paise'] ?? 0;
      final reply = await api.order('/live/sessions/${session['id']}/orders', {
        'platform': ref.read(platformProvider),
        'lang': ref.read(settingsProvider).lang,
        'expected_total_paise': total,
      }, _keys.putIfAbsent('${session['id']}-$total', () => 'live-${DateTime.now().microsecondsSinceEpoch}'));
      _keys.clear();
      if (!mounted) return;
      if (provider != null) await _payOrder(context, api, provider, reply);
      if (provider == null && mounted) {
        toast(context.l.liveBooked);
        setState(() => _version++);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final platform = ref.watch(platformProvider);
    final api = ref.read(apiProvider);
    return Shell(
      title: l.liveTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (api.signedIn)
            Loader<Json>(
              id: 'host$lang',
              load: () => api.read('/me/live/hosting', query: {'lang': lang}, auth: true),
              builder: (context, reply) => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  for (final s in _list(reply['items']))
                    Panel(
                      title: '${l.liveHosting}: ${s['title']}',
                      child: LiveJoin(liveId: '${s['id']}', hostState: '${s['state']}'),
                    ),
                ],
              ),
            ),
          Loader<Json>(
            id: '$lang$_version',
            load: () => api.read('/live/sessions', query: {'lang': lang, 'platform': platform}),
            builder: (context, reply) {
              final items = _list(reply['items']);
              if (items.isEmpty) {
                return Notice(
                  icon: Icons.live_tv_outlined,
                  message: l.liveEmpty,
                  action: l.home,
                  onAction: () => context.go('/'),
                );
              }
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Panel(child: Text(l.liveNoRecording)),
                  for (final s in items)
                    Panel(
                      title: '${s['title']}',
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text('${s['about']}'),
                          Text('${s['host']} · ${when(s['starts_at'], lang)}'),
                          const SizedBox(height: 8),
                          if ((s['left'] as int) <= 0)
                            Text(l.liveFull)
                          else
                            AccountGate(
                              builder: (context) => s['free'] == true
                                  ? FilledButton(
                                      onPressed: busy ? null : () => _book(s, null),
                                      child: Text('${l.liveRegister} · ${l.liveFree}'),
                                    )
                                  : QuotePanel(
                                      quote: s['quote'] as Json,
                                      item: '${s['title']}',
                                      period: when(s['starts_at'], lang),
                                      child: PayStep(
                                        quote: s['quote'] as Json,
                                        onPay: busy ? null : (p) => _book(s, p),
                                      ),
                                    ),
                            ),
                        ],
                      ),
                    ),
                ],
              );
            },
          ),
          TextButton(onPressed: () => context.push('/store/orders'), child: Text(l.storeOrders)),
        ],
      ),
    );
  }
}

/// Joining a session: a viewer only listens and watches. The host also starts and ends it.
class LiveJoin extends ConsumerStatefulWidget {
  const LiveJoin({super.key, required this.liveId, this.hostState});

  final String liveId;

  /// Null for a viewer.
  final String? hostState;

  @override
  ConsumerState<LiveJoin> createState() => _LiveJoinState();
}

class _LiveJoinState extends ConsumerState<LiveJoin> with Busy {
  late final CallMedia _media = ref.read(callMediaProvider)();
  late String? _state = widget.hostState;

  @override
  void initState() {
    super.initState();
    _media.addListener(_changed);
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _media.removeListener(_changed);
    _media.leave().catchError((_) {});
    super.dispose();
  }

  Future<void> _join() => run(() async {
    final ticket = await ref.read(apiProvider).write('/live/sessions/${widget.liveId}/join', const {});
    try {
      await _media.connect(ticket);
    } catch (_) {
      await _media.leave();
      throw ApiException('callFailed');
    }
  });

  Future<void> _move(String action) => run(() async {
    final reply = await ref.read(apiProvider).write('/live/sessions/${widget.liveId}/$action', const {});
    if (action == 'end') await _media.leave();
    if (mounted) setState(() => _state = '${reply['state']}');
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final picture = _media.connected ? _media.remoteVideo() : null;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (picture != null) SizedBox(height: 220, child: picture),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            if (!_media.connected)
              FilledButton(onPressed: busy ? null : _join, child: Text(l.liveJoin))
            else
              OutlinedButton(onPressed: () => run(_media.leave), child: Text(l.leaveCall)),
            if (_state == 'scheduled')
              OutlinedButton(onPressed: busy ? null : () => _move('start'), child: Text(l.liveStart)),
            if (_state == 'live') OutlinedButton(onPressed: busy ? null : () => _move('end'), child: Text(l.liveEnd)),
          ],
        ),
      ],
    );
  }
}
