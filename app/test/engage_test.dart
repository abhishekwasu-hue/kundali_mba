import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/engage.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

class Server {
  Server({this.features = const ['assistant', 'referrals', 'share_cards', 'horoscope', 'consult_chat']});

  final List<String> features;
  final calls = <String>[];
  bool consent = false;

  Map<String, dynamic> get status => {
    'daily_limit': 5,
    'remaining': 4,
    'ai_available': true,
    'ai_consent': consent,
    'consent_version': '1',
  };

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    calls.add('${r.method} $path${r.url.hasQuery ? '?${r.url.query}' : ''}');
    switch ('${r.method} $path') {
      case 'GET /meta':
        return _json({'features': features, 'max_questions': 5, 'free_sections': '*'});
      case 'GET /profiles/p1/ask':
        return _json({'items': [], ...status});
      case 'POST /profiles/p1/ask':
        final body = jsonDecode(r.body) as Map;
        if (body['topic'] == null) {
          return _json({
            'topic': null,
            'choices': ['career', 'travel'],
            'answer': null,
            ...status,
          });
        }
        return _json({
          'question': body['text'],
          'topic': body['topic'],
          'choices': [],
          'answer': ['A calm plan helps.'],
          'source': 'rules',
          ...status,
        });
      case 'GET /notices':
        return _json({
          'items': [
            {'purpose': 'ai_assistant', 'version': '1'},
          ],
        });
      case 'POST /me/consents':
        consent = true;
        return _json({}, 201);
      case 'GET /me/referral':
        return _json({'code': 'ABCD2345', 'joined': 2, 'used_a_code': false});
      case 'POST /me/referral/claim':
        return _json({'detail': 'badReferral'}, 422);
      case 'GET /share/horoscope/0.png':
        return http.Response.bytes([1, 2, 3], 200);
      case 'GET /horoscope':
        return _json({
          'period': 'day',
          'date': '2026-12-23',
          'end': '2026-12-23',
          'moon_sign': 0,
          'text': {'title': 'Today', 'sections': []},
        });
    }
    return _json({'detail': 'featureOff'}, 404);
  }
}

Future<List<Uint8List>> start(WidgetTester tester, Server server, String path) async {
  tester.view.physicalSize = const Size(390, 2400);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'en', 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  final shared = <Uint8List>[];
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
        shareImageProvider.overrideWithValue((bytes) async => shared.add(bytes)),
      ],
      child: const KundliApp(),
    ),
  );
  await settle(tester);
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);
  await settle(tester);
  return shared;
}

/// The stars turn for ever, so pumpAndSettle would never return.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 8; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

void main() {
  testWidgets('ask: labelled, offers subjects, shows the answer and the astrologer link', (tester) async {
    final server = Server();
    await start(tester, server, '/profiles/p1/ask');
    expect(find.textContaining('automated guidance'), findsOneWidget);
    await tester.tap(find.byType(Switch));
    await settle(tester);
    expect(server.consent, isTrue);
    await tester.enterText(find.byType(TextField), 'what now');
    await tester.tap(find.text('Get the answer'));
    await settle(tester);
    await tester.tap(find.text('Travel'));
    await settle(tester);
    expect(find.text('A calm plan helps.'), findsOneWidget);
    expect(find.text('From the chart rules'), findsOneWidget);
    expect(find.text('Talk to an astrologer'), findsOneWidget);
  });

  testWidgets('referral: the code, the count and a refused code', (tester) async {
    await start(tester, Server(), '/referral');
    expect(find.text('ABCD2345'), findsOneWidget);
    expect(find.text('Joined with your code: 2'), findsOneWidget);
    await tester.enterText(find.byType(TextField), 'WRONGCOD');
    await tester.tap(find.text('Use the code'));
    await settle(tester);
    expect(find.text('This code is not right.'), findsOneWidget);
  });

  testWidgets('horoscope is shared as a picture only while the module is on', (tester) async {
    final shared = await start(tester, Server(), '/horoscope');
    await tester.tap(find.text('Share as a picture'));
    await settle(tester);
    expect(shared.single, [1, 2, 3]);
  });

  testWidgets('no share button when share cards are off', (tester) async {
    await start(tester, Server(features: const ['horoscope']), '/horoscope');
    expect(find.text('Share as a picture'), findsNothing);
  });
}
