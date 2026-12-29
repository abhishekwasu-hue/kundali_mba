import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:kundli/screens/consult/call.dart';
import 'package:material_ui/material_ui.dart';

import 'consult_test.dart' show Server, close, tap;

class FakeMedia extends CallMedia {
  final log = <String>[];
  bool fail = false, on = false;

  @override
  bool get connected => on;
  @override
  Future<void> connect(Map<String, dynamic> ticket) async {
    if (fail) throw Exception('no media');
    log.add('connect ${ticket['token']}');
    on = true;
    notifyListeners();
  }

  @override
  Future<void> setMicrophone(bool value) async => log.add('mic $value');
  @override
  Future<void> setCamera(bool value) async => log.add('camera $value');
  @override
  Future<void> leave() async {
    log.add('leave');
    on = false;
    notifyListeners();
  }

  @override
  Widget? remoteVideo() => const Placeholder();
}

class CallServer extends Server {
  bool noSlots = false;
  CallServer({super.features = const ['consult_chat', 'consult_voice', 'consult_video', 'appointments']});

  bool recording = false, consented = false;
  String type = 'video', status = 'booked';
  bool prepaid = false;
  int asked = 0;
  String? dispute;

  Map<String, dynamic> get appointment => {
    'id': 'ap1',
    'as': side,
    'astrologer_id': 'a1',
    'astrologer_name': 'Meera Joshi',
    'type': 'voice',
    'start_at': '2026-12-25T10:30:00Z',
    'end_at': '2026-12-25T11:00:00Z',
    'status': status,
    'pay': 'hold',
    'held_paise': 7500,
    'fee_paise': status == 'no_show_user' ? 3000 : 0,
    'session_id': status == 'started' ? 's1' : null,
    'user_joined': false,
    'astrologer_joined': false,
    'late_cancel_fee_paise': 750,
    'can_dispute': status == 'no_show_user' && dispute == null,
    'dispute': dispute == null ? null : {'status': dispute, 'refund_paise': 1000},
  };

  @override
  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    switch (call) {
      case 'GET /sessions/s1':
        return Server.json({
          ...session,
          'type': type,
          'extension_minutes': asked,
          if (prepaid) 'ends_by': '2026-12-25T11:00:00Z',
        });
      case 'POST /sessions/s1/extend/accept':
      case 'POST /sessions/s1/extend/decline':
        calls.add(call);
        asked = 0;
        return Server.json({'session_id': 's1'});
      case 'POST /sessions/s1/extend':
      case 'POST /appointments/ap1/dispute':
        calls.add(call);
        bodies[call] = Server.decode(r.body);
        if (call.endsWith('dispute')) dispute = 'open';
        if (call.endsWith('extend')) asked = 10;
        return Server.json({'id': 'd1', 'status': 'open'}, 200);
      case 'POST /sessions/s1/rtc-token':
        calls.add(call);
        if (recording && !r.body.contains('true')) return Server.json({'detail': 'recordingConsentNeeded'}, 409);
        return Server.json({'token': 't1', 'url': 'wss://x', 'video': type == 'video', 'recording': recording});
      case 'GET /astrologers/a1':
        calls.add(call);
        return Server.json({
          ...Server.astrologer,
          'rates': {'chat': 1500, 'voice': 2000, 'video': 3000},
          'favourite': false,
          'bio': <String, String>{},
          'availability': <Object>[],
          'reviews': <Object>[],
        });
      case 'GET /appointments/slots':
        calls.add(call);
        queries[call] = r.url.queryParameters;
        return Server.json({
          'astrologer_name': 'Meera Joshi',
          'type': r.url.queryParameters['type'],
          'rate_paise': 2000,
          'slots': noSlots ? <String>[] : ['2026-12-25T10:30:00Z', '2026-12-25T11:00:00Z'],
          'pay': {'hold': 10000, 'prepay': 60000},
          'terms': {
            'free_cancel_hours': 24,
            'late_cancel_fee_bps': 1000,
            'no_show_minutes': 10,
            'user_no_show_fee_bps': 0,
          },
        });
      case 'GET /appointments':
        calls.add(call);
        queries[call] = r.url.queryParameters;
        return Server.json({
          'items': [appointment],
          'next_cursor': null,
        });
      case 'POST /appointments':
      case 'POST /appointments/ap1/reschedule':
      case 'POST /appointments/ap1/join':
      case 'POST /appointments/ap1/cancel':
      case 'POST /appointments/ap1/start':
        calls.add(call);
        bodies[call] = r.body.isEmpty ? {} : Server.decode(r.body);
        return Server.json({'id': 'ap1', 'session_id': 's1'}, call == 'POST /appointments' ? 201 : 200);
    }
    return super.handle(r);
  }
}

void main() {
  late FakeMedia media;
  setUp(() => media = FakeMedia());

  Future<void> open(WidgetTester tester, CallServer server, String route, {double width = 390, String lang = 'en'}) =>
      server.open(tester, route, width: width, lang: lang, media: () => media);

  testWidgets('a video call: join, mute, camera, leave, and hang up on closing', (tester) async {
    final server = CallServer();
    await open(tester, server, '/consult/session/s1');
    await tap(tester, find.text('Join the call'));
    expect(media.log, ['connect t1']);
    expect(find.text('You are on the call.'), findsOneWidget);
    await tap(tester, find.byTooltip('Mute'));
    await tap(tester, find.byTooltip('Camera off'));
    expect(media.log, containsAllInOrder(['mic false', 'camera false']));
    await tap(tester, find.text('Leave the call'));
    expect(find.text('Join the call'), findsOneWidget);
    await close(tester);
    expect(media.log.last, 'leave');
  });

  testWidgets('recording asks for consent first; a failed connection says so', (tester) async {
    final server = CallServer()
      ..recording = true
      ..type = 'voice';
    await open(tester, server, '/consult/session/s1');
    await tap(tester, find.text('Join the call'));
    expect(find.text('Call recording'), findsOneWidget);
    await tap(tester, find.text('Cancel'));
    expect(media.log, isEmpty);
    media.fail = true;
    await tap(tester, find.text('Join the call'));
    await tap(tester, find.text('I agree'));
    expect(find.textContaining('The call could not connect'), findsOneWidget);
    await close(tester);
  });

  testWidgets('with no free time, booking asks for nothing', (tester) async {
    final server = CallServer()..noSlots = true;
    await open(tester, server, '/consult/book/a1?type=voice');
    expect(find.text('No free times right now.'), findsOneWidget);
    expect(find.textContaining('Hold ₹'), findsNothing);
    expect(find.text('Confirm booking'), findsNothing);
    await close(tester);
  });

  testWidgets('profile offers each kind; booking shows prices and terms before reserving', (tester) async {
    final server = CallServer();
    await open(tester, server, '/consult/astrologer/a1');
    expect(find.text('Ask for a voice call'), findsOneWidget);
    expect(find.text('Ask for a video call'), findsOneWidget);
    await open(tester, server, '/consult/book/a1?type=voice');
    expect(server.queries['GET /appointments/slots'], {'astrologer_id': 'a1', 'type': 'voice'});
    expect(find.textContaining('Free cancellation until 24 hours before'), findsOneWidget);
    expect(find.text('Hold ₹100.00 now'), findsOneWidget);
    await tap(tester, find.byType(ChoiceChip).first);
    await tap(tester, find.text('Prepay the whole slot: ₹600.00'));
    await tap(tester, find.text('Confirm booking'));
    expect(server.bodies['POST /appointments'], containsPair('pay', 'prepay'));
    expect(server.calls, contains('GET /appointments'));
    await close(tester);
  });

  testWidgets('my appointments: arrive, move, cancel with the charge shown', (tester) async {
    final server = CallServer();
    await open(tester, server, '/consult/appointments');
    await tap(tester, find.text('I am here'));
    await tap(tester, find.text('Cancel appointment'));
    expect(find.textContaining('₹7.50'), findsOneWidget);
    await tap(tester, find.widgetWithText(FilledButton, 'Cancel appointment'));
    expect(server.calls, containsAll(['POST /appointments/ap1/join', 'POST /appointments/ap1/cancel']));
    await tap(tester, find.text('Change time'));
    await tap(tester, find.byType(ChoiceChip).last);
    await tap(tester, find.text('Confirm booking'));
    expect(server.bodies['POST /appointments/ap1/reschedule'], {'start': '2026-12-25T11:00:00Z'});
    await close(tester);
  });

  testWidgets('the astrologer calendar starts a session', (tester) async {
    final server = CallServer()..side = 'astrologer';
    await open(tester, server, '/astrologer/calendar');
    expect(server.queries['GET /appointments'], {'as': 'astrologer'});
    await tap(tester, find.text('Start the session'));
    expect(server.calls, contains('POST /appointments/ap1/start'));
    await close(tester);
  });

  testWidgets('a prepaid session is extended only after the client says yes', (tester) async {
    final server = CallServer()..prepaid = true;
    await open(tester, server, '/consult/session/s1');
    expect(find.textContaining('This prepaid session ends at'), findsOneWidget);
    await tap(tester, find.text('Add 10 minutes'));
    expect(find.textContaining('₹150.00'), findsOneWidget);
    expect(server.calls, isNot(contains('POST /sessions/s1/extend')));
    await tap(tester, find.widgetWithText(FilledButton, 'Add 10 minutes').last);
    expect(server.bodies['POST /sessions/s1/extend'], {'minutes': 10});
    expect(find.textContaining('Waiting for the astrologer to agree (10'), findsOneWidget);
    await close(tester);
  });

  testWidgets('the astrologer accepts or declines more time', (tester) async {
    for (final (button, answer) in [('Accept', 'accept'), ('Decline', 'decline')]) {
      final server = CallServer()
        ..side = 'astrologer'
        ..prepaid = true
        ..asked = 10;
      await open(tester, server, '/consult/session/s1');
      expect(find.text('The client asks for 10 more minutes.'), findsOneWidget);
      await tap(tester, find.textContaining(button).first);
      expect(server.calls, contains('POST /sessions/s1/extend/$answer'));
      expect(find.text('The client asks for 10 more minutes.'), findsNothing);
      await close(tester);
    }
  });

  testWidgets('a charged appointment fee can be disputed once', (tester) async {
    final server = CallServer()..status = 'no_show_user';
    await open(tester, server, '/consult/appointments');
    await tap(tester, find.text('Dispute the charge'));
    await tester.enterText(find.byType(TextField), 'I was there');
    await tester.pump();
    await tap(tester, find.byType(FilledButton).last);
    expect(server.bodies['POST /appointments/ap1/dispute'], {'reason': 'I was there'});
    expect(find.text('The dispute is being checked.'), findsOneWidget);
    expect(find.text('Dispute the charge'), findsNothing);
    server.dispute = 'refunded';
    await close(tester);
    await open(tester, server, '/consult/appointments');
    expect(find.textContaining('Refunded: ₹10.00'), findsOneWidget);
    await close(tester);
  });

  testWidgets('no overflow at 390 and 1280 in Marathi and Hindi', (tester) async {
    for (final (lang, width) in [('mr', 390.0), ('hi', 390.0), ('mr', 1280.0)]) {
      for (final route in [
        '/consult/astrologer/a1',
        '/consult/book/a1?type=video',
        '/consult/appointments',
        '/consult/session/s1',
      ]) {
        final server = CallServer()
          ..prepaid = true
          ..status = 'no_show_user';
        await open(tester, server, route, width: width, lang: lang);
        await close(tester);
      }
      for (final side in ['user', 'astrologer']) {
        final server = CallServer()
          ..side = side
          ..prepaid = true
          ..asked = 10;
        await open(tester, server, '/consult/session/s1', width: width, lang: lang);
        await close(tester);
      }
      for (final status in ['no_show_user', 'started']) {
        await open(tester, CallServer()..status = status, '/astrologer/calendar', width: width, lang: lang);
        await close(tester);
      }
    }
  });
}
