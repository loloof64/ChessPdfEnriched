import 'package:archive/archive.dart';
import 'package:chess_pdf_enriched/main.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  const start = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
  const afterE4 = 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1';
  const afterE5 = 'rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2';

  Book book({bool tree = true}) => Book('t.chessbook', 'T', {
    1: {
      'width': 600,
      'height': 800,
      'blocks': [
        {'id': 'p1_t1', 'bbox': [10, 10, 300, 100], 'text': '1.e4 e5', 'moves': ['a1', 'a2']},
      ],
      'moves': [
        {'id': 'a1', 'block': 'p1_t1', 'span': [2, 4], 'raw': 'e4', 'san': 'e4', 'uci': 'e2e4', 'fen': afterE4, 'ok': true, 'variation_depth': 0, 'before': start, if (tree) 'parent': null},
        {'id': 'a2', 'block': 'p1_t1', 'span': [5, 7], 'raw': 'e5', 'san': 'e5', 'uci': 'e7e5', 'fen': afterE5, 'ok': true, 'variation_depth': 0, 'before': afterE4, if (tree) 'parent': 'a1'},
      ],
      'diagrams': [],
    },
  }, Archive(), {}, 200);

  testWidgets('Previous move goes back along the game', (tester) async {
    tester.view.physicalSize = const Size(1600, 1000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(ReaderApp(initial: book()));
    await tester.tapOnText(find.textRange.ofSubstring('e5'));
    await tester.pump();
    expect(find.textContaining('1... e5'), findsOneWidget);
    await tester.tap(find.byTooltip('Previous move'));
    await tester.pump();
    expect(find.textContaining('1. e4'), findsOneWidget);
  });

  testWidgets('a book without a tree opens with disabled buttons', (tester) async {
    tester.view.physicalSize = const Size(1600, 1000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(ReaderApp(initial: book(tree: false)));
    await tester.tapOnText(find.textRange.ofSubstring('e5'));
    await tester.pump();
    expect(tester.widget<IconButton>(find.ancestor(of: find.byTooltip('Previous move'), matching: find.byType(IconButton))).onPressed, isNull);
  });
}
