import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/upload.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

final _png = base64Decode(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhWpQ0wAAAABJRU5ErkJggg==',
);

/// A stand-in for the upload routes, in the shapes the app expects.
class Fake {
  final calls = <String>[];
  final bodies = <String, Object?>{};

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    final key = '${r.method} $path';
    calls.add(key);
    if (r.headers['content-type']?.startsWith('application/json') == true && r.body.isNotEmpty) {
      bodies[key] = jsonDecode(r.body);
    } else if (r.bodyBytes.isNotEmpty) {
      bodies[key] = r.headers['content-type'];
    }
    switch (key) {
      case 'GET /meta':
        return _json({
          'features': ['kundli_upload'],
        });
      case 'POST /auth/guest':
        return _json({'token': 't'});
      case 'GET /notices':
        return _json({
          'items': [
            {'purpose': 'age', 'version': '1'},
            {'purpose': 'storage', 'version': '1'},
          ],
        });
      case 'POST /me/consents':
        return _json({}, 201);
      case 'GET /uploads':
        return _json({'items': []});
      case 'POST /uploads':
        return _json({
          'id': 'u1',
          'type': 'application/pdf',
          'pages': 2,
          // a second file has nothing to read
          'prefill': calls.where((c) => c == 'POST /uploads').length > 1
              ? <String, Object>{}
              : {'birth_date': '1990-08-15', 'birth_time': '18:30'},
        }, 201);
      case 'GET /uploads/u1/page/1' || 'GET /uploads/u1/page/2':
        return http.Response.bytes(_png, 200);
      case 'POST /uploads/reading':
        return _json({'id': 'u1'}, 201);
      case 'GET /uploads/u1':
        return _json({
          'id': 'u1',
          'reading': {
            'name': 'Asha Test',
            'lang': 'en',
            'chart': {'lagna_sign': 0, 'planets_by_sign': List.generate(12, (_) => <Object>[])},
            'sections': [
              {
                'id': 'given',
                'title': 'The chart you gave',
                'paragraphs': [
                  {'text': 'Lagna: Aries sign.'},
                ],
              },
            ],
          },
        });
    }
    return _json({'detail': 'not found'}, 404);
  }
}

late AppLocalizations l;

/// The page has moving decoration, so it never settles; a few frames are enough.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 10; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

Future<Fake> start(WidgetTester tester, {Size size = const Size(390, 2600)}) async {
  final fake = Fake();
  SharedPreferences.setMockInitialValues({'lang': 'en'});
  final prefs = await SharedPreferences.getInstance();
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(fake.handle), base: 'http://x/api/v1')),
        pickKundliFileProvider.overrideWithValue(() async => Uint8List.fromList(utf8.encode('%PDF-1.7 made up'))),
      ],
      child: const KundliApp(),
    ),
  );
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/upload');
  await settle(tester);
  l = AppLocalizations.of(tester.element(find.text('Explain my kundli').first));
  return fake;
}

Future<void> consent(WidgetTester tester) async {
  await tester.tap(find.text(l.consentAge));
  await tester.tap(find.text(l.consentStore));
  await settle(tester);
}

void main() {
  test('the file kind is read from its first bytes', () {
    expect(kundliFileType(Uint8List.fromList(utf8.encode('%PDF-1.7'))), 'application/pdf');
    expect(kundliFileType(Uint8List.fromList(utf8.encode('RIFF0000WEBPVP8 '))), 'image/webp');
    expect(kundliFileType(_png), 'image/png');
    expect(kundliFileType(Uint8List.fromList(utf8.encode('GIF89a'))), isNull);
  });

  test('positions need every sign', () {
    final signs = <String, int?>{for (final p in uploadPoints) p: 1};
    expect(positionsOf(signs)!['planets'], hasLength(9));
    expect(positionsOf({...signs, 'ketu': null}), isNull);
  });

  testWidgets('nothing is sent without the consents', (tester) async {
    final fake = await start(tester);
    await tester.tap(find.text(l.uploadChoose));
    await settle(tester);
    expect(fake.calls, isNot(contains('POST /uploads')));
    expect(find.text(l.needConsent), findsWidgets);
  });

  testWidgets('a PDF is shown beside a prefilled form that the person confirms', (tester) async {
    final fake = await start(tester);
    await consent(tester);
    await tester.tap(find.text(l.uploadChoose));
    await settle(tester);
    expect(fake.bodies['POST /uploads'], 'application/pdf');
    expect(find.text(l.uploadYourFile), findsOneWidget);
    expect(find.text(l.uploadPrefilled), findsOneWidget);
    for (final value in ['1990', '08', '15', '18', '30']) {
      expect(find.widgetWithText(TextFormField, value), findsOneWidget, reason: value);
    }
    // nothing is computed until the name and a place from the list are there
    await tester.ensureVisible(find.text(l.uploadMake));
    await tester.tap(find.text(l.uploadMake));
    await settle(tester);
    expect(fake.calls, isNot(contains('POST /kundli')));
    await tester.tap(find.byIcon(Icons.chevron_right));
    await settle(tester);
    expect(fake.calls, contains('GET /uploads/u1/page/2'));
  });

  testWidgets('signs alone go to the reading', (tester) async {
    final fake = await start(tester);
    await consent(tester);
    await tester.tap(find.text(l.uploadWithoutFile));
    await settle(tester);
    await tester.enterText(find.widgetWithText(TextFormField, l.fullName), 'Asha Test');
    await tester.ensureVisible(find.text(l.uploadExplain));
    await tester.tap(find.text(l.uploadExplain));
    await settle(tester);
    expect(find.text(l.uploadAllSigns), findsOneWidget);
    for (final point in uploadPoints) {
      final field = tester.widget<DropdownButtonFormField<int>>(find.byKey(ValueKey('sign-$point')));
      field.onChanged!(point == 'ketu' ? 7 : 1);
    }
    await settle(tester);
    await tester.tap(find.text(l.uploadExplain));
    await settle(tester);
    final sent = fake.bodies['POST /uploads/reading'] as Map;
    expect(sent['positions']['lagna'], 1);
    expect(sent['positions']['planets']['ketu'], 7);
    expect(find.text('The chart you gave'), findsOneWidget);
    expect(find.text(l.downloadPdf), findsOneWidget);
  });

  testWidgets('a second file does not keep what the first one filled in', (tester) async {
    await start(tester);
    await consent(tester);
    await tester.tap(find.text(l.uploadChoose));
    await settle(tester);
    expect(find.widgetWithText(TextFormField, '1990'), findsOneWidget);
    await tester.ensureVisible(find.text(l.uploadChoose));
    await tester.tap(find.text(l.uploadChoose));
    await settle(tester);
    expect(find.widgetWithText(TextFormField, '1990'), findsNothing);
    expect(find.text(l.uploadNoPrefill), findsOneWidget);
  });
}
