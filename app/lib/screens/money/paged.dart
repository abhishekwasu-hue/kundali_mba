import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../../widgets/error_notice.dart';

/// A newest-first `items` / `next_cursor` list of the account, a page at a time.
class PagedList extends ConsumerStatefulWidget {
  const PagedList({
    super.key,
    required this.path,
    required this.empty,
    required this.itemBuilder,
    this.query = const {},
    this.compact = false,
    this.emptyAction,
    this.onEmptyAction,
    this.pending,
  });

  final String path, empty;
  final Map<String, String> query;

  /// An empty list inside a card is one line of text, not a whole-page notice.
  final bool compact;

  /// What to do when there is nothing yet.
  final String? emptyAction;
  final VoidCallback? onEmptyAction;

  /// An item the server is still working on: while there is one, the first page is read again now and then.
  final bool Function(Map<String, dynamic>)? pending;

  final Widget Function(BuildContext, Map<String, dynamic>) itemBuilder;

  @override
  ConsumerState<PagedList> createState() => _PagedListState();
}

class _PagedListState extends ConsumerState<PagedList> with Busy {
  final _items = <Map<String, dynamic>>[];
  String? _cursor;
  Object? _error;
  bool _loaded = false;
  Timer? _timer;
  int _polls = 0;

  static const _pollEvery = Duration(seconds: 10);
  static const _maxPolls = 60;

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  void _schedule() {
    _timer?.cancel();
    final pending = widget.pending;
    if (pending == null || _polls >= _maxPolls || !_items.any(pending)) return;
    _timer = Timer(_pollEvery, _poll);
  }

  Future<void> _poll() async {
    _polls++;
    try {
      final reply = await ref.read(apiProvider).read(widget.path, query: widget.query, auth: true);
      if (!mounted) return;
      final fresh = {for (final i in (reply['items'] as List).cast<Map<String, dynamic>>()) i['id']: i};
      setState(() {
        for (var i = 0; i < _items.length; i++) {
          _items[i] = fresh[_items[i]['id']] ?? _items[i];
        }
      });
    } on ApiException {
      // the next round asks again
    }
    if (mounted) _schedule();
  }

  @override
  void initState() {
    super.initState();
    _more();
  }

  @override
  void onFailure(Object error) => setState(() => _error = error);

  Future<void> _more() => run(() async {
    final reply = await ref
        .read(apiProvider)
        .read(widget.path, query: {...widget.query, 'cursor': ?_cursor}, auth: true);
    if (!mounted) return;
    setState(() {
      _items.addAll((reply['items'] as List).cast<Map<String, dynamic>>());
      _cursor = reply['next_cursor']?.toString();
      _loaded = true;
      _error = null;
    });
    _schedule();
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    if (_error != null) {
      return ErrorNotice(
        error: _error!,
        onRetry: () {
          setState(() => _error = null);
          _more();
        },
      );
    }
    if (!_loaded) return const Skeleton(rows: 3);
    if (_items.isEmpty) {
      return widget.compact
          ? Text(widget.empty)
          : Notice(
              icon: Icons.inbox_outlined,
              message: widget.empty,
              action: widget.emptyAction,
              onAction: widget.onEmptyAction,
            );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final item in _items) widget.itemBuilder(context, item),
        if (_cursor != null) TextButton(onPressed: busy ? null : _more, child: Text(l.loadMore)),
      ],
    );
  }
}
