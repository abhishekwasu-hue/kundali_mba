import 'dart:async';
import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/consult/call.dart';
import 'package:kundli/screens/consult/link.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

class FakeSocket implements ChatSocket {
  final frames = StreamController<dynamic>();
  final sent = <Map<String, dynamic>>[];
  @override
  int? closeCode;
  @override
  Stream<dynamic> get incoming => frames.stream;
  @override
  void send(String frame) => sent.add(jsonDecode(frame) as Map<String, dynamic>);
  @override
  void close() {}
  void server(Map<String, dynamic> frame) => frames.add(jsonEncode(frame));
}

class Server {
  Server({this.features = const ['consult_chat']});

  final List<String> features;
  final calls = <String>[];
  final queries = <String, Map<String, String>>{};
  final bodies = <String, Map<String, dynamic>>{};
  final sockets = <FakeSocket>[];
  int balance = 100000;
  String state = 'active', side = 'user';
  bool applied = false, favourite = false, previewShared = false, hasBank = false, bankPayouts = false;
  String kyc = 'verified';

  static const astrologer = {
    'id': 'a1',
    'name': 'Meera Joshi',
    'photo_url': null,
    'languages': ['mr', 'en'],
    'skills': ['vedic', 'career'],
    'experience_years': 8,
    'rates': {'chat': 1500},
    'rating': 4.5,
    'rating_count': 2,
    'status': 'online',
    'verified': true,
  };

  Map<String, dynamic> get session => {
    'id': 's1',
    'astrologer_id': 'a1',
    'astrologer_name': 'Meera Joshi',
    'as': side,
    'type': 'chat',
    'state': state,
    'rate_paise': 1500,
    'hold_paise': 7500,
    'billed_seconds': state == 'ended' ? 120 : 0,
    'cost_paise': state == 'ended' ? 3000 : 0,
    'shared_profile': false,
    'preview_shared': previewShared,
    'end_reason': state == 'ended' ? 'userEnded' : null,
    'created_at': '2026-12-23T10:00:00Z',
    'started_at': '2026-12-23T10:00:10Z',
    'ended_at': null,
    'summary': state == 'ended' ? 'Plan your week.' : null,
    'dispute': null,
    'review': null,
  };

  static Map<String, dynamic> decode(String body) => jsonDecode(body) as Map<String, dynamic>;

  static http.Response json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    calls.add(call);
    queries[call] = r.url.queryParameters;
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body) as Map<String, dynamic>;
    switch (call) {
      case 'GET /meta':
        return json({'max_questions': 5, 'free_sections': '*', 'features': features});
      case 'GET /me':
        return json({'age_confirmed': true});
      case 'GET /me/wallet':
        return json({'balance_paise': balance, 'lots': <Object>[]});
      case 'GET /profiles':
        return json({
          'profiles': [
            {'id': 'p1', 'name': 'Asha', 'relation': 'self'},
          ],
        });
      case 'GET /astrologers':
        return json({
          'items': [
            {...astrologer, 'favourite': favourite},
          ],
          'next_cursor': null,
        });
      case 'GET /astrologers/a1':
        return json({
          ...astrologer,
          'favourite': favourite,
          'bio': {'en': 'Vedic astrologer.'},
          'availability': [
            {'weekday': 0, 'start': '10:00', 'end': '13:00'},
          ],
          'reviews': [
            {'stars': 5, 'text': 'Clear and kind.', 'reply': null, 'at': '2026-12-20T10:00:00Z'},
          ],
        });
      case 'PUT /favourites/a1':
        favourite = true;
        return http.Response('', 204);
      case 'POST /sessions':
        state = 'requested';
        return json(session, 201);
      case 'GET /sessions/s1':
        return json(session);
      case 'GET /sessions/s1/messages':
        return json({
          'items': [
            {'type': 'message', 'seq': 1, 'sender': 'user', 'text': 'Namaskar', 'read': true},
          ],
          'next_cursor': null,
        });
      case 'POST /sessions/s1/review':
      case 'POST /sessions/s1/report':
      case 'POST /sessions/s1/dispute':
      case 'POST /sessions/s1/summary':
        return json({'ok': true}, 201);
      case 'POST /blocks':
        state = 'ended';
        return json({'ok': true}, 201);
      case 'POST /sessions/s1/end':
        state = 'ended';
        return json(session);
      case 'POST /sessions/s1/accept':
        state = 'accepted';
        return json(session);
      case 'GET /sessions/s1/preview':
        return json({
          'shared': true,
          'questions': [
            {'category': 'career', 'text': 'Should I change jobs?'},
            {'category': 'money', 'text': null},
          ],
          'summary': {
            'lagna_sign': 1,
            'moon_sign': 2,
            'nakshatra': 3,
            'pada': 1,
            'dasha': ['sun', 'moon'],
          },
        });
      case 'DELETE /sessions/s1/preview-consent':
        previewShared = false;
        return http.Response('', 204);
      case 'GET /sessions/s1/workspace':
        return json({
          'shared': false,
          'questions': [
            {'text': 'Should I change jobs?'},
          ],
        });
      case 'GET /sessions/s1/notes':
        return json({'text': ''});
      case 'PUT /sessions/s1/notes':
        return json({'ok': true});
      case 'GET /astrologer/status':
        if (!applied) return json({'detail': 'notAstrologer'}, 404);
        return json({
          'id': 'a1',
          'status': 'approved',
          'display_name': 'Meera Joshi',
          'test_done': true,
          'test_passed': true,
          'interview_at': null,
          'kyc_status': kyc,
          'has_bank': hasBank,
          'has_pan': hasBank,
          'bank_payouts': bankPayouts,
          'agreement_version': '1',
          'agreement_needed': '1',
          'online': false,
          'rates': {'chat': 1500},
          'bio': <String, String>{},
          'languages': ['mr'],
          'skills': ['vedic'],
          'photo_url': '',
        });
      case 'PUT /astrologer/status':
      case 'PUT /astrologer/rates':
        return json({});
      case 'PUT /astrologer/bank':
        kyc = 'pending';
        hasBank = true;
        return json({'kyc_status': kyc});
      case 'POST /astrologer/application':
        applied = true;
        return json({}, 201);
      case 'GET /astrologer/sessions':
        return json({
          'items': [
            {'id': 's1', 'state': 'requested', 'type': 'chat', 'rate_paise': 1500},
          ],
        });
      case 'GET /astrologer/earnings':
        return json({
          'outstanding_paise': 2100,
          'items': [
            {
              'session_id': 's1',
              'at': '2026-12-20T10:00:00Z',
              'gross_paise': 3000,
              'commission_paise': 900,
              'net_paise': 2100,
              'reversed_paise': 0,
            },
          ],
          'next_cursor': null,
          'payouts': bankPayouts
              ? [
                  {
                    'at': '2026-12-21T10:00:00Z',
                    'amount_paise': 2100,
                    'tds_paise': 210,
                    'tcs_paise': 0,
                    'status': 'paid',
                    'utr': 'UTR12345',
                  },
                ]
              : <Object>[],
        });
      default:
        return json({}, 404);
    }
  }

  Future<void> open(
    WidgetTester tester,
    String route, {
    double width = 390,
    String lang = 'en',
    CallMedia Function()? media,
  }) async {
    tester.view.physicalSize = Size(width, 3000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    SharedPreferences.setMockInitialValues({'lang': lang, 'token': 't', 'signedIn': true});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        key: UniqueKey(),
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(handle), base: 'http://test/api/v1')),
          if (media != null) callMediaProvider.overrideWithValue(media),
          chatSocketProvider.overrideWithValue((uri) {
            final socket = FakeSocket();
            sockets.add(socket);
            return socket;
          }),
        ],
        child: MediaQuery(
          data: MediaQueryData.fromView(tester.view).copyWith(disableAnimations: true),
          child: const KundliApp(),
        ),
      ),
    );
    await settle(tester);
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
    await settle(tester);
  }
}

/// pumpAndSettle would wait for the waiting screen's turning mandala and the chat's timers.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 12; i++) {
    await tester.pump(const Duration(milliseconds: 100));
  }
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await settle(tester);
}

/// Takes the app down so the chat's timers stop.
Future<void> close(WidgetTester tester) => tester.pumpWidget(const SizedBox());

void main() {
  testWidgets('with chat off nothing is offered, but onboarding opens', (tester) async {
    final server = Server(features: const []);
    await server.open(tester, '/');
    expect(find.text('Talk to an astrologer'), findsNothing);
    await server.open(tester, '/consult');
    expect(find.text('Consultations are not open at the moment.'), findsOneWidget);
    expect(server.calls, isNot(contains('GET /astrologers')));
    await server.open(tester, '/astrologer');
    expect(find.text('Astrologer application'), findsOneWidget);
    await close(tester);
  });

  testWidgets('list, filters, profile and favourite', (tester) async {
    final server = Server();
    await server.open(tester, '/consult', width: 1280);
    expect(find.text('Meera Joshi'), findsOneWidget);
    await tap(tester, find.text('Online only'));
    expect(server.queries['GET /astrologers'], {'online': 'true', 'sort': 'rating'});
    await tap(tester, find.text('Meera Joshi'));
    expect(find.text('Clear and kind.'), findsOneWidget);
    await tap(tester, find.byTooltip('Add to favourites'));
    expect(server.calls, contains('PUT /favourites/a1'));
    expect(find.byTooltip('Remove from favourites'), findsOneWidget);
    await close(tester);
  });

  testWidgets('a low wallet blocks the request; sharing a chart needs consent', (tester) async {
    final server = Server()..balance = 100;
    await server.open(tester, '/consult/request/a1');
    final button = find.widgetWithText(FilledButton, 'Request a chat');
    // not enough money: the one step that helps takes the place of the request
    expect(button, findsNothing);
    expect(find.text('Add money and continue'), findsOneWidget);
    server.balance = 100000;
    await server.open(tester, '/consult/request/a1');
    await tap(tester, find.text('Do not share'));
    await tap(tester, find.text('Asha').last);
    expect(tester.widget<FilledButton>(button).onPressed, isNull);
    await tap(tester, find.byType(Checkbox).first);
    await tap(tester, button);
    expect(server.bodies['POST /sessions'], isNot(contains('preview_consent')));
    expect(server.bodies['POST /sessions'], containsPair('profile_id', 'p1'));
    expect(server.bodies['POST /sessions'], containsPair('share_consent', true));
    expect(find.text('Waiting for the astrologer to answer...'), findsOneWidget);
    await close(tester);
  });

  testWidgets('a preview is sent only when ticked, and can be taken back while waiting', (tester) async {
    final server = Server()..previewShared = true;
    await server.open(tester, '/consult/request/a1');
    await tester.enterText(find.byType(TextField).last, 'Should I change jobs?');
    await settle(tester);
    await tap(tester, find.byType(Checkbox));
    await tap(tester, find.widgetWithText(FilledButton, 'Request a chat'));
    expect(server.bodies['POST /sessions'], containsPair('preview_consent', '2'));
    await tap(tester, find.text('Stop showing the preview'));
    expect(server.calls, contains('DELETE /sessions/s1/preview-consent'));
    expect(find.text('Stop showing the preview'), findsNothing);
    await close(tester);
  });

  testWidgets('chat: messages, receipts, typing, cost, low balance, reconnect and end', (tester) async {
    final server = Server();
    await server.open(tester, '/consult/session/s1');
    final socket = server.sockets.single;
    expect(socket.sent.first, {'type': 'auth', 'token': 't', 'last_seq': 0});
    socket.server({'type': 'state', 'state': 'active', 'billed_seconds': 60, 'cost_paise': 1500});
    socket.server({'type': 'message', 'seq': 1, 'sender': 'astrologer', 'text': 'How can I help?'});
    await settle(tester);
    expect(find.text('How can I help?'), findsOneWidget);
    expect(socket.sent.map((f) => f['type']), containsAll(['delivered', 'read']));
    expect(find.text('₹15.00'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'My question');
    await tester.tap(find.byTooltip('Send'));
    await settle(tester);
    final sent = socket.sent.lastWhere((f) => f['type'] == 'message');
    expect(find.byIcon(Icons.schedule), findsOneWidget);
    socket.server({'type': 'ack', 'client_id': sent['client_id'], 'seq': 2});
    socket.server({'type': 'read', 'seq': 2, 'from': 'astrologer'});
    socket.server({'type': 'typing', 'from': 'astrologer'});
    socket.server({'type': 'tick', 'billed_seconds': 180, 'cost_paise': 4500});
    socket.server({'type': 'low_balance', 'seconds_left': 90});
    await settle(tester);
    expect(find.text('Read'), findsOneWidget);
    expect(find.text('Typing...'), findsOneWidget);
    expect(find.text('₹45.00'), findsOneWidget);
    expect(find.text('Low balance. About 1:30 left.'), findsOneWidget);

    await socket.frames.close();
    await settle(tester);
    expect(find.text('Reconnecting...'), findsOneWidget);
    await tester.pump(const Duration(seconds: 2));
    await settle(tester);
    expect(server.sockets.length, 2);
    // own message 2 was read, so nothing before it is asked for again
    expect(server.sockets.last.sent.first['last_seq'], 2);
    server.sockets.last.server({'type': 'state', 'state': 'active', 'billed_seconds': 190, 'cost_paise': 4750});
    await settle(tester);

    await tap(tester, find.text('End session'));
    await tap(tester, find.widgetWithText(FilledButton, 'End session'));
    expect(server.calls, contains('POST /sessions/s1/end'));
    expect(find.text('Plan your week.'), findsOneWidget);
    expect(find.text('Namaskar'), findsOneWidget);
    await close(tester);
  });

  for (final side in ['user', 'astrologer']) {
    testWidgets('during the chat the $side can report and block, which ends it', (tester) async {
      final server = Server()..side = side;
      await server.open(tester, '/consult/session/s1');
      server.sockets.single.server({'type': 'state', 'state': 'active', 'billed_seconds': 0, 'cost_paise': 0});
      await settle(tester);
      // not through tap(): ensureVisible would also scroll the astrologer's tabs sideways
      await tester.tap(find.byTooltip('Report / Block'));
      await settle(tester);
      await tap(tester, find.text('Report'));
      await tester.enterText(find.byType(TextField).last, 'Asked for my number');
      await settle(tester);
      await tap(tester, find.widgetWithText(FilledButton, 'Send'));
      expect(server.bodies['POST /sessions/s1/report'], {'reason': 'Asked for my number'});
      // not through tap(): ensureVisible would also scroll the astrologer's tabs sideways
      await tester.tap(find.byTooltip('Report / Block'));
      await settle(tester);
      await tap(tester, find.text('Block'));
      await tap(tester, find.widgetWithText(FilledButton, 'Block'));
      expect(server.bodies['POST /blocks'], {'session_id': 's1'});
      expect(find.text('Transcript'), findsOneWidget);
      await close(tester);
    });
  }

  testWidgets('a message refused because of a pause goes when the session is active again', (tester) async {
    final server = Server();
    await server.open(tester, '/consult/session/s1');
    final socket = server.sockets.single;
    socket.server({'type': 'state', 'state': 'active', 'billed_seconds': 0, 'cost_paise': 0});
    await settle(tester);
    // the server has paused, but this device does not know it yet
    server.state = 'paused';
    await tester.enterText(find.byType(TextField), 'Are you there?');
    await tester.tap(find.byTooltip('Send'));
    await settle(tester);
    Iterable<Map> messages() => socket.sent.where((f) => f['type'] == 'message');
    final id = messages().single['client_id'];
    socket.server({'type': 'error', 'code': 'sessionNotActive', 'client_id': id});
    socket.server({'type': 'state', 'state': 'paused', 'billed_seconds': 0, 'cost_paise': 0});
    await settle(tester);
    expect(find.text('Are you there?'), findsOneWidget);
    server.state = 'active';
    socket.server({'type': 'state', 'state': 'active', 'billed_seconds': 0, 'cost_paise': 0});
    await settle(tester);
    expect(messages().length, greaterThan(1));
    expect(messages().map((m) => m['client_id']).toSet(), {id}); // the server takes it once
    socket.server({'type': 'ack', 'client_id': id, 'seq': 3});
    await settle(tester);
    expect(find.byIcon(Icons.schedule), findsNothing);
    await close(tester);
  });

  testWidgets('pings within 10 s; 4429 waits, 4401 stops', (tester) async {
    final server = Server();
    await server.open(tester, '/consult/session/s1');
    final socket = server.sockets.single;
    socket.server({'type': 'state', 'state': 'active', 'billed_seconds': 0, 'cost_paise': 0});
    await tester.pump(const Duration(seconds: 10));
    expect(socket.sent.map((f) => f['type']), contains('ping'));
    socket.closeCode = 4429;
    await socket.frames.close();
    await tester.pump(const Duration(seconds: 20));
    expect(server.sockets.length, 1);
    await tester.pump(const Duration(seconds: 11));
    await settle(tester);
    expect(server.sockets.length, 2);
    server.sockets.last.closeCode = 4401;
    await server.sockets.last.frames.close();
    await tester.pump(const Duration(minutes: 1));
    expect(server.sockets.length, 2);
    await close(tester);
  });

  testWidgets('afterwards: review, report, dispute and block', (tester) async {
    final server = Server()..state = 'ended';
    await server.open(tester, '/consult/session/s1');
    await tap(tester, find.byTooltip('4 stars'));
    await tap(tester, find.text('Send review'));
    expect(server.bodies['POST /sessions/s1/review'], {'stars': 4, 'text': ''});
    for (final (label, call) in [('Report', 'report'), ('Dispute the charge', 'dispute')]) {
      await tap(tester, find.widgetWithText(OutlinedButton, label));
      await tester.enterText(find.byType(TextField).last, 'Not as described');
      await settle(tester);
      await tap(tester, find.widgetWithText(FilledButton, 'Send'));
      expect(server.bodies['POST /sessions/s1/$call'], {'reason': 'Not as described'});
    }
    await tap(tester, find.widgetWithText(OutlinedButton, 'Block'));
    await tap(tester, find.widgetWithText(FilledButton, 'Block'));
    expect(server.bodies['POST /blocks'], {'session_id': 's1'});
    await close(tester);
  });

  testWidgets('astrologer: apply', (tester) async {
    final server = Server();
    await server.open(tester, '/astrologer');
    await tester.enterText(find.widgetWithText(TextField, 'Display name'), 'Meera Joshi');
    await tester.enterText(find.widgetWithText(TextField, 'Experience (years)'), '8');
    await tap(tester, find.widgetWithText(FilterChip, 'Vedic').first);
    await tap(tester, find.widgetWithText(FilterChip, 'English'));
    await tap(tester, find.widgetWithText(FilterChip, 'Career'));
    await tester.enterText(find.byType(TextField).last, 'A reading of a tenth house question.');
    await tap(tester, find.text('Send application'));
    expect(server.bodies['POST /astrologer/application'], containsPair('languages', ['en']));
    expect(find.text('Available for chats'), findsOneWidget);
    await close(tester);
  });

  testWidgets('astrologer: online, incoming request, accept, workspace, notes, summary, earnings', (tester) async {
    final server = Server()
      ..applied = true
      ..side = 'astrologer'
      ..state = 'requested';
    await server.open(tester, '/astrologer');
    await tap(tester, find.byType(Switch).first);
    expect(server.bodies['PUT /astrologer/status'], {'online': true});
    await tap(tester, find.widgetWithText(FilledButton, 'Open'));
    // the server shows the chart and questions only after the request is accepted
    expect(server.calls, isNot(contains('GET /sessions/s1/workspace')));
    expect(find.text('• Should I change jobs?'), findsOneWidget);
    await tap(tester, find.text('Accept'));
    expect(server.calls, contains('POST /sessions/s1/accept'));
    server.sockets.last.server({'type': 'state', 'state': 'active', 'billed_seconds': 0, 'cost_paise': 0});
    await settle(tester);
    await tap(tester, find.text('Chart'));
    expect(find.text('• Should I change jobs?'), findsOneWidget);
    await tap(tester, find.text('Notes'));
    await tester.enterText(find.byType(TextField).last, 'Saturn period');
    await tap(tester, find.text('Save'));
    expect(server.bodies['PUT /sessions/s1/notes'], {'text': 'Saturn period'});
    server.state = 'ended';
    server.sockets.last.server({'type': 'ended', 'reason': 'userEnded', 'billed_seconds': 120, 'cost_paise': 3000});
    await settle(tester);
    await tester.enterText(find.widgetWithText(TextField, 'Write the summary'), 'Plan your week.');
    await tap(tester, find.text('Send summary'));
    expect(server.bodies['POST /sessions/s1/summary'], {'text': 'Plan your week.'});
    await server.open(tester, '/astrologer/earnings');
    expect(find.text('₹21.00'), findsNWidgets(2)); // outstanding, and the net of the one session
    await close(tester);
  });
  testWidgets('astrologer: bank details are saved and then wait for verification', (tester) async {
    final server = Server()
      ..applied = true
      ..bankPayouts = true;
    await server.open(tester, '/astrologer');
    await tap(tester, find.widgetWithText(FilledButton, 'Save').first);
    expect(server.calls, isNot(contains('PUT /astrologer/bank')));
    Future<void> type(String label, String value) => tester.enterText(find.widgetWithText(TextField, label), value);
    await type('Account holder name', 'Meera Joshi');
    await type('Account number', '123456789012');
    await type('IFSC code', 'sbin0001234');
    await tap(tester, find.widgetWithText(FilledButton, 'Save').first);
    expect(server.bodies['PUT /astrologer/bank'], containsPair('ifsc', 'SBIN0001234'));
    expect(find.text('KYC pending'), findsOneWidget);
    expect(find.text('A PAN is on record. Leave empty to keep it.'), findsOneWidget);
    await server.open(tester, '/astrologer/earnings');
    expect(find.textContaining('UTR: UTR12345'), findsOneWidget);
    await close(tester);
  });

  // an overflowing row fails the test by itself
  testWidgets('no overflow at 390 and 1280 in Marathi and Hindi', (tester) async {
    for (final (lang, width) in [('mr', 390.0), ('hi', 390.0), ('mr', 1280.0)]) {
      for (final route in ['/', '/consult', '/consult/astrologer/a1', '/consult/request/a1', '/consult/history']) {
        await Server().open(tester, route, width: width, lang: lang);
        await close(tester);
      }
      for (final (side, state) in [
        ('user', 'requested'),
        ('user', 'active'),
        ('user', 'ended'),
        ('astrologer', 'requested'),
        ('astrologer', 'active'),
        ('astrologer', 'ended'),
      ]) {
        final server = Server()
          ..side = side
          ..state = state;
        await server.open(tester, '/consult/session/s1', width: width, lang: lang);
        if (state == 'active') {
          server.sockets.last
            ..server({'type': 'state', 'state': 'active', 'billed_seconds': 3600, 'cost_paise': 12345600})
            ..server({'type': 'low_balance', 'seconds_left': 90});
          await settle(tester);
        }
        await close(tester);
      }
      for (final route in ['/astrologer', '/astrologer/earnings']) {
        await (Server()
              ..applied = true
              ..bankPayouts = true)
            .open(tester, route, width: width, lang: lang);
        await close(tester);
      }
      await Server().open(tester, '/astrologer', width: width, lang: lang);
      await close(tester);
    }
  });
}
