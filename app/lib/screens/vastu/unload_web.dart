import 'dart:js_interop';

import 'package:web/web.dart' as web;

/// Asks the browser to warn before the page is reloaded or closed while [unsaved]. Returns the way to stop.
void Function() warnOnUnload(bool Function() unsaved) {
  final listener = ((web.BeforeUnloadEvent event) {
    if (!unsaved()) return;
    event.preventDefault();
    event.returnValue = '';
  }).toJS;
  web.window.addEventListener('beforeunload', listener);
  return () => web.window.removeEventListener('beforeunload', listener);
}
