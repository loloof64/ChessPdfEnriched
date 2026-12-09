/// The game tree of a book: every move knows its `parent` (the move that leads to its position).
/// Pure data, no UI. Moves without a `parent` key (old books, illegal moves) are simply not in the tree.
class MoveTree {
  MoveTree(Iterable<Map<String, dynamic>> moves) {
    for (final m in moves) {
      if (!m.containsKey('parent')) continue;
      final id = m['id'] as String, p = m['parent'] as String?;
      hasTree = true;
      _parent[id] = p;
      _children.putIfAbsent(id, () => []);
      if (p != null) _children.putIfAbsent(p, () => []).add(id);
    }
  }

  bool hasTree = false;
  final _parent = <String, String?>{};
  final _children = <String, List<String>>{};

  String? first(String id) {
    if (!_parent.containsKey(id)) return null;
    var c = id;
    while (_parent[c] != null) {
      c = _parent[c]!;
    }
    return c;
  }

  String? last(String id) {
    if (!_parent.containsKey(id)) return null;
    var c = id;
    while (_children[c]!.isNotEmpty) {
      c = _children[c]!.first;
    }
    return c;
  }

  String? previous(String id) => _parent[id];

  /// Moves that can follow: the main continuation first, then the variations.
  List<String> next(String id) => _children[id] ?? const [];

  /// Alternatives to `id`, when `id` is the main move of its position.
  List<String> down(String id) {
    final p = _parent[id];
    if (p == null || _children[p]!.first != id) return const [];
    return _children[p]!.sublist(1);
  }

  /// The move that a variation replaces, found from the nearest enclosing variation.
  String? up(String id) {
    String? c = id;
    while (c != null) {
      final p = _parent[c];
      if (p != null && _children[p]!.first != c) return _children[p]!.first;
      c = p;
    }
    return null;
  }

  String? firstOfDiagram(Map<String, dynamic> diagram) =>
      diagram['first_move'] as String?;
}
