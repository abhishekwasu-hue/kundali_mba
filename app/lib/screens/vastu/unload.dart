/// Only a web page can be reloaded or closed under the app; elsewhere there is nothing to hook.
void Function() warnOnUnload(bool Function() unsaved) => () {};
