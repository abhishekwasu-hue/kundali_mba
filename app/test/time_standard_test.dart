import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:kundli/api.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/state.dart';
import 'package:kundli/widgets/time_standard.dart';

void main() {
  testWidgets('the clock is asked for an old birth, and forgotten when the date no longer has a choice', (
    tester,
  ) async {
    var calls = 0;
    SharedPreferences.setMockInitialValues({});
    final api = Api(
      await SharedPreferences.getInstance(),
      base: 'http://test/api/v1',
      client: MockClient((request) async {
        calls++;
        return http.Response(
          jsonEncode({
            'time_standard': 'bombay_time',
            'options': [
              {'id': 'bombay_time'},
              {'id': 'ist'},
            ],
          }),
          200,
        );
      }),
    );
    var birth = {'birth_date': '1950-01-01', 'birth_time': '08:00', 'latitude': 19.0, 'longitude': 72.85};
    String? chosen;
    late StateSetter set;
    await tester.pumpWidget(
      ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: MaterialApp(
          localizationsDelegates: AppLocalizations.localizationsDelegates,
          supportedLocales: AppLocalizations.supportedLocales,
          locale: const Locale('en'),
          home: StatefulBuilder(
            builder: (_, s) {
              set = s;
              return Scaffold(
                body: TimeStandardAsk(birth: birth, selected: chosen, onChanged: (id) => s(() => chosen = id)),
              );
            },
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(calls, 1);
    await tester.tap(find.text('Indian Standard Time'));
    await tester.pumpAndSettle();
    expect(chosen, 'ist');
    expect(calls, 1);
    set(() => birth = {...birth, 'birth_date': '1990-01-01'});
    await tester.pumpAndSettle();
    expect(chosen, isNull);
    expect(find.text('Indian Standard Time'), findsNothing);
    expect(calls, 1); // nothing to ask for a modern Indian birth
  });
}
