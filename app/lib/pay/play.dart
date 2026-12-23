import 'dart:async';

import 'package:in_app_purchase/in_app_purchase.dart';
import 'package:in_app_purchase_android/in_app_purchase_android.dart';

import '../api.dart';
import '../payments.dart';

enum PlayState { purchased, pending, cancelled, failed }

class PlayPurchase {
  const PlayPurchase(this.state, {this.accountId = '', this.token = '', this.acknowledged = false});

  final PlayState state;

  /// Our payment id, as it was given to Play when buying.
  final String accountId;
  final String token;
  final bool acknowledged;
}

/// What the app needs of Google Play Billing.
abstract class PlayShop {
  Stream<PlayPurchase> get purchases;

  /// Opens the purchase sheet. False when Play does not offer the product (or, for a subscription, that base plan)
  /// or cannot start.
  Future<bool> buy(String productId, String accountId, {String? basePlanId});

  /// Reports purchases still owned (not yet consumed) on [purchases].
  Future<void> restore();
}

/// Buys through Play and has the server check the purchase token. The app never consumes or acknowledges: the server
/// does, after it has granted, so a purchase it never heard of is returned by Play to the buyer.
class PlayPayment implements PaymentProvider {
  PlayPayment(this.shop, this.api) {
    _listening = shop.purchases.listen(_received);
  }

  final PlayShop shop;
  final Api api;
  late final StreamSubscription<PlayPurchase> _listening;
  Completer<void>? _waiting;
  String _account = '';

  void dispose() => _listening.cancel();

  Future<void> restore() async {
    try {
      await shop.restore();
    } catch (_) {
      // nothing to do: the server also hears of purchases from Google itself
    }
  }

  @override
  Future<void> pay(Map<String, dynamic> intent) async {
    final store = intent['store'];
    if (store is! Map) throw ApiException('paymentsUnavailable');
    if (_waiting != null) throw ApiException('paymentPending');
    final waiting = _waiting = Completer<void>();
    _account = store['account_id'] as String;
    try {
      // waited for before the sheet opens: the answer may come first
      final result = waiting.future..ignore();
      final product = store['product_id'] as String;
      final plan = store['base_plan_id'] as String?;
      if (!await shop.buy(product, _account, basePlanId: plan)) throw ApiException('paymentFailed');
      await result;
    } finally {
      _waiting = null;
    }
  }

  Future<void> _received(PlayPurchase p) async {
    final waiting = _waiting;
    final mine = waiting != null && !waiting.isCompleted && (p.accountId == _account || p.accountId.isEmpty);
    switch (p.state) {
      case PlayState.cancelled:
        if (mine) waiting.completeError(ApiException('paymentCancelled'));
      case PlayState.failed:
        if (mine) waiting.completeError(ApiException('paymentFailed'));
      case PlayState.pending:
        if (mine) waiting.completeError(ApiException('paymentPending'));
      case PlayState.purchased:
        // an old subscription, already dealt with
        if (p.accountId.isEmpty || (p.acknowledged && p.accountId != _account)) return;
        try {
          await api.write('/payments/play/verify', {'payment_id': p.accountId, 'purchase_token': p.token});
          if (mine && !waiting.isCompleted) waiting.complete();
        } catch (error) {
          // left unacknowledged: verified again at the next start, or from Google's notification
          if (mine && !waiting.isCompleted) waiting.completeError(error);
        }
    }
  }
}

class GooglePlayShop implements PlayShop {
  InAppPurchase get _play => InAppPurchase.instance;

  @override
  Stream<PlayPurchase> get purchases => _play.purchaseStream.expand((list) => list.map(playPurchase));

  @override
  Future<bool> buy(String productId, String accountId, {String? basePlanId}) async {
    if (!await _play.isAvailable()) return false;
    final found = (await _play.queryProductDetails({productId})).productDetails;
    // one entry per subscription offer: only a base plan itself (the one the server named), never an offer
    final product = found.where((p) => _wanted(p, basePlanId)).firstOrNull;
    if (product == null) return false;
    return _play.buyNonConsumable(
      purchaseParam: PurchaseParam(productDetails: product, applicationUserName: accountId),
    );
  }

  static bool _wanted(ProductDetails p, String? basePlanId) {
    if (p is! GooglePlayProductDetails || p.subscriptionIndex == null) return basePlanId == null;
    final offer = p.productDetails.subscriptionOfferDetails![p.subscriptionIndex!];
    return offer.offerId == null && (basePlanId == null || offer.basePlanId == basePlanId);
  }

  @override
  Future<void> restore() => _play.restorePurchases();
}

PlayPurchase playPurchase(PurchaseDetails details) {
  final bought = details is GooglePlayPurchaseDetails ? details.billingClientPurchase : null;
  return PlayPurchase(
    switch (details.status) {
      PurchaseStatus.pending => PlayState.pending,
      PurchaseStatus.canceled => PlayState.cancelled,
      PurchaseStatus.error => PlayState.failed,
      PurchaseStatus.purchased || PurchaseStatus.restored => PlayState.purchased,
    },
    accountId: bought?.obfuscatedAccountId ?? '',
    token: details.verificationData.serverVerificationData,
    acknowledged: bought?.isAcknowledged ?? false,
  );
}
