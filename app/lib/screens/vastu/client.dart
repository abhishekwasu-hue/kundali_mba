import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../api.dart';
import '../../state.dart';

typedef Json = Map<String, dynamic>;

Json asJson(Object? value) => value is Map ? value.cast<String, dynamic>() : <String, dynamic>{};
List<Json> jsonList(Object? value) => [for (final v in value as List? ?? const []) asJson(v)];

/// The routes of docs/modules/vastu.md, under /api/v1/vastu. All need a signed-in account.
class VastuApi {
  VastuApi(this.api);

  final Api api;

  Future<Json> _get(String path, [Map<String, String>? query]) => api.read('/vastu$path', query: query, auth: true);

  Future<List<Json>> properties() async => jsonList((await _get('/properties'))['items']);
  Future<Json> property(String id) => _get('/properties/$id');
  Future<String> createProperty(Json body) async => '${(await api.write('/vastu/properties', body))['id']}';
  Future<void> updateProperty(String id, Json body) => api.put('/vastu/properties/$id', body);
  Future<void> deleteProperty(String id) => api.remove('/vastu/properties/$id');
  Future<List<Json>> history(String id) async => jsonList((await _get('/properties/$id/history'))['items']);

  /// `{version, plan}`, or null when this floor has no plan yet.
  Future<Json?> plan(String id, int floor) async {
    try {
      return await _get('/properties/$id/plans/$floor');
    } on ApiException catch (e) {
      if (e.status == 404) return null;
      rethrow;
    }
  }

  /// The new version; a plan changed elsewhere answers 409.
  Future<int> savePlan(String id, int floor, int version, Json plan) async =>
      (await api.put('/vastu/properties/$id/plans/$floor', {'version': version, 'plan': plan}))['version'] as int;

  Future<void> uploadImage(String id, int floor, Uint8List bytes, String type) =>
      api.upload('/vastu/properties/$id/plans/$floor/image', bytes, type);

  Future<Uint8List?> image(String id, int floor) async {
    try {
      return await api.download('/vastu/properties/$id/plans/$floor/image');
    } on ApiException catch (e) {
      if (e.status == 404) return null;
      rethrow;
    }
  }

  Future<void> deleteImage(String id, int floor) => api.remove('/vastu/properties/$id/plans/$floor/image');

  Future<Json> compass(String id, List<Json> readings) =>
      api.write('/vastu/properties/$id/compass', {'readings': readings});

  Future<Json> mandala(String id, int grid, int floor, String lang) =>
      _get('/properties/$id/mandala', {'grid': '$grid', 'floor': '$floor', 'lang': lang});

  /// The checks of [floor]; of the server's default floor when none is named or that floor holds no plan there.
  Future<Json> checks(String id, String lang, {int? floor}) async {
    if (floor != null) {
      try {
        return await _get('/properties/$id/checks', {'lang': lang, 'floor': '$floor'});
      } on ApiException catch (e) {
        if (e.status != 404) rethrow;
      }
    }
    return _get('/properties/$id/checks', {'lang': lang});
  }

  Future<Json> ayadi(Json body, String lang) => api.write('/vastu/ayadi', body, query: {'lang': lang});

  Future<Json> findDimensions(Json body, String lang) => api.write('/vastu/ayadi/find', body, query: {'lang': lang});

  Future<Json> muhurta(String id, Json body, String lang) =>
      api.write('/vastu/properties/$id/muhurta', body, query: {'lang': lang});

  Future<Json> siteGuide(String lang) => _get('/guide/site', {'lang': lang});

  /// `{product_id, price_paise, currency, on_sale, orders}` of the PDF report of this property.
  Future<Json> reportOffer(String id, String lang) => _get('/properties/$id/report', {'lang': lang});

  Future<Uint8List> reportPdf(String id, String lang) =>
      api.download('/vastu/properties/$id/report/pdf', query: {'lang': lang});

  Future<void> share(String id, String sessionId) =>
      api.write('/vastu/properties/$id/share', {'session_id': sessionId, 'consent': true});

  Future<Json> shared(String sessionId, String lang) => _get('/shares/$sessionId', {'lang': lang});

  Future<void> expertNote(String sessionId, String text) => api.write('/vastu/shares/$sessionId/notes', {'text': text});

  Future<List<Json>> sessions() async => jsonList((await api.read('/sessions', auth: true))['items']);
}

final vastuApiProvider = Provider<VastuApi>((ref) => VastuApi(ref.watch(apiProvider)));
