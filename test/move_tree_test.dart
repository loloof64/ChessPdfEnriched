import 'package:flutter_test/flutter_test.dart';
import 'package:chess_pdf_enriched/move_tree.dart';

void main() {
  Map<String, dynamic> m(String id, String? parent) => {'id': id, 'parent': parent};
  final tree = MoveTree([
    m('a1', null), m('a2', 'a1'), m('a3', 'a2'),
    m('b2', 'a1'), m('b3', 'b2'), m('c3', 'b2'),
    m('g2', null),
  ]);

  test('walks the tree', () {
    expect(tree.first('a3'), 'a1');
    expect(tree.first('b3'), 'a1');
    expect(tree.first('g2'), 'g2');
    expect(tree.last('a1'), 'a3');
    expect(tree.last('b2'), 'b3');
    expect(tree.previous('a1'), null);
    expect(tree.previous('b2'), 'a1');
    expect(tree.next('a1'), ['a2', 'b2']);
    expect(tree.next('a3'), <String>[]);
    expect(tree.down('a2'), ['b2']);
    expect(tree.down('b2'), <String>[]);
    expect(tree.up('b3'), 'a2');
    expect(tree.up('a2'), null);
    expect(tree.up('c3'), 'b3');
  });

  test('no parent keys: no tree', () {
    expect(MoveTree([{'id': 'x'}]).hasTree, false);
    expect(tree.hasTree, true);
  });
}
