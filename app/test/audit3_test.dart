import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/form_model.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// A device whose storage takes only two kundlis.
class _Small implements SharedPreferences {
  _Small(this._inner);
  final SharedPreferences _inner;

  @override
  Future<bool> setString(String key, String value) {
    final docs = _inner.getKeys().where((k) => k.startsWith('doc_') && k != key).length;
    if (key.startsWith('doc_') && docs >= 2) throw StateError('quota');
    return _inner.setString(key, value);
  }

  @override
  Set<String> getKeys() => _inner.getKeys();
  @override
  String? getString(String key) => _inner.getString(key);
  @override
  bool? getBool(String key) => _inner.getBool(key);
  @override
  List<String>? getStringList(String key) => _inner.getStringList(key);
  @override
  Future<bool> setStringList(String key, List<String> value) => _inner.setStringList(key, value);
  @override
  Future<bool> remove(String key) => _inner.remove(key);
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  Map<String, dynamic> draft(String hour, bool? pm) => emptyDraft('en')
    ..addAll({
      'day': '1',
      'month': '2',
      'year': '1990',
      'hour': hour,
      'minute': '45',
      'pm': pm,
      'place': {'name': 'Pune', 'latitude': 18.52, 'longitude': 73.85},
    });

  test('changing the clock setting never moves a birth time', () {
    for (final (hour, pm, time) in [('3', true, '15:45'), ('12', false, '00:45'), ('12', true, '12:45')]) {
      final d = draft(hour, pm);
      adoptClock(d, use24h: false);
      expect(birthOf(d, use24h: false)!['birth_time'], time);
      expect(birthOf(d, use24h: true)!['birth_time'], time); // before the form is even drawn again
      expect(adoptClock(d, use24h: true), isTrue);
      expect(birthOf(d, use24h: true)!['birth_time'], time);
      expect(adoptClock(d, use24h: false), isTrue);
      expect(d['hour'], hour);
      expect(birthOf(d, use24h: false)!['birth_time'], time);
    }
    // a person saved by an earlier version, which did not note the clock
    expect(birthOf(draft('3', true), use24h: true)!['birth_time'], '15:45');
    expect(birthOf(draft('15', false), use24h: false)!['birth_time'], '15:45');
  });

  test('without AM or PM there is no birth time to send', () {
    expect(birthOf(draft('3', null), use24h: false), isNull);
    expect(halfMissing(draft('3', null), use24h: false), isTrue);
  });

  test('a revoked sign-in is told, and the request is not repeated as a guest', () async {
    SharedPreferences.setMockInitialValues({'token': 't', 'signedIn': true});
    final calls = <String>[];
    final api = Api(
      await SharedPreferences.getInstance(),
      base: 'http://test/api/v1',
      client: MockClient((r) async {
        calls.add(r.url.path);
        return http.Response('{"detail":"not signed in"}', 401);
      }),
    );
    await expectLater(
      api.write('/me/delete', {}),
      throwsA(isA<ApiException>().having((e) => e.code, 'code', 'signInAgain')),
    );
    expect(calls, ['/api/v1/me/delete']);
    expect(api.signedIn, isFalse);
  });

  test('a full device drops the kundli opened longest ago, and opening one never fails', () async {
    SharedPreferences.setMockInitialValues({'token': 't'});
    final prefs = _Small(await SharedPreferences.getInstance());
    final api = Api(
      prefs,
      base: 'http://test/api/v1',
      client: MockClient((r) async => http.Response(jsonEncode({'id': r.url.pathSegments.last}), 200)),
    );
    for (final id in ['a', 'b', 'a', 'c']) {
      expect((await api.kundli(id))['id'], id);
    }
    expect(prefs.getKeys().where((k) => k.startsWith('doc_')).toSet(), {'doc_a', 'doc_c'});
  });
}
