/// The game tree of a book: every move knows its `parent` (the move that leads to its position).
/// Pure data, no UI. Moves without a `parent` key (old books, illegal moves) are simply not in the tree.
class MoveTree {
  MoveTree(Iterable<Map<String, dynamic>> moves) {
    for (final m in moves) {
      if (!m.containsKey('parent')) continue;
      final id = m['id'] as String, p = m['parent'] as String?;
      hasTree = true;
      // the first moves played from one position of one page are alternatives: they hang from a 'start position' node
      final from = p ?? (m['before'] == null ? null : '^${id.split('_').first} ${m['before']}');
      _parent[id] = from;
      _children.putIfAbsent(id, () => []);
      if (from != null) _children.putIfAbsent(from, () => []).add(id);
    }
  }

  /// A start position (before any move), not a move: reached by `up` only.
  static bool isStart(String id) => id.startsWith('^');

  bool hasTree = false;
  final _parent = <String, String?>{};
  final _children = <String, List<String>>{};

  /// The start position of the line (before its first move); the first move itself when its position is not recorded.
  String? first(String id) {
    if (!_parent.containsKey(id)) return null;
    var c = id;
    while (_parent[c] != null && !isStart(_parent[c]!)) {
      c = _parent[c]!;
    }
    return _parent[c] ?? c;
  }

  String? last(String id) {
    if (!_parent.containsKey(id)) return null;
    var c = id;
    while (_children[c]!.isNotEmpty) {
      c = _children[c]!.first;
    }
    return c;
  }

  /// The move before `id`, or the start position before the first move.
  String? previous(String id) => _parent[id];

  /// Moves that can follow: the main continuation first, then the variations.
  List<String> next(String id) => _children[id] ?? const [];

  /// Alternatives to `id`, when `id` is the main move of its position.
  List<String> down(String id) {
    final p = _parent[id];
    if (p == null || _children[p]!.first != id) return const [];
    return _children[p]!.sublist(1);
  }

  /// Out of the nearest enclosing variation: the position where it was chosen (the move before it, or the start position).
  String? up(String id) {
    String? c = id;
    while (c != null) {
      final p = _parent[c];
      if (p != null && _children[p]!.first != c) return p;
      c = p;
    }
    return null;
  }

  String? firstOfDiagram(Map<String, dynamic> diagram) =>
      diagram['first_move'] as String?;
}
