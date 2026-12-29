import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/account.dart' show SignInForm;
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

class Server {
  Server({this.features = const ['subscriptions', 'email_notices', 'whatsapp']});

  final List<String> features;
  final calls = <String>[];
  final bodies = <String, Map<String, dynamic>>{};
  final keys = <String?>[];
  final consents = <String>{'storage'};
  bool loseReply = false;
  Map<String, dynamic> settings = {
    'topics': <String>[],
    'channels': ['app'],
    'lang': 'en',
    'max_per_month': 4,
    'mercury_station': false,
    'paused_until': null,
  };
  Map<String, dynamic> subscription = {
    'plan_id': 'seva_plus_yearly',
    'tier': 'seva_plus',
    'status': 'active',
    'period_end': '2027-12-01T00:00:00Z',
    'cancel_at_period_end': false,
    'grants': ['updates'],
    'next_debit': {'at': '2027-12-01T00:00:00Z', 'amount_paise': 99900, 'skip_requested': false},
    'sample': {'available': false, 'ends_at': null},
    'questions': {'quota': 6, 'used': 1},
  };

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  bool stale = false;

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    final call = '${r.method} $path';
    calls.add(call);
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body) as Map<String, dynamic>;
    switch (call) {
      case 'GET /meta':
        return _json({'features': features, 'max_questions': 5, 'free_sections': '*'});
      case 'GET /updates/subscription':
        return _json(subscription);
      case 'POST /updates/renewal/skip':
        (subscription['next_debit'] as Map)['skip_requested'] = true;
        return _json({});
      case 'POST /me/subscription/cancel':
        subscription['cancel_at_period_end'] = true;
        return _json({});
      case 'POST /updates/delete-data':
        if (stale) return _json({'detail': 'recentSignInNeeded'}, 403);
        return _json({'delete_after': '2027-01-03T00:00:00Z'});
      case 'DELETE /updates/delete-data':
        return _json({});
      case 'GET /updates/messages':
        return _json({
          'items': [
            {'id': 'm1', 'title': 'A new sub-period begins', 'send_on': '2026-12-20', 'read_at': null},
          ],
          'next_cursor': null,
        });
      case 'GET /updates/messages/m1':
        return _json({
          'title': 'A new sub-period begins',
          'send_on': '2026-12-20',
          'blocks': [
            {'part': 'change', 'heading': 'What changes', 'text': 'A new period starts.', 'source': 'BPHS ch. 46'},
            {'part': 'disclaimer', 'heading': '', 'text': 'Guidance, not a guarantee.', 'source': ''},
          ],
        });
      case 'GET /updates/settings':
        return _json(settings);
      case 'PUT /updates/settings':
        settings = bodies[call]!;
        return _json(settings);
      case 'POST /updates/pause':
        settings = {...settings, 'paused_until': '2099-01-01T00:00:00Z'};
        return _json(settings);
      case 'GET /me/consents':
        return _json({
          'items': [
            for (final p in consents) {'purpose': p, 'withdrawn_at': null},
          ],
        });
      case 'GET /notices':
        return _json({
          'items': [
            for (final p in ['email_updates', 'whatsapp_updates']) {'purpose': p, 'version': '1'},
          ],
        });
      case 'POST /me/consents':
        consents.add(bodies[call]!['purpose'] as String);
        return _json({}, 201);
      case 'GET /updates/notice':
        return _json({
          'version': '1',
          'sections': [
            {'heading': 'What we keep', 'text': 'Birth details.'},
          ],
        });
      case 'POST /updates/invites/abc':
        return _json({});
      case 'GET /profiles':
        return _json({
          'profiles': [
            {'id': 'p0', 'name': 'Self One', 'relation': 'self'},
            {'id': 'p1', 'name': 'Test Child', 'relation': 'child'},
          ],
        });
      case 'GET /updates/family':
        return _json({'items': []});
      case 'PUT /updates/family/p1':
        return _json({'status': 'invited'});
      case 'GET /updates/invites/abc':
        return _json({'invited_by': 'Holder One', 'about': 'Mother One', 'status': 'invited'});
      case 'POST /updates/invites/abc/code':
        return _json({'sent': true});
      case 'GET /updates/questions':
        return _json({
          'quota': 6,
          'used': 1,
          'items': [
            {
              'id': 'q1',
              'question': 'When to change work?',
              'answer': 'Plan calmly.',
              'status': 'answered',
              'answered_by': 'engine',
              'created_at': '2026-12-01T00:00:00Z',
            },
          ],
        });
      case 'POST /updates/questions':
        keys.add(r.headers['idempotency-key']);
        if (loseReply) {
          loseReply = false;
          return _json({'detail': 'somethingWrong'}, 500);
        }
        return _json({});
      case 'GET /plans':
        return _json({
          'items': [
            {'id': 'seva_monthly', 'name': 'planSeva', 'price_paise': 4900, 'period_days': 30, 'on_sale': true},
            {'id': 'seva_yearly', 'name': 'planSeva', 'price_paise': 49900, 'period_days': 365, 'on_sale': true},
          ],
        });
      case 'GET /notifications':
        return _json({
          'items': [
            {
              'id': 'n1',
              'code': 'updateMessage',
              'params': {'message_id': 'm1'},
              'created_at': '2026-12-20T00:00:00Z',
              'read_at': '2026-12-20T00:00:00Z',
            },
          ],
          'next_cursor': null,
        });
    }
    return _json({'detail': 'featureOff'}, 404);
  }
}

/// The stars turn for ever, so pumpAndSettle would never return.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 8; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

Future<void> start(WidgetTester tester, Server server, String path, {String lang = 'en'}) async {
  tester.view.physicalSize = const Size(390, 3600);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': lang, 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
      ],
      child: const KundliApp(),
    ),
  );
  await settle(tester);
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);
  await settle(tester);
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder.first);
  await tester.tap(finder.first);
  await settle(tester);
}

void main() {
  testWidgets('skipping a renewal and cancelling each ask once', (tester) async {
    final server = Server();
    await start(tester, server, '/updates');
    expect(find.text('Written questions: 1 of 6 used.'), findsOneWidget);
    await tap(tester, find.text('Skip the next renewal'));
    expect(server.calls, isNot(contains('POST /updates/renewal/skip')));
    await tap(tester, find.widgetWithText(FilledButton, 'Skip the next renewal'));
    expect(server.calls, contains('POST /updates/renewal/skip'));
    expect(find.text('The next renewal will be skipped.'), findsOneWidget);
    await tap(tester, find.widgetWithText(OutlinedButton, 'Cancel subscription'));
    await tap(tester, find.widgetWithText(FilledButton, 'Cancel subscription'));
    expect(server.calls, contains('POST /me/subscription/cancel'));
    // once it is stopping, the data may be asked to be deleted, and the request taken back
    await tap(tester, find.text('Delete my data after my plan ends'));
    await tap(tester, find.widgetWithText(FilledButton, 'Remove'));
    await tap(tester, find.text('Cancel the deletion'));
    expect(server.calls, containsAll(['POST /updates/delete-data', 'DELETE /updates/delete-data']));
  });

  testWidgets('cancel stays while a debit is coming after a skipped renewal', (tester) async {
    final server = Server()..subscription['status'] = 'cancelled';
    await start(tester, server, '/updates');
    expect(find.text('Cancel subscription'), findsOneWidget);
  });

  testWidgets('deleting data after an old sign-in asks to sign in again', (tester) async {
    final server = Server()
      ..stale = true
      ..subscription['cancel_at_period_end'] = true;
    await start(tester, server, '/updates');
    await tap(tester, find.text('Delete my data after my plan ends'));
    await tap(tester, find.widgetWithText(FilledButton, 'Remove'));
    expect(find.byType(SignInForm), findsOneWidget);
  });

  testWidgets('a message opens from the list and from the inbox, with its source and disclaimer', (tester) async {
    final server = Server();
    await start(tester, server, '/updates');
    await tap(tester, find.text('A new sub-period begins'));
    expect(find.text('Source: BPHS ch. 46'), findsOneWidget);
    expect(find.text('Guidance, not a guarantee.'), findsOneWidget);

    await start(tester, server, '/inbox');
    await tap(tester, find.byType(ListTile));
    expect(find.text('What changes'), findsOneWidget);
  });

  testWidgets('email is added only after its own consent, and a refusal saves nothing', (tester) async {
    final server = Server();
    await start(tester, server, '/updates/settings');
    await tap(tester, find.byKey(const ValueKey('channel_email')));
    await tap(tester, find.widgetWithText(TextButton, 'Cancel'));
    expect(server.calls, isNot(contains('PUT /updates/settings')));
    await tap(tester, find.byKey(const ValueKey('channel_email')));
    await tap(tester, find.widgetWithText(FilledButton, 'I agree'));
    expect(server.consents, contains('email_updates'));
    expect(server.consents, isNot(contains('whatsapp_updates')));
    expect(server.settings['channels'], ['app', 'email']);
    await tap(tester, find.widgetWithText(FilterChip, 'Money'));
    expect(server.settings['topics'], ['money']);
    await tap(tester, find.text('Pause for 30 days'));
    expect(server.bodies['POST /updates/pause'], {'days': 30});
    expect(find.text('Resume'), findsOneWidget);
  });

  testWidgets('a channel whose module is off is not offered', (tester) async {
    await start(tester, Server(features: const ['subscriptions']), '/updates/settings');
    expect(find.byKey(const ValueKey('channel_app')), findsOneWidget);
    expect(find.byKey(const ValueKey('channel_email')), findsNothing);
    expect(find.byKey(const ValueKey('channel_whatsapp')), findsNothing);
  });

  testWidgets('the two update consents are separate switches', (tester) async {
    final server = Server();
    await start(tester, server, '/consents');
    await tap(tester, find.text('Guidance on WhatsApp'));
    expect(server.consents, containsAll(['whatsapp_updates']));
    expect(server.consents, isNot(contains('email_updates')));
  });

  testWidgets('a member under 18 needs the parent named and the permission ticked', (tester) async {
    final server = Server();
    await start(tester, server, '/updates/family');
    expect(find.text('Self One'), findsNothing);
    await tap(tester, find.text('Start updates for this member'));
    await tap(tester, find.text('The member is under 18'));
    await tap(tester, find.byKey(const ValueKey('permission')));
    final save = find.widgetWithText(FilledButton, 'Save');
    expect(tester.widget<FilledButton>(save).onPressed, isNull);
    await tester.enterText(find.byKey(const ValueKey('parent')), 'Parent One');
    await tester.enterText(find.byKey(const ValueKey('parentRelation')), 'mother');
    await settle(tester);
    await tap(tester, save);
    expect(server.bodies['PUT /updates/family/p1'], {
      'permission': true,
      'is_minor': true,
      'parent_name': 'Parent One',
      'parent_relation': 'mother',
    });
    expect(find.byKey(const ValueKey('contact')), findsNothing);
  });

  testWidgets('an adult member needs a contact, and no link is shown to the holder', (tester) async {
    final server = Server();
    await start(tester, server, '/updates/family');
    await tap(tester, find.text('Start updates for this member'));
    await tap(tester, find.byKey(const ValueKey('permission')));
    final save = find.widgetWithText(FilledButton, 'Save');
    expect(tester.widget<FilledButton>(save).onPressed, isNull);
    await tester.enterText(find.byKey(const ValueKey('contact')), 'mother@example.com');
    await settle(tester);
    await tap(tester, save);
    expect(server.bodies['PUT /updates/family/p1'], {
      'permission': true,
      'is_minor': false,
      'contact': 'mother@example.com',
    });
    expect(find.textContaining('invite/'), findsNothing);
  });

  testWidgets('the invitation starts unticked and sends the notice version', (tester) async {
    final server = Server();
    await start(tester, server, '/updates/invite/abc');
    expect(find.text('What we keep'), findsOneWidget);
    expect(tester.widget<CheckboxListTile>(find.byType(CheckboxListTile)).value, isFalse);
    expect(tester.widget<FilledButton>(find.widgetWithText(FilledButton, 'I agree')).onPressed, isNull);
    expect(find.textContaining('Holder One invited you'), findsOneWidget);
    await tap(tester, find.byType(CheckboxListTile));
    expect(tester.widget<FilledButton>(find.widgetWithText(FilledButton, 'I agree')).onPressed, isNull);
    await tap(tester, find.widgetWithText(OutlinedButton, 'Send me a code'));
    await tester.enterText(find.byKey(const ValueKey('code')), '123456');
    await settle(tester);
    await tap(tester, find.widgetWithText(FilledButton, 'I agree'));
    expect(server.bodies['POST /updates/invites/abc'], {'consent': true, 'version': '1', 'code': '123456'});
    expect(find.text('Thank you. Your consent is recorded.'), findsOneWidget);
  });

  testWidgets('the invited member can withdraw from the same link', (tester) async {
    final server = Server();
    await start(tester, server, '/updates/invite/abc');
    await tap(tester, find.widgetWithText(TextButton, 'Withdraw my consent'));
    expect(server.bodies['POST /updates/invites/abc'], {'consent': false});
    expect(find.textContaining('Your consent is withdrawn.'), findsOneWidget);
  });

  testWidgets('a question sent again after a lost reply carries the same key', (tester) async {
    final server = Server()..loseReply = true;
    await start(tester, server, '/updates/questions');
    expect(find.text('Written by the system'), findsOneWidget);
    await tester.enterText(find.byType(TextField), 'Is this a good year to study?');
    await tap(tester, find.widgetWithText(FilledButton, 'Ask'));
    await tap(tester, find.widgetWithText(FilledButton, 'Ask'));
    expect(server.keys, hasLength(2));
    expect(server.keys.toSet(), hasLength(1));
  });

  testWidgets('the yearly plan is shown first, with GST and what it gives', (tester) async {
    await start(tester, Server(), '/plans');
    expect(
      tester.getTopLeft(find.textContaining('₹499.00')).dy,
      lessThan(tester.getTopLeft(find.textContaining('₹49.00')).dy),
    );
    expect(find.text('Prices shown include GST.'), findsOneWidget); // one card for the plan's two prices
  });

  for (final lang in ['mr', 'hi']) {
    testWidgets('the screens fit a narrow phone in $lang', (tester) async {
      final server = Server();
      for (final path in ['/updates', '/updates/settings', '/updates/family', '/updates/questions']) {
        await start(tester, server, path, lang: lang);
        expect(tester.takeException(), isNull, reason: path);
      }
    });
  }
}
