import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../pages.dart';
import 'client.dart';
import 'common.dart';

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
  const ReportTab({super.key, required this.propertyId});

  final String propertyId;

  @override
  ConsumerState<ReportTab> createState() => _ReportState();
}

class _ReportState extends ConsumerState<ReportTab> with Busy {
  String? _session;
  bool _consent = false;

  Future<void> _download() => run(() async {
    final bytes = await ref.read(vastuApiProvider).reportPdf(widget.propertyId, ref.read(settingsProvider).lang);
    await ref.read(shareReportProvider)(bytes);
  });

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
        if (ref.watch(flagProvider('vastu_report')))
          Panel(
            title: l.vastuReport,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.vastuReportHelp),
                const SizedBox(height: 8),
                FilledButton.icon(
                  key: const ValueKey('pdf'),
                  onPressed: busy ? null : _download,
                  icon: const Icon(Icons.picture_as_pdf_outlined),
                  label: Text(l.vastuDownloadReport),
                ),
              ],
            ),
          ),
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
                      ? Text(l.vastuNoSession)
                      : Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            const SizedBox(height: 8),
                            Pick<String>(
                              label: l.vastuSession,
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
