import 'package:flutter_riverpod/flutter_riverpod.dart';

/// What the router asks before it takes a property's screen away.
class VastuLeave {
  Future<bool> Function()? ask;

  Future<bool> call() async => await ask?.call() ?? true;
}

final vastuLeaveProvider = Provider<VastuLeave>((ref) => VastuLeave());
