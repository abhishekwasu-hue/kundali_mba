import 'package:material_ui/material_ui.dart';

/// Colour tokens of docs/DESIGN_SYSTEM.md. No red is used for astrology results.
class Tokens {
  const Tokens({
    required this.background,
    required this.primary,
    required this.primaryInk,
    required this.teal,
    required this.strength,
    required this.attention,
    required this.surface,
    required this.text,
    required this.textMuted,
  });

  final List<Color> background;
  final Color primary, primaryInk, teal, strength, attention, surface, text, textMuted;

  static const dark = Tokens(
    background: [Color(0xFF0F1226), Color(0xFF1B1F4A)],
    primary: Color(0xFFFFB74D),
    primaryInk: Color(0xFFFFB74D),
    teal: Color(0xFF4DD0E1),
    strength: Color(0xFF7BC67E),
    attention: Color(0xFFE0A21F),
    surface: Color(0xFF23284F),
    text: Color(0xFFF4F2FA),
    textMuted: Color(0xFFC0C3DC),
  );

  static const light = Tokens(
    background: [Color(0xFFFBF8F3), Color(0xFFFBF8F3)],
    primary: Color(0xFFE07A1F),
    // the saffron itself is too pale for text on the light background
    primaryInk: Color(0xFF9A4D08),
    teal: Color(0xFF00727F),
    strength: Color(0xFF2E7D32),
    attention: Color(0xFF8A5A00),
    surface: Color(0xFFFFFFFF),
    text: Color(0xFF1D2040),
    textMuted: Color(0xFF555A78),
  );

  static Tokens of(BuildContext context) => Theme.of(context).brightness == Brightness.dark ? dark : light;
}

const onPrimary = Color(0xFF1D1300);

ThemeData buildTheme(Brightness brightness, String lang) {
  final t = brightness == Brightness.dark ? Tokens.dark : Tokens.light;
  final body = lang == 'en' ? 'Inter' : 'Mukta';
  final heading = switch (lang) {
    'mr' => 'TiroMr',
    'hi' => 'TiroHi',
    _ => 'Inter',
  };
  final scheme = ColorScheme.fromSeed(seedColor: t.primary, brightness: brightness).copyWith(
    primary: t.primary,
    onPrimary: onPrimary,
    secondary: t.teal,
    surface: t.surface,
    onSurface: t.text,
    onSurfaceVariant: t.textMuted,
    // validation messages are amber with an icon, never red
    error: t.attention,
    onError: onPrimary,
  );
  final base = ThemeData(brightness: brightness, colorScheme: scheme, fontFamily: body, useMaterial3: true);
  TextStyle style(double size, {FontWeight? weight, String? family, Color? color}) => TextStyle(
    fontSize: size,
    height: 1.55,
    fontWeight: weight,
    fontFamily: family ?? body,
    fontFamilyFallback: const ['Mukta', 'Inter'],
    color: color ?? t.text,
  );
  return base.copyWith(
    scaffoldBackgroundColor: Colors.transparent,
    // merged, not replaced: a style that is not named here keeps a colour that can be read (dialog titles)
    textTheme: base.textTheme.merge(
      TextTheme(
        headlineMedium: style(28, family: heading, weight: FontWeight.w700, color: t.primaryInk),
        headlineSmall: style(22, family: heading),
        titleLarge: style(22, family: heading, color: t.teal),
        titleMedium: style(19, weight: FontWeight.w700),
        titleSmall: style(17, weight: FontWeight.w700),
        bodyLarge: style(17),
        bodyMedium: style(17),
        bodySmall: style(14, color: t.textMuted),
        labelLarge: style(17, weight: FontWeight.w700),
        labelMedium: style(14),
        labelSmall: style(13),
      ),
    ),
    // selected rows and opened tiles write in the primary colour, which in the light theme is too pale for text
    listTileTheme: ListTileThemeData(selectedColor: t.primaryInk),
    expansionTileTheme: ExpansionTileThemeData(textColor: t.primaryInk, iconColor: t.primaryInk),
    appBarTheme: AppBarTheme(backgroundColor: Colors.transparent, foregroundColor: t.text, elevation: 0),
    cardTheme: CardThemeData(
      color: t.surface,
      elevation: brightness == Brightness.dark ? 0 : 1,
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(48, 52),
        textStyle: style(17, weight: FontWeight.w700),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(minimumSize: const Size(48, 48), foregroundColor: t.primaryInk),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(minimumSize: const Size(48, 48), foregroundColor: t.primaryInk),
    ),
    inputDecorationTheme: const InputDecorationTheme(border: OutlineInputBorder()),
    materialTapTargetSize: MaterialTapTargetSize.padded,
  );
}

/// WCAG relative contrast between two opaque colours.
double contrast(Color a, Color b) {
  final la = a.computeLuminance(), lb = b.computeLuminance();
  final hi = la > lb ? la : lb, lo = la > lb ? lb : la;
  return (hi + 0.05) / (lo + 0.05);
}
