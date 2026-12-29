import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import 'p17_test.dart';

void main() {
  testWidgets('home groups its entries, and My bookings is one of them', (tester) async {
    await open(tester, '/', server: Server()..extra['GET /trust/wellbeing-card'] = {'show': false});
    for (final heading in ['Family', 'Puja and experts', 'Mine']) {
      expect(find.text(heading), findsOneWidget);
    }
    expect(find.text('My bookings'), findsOneWidget);
    expect(find.text('Kundli and matching'), findsNothing);
  });

  testWidgets('the dashboard is offered to partners only', (tester) async {
    await open(tester, '/settings');
    expect(find.text('Join as a service partner'), findsOneWidget);
    expect(find.text('Partner dashboard'), findsNothing);
    await open(tester, '/', server: Server());
    await open(tester, '/settings', server: Server()..partner = {'exists': true});
    expect(find.text('Partner dashboard'), findsOneWidget);
  });

  testWidgets('who is not a partner is offered to join, not to try again', (tester) async {
    await open(tester, '/partner');
    expect(find.text('You have not joined as a service partner yet.'), findsOneWidget);
    expect(find.text('Join as a service partner'), findsOneWidget);
  });

  testWidgets('rites can be searched, with the bookings at the top', (tester) async {
    await open(tester, '/rites');
    expect(find.byKey(const ValueKey('toBookings')), findsOneWidget);
    await tester.enterText(find.byKey(const ValueKey('searchRites')), 'zzz');
    await tester.pump();
    expect(find.text('Shraddha'), findsNothing);
    expect(find.text('No puja or rite matches this search.'), findsOneWidget);
  });

  testWidgets('nearby filters open in a sheet, are counted and can be cleared', (tester) async {
    await open(tester, '/nearby', size: const Size(420, 1800));
    await tester.tap(find.byKey(const ValueKey('filters')));
    await settle(tester);
    await tester.tap(find.byType(DropdownButtonFormField<String>).first);
    await settle(tester);
    await tester.tap(find.text('Purohit').last);
    await settle(tester);
    await tester.tap(find.text('Show results'));
    await settle(tester);
    expect(find.text('Filters (1)'), findsOneWidget);
    await tester.tap(find.byKey(const ValueKey('filters')));
    await settle(tester);
    await tester.tap(find.byKey(const ValueKey('clearFilters')));
    await settle(tester);
    await tester.tap(find.text('Show results'));
    await settle(tester);
    expect(find.text('Filters'), findsOneWidget);
  });

  testWidgets('a name is chosen: saving stays on screen', (tester) async {
    final server = Server()
      ..extra['GET /family/names'] = {
        'syllables': <String>[],
        'notes': <String>[],
        'items': [
          {'id': '1', 'name': 'Anil', 'meaning': 'wind', 'source': 's'},
        ],
      };
    await open(tester, '/family/names', server: server, size: const Size(360, 640));
    await tester.scrollUntilVisible(find.text('Anil'), 200, scrollable: find.byType(Scrollable).first);
    await tester.tap(find.text('Anil'));
    await tester.pump();
    expect(find.text('Selected: 1'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a diary entry that is incomplete says what is missing', (tester) async {
    final server = Server()..extra['GET /trust/predictions'] = {'app_record': <String, int>{}, 'items': <Object>[]};
    await open(tester, '/diary', server: server);
    expect(find.text('What the app said'), findsNothing);
    await tester.tap(find.byKey(const ValueKey('addPrediction')));
    await settle(tester);
    await tester.tap(find.text('Save'));
    await tester.pump();
    expect(find.text('Fill this in.'), findsOneWidget);
  });

  for (final lang in ['mr', 'hi', 'en']) {
    testWidgets('these screens fit a small phone in $lang', (tester) async {
      for (final path in [
        '/',
        '/settings',
        '/rites',
        '/rites/shraddha/book',
        '/bookings/b1',
        '/nearby',
        '/family/ancestors',
        '/family/names',
        '/second-opinion',
        '/diary',
        '/partner/join',
        '/partner',
      ]) {
        await open(tester, path, lang: lang, size: const Size(320, 640));
        expect(tester.takeException(), isNull, reason: path);
        await open(tester, '/help', size: const Size(320, 640));
        tester.takeException();
      }
    });
  }
}
