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

/// The navy and saffron scheme. Every container role is set, so that no component falls back to a tone derived from
/// the saffron (which turns brown).
ColorScheme buildScheme(Brightness brightness) {
  final dark = brightness == Brightness.dark;
  final t = dark ? Tokens.dark : Tokens.light;
  Color pick(int onDark, int onLight) => Color(dark ? onDark : onLight);
  final indigo = pick(0xFF343B78, 0xFFE4E6F8), onIndigo = t.text;
  return ColorScheme.fromSeed(seedColor: const Color(0xFF3F4AA8), brightness: brightness).copyWith(
    primary: t.primary,
    onPrimary: onPrimary,
    primaryContainer: pick(0xFF414A94, 0xFFFFE7CC),
    onPrimaryContainer: pick(0xFFFFE3BC, 0xFF4A2400),
    secondary: t.teal,
    onSecondary: pick(0xFF00262B, 0xFFFFFFFF),
    secondaryContainer: indigo,
    onSecondaryContainer: onIndigo,
    tertiary: t.teal,
    onTertiary: pick(0xFF00262B, 0xFFFFFFFF),
    tertiaryContainer: pick(0xFF1E4A66, 0xFFD6F0F3),
    onTertiaryContainer: onIndigo,
    // validation messages are amber with an icon, never red
    error: t.attention,
    onError: pick(0xFF1D1300, 0xFFFFFFFF),
    errorContainer: pick(0xFF353A6B, 0xFFFFEFC7),
    onErrorContainer: pick(0xFFFFE3A8, 0xFF4A3000),
    surface: t.surface,
    onSurface: t.text,
    onSurfaceVariant: t.textMuted,
    surfaceDim: pick(0xFF0F1226, 0xFFE6E3EC),
    surfaceBright: pick(0xFF343A70, 0xFFFFFFFF),
    surfaceContainerLowest: pick(0xFF0F1226, 0xFFFFFFFF),
    surfaceContainerLow: pick(0xFF1B1F42, 0xFFFFFFFF),
    surfaceContainer: pick(0xFF1C2047, 0xFFF4F3FA),
    surfaceContainerHigh: pick(0xFF272C57, 0xFFF6F5FC),
    surfaceContainerHighest: pick(0xFF30366A, 0xFFE9E8F3),
    outline: pick(0xFF8A8FBA, 0xFF71759A),
    outlineVariant: pick(0xFF3B4174, 0xFFD8D7E6),
    inverseSurface: pick(0xFFE9E8F6, 0xFF252A55),
    onInverseSurface: pick(0xFF1D2040, 0xFFF4F2FA),
    inversePrimary: pick(0xFF9A4D08, 0xFFFFB74D),
    surfaceTint: Colors.transparent,
  );
}

ThemeData buildTheme(Brightness brightness, String lang) {
  final t = brightness == Brightness.dark ? Tokens.dark : Tokens.light;
  final body = lang == 'en' ? 'Inter' : 'Mukta';
  final heading = switch (lang) {
    'mr' => 'TiroMr',
    'hi' => 'TiroHi',
    _ => 'Inter',
  };
  final scheme = buildScheme(brightness);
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
    appBarTheme: AppBarTheme(
      backgroundColor: Colors.transparent,
      foregroundColor: t.text,
      elevation: 0,
      scrolledUnderElevation: 0,
    ),
    cardTheme: CardThemeData(
      color: t.surface,
      elevation: 0,
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        // on the light background a white card needs an edge
        side: brightness == Brightness.dark ? BorderSide.none : BorderSide(color: scheme.outlineVariant),
      ),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: scheme.surfaceContainer,
      indicatorColor: scheme.primaryContainer,
    ),
    dialogTheme: DialogThemeData(
      backgroundColor: scheme.surfaceContainerHigh,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      insetPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
      actionsPadding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
    ),
    popupMenuTheme: PopupMenuThemeData(color: scheme.surfaceContainerHigh),
    menuTheme: MenuThemeData(style: MenuStyle(backgroundColor: WidgetStatePropertyAll(scheme.surfaceContainerHigh))),
    bottomSheetTheme: BottomSheetThemeData(backgroundColor: scheme.surfaceContainerHigh),
    chipTheme: ChipThemeData(
      side: BorderSide(color: scheme.outlineVariant),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
    ),
    snackBarTheme: const SnackBarThemeData(behavior: SnackBarBehavior.floating),
    progressIndicatorTheme: ProgressIndicatorThemeData(
      color: t.primary,
      linearTrackColor: scheme.surfaceContainerHighest,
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
    inputDecorationTheme: InputDecorationTheme(
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
      helperMaxLines: 3,
      errorMaxLines: 3,
    ),
    materialTapTargetSize: MaterialTapTargetSize.padded,
  );
}

/// WCAG relative contrast between two opaque colours.
double contrast(Color a, Color b) {
  final la = a.computeLuminance(), lb = b.computeLuminance();
  final hi = la > lb ? la : lb, lo = la > lb ? lb : la;
  return (hi + 0.05) / (lo + 0.05);
}
