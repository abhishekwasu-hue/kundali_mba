import 'dart:async';
import 'dart:js_interop';
import 'dart:js_interop_unsafe';

import 'package:web/web.dart' as web;

import '../api.dart';
import 'gateway.dart';

/// The only third-party script of the app, loaded when someone first pays (and allowed by the web server's
/// content security policy only when the gateway is configured).
const _script = 'https://checkout.razorpay.com/v1/checkout.js';

@JS('Razorpay')
external JSFunction? get _loaded;

@JS('Razorpay')
extension type _Razorpay._(JSObject _) implements JSObject {
  external _Razorpay(JSObject options);
  external void open();
}

Checkout? webCheckout() => _WebCheckout();

class _WebCheckout implements Checkout {
  Future<void>? _loading;

  Future<void> _load() {
    if (_loaded != null) return Future.value();
    return _loading ??= () {
      final done = Completer<void>();
      final script = web.HTMLScriptElement()..src = _script;
      script.onload = ((web.Event _) => done.complete()).toJS;
      script.onerror = ((web.Event _) {
        script.remove();
        _loading = null; // the next attempt loads it again
        done.completeError(ApiException('offline'));
      }).toJS;
      web.document.head!.appendChild(script);
      return done.future;
    }();
  }

  @override
  Future<void> open(Map<String, Object> options) async {
    await _load();
    final done = Completer<void>();
    final sheet = options.jsify()! as JSObject;
    void paid(JSAny? _) {
      if (!done.isCompleted) done.complete();
    }

    void closed() {
      if (!done.isCompleted) done.completeError(ApiException('paymentCancelled'));
    }

    sheet['handler'] = paid.toJS;
    sheet['modal'] = <String, Object?>{}.jsify();
    (sheet['modal']! as JSObject)['ondismiss'] = closed.toJS;
    _Razorpay(sheet).open();
    return done.future;
  }
}
