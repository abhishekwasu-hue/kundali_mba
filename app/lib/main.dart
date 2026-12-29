import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'generated/identity.g.dart';
import 'l10n/gen/app_localizations.dart';
import 'payments.dart';
import 'screens/account.dart';
import 'screens/consult/appointments.dart';
import 'screens/consult/astrologer.dart';
import 'screens/consult/session.dart';
import 'screens/consult/user.dart';
import 'screens/engage.dart';
import 'screens/family/family.dart';
import 'screens/family/names.dart';
import 'screens/form.dart';
import 'screens/free/horoscope.dart';
import 'screens/free/learn.dart';
import 'screens/free/matching.dart';
import 'screens/free/muhurta.dart';
import 'screens/free/panchang.dart';
import 'screens/free/tools.dart';
import 'screens/help.dart';
import 'screens/home.dart';
import 'screens/income_plan.dart';
import 'screens/inbox.dart';
import 'screens/money/document.dart';
import 'screens/money/invoices.dart';
import 'screens/money/plans.dart';
import 'screens/money/reports.dart';
import 'screens/money/wallet.dart';
import 'screens/pages.dart';
import 'screens/partners/booking.dart';
import 'screens/partners/dashboard.dart';
import 'screens/partners/join.dart';
import 'screens/partners/marketplace.dart';
import 'screens/past_periods.dart';
import 'screens/profiles.dart';
import 'screens/progress.dart';
import 'screens/result.dart';
import 'screens/server.dart';
import 'screens/store.dart';
import 'screens/trust/trust.dart';
import 'screens/updates/family.dart';
import 'screens/updates/hub.dart';
import 'screens/updates/settings.dart';
import 'screens/upload.dart';
import 'screens/vastu/detail.dart';
import 'screens/vastu/guide.dart';
import 'screens/vastu/leave.dart';
import 'screens/vastu/list.dart';
import 'screens/vastu/shared.dart';
import 'server.dart';
import 'state.dart';
import 'theme.dart';
import 'widgets/common.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final prefs = await SharedPreferences.getInstance();
  runApp(ProviderScope(overrides: [prefsProvider.overrideWithValue(prefs)], child: const KundliApp()));
}

Page<void> _page(BuildContext context, GoRouterState state, Widget child) =>
    (MediaQuery.maybeDisableAnimationsOf(context) ?? false)
    ? NoTransitionPage(key: state.pageKey, child: child)
    : CustomTransitionPage(
        key: state.pageKey,
        child: child,
        transitionDuration: const Duration(milliseconds: 250),
        transitionsBuilder: (_, animation, _, child) => FadeTransition(opacity: animation, child: child),
      );

GoRouter buildRouter({bool serverSetup = false}) {
  // the address follows screens opened with `push` too, so that a reload or a shared link comes back to them
  GoRouter.optionURLReflectsImperativeAPIs = true;
  return _router(serverSetup);
}

GoRouter _router(bool serverSetup) => GoRouter(
  // an unknown address gets a translated page with the usual navigation
  errorBuilder: (context, state) => Shell(
    child: Notice(
      icon: Icons.explore_off_outlined,
      message: context.l.web_notFound,
      action: context.l.home,
      onAction: () => context.go('/'),
    ),
  ),
  routes: [
    if (serverSetup) GoRoute(path: '/server', pageBuilder: (c, s) => _page(c, s, const ServerScreen())),
    GoRoute(path: '/', pageBuilder: (c, s) => _page(c, s, const HomeScreen())),
    GoRoute(
      path: '/new',
      pageBuilder: (c, s) =>
          _page(c, s, FormScreen(initialStep: int.tryParse(s.uri.queryParameters['step'] ?? '') ?? 0)),
    ),
    GoRoute(
      path: '/progress/:id',
      pageBuilder: (c, s) => _page(c, s, ProgressScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/kundli/:id',
      pageBuilder: (c, s) => _page(c, s, ResultScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/kundli/:id/past',
      pageBuilder: (c, s) => _page(c, s, PastPeriodsScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/income-plan', pageBuilder: (c, s) => _page(c, s, const IncomePlanScreen())),
    GoRoute(path: '/kundlis', pageBuilder: (c, s) => _page(c, s, const KundlisScreen())),
    GoRoute(path: '/panchang', pageBuilder: (c, s) => _page(c, s, const PanchangScreen())),
    GoRoute(path: '/panchang/month', pageBuilder: (c, s) => _page(c, s, const PanchangMonthScreen())),
    GoRoute(path: '/festivals', pageBuilder: (c, s) => _page(c, s, const FestivalsScreen())),
    GoRoute(path: '/horoscope', pageBuilder: (c, s) => _page(c, s, const HoroscopeScreen())),
    GoRoute(path: '/matching', pageBuilder: (c, s) => _page(c, s, const MatchingScreen())),
    GoRoute(
      path: '/matching/:id',
      pageBuilder: (c, s) => _page(c, s, MatchingResultScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/muhurta', pageBuilder: (c, s) => _page(c, s, const MuhurtaScreen())),
    GoRoute(path: '/vastu', pageBuilder: (c, s) => _page(c, s, const VastuListScreen())),
    GoRoute(path: '/vastu/new', pageBuilder: (c, s) => _page(c, s, const PropertyFormScreen())),
    GoRoute(path: '/vastu/guide', pageBuilder: (c, s) => _page(c, s, const SiteGuideScreen())),
    GoRoute(
      path: '/vastu/property/:id',
      onExit: (c, s) => ProviderScope.containerOf(c).read(vastuLeaveProvider)(),
      pageBuilder: (c, s) => _page(c, s, PropertyScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/vastu/property/:id/edit',
      pageBuilder: (c, s) => _page(c, s, PropertyFormScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/vastu/shared/:sessionId',
      pageBuilder: (c, s) => _page(c, s, SharedScreen(sessionId: s.pathParameters['sessionId']!)),
    ),
    GoRoute(path: '/partner/join', pageBuilder: (c, s) => _page(c, s, const JoinScreen())),
    GoRoute(path: '/partner', pageBuilder: (c, s) => _page(c, s, const PartnerDashboardScreen())),
    GoRoute(path: '/nearby', pageBuilder: (c, s) => _page(c, s, const MarketplaceScreen())),
    GoRoute(
      path: '/nearby/:id',
      pageBuilder: (c, s) => _page(c, s, PartnerProfileScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/rites', pageBuilder: (c, s) => _page(c, s, const RitesScreen())),
    GoRoute(
      path: '/rites/:key/book',
      pageBuilder: (c, s) =>
          _page(c, s, BookRiteScreen(rite: s.pathParameters['key']!, partner: s.uri.queryParameters['partner'])),
    ),
    GoRoute(path: '/bookings', pageBuilder: (c, s) => _page(c, s, const BookingsScreen())),
    GoRoute(
      path: '/bookings/inperson/:partner',
      pageBuilder: (c, s) => _page(c, s, InPersonScreen(partner: s.pathParameters['partner']!)),
    ),
    GoRoute(
      path: '/bookings/:id',
      pageBuilder: (c, s) => _page(c, s, BookingScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/family/ancestors', pageBuilder: (c, s) => _page(c, s, const AncestorsScreen())),
    GoRoute(path: '/family/board', pageBuilder: (c, s) => _page(c, s, const FamilyBoardScreen())),
    GoRoute(path: '/family/calendar', pageBuilder: (c, s) => _page(c, s, const FamilyCalendarScreen())),
    GoRoute(path: '/family/names', pageBuilder: (c, s) => _page(c, s, const NamesScreen())),
    GoRoute(
      path: '/names/shared/:token',
      pageBuilder: (c, s) => _page(c, s, SharedNamesScreen(token: s.pathParameters['token']!)),
    ),
    GoRoute(path: '/second-opinion', pageBuilder: (c, s) => _page(c, s, const SecondOpinionScreen())),
    GoRoute(path: '/diary', pageBuilder: (c, s) => _page(c, s, const DiaryScreen())),
    GoRoute(path: '/upload', pageBuilder: (c, s) => _page(c, s, const UploadScreen())),
    GoRoute(
      path: '/upload/:id',
      pageBuilder: (c, s) => _page(c, s, ReadingScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/learn', pageBuilder: (c, s) => _page(c, s, const LearnScreen())),
    GoRoute(
      path: '/learn/:slug',
      pageBuilder: (c, s) => _page(c, s, ArticleScreen(slug: s.pathParameters['slug']!)),
    ),
    GoRoute(
      path: '/profiles/:id/varshaphal',
      pageBuilder: (c, s) => _page(c, s, VarshaphalScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/profiles/:id/alerts',
      pageBuilder: (c, s) => _page(c, s, AlertsScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/profiles/:id/dasha',
      pageBuilder: (c, s) => _page(c, s, DashaScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/profiles/:id/charts',
      pageBuilder: (c, s) => _page(c, s, ChartsScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/profiles/:id/ask',
      pageBuilder: (c, s) => _page(c, s, AskScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/referral', pageBuilder: (c, s) => _page(c, s, const ReferralScreen())),
    GoRoute(path: '/reports', pageBuilder: (c, s) => _page(c, s, const CatalogueScreen())),
    GoRoute(
      path: '/reports/order/:id',
      pageBuilder: (c, s) => _page(c, s, OrderScreen(reportId: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/reports/document/:id',
      pageBuilder: (c, s) => _page(c, s, DocumentScreen(orderId: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/reports/library', pageBuilder: (c, s) => _page(c, s, const LibraryScreen())),
    GoRoute(path: '/wallet', pageBuilder: (c, s) => _page(c, s, const WalletScreen())),
    GoRoute(path: '/plans', pageBuilder: (c, s) => _page(c, s, const PlansScreen())),
    GoRoute(path: '/subscription', pageBuilder: (c, s) => _page(c, s, const SubscriptionScreen())),
    GoRoute(path: '/updates', pageBuilder: (c, s) => _page(c, s, const UpdatesScreen())),
    GoRoute(path: '/updates/settings', pageBuilder: (c, s) => _page(c, s, const UpdateSettingsScreen())),
    GoRoute(path: '/updates/family', pageBuilder: (c, s) => _page(c, s, const UpdateFamilyScreen())),
    GoRoute(path: '/updates/questions', pageBuilder: (c, s) => _page(c, s, const UpdateQuestionsScreen())),
    GoRoute(path: '/updates/notice', pageBuilder: (c, s) => _page(c, s, const UpdatesNoticeScreen())),
    GoRoute(
      path: '/updates/:id',
      pageBuilder: (c, s) => _page(c, s, UpdateMessageScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/updates/invite/:token',
      pageBuilder: (c, s) => _page(c, s, InviteScreen(token: s.pathParameters['token']!)),
    ),
    GoRoute(path: '/invoices', pageBuilder: (c, s) => _page(c, s, const InvoicesScreen())),
    GoRoute(
      path: '/invoices/:id',
      pageBuilder: (c, s) => _page(c, s, InvoiceScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/store', pageBuilder: (c, s) => _page(c, s, const StoreScreen())),
    GoRoute(path: '/puja', pageBuilder: (c, s) => _page(c, s, const StoreScreen(puja: true))),
    GoRoute(path: '/store/orders', pageBuilder: (c, s) => _page(c, s, const StoreOrdersScreen())),
    GoRoute(path: '/live', pageBuilder: (c, s) => _page(c, s, const LiveScreen())),
    GoRoute(path: '/consult', pageBuilder: (c, s) => _page(c, s, const AstrologersScreen())),
    GoRoute(path: '/consult/history', pageBuilder: (c, s) => _page(c, s, const ConsultHistoryScreen())),
    GoRoute(
      path: '/consult/astrologer/:id',
      pageBuilder: (c, s) => _page(c, s, AstrologerScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/consult/request/:id',
      pageBuilder: (c, s) => _page(
        c,
        s,
        RequestScreen(
          astrologerId: s.pathParameters['id']!,
          type: s.uri.queryParameters['type'] ?? 'chat',
          intro: s.uri.queryParameters['intro'] == 'true',
        ),
      ),
    ),
    GoRoute(
      path: '/consult/book/:id',
      pageBuilder: (c, s) => _page(
        c,
        s,
        BookScreen(
          astrologerId: s.pathParameters['id']!,
          type: s.uri.queryParameters['type'] ?? 'chat',
          moving: s.uri.queryParameters['moving'],
        ),
      ),
    ),
    GoRoute(path: '/consult/appointments', pageBuilder: (c, s) => _page(c, s, const AppointmentsScreen())),
    GoRoute(
      path: '/astrologer/calendar',
      pageBuilder: (c, s) => _page(c, s, const AppointmentsScreen(astrologer: true)),
    ),
    GoRoute(
      path: '/consult/session/:id',
      pageBuilder: (c, s) => _page(c, s, SessionScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/astrologer', pageBuilder: (c, s) => _page(c, s, const AstrologerDeskScreen())),
    GoRoute(path: '/astrologer/earnings', pageBuilder: (c, s) => _page(c, s, const EarningsScreen())),
    GoRoute(path: '/settings', pageBuilder: (c, s) => _page(c, s, const SettingsScreen())),
    GoRoute(path: '/help', pageBuilder: (c, s) => _page(c, s, const HelpScreen())),
    GoRoute(path: '/help/new', pageBuilder: (c, s) => _page(c, s, const NewTicketScreen())),
    GoRoute(path: '/help/tickets', pageBuilder: (c, s) => _page(c, s, const TicketsScreen())),
    GoRoute(
      path: '/help/tickets/:id',
      pageBuilder: (c, s) => _page(c, s, TicketScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(
      path: '/legal/:page',
      pageBuilder: (c, s) => _page(c, s, LegalScreen(page: s.pathParameters['page']!)),
    ),
    GoRoute(path: '/signin', pageBuilder: (c, s) => _page(c, s, const SignInScreen())),
    GoRoute(path: '/privacy-centre', pageBuilder: (c, s) => _page(c, s, const PrivacyCentreScreen())),
    GoRoute(path: '/consents', pageBuilder: (c, s) => _page(c, s, const ConsentsScreen())),
    GoRoute(path: '/profiles', pageBuilder: (c, s) => _page(c, s, const ProfilesScreen())),
    GoRoute(
      path: '/profiles/:id',
      pageBuilder: (c, s) => _page(c, s, ProfileEditorScreen(id: s.pathParameters['id']!)),
    ),
    GoRoute(path: '/inbox', pageBuilder: (c, s) => _page(c, s, const InboxScreen())),
    GoRoute(path: '/notification-settings', pageBuilder: (c, s) => _page(c, s, const NotificationSettingsScreen())),
    GoRoute(path: '/privacy', pageBuilder: (c, s) => _page(c, s, const PrivacyScreen())),
  ],
);

class KundliApp extends ConsumerStatefulWidget {
  const KundliApp({super.key});

  @override
  ConsumerState<KundliApp> createState() => _KundliAppState();
}

class _KundliAppState extends ConsumerState<KundliApp> {
  late final _router = buildRouter(serverSetup: ref.read(serverSetupProvider));

  @override
  Widget build(BuildContext context) {
    final settings = ref.watch(settingsProvider);
    // alive from the start: purchases are listened for, and restored once someone is signed in
    ref.watch(paymentProvidersProvider);
    return MaterialApp.router(
      onGenerateTitle: (context) => kIsWeb ? webTitle : AppLocalizations.of(context).appName,
      debugShowCheckedModeBanner: false,
      routerConfig: _router,
      locale: Locale(settings.lang),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      theme: buildTheme(Brightness.light, settings.lang),
      darkTheme: buildTheme(Brightness.dark, settings.lang),
      themeMode: settings.theme,
      builder: (context, child) {
        final media = MediaQuery.of(context);
        final scale = media.textScaler.scale(1) * (settings.largerText ? 1.2 : 1);
        return MediaQuery(
          data: media.copyWith(textScaler: TextScaler.linear(scale)),
          child: ref.watch(serverSetupProvider)
              ? _ServerNotice(onSet: () => _router.go('/server'), child: child!)
              : child!,
        );
      },
    );
  }
}

/// Test builds only: says plainly that no server is set or that it does not answer.
class _ServerNotice extends ConsumerWidget {
  const _ServerNotice({required this.onSet, required this.child});

  final VoidCallback onSet;
  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final status = ref.watch(serverStatusProvider).value;
    if (status == null || status == ServerStatus.ok) return child;
    final l = context.l;
    return Column(
      children: [
        Material(
          color: Theme.of(context).colorScheme.errorContainer,
          child: SafeArea(
            bottom: false,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(status == ServerStatus.notSet ? l.serverNotSet : l.serverUnreachable),
                  Wrap(
                    alignment: WrapAlignment.end,
                    children: [
                      if (status == ServerStatus.unreachable)
                        TextButton(onPressed: () => ref.invalidate(serverStatusProvider), child: Text(l.retry)),
                      TextButton(key: const ValueKey('setServer'), onPressed: onSet, child: Text(l.serverTitle)),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
        Expanded(
          child: MediaQuery.removePadding(context: context, removeTop: true, child: child),
        ),
      ],
    );
  }
}
