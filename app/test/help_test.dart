import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

http.Response _json(Object body, [int status = 200]) =>
    http.Response.bytes(utf8.encode(jsonEncode(body)), status, headers: {'content-type': 'application/json'});

final _ticket = {
  'id': 't1',
  'category': 'grievance',
  'status': 'answered',
  'subject': 'Charged twice',
  'at': '2026-12-20T10:00:00Z',
  'updated_at': '2026-12-21T10:00:00Z',
};

void main() {
  final sent = <String>[];

  Future<http.Response> handle(http.Request r) async {
    final path = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    if (r.method == 'POST') sent.add('$path ${r.body}');
    return switch (path) {
      'GET /meta' => _json({
        'features': ['support'],
      }),
      'POST /auth/guest' => _json({'token': 't'}),
      'GET /help' => _json({
        'items': [
          {'q': 'Is the kundli free?', 'a': 'Yes.'},
        ],
      }),
      'GET /legal/terms' => _json({
        'title': 'Terms of use',
        'draft': true,
        'notice': 'DRAFT',
        'company': 'Northbound Private Technologies',
        'sections': [
          {'heading': 'Who we are', 'text': '[to be filled]'},
        ],
      }),
      'POST /tickets' => _json(_ticket, 201),
      'GET /tickets' => _json({
        'items': [_ticket],
      }),
      'GET /tickets/t1' || 'POST /tickets/t1/messages' => _json({
        ..._ticket,
        'messages': [
          {'from_staff': true, 'body': 'We are checking.', 'at': '2026-12-21T10:00:00Z'},
        ],
      }),
      _ => _json({}, 404),
    };
  }

  Future<void> open(WidgetTester tester, String route, [String lang = 'en']) async {
    tester.view.physicalSize = const Size(390, 2400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    SharedPreferences.setMockInitialValues({'lang': lang});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        key: UniqueKey(),
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(handle), base: 'http://test/api/v1')),
        ],
        child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
      ),
    );
    await tester.pumpAndSettle();
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
    await tester.pumpAndSettle();
  }

  testWidgets('help shows the FAQ, the ticket links and every legal page', (tester) async {
    await open(tester, '/help');
    for (final text in ['Is the kundli free?', 'New ticket', 'Terms of use', 'Grievance Officer', 'Contact']) {
      expect(find.text(text), findsOneWidget, reason: text);
    }
  });

  testWidgets('a legal page is marked as a draft, in every language, without overflow', (tester) async {
    for (final lang in ['mr', 'hi', 'en']) {
      await open(tester, '/legal/terms', lang);
      expect(find.text('DRAFT'), findsOneWidget);
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('a ticket is checked, sent once, and its thread shows the reply', (tester) async {
    sent.clear();
    await open(tester, '/help/new');
    await tester.tap(find.text('Send'));
    await tester.pumpAndSettle();
    expect(sent.where((s) => s.startsWith('POST /tickets')), isEmpty);
    await tester.enterText(find.widgetWithText(TextField, 'Subject'), 'Charged twice');
    await tester.enterText(find.widgetWithText(TextField, 'Your message'), 'Please check.');
    await tester.tap(find.text('Send'));
    await tester.pumpAndSettle();
    expect(sent.where((s) => s.startsWith('POST /tickets ')).length, 1);
    expect(find.text('We are checking.'), findsOneWidget);
  });

  testWidgets('the ticket list names type and status', (tester) async {
    await open(tester, '/help/tickets');
    expect(find.textContaining('Grievance · Answered'), findsOneWidget);
  });
}
