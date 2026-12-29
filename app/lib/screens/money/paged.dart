import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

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
    this.emptyAction,
    this.onEmptyAction,
  });

  final String path, empty;
  final Map<String, String> query;

  /// The next step offered when there is nothing in the list.
  final String? emptyAction;
  final VoidCallback? onEmptyAction;
  final Widget Function(BuildContext, Map<String, dynamic>) itemBuilder;

  @override
  ConsumerState<PagedList> createState() => _PagedListState();
}

class _PagedListState extends ConsumerState<PagedList> with Busy {
  final _items = <Map<String, dynamic>>[];
  String? _cursor;
  Object? _error;
  bool _loaded = false;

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
      return Notice(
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
