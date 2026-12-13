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
    expect(tree.up('b3'), 'a1'); // the move before the choice
    expect(tree.up('a2'), null);
    expect(tree.up('c3'), 'b2');
  });

  test('alternatives to the first move: up goes to the start position', () {
    Map<String, dynamic> r(String id, String? parent) => {...m(id, parent), 'before': 'start'};
    final t = MoveTree([r('p1_m1', null), r('p1_m2', null), m('p1_m3', 'p1_m2')]);
    final start = t.up('p1_m3')!;
    expect(MoveTree.isStart(start), true);
    expect(t.up('p1_m2'), start);
    expect(t.next(start), ['p1_m1', 'p1_m2']);
    expect(t.down('p1_m1'), ['p1_m2']);
    expect(t.previous('p1_m1'), start);
    expect(t.previous(start), null);
    expect(t.first('p1_m3'), start);
    expect(t.up('p1_m1'), null);
    expect(t.up(start), null);
  });

  test('no parent keys: no tree', () {
    expect(MoveTree([{'id': 'x'}]).hasTree, false);
    expect(tree.hasTree, true);
  });
}
