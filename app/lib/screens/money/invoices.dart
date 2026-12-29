import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import '../share_text.dart';
import 'common.dart';
import 'paged.dart';

class InvoicesScreen extends ConsumerWidget {
  const InvoicesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.invoices,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => PagedList(
              path: '/me/invoices',
              empty: l.noInvoices,
              itemBuilder: (context, i) => Card(
                child: ListTile(
                  title: Text(lookup(l, '${i['description']}')),
                  subtitle: Text('${i['number']} · ${longDay(i['issued_at'], lang)}'),
                  trailing: Text(money(i['total_paise'], lang), style: context.text.titleMedium),
                  onTap: () => context.push('/invoices/${i['id']}'),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class InvoiceScreen extends ConsumerWidget {
  const InvoiceScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget row(String label, String value) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Wrap(
        alignment: WrapAlignment.spaceBetween,
        spacing: 12,
        children: [
          Text(label),
          Text(value, style: context.text.titleSmall),
        ],
      ),
    );
    return Shell(
      title: l.invoice,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: id,
              load: () => ref.read(apiProvider).read('/me/invoices/$id', auth: true),
              builder: (context, i) {
                final seller = i['seller'] as Map? ?? const {};
                final buyer = i['buyer'] as Map? ?? const {};
                final rate = (i['tax_rate_bps'] as int) / 100;
                final percent = digits(rate == rate.roundToDouble() ? rate.toInt() : rate, lang);
                String filled(Object? v) => v == null ? '' : '$v';
                return Panel(
                  title: lookup(l, '${i['description']}'),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      row(l.invoiceNumber, '${i['number']}'),
                      row(l.date, longDay(i['issued_at'], lang)),
                      if (filled(seller['name']).isNotEmpty) row(l.seller, '${seller['name']}'),
                      if (filled(seller['address']).isNotEmpty) Text('${seller['address']}'),
                      if (filled(i['gstin']).isNotEmpty) row('GSTIN', '${i['gstin']}'),
                      if (filled(i['sac']).isNotEmpty) row('SAC', '${i['sac']}'),
                      if (filled(buyer['email'] ?? buyer['phone']).isNotEmpty)
                        row(l.buyer, '${buyer['email'] ?? buyer['phone']}'),
                      const Divider(),
                      row(l.taxableValue, money(i['taxable_paise'], lang)),
                      row(
                        i['tax_inclusive'] == true ? l.taxIncluded(percent) : l.taxAdded(percent),
                        money(i['tax_paise'], lang),
                      ),
                      row(l.total, money(i['total_paise'], lang)),
                      const SizedBox(height: 8),
                      OutlinedButton.icon(
                        onPressed: () => ref.read(shareTextProvider)(
                          [
                            '${l.invoice}: ${lookup(l, '${i['description']}')}',
                            '${l.invoiceNumber}: ${i['number']}',
                            '${l.date}: ${longDay(i['issued_at'], lang)}',
                            if (filled(seller['name']).isNotEmpty) '${l.seller}: ${seller['name']}',
                            if (filled(i['gstin']).isNotEmpty) 'GSTIN: ${i['gstin']}',
                            '${l.taxableValue}: ${money(i['taxable_paise'], lang)}',
                            '${i['tax_inclusive'] == true ? l.taxIncluded(percent) : l.taxAdded(percent)}: '
                                '${money(i['tax_paise'], lang)}',
                            '${l.total}: ${money(i['total_paise'], lang)}',
                            for (final n in (i['credit_notes'] as List).cast<Map<String, dynamic>>())
                              '${l.creditNote}: ${n['number']} · ${l.refunded}: ${money(n['total_paise'], lang)}',
                          ].join('\n'),
                        ),
                        icon: const Icon(Icons.share_outlined),
                        label: Text(l.shareInvoice),
                      ),
                      for (final n in (i['credit_notes'] as List).cast<Map<String, dynamic>>()) ...[
                        const Divider(),
                        row(l.creditNote, '${n['number']}'),
                        row(l.date, longDay(n['issued_at'], lang)),
                        row(l.refunded, money(n['total_paise'], lang)),
                      ],
                    ],
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
