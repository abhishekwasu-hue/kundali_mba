import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/payments.dart';
import 'package:kundli/screens/trust/trust.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

const allFlags = [
  'partner_signup',
  'purohit_booking',
  'area_marketplace',
  'family_tithi',
  'family_board',
  'baby_names',
  'second_opinion',
  'prediction_diary',
  'wellbeing_referral',
  'consult_chat',
];

class FakePay implements PaymentProvider {
  final paid = <Map<String, dynamic>>[];
  @override
  Future<void> pay(Map<String, dynamic> intent) async => paid.add(intent);
}

class Server {
  Server({this.features = allFlags});

  final List<String> features;
  final calls = <String>[];
  final bodies = <String, Map<String, dynamic>>{};
  Map<String, dynamic> partner = {'exists': false};

  /// Replies that one test sets, looked at first.
  final extra = <String, Object>{};

  static const card = {
    'id': 'sp1',
    'name': 'Govind Kulkarni',
    'photo_url': '',
    'roles': ['purohit'],
    'languages': ['mr'],
    'experience_years': 12,
    'traditions': ['rigvedi'],
    'rites': [
      {
        'rite_key': 'shraddha',
        'name': 'Shraddha',
        'dakshina_paise': 150000,
        'samagri_included': false,
        'samagri_paise': 30000,
        'travel_paise': 0,
      },
    ],
    'areas': [
      {'state': 'Maharashtra', 'district': 'Pune', 'taluka': ''},
    ],
    'rating': 4.6,
    'rating_count': 5,
    'badges': ['kyc', 'references'],
    'distance_km': 3.2,
    'price_from_paise': 150000,
    'astrologer_id': null,
    'rates': <String, int>{},
    'inperson_paise': null,
    'intro': null,
    'ai': false,
    'bio': {'en': 'Family rites.'},
    'hours': <Object>[],
    'temples': <String>[],
    'reviews': <Object>[],
  };

  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    calls.add(call);
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body) as Map<String, dynamic>;
    http.Response json(Object body, [int status = 200]) => http.Response.bytes(
      utf8.encode(jsonEncode(body)),
      status,
      headers: {'content-type': 'application/json; charset=utf-8'},
    );
    if (extra[call] case final Object body) return json(body);
    switch (call) {
      case 'POST /auth/guest':
        return json({'token': 't'});
      case 'GET /meta':
        return json({
          'max_questions': 5,
          'free_sections': '*',
          'features': features,
          'payments': {'gateway': true},
        });
      case 'GET /me':
        return json({'age_confirmed': true});
      case 'GET /profiles':
        return json({
          'profiles': [
            {'id': 'p1', 'name': 'Asha', 'relation': 'self'},
          ],
        });
      case 'GET /partners/join-info':
        return json({
          'agreement_version': '1',
          'references_required': 2,
          'traditions': ['rigvedi', 'other'],
          'benefits': <String>[],
        });
      case 'GET /partners/me':
        return json(partner);
      case 'PUT /partners/me':
        partner = {...partner, 'exists': true, ...bodies[call]!, 'roles': <String, Object>{}};
        return json(partner);
      case 'GET /marketplace':
        return json({
          'items': [card],
          'next_cursor': null,
        });
      case 'GET /marketplace/sp1':
        return json(card);
      case 'GET /rites':
        return json({
          'items': [
            {
              'key': 'shraddha',
              'name': 'Shraddha',
              'description': 'The annual rite for an ancestor.',
              'places': ['home', 'online-sankalp'],
              'needs_muhurta': false,
              'family_samagri': <String>[],
              'purohit_samagri': <String>[],
              'min_paise': 100000,
              'max_paise': 500000,
            },
          ],
        });
      case 'GET /family/ancestors':
        return json({
          'items': [
            {
              'id': 'an1',
              'name': 'Vasant',
              'relation': 'Grandfather',
              'observed': {'tithi': 8, 'paksha': 'krishna', 'month': 'ashwin', 'month_name': 'Ashwin'},
              'next': {
                'date': '2027-10-22',
                'candidates': ['2027-10-22', '2027-10-23'],
                'notes': ['The tithi touches two afternoons.'],
                'flags': <String>[],
              },
              'pitru_paksha': null,
              'sarva_pitru': null,
              'book': {'rite_key': 'shraddha'},
            },
          ],
        });
      case 'GET /bookings/b1':
        return json({
          'id': 'b1',
          'as': 'user',
          'kind': 'rite',
          'rite_key': 'shraddha',
          'mode': 'home',
          'status': 'done',
          'start_at': '2027-01-05T04:30:00Z',
          'partner_name': 'Govind Kulkarni',
          'price': {'dakshina_paise': 150000, 'total_paise': 150000},
          'contact': {'phone': '9800000000'},
          'proofs': <Object>[],
        });
      case 'POST /bookings/b1/confirm':
        return json({'id': 'b1'});
      case 'GET /trust/wellbeing-card':
        return json({
          'show': true,
          'title': 'You are not alone',
          'text': 'Talking to someone can help.',
          'helpline': '14416',
          'emergency': '112',
          'astrologer_note': null,
        });
    }
    return json({'detail': 'notFound'}, 404);
  }
}

Future<(Server, FakePay, List<String>)> open(
  WidgetTester tester,
  String path, {
  Server? server,
  Size size = const Size(420, 2600),
  String lang = 'en',
}) async {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': lang, 'signedIn': true, 'token': 't'});
  final prefs = await SharedPreferences.getInstance();
  final fake = server ?? Server();
  final pay = FakePay();
  final dialled = <String>[];
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(fake.handle), base: 'https://x.test/api/v1')),
        paymentProvidersProvider.overrideWithValue({'gateway': pay}),
        dialProvider.overrideWithValue((n) async => dialled.add(n)),
      ],
      child: const KundliApp(),
    ),
  );
  await tester.pump();
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);
  await settle(tester);
  return (fake, pay, dialled);
}

/// The stars animate for ever, so wait for the requests rather than for stillness.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 8; i++) {
    await tester.pump(const Duration(milliseconds: 100));
  }
}

void main() {
  testWidgets('no entry point shows while the flags are off', (tester) async {
    await open(tester, '/', server: Server(features: const []));
    for (final text in ['Book a puja or rite', 'Astrologers and purohits in your area', 'Family board', 'Nearby']) {
      expect(find.text(text), findsNothing);
    }
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/settings');
    await settle(tester);
    expect(find.text('Join as a service partner'), findsNothing);
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/partner/join');
    await settle(tester);
    expect(find.text('This service is not open yet.'), findsOneWidget);
  });

  testWidgets('the menu offers to join, and the form saves where the applicant is', (tester) async {
    final (server, _, _) = await open(tester, '/settings');
    await tester.tap(find.text('Join as a service partner'));
    await settle(tester);
    await tester.tap(find.byKey(const ValueKey('role_purohit')));
    await tester.pump();
    await tester.tap(find.text('Continue'));
    await settle(tester);
    expect(server.bodies['PUT /partners/me'], {
      'progress': {
        'step': 'identity',
        'roles': ['purohit'],
      },
    });
    expect(find.text('Name shown to people'), findsOneWidget);
  });

  testWidgets('the marketplace shows checks done and no phone number', (tester) async {
    await open(tester, '/nearby');
    expect(find.text('Govind Kulkarni'), findsOneWidget);
    expect(find.text('Identity checked'), findsOneWidget);
    expect(find.textContaining('certified'), findsNothing);
    await tester.tap(find.text('Govind Kulkarni'));
    await settle(tester);
    expect(find.textContaining('shown only after a confirmed booking'), findsOneWidget);
    expect(find.text('Book Shraddha'), findsOneWidget);
  });

  testWidgets('a shraddha day in doubt shows both days and the way to book', (tester) async {
    await open(tester, '/family/ancestors');
    expect(find.textContaining('Possible days'), findsOneWidget);
    expect(find.text('Book a purohit for shraddha'), findsOneWidget);
  });

  testWidgets('the customer confirms a rite that was marked done', (tester) async {
    final (server, _, _) = await open(tester, '/bookings/b1');
    expect(find.textContaining('9800000000'), findsOneWidget);
    await tester.tap(find.text('Yes, it was'));
    await settle(tester);
    expect(server.bodies['POST /bookings/b1/confirm'], {'ok': true});
  });

  testWidgets('the wellbeing card offers the two helplines', (tester) async {
    final (_, _, dialled) = await open(tester, '/second-opinion');
    expect(find.text('You are not alone'), findsOneWidget);
    await tester.tap(find.text('Call Tele-MANAS 14416'));
    await tester.tap(find.text('Call emergency 112'));
    expect(dialled, ['14416', '112']);
  });

  testWidgets('an astrologer is not asked for rite hours, and the areas reach the application', (tester) async {
    const pune = {'state': 'Maharashtra', 'district': 'Pune', 'taluka': ''};
    final server = Server()
      ..partner = {
        'exists': true,
        'roles': <String, Object>{},
        'progress': {
          'step': 'areas',
          'roles': ['astrologer'],
          'areas': [pune],
        },
      };
    await open(tester, '/partner/join', server: server);
    await tester.tap(find.byKey(const ValueKey('save')));
    await settle(tester);
    expect(server.bodies['PUT /partners/me'], {
      'progress': {
        'step': 'astrologer',
        'roles': ['astrologer'],
        'areas': [pune],
      },
    });
    server.extra['POST /partners/me/roles/astrologer'] = {...server.partner, 'exists': true};
    server.extra['PUT /partners/me/areas/astrologer'] = {...server.partner, 'exists': true};
    await tester.tap(find.byKey(const ValueKey('save')));
    await settle(tester);
    expect(server.bodies['PUT /partners/me/areas/astrologer'], {
      'items': [pune],
    });
    expect(server.calls.where((c) => c.contains('hours')), isEmpty);
    expect(((server.bodies['PUT /partners/me']!['progress']) as Map).containsKey('areas'), isFalse);
  });

  testWidgets('the wellbeing card leads to the counsellor', (tester) async {
    final server = Server()
      ..extra['GET /trust/wellbeing-card'] = {
        'show': true,
        'title': 'You are not alone',
        'text': 'Talking to someone can help.',
        'helpline': '14416',
        'emergency': '112',
        'counsellor': {'partner_id': 'sp1'},
      };
    await open(tester, '/second-opinion', server: server);
    await tester.tap(find.byKey(const ValueKey('counsellor')));
    await settle(tester);
    expect(find.text('Govind Kulkarni'), findsOneWidget);
  });

  testWidgets('after words of distress the way to book a rite is not offered', (tester) async {
    await open(tester, '/nearby');
    expect(find.text('Book a puja or rite'), findsNothing);
    await open(tester, '/', server: Server());
    expect(find.text('Book a puja or rite'), findsNothing);
  });

  testWidgets('without distress the way to book a rite is there', (tester) async {
    await open(tester, '/nearby', server: Server()..extra['GET /trust/wellbeing-card'] = {'show': false});
    expect(find.text('Book a puja or rite'), findsOneWidget);
  });

  testWidgets('a visit that has started is reported, not cancelled, and names the astrologer', (tester) async {
    final server = Server()
      ..extra['GET /bookings/b1'] = {
        'id': 'b1',
        'as': 'user',
        'kind': 'in_person',
        'status': 'accepted',
        'start_at': '2020-01-05T04:30:00Z',
        'partner_name': 'Govind Kulkarni',
        'price': {'dakshina_paise': 150000, 'total_paise': 150000},
        'proofs': <Object>[],
      };
    await open(tester, '/bookings/b1', server: server);
    expect(find.textContaining('Astrologer'), findsWidgets);
    expect(find.textContaining('Purohit'), findsNothing);
    expect(find.text('Cancel booking'), findsNothing);
    await tester.tap(find.text('No, there is a problem'));
    await settle(tester);
    expect(server.bodies['POST /bookings/b1/confirm'], {'ok': false});
  });

  testWidgets('a diary answer can carry a note', (tester) async {
    final server = Server()
      ..extra['GET /trust/predictions'] = {
        'app_record': <String, int>{},
        'items': [
          {
            'id': 'd1',
            'source': 'app',
            'topic': 'career',
            'text': 'A new job.',
            'window_from': '2026-01-01',
            'window_to': '2026-02-01',
            'outcome': null,
            'due': true,
          },
        ],
      }
      ..extra['PUT /trust/predictions/d1'] = <String, Object>{};
    await open(tester, '/diary', server: server);
    await tester.enterText(find.byKey(const ValueKey('note_d1')), 'Came in March.');
    await tester.tap(find.text('Partly'));
    await settle(tester);
    expect(server.bodies['PUT /trust/predictions/d1'], {'outcome': 'partly', 'note': 'Came in March.'});
  });

  testWidgets('a shraddha reminder books in one tap', (tester) async {
    final server = Server()
      ..extra['GET /notifications'] = {
        'items': [
          {
            'id': 'n1',
            'code': 'shraddhaReminder',
            'created_at': '2027-01-01T00:00:00Z',
            'read_at': '2027-01-01T00:00:00Z',
            'params': {'on': '2027-02-01', 'rite_key': 'shraddha'},
          },
        ],
        'next_cursor': null,
      };
    await open(tester, '/inbox', server: server);
    await tester.tap(find.text('Book a purohit for shraddha'));
    await settle(tester);
    expect(GoRouter.of(tester.element(find.byType(Scaffold).last)).state.uri.path, '/rites/shraddha/book');
  });

  testWidgets('a purohit sees the coming muhurta days', (tester) async {
    final server = Server()
      ..extra['GET /partners/me/dashboard'] = {
        'partner': {'display_name': 'Govind'},
        'roles': {
          'purohit': {'status': 'approved'},
        },
      }
      ..extra['GET /partners/me/demand'] = {
        'items': [
          {
            'date': '2027-01-09',
            'rites': ['shraddha'],
            'bookings': 3,
          },
        ],
      };
    await open(tester, '/partner', server: server);
    expect(find.textContaining('Shraddha'), findsOneWidget);
    expect(find.text('Bookings in your districts: 3'), findsOneWidget);
  });

  for (final (lang, shown) in [('en', findsOneWidget), ('mr', findsNothing)]) {
    testWidgets('the English source note of a name is shown only in English ($lang)', (tester) async {
      final server = Server()
        ..extra['GET /family/names'] = {
          'syllables': <String>[],
          'notes': <String>[],
          'items': [
            {'id': '1', 'name': 'Anil', 'meaning': 'wind', 'source': 'Sanskrit dictionary'},
          ],
        };
      await open(tester, '/family/names', server: server, lang: lang);
      expect(find.textContaining('Sanskrit dictionary'), shown);
    });
  }

  testWidgets('the family board says which dasha level is which', (tester) async {
    Map<String, String> period(String name) => {'name': name, 'start': '2026-01-01', 'end': '2028-01-01'};
    final server = Server()
      ..extra['GET /family/board'] = {
        'items': [
          {
            'profile_id': 'p1',
            'name': 'Asha',
            'dasha': {'maha': period('Guru'), 'antar': period('Shani'), 'pratyantar': period('Budh')},
          },
        ],
      };
    await open(tester, '/family/board', server: server);
    expect(find.textContaining('Mahadasha: Guru'), findsOneWidget);
    expect(find.textContaining('Antardasha: Shani'), findsOneWidget);
    expect(find.textContaining('Pratyantar dasha: Budh'), findsOneWidget);
  });

  for (final (quiet, shown) in [(true, findsNothing), (false, findsOneWidget)]) {
    testWidgets('the store is not offered in a quiet period (quiet: $quiet)', (tester) async {
      final server = Server(features: const [...allFlags, 'store'])
        ..extra['GET /trust/wellbeing-card'] = {'show': quiet};
      await open(tester, '/', server: server);
      expect(find.widgetWithIcon(ListTile, Icons.storefront_outlined), shown);
      expect(find.widgetWithIcon(ListTile, Icons.shopping_bag_outlined), findsOneWidget);
    });
  }

  test('session credit may go through the gateway on Android, digital goods may not', () {
    final providers = {'gateway': FakePay()};
    expect(providerFor(providers, {'path': 'gateway', 'product': 'session_credit'}, 'android'), isNotNull);
    expect(providerFor(providers, {'path': 'gateway', 'product': 'wallet_recharge'}, 'android'), isNull);
    expect(providerFor(providers, {'path': 'gateway', 'product': 'report'}, 'android'), isNull);
  });
}
