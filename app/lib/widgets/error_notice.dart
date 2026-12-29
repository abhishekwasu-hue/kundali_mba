import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../generated/strings.g.dart';
import '../screens/account.dart';
import 'common.dart';

/// Why something could not be loaded, with the one step that can help: sign in, leave, or try again.
class ErrorNotice extends StatelessWidget {
  const ErrorNotice({super.key, required this.error, required this.onRetry});

  final Object error;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final e = error is ApiException ? error as ApiException : null;
    if (e != null && (e.status == 401 || const {'signInFirst', 'signInNeeded'}.contains(e.code))) {
      return Panel(
        title: l.signInFirst,
        child: SignInForm(onDone: onRetry),
      );
    }
    // asking again cannot bring what is not there, is switched off or belongs to someone else
    final gone =
        e != null &&
        (const {404, 410}.contains(e.status) || const {'featureOff', 'forbidden', 'notYourself'}.contains(e.code));
    if (!gone) {
      return Notice(
        icon: Icons.cloud_off_outlined,
        message: context.message(error),
        action: l.retry,
        onAction: onRetry,
      );
    }
    final known = lookup(l, e.code);
    final below = Navigator.canPop(context);
    final location = locationOf(context);
    final home = !below && location != null && location != '/';
    return Notice(
      icon: Icons.search_off_outlined,
      message: known == l.somethingWrong ? l.web_notFound : known,
      action: below ? l.back : (home ? l.home : null),
      onAction: below ? () => Navigator.maybePop(context) : () => context.go('/'),
    );
  }
}
