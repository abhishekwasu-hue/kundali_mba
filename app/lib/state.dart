import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'api.dart';
import 'server.dart';

const languages = {'mr': 'मराठी', 'hi': 'हिंदी', 'en': 'English'};

final prefsProvider = Provider<SharedPreferences>((ref) => throw UnimplementedError('set in main'));
final apiProvider = Provider<Api>((ref) {
  final prefs = ref.watch(prefsProvider);
  final chosen = ref.watch(serverSetupProvider) ? ref.watch(serverUrlProvider) : null;
  return chosen == null ? Api(prefs) : Api(prefs, base: '$chosen/api/v1');
});

/// The server the user of a test build chose.
class ServerUrlNotifier extends Notifier<String?> {
  @override
  String? build() => ref.watch(prefsProvider).getString('serverUrl');

  /// Another server knows nothing of this sign-in, and must not be sent its token.
  Future<void> set(String address) async {
    if (address == state) return;
    final prefs = ref.read(prefsProvider);
    for (final key in prefs.getKeys().toList()) {
      if (key == 'token' || key == 'signedIn' || key == 'exportId' || key.startsWith('doc_')) await prefs.remove(key);
    }
    await prefs.setString('serverUrl', address);
    state = address;
  }
}

final serverUrlProvider = NotifierProvider<ServerUrlNotifier, String?>(ServerUrlNotifier.new);

@immutable
class AppSettings {
  const AppSettings({required this.lang, required this.theme, required this.largerText, required this.use24h});

  final String lang;
  final ThemeMode theme;
  final bool largerText, use24h;

  AppSettings copyWith({String? lang, ThemeMode? theme, bool? largerText, bool? use24h}) => AppSettings(
    lang: lang ?? this.lang,
    theme: theme ?? this.theme,
    largerText: largerText ?? this.largerText,
    use24h: use24h ?? this.use24h,
  );
}

class SettingsNotifier extends Notifier<AppSettings> {
  @override
  AppSettings build() {
    final p = ref.watch(prefsProvider);
    final device = PlatformDispatcher.instance.locale.languageCode;
    return AppSettings(
      lang: p.getString('lang') ?? (languages.containsKey(device) ? device : 'mr'),
      theme: p.getString('theme') == 'light' ? ThemeMode.light : ThemeMode.dark,
      largerText: p.getBool('largerText') ?? false,
      use24h: p.getBool('use24h') ?? false,
    );
  }

  void change({String? lang, ThemeMode? theme, bool? largerText, bool? use24h}) {
    state = state.copyWith(lang: lang, theme: theme, largerText: largerText, use24h: use24h);
    final p = ref.read(prefsProvider);
    p.setString('lang', state.lang);
    p.setString('theme', state.theme == ThemeMode.light ? 'light' : 'dark');
    p.setBool('largerText', state.largerText);
    p.setBool('use24h', state.use24h);
  }
}

final settingsProvider = NotifierProvider<SettingsNotifier, AppSettings>(SettingsNotifier.new);

/// Falls back to the Phase 1 defaults (everything free) while offline.
final metaProvider = FutureProvider<Map<String, dynamic>>((ref) async {
  try {
    return await ref.watch(apiProvider).meta();
  } on ApiException {
    // everything the server can switch on is missing meanwhile: ask again until it answers
    final again = Timer(const Duration(seconds: 15), ref.invalidateSelf);
    ref.onDispose(again.cancel);
    return {'max_questions': 5, 'free_sections': '*'};
  }
});
