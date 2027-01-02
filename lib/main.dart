import 'dart:convert';
import 'dart:math';
import 'dart:io' as io;

import 'package:archive/archive.dart';
import 'package:crypto/crypto.dart';
import 'package:chessground/chessground.dart';
import 'package:dartchess/dartchess.dart';
import 'package:file_picker/file_picker.dart';
import 'move_tree.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'l10n/app_localizations.dart';
import 'ui_language.dart';

/// Minimal .chessbook reader: text on the left with clickable moves, board on the right.
/// Book to open at start: first program argument, else CHESSBOOK; otherwise the "Ouvrir" screen.
Future<void> main(List<String> args) async {
  WidgetsFlutterBinding.ensureInitialized();
  final path = args.firstOrNull ?? io.Platform.environment['CHESSBOOK'];
  runApp(
    ReaderApp(
      initial: path == null ? null : Book.load(path),
      initialLocale: await loadUiLanguage(),
    ),
  );
}

class Book {
  Book(
    this.path,
    this.title,
    this.pages,
    this._zip,
    this.corrections,
    this.dpi,
  );

  final String path;
  final double dpi; // resolution the page images were rendered at (manifest 'dpi', 200 when absent): 100 % zoom = 96 / dpi px per page px
  final String title;
  final Map<int, Map<String, dynamic>> pages;
  final Archive _zip;
  Iterable<String> get names => _zip.files.map((f) => f.name);
  final _cache = <String, Uint8List>{}; // recently used files (page scans are big: decoded on demand, a few kept)

  /// Bytes of a file of the book ('scans/p0003.png', 'diagrams/p2_d1.png', ...), or null when absent.
  Uint8List? file(String? name) {
    if (name == null) return null;
    final hit = _cache.remove(name);
    if (hit != null) return _cache[name] = hit;
    final bytes = _zip.findFile(name)?.readBytes();
    if (bytes == null) return null;
    if (_cache.length >= 12) _cache.remove(_cache.keys.first);
    return _cache[name] = Uint8List.fromList(bytes);
  }

  final Map<String, Map<String, dynamic>>
  corrections; // target id -> entry of corrections.json

  static String hash(String s) => 'sha256:${sha256.convert(utf8.encode(s))}';

  factory Book.load(String path) {
    final zip = ZipDecoder().decodeBytes(io.File(path).readAsBytesSync());
    Map<String, dynamic> json(String name) =>
        jsonDecode(utf8.decode(zip.findFile(name)!.readBytes()!))
            as Map<String, dynamic>;
    final pages = <int, Map<String, dynamic>>{};
    for (final f in zip.files) {
      final m = RegExp(r'^pages/p(\d+)\.json$').firstMatch(f.name);
      if (m != null) pages[int.parse(m.group(1)!)] = json(f.name);
    }
    final corrections = <String, Map<String, dynamic>>{};
    if (zip.findFile('corrections.json') != null) {
      for (final c in json('corrections.json')['corrections'] as List) {
        corrections[(c as Map<String, dynamic>)['target'] as String] = c;
      }
    }
    final manifest = json('manifest.json');
    return Book(
      path,
      manifest['title'] as String,
      pages,
      zip,
      corrections,
      ((manifest['dpi'] as num?) ?? 200).toDouble(),
    );
  }

  /// Every move of the book by id, the page it is on, and the game tree (buttons are disabled when the book has no tree).
  late final Map<String, Map<String, dynamic>> moveById = {
    for (final n in (pages.keys.toList()..sort()))
      for (final m in pages[n]!['moves'] as List)
        (m as Map<String, dynamic>)['id'] as String: m,
  };
  late final Map<String, int> _pageOfMove = {
    for (final e in pages.entries)
      for (final m in e.value['moves'] as List) (m as Map<String, dynamic>)['id'] as String: e.key,
  };
  int pageOf(String id) => _pageOfMove[id]!;
  late final MoveTree tree = MoveTree(moveById.values);

  /// FEN to show for a diagram: the reviewed value, unless the generated FEN changed since (then it needs review).
  String? fenOf(Map<String, dynamic> d) {
    final generated = d['fen'] as String?;
    final c = corrections[d['id']];
    if (generated == null || c == null || c['type'] != 'diagram_fen') {
      return generated;
    }
    return c['source_hash'] == hash(generated)
        ? c['value'] as String
        : generated;
  }

  bool isCorrected(Map<String, dynamic> d) => fenOf(d) != d['fen'];

  bool needsReview(Map<String, dynamic> d) {
    final c = corrections[d['id']];
    final generated = d['fen'] as String?;
    return c != null &&
        generated != null &&
        c['source_hash'] != hash(generated);
  }

  /// Stores a diagram correction in corrections.json (the only file the reader writes): the zip is rewritten to a
  /// temporary file next to the original, then renamed over it.
  void saveDiagramFen(String id, String generatedFen, String value) {
    corrections[id] = {
      'target': id,
      'type': 'diagram_fen',
      'value': value,
      'source_hash': hash(generatedFen),
      'needs_review': false,
    };
    final out = Archive();
    for (final f
        in ZipDecoder().decodeBytes(io.File(path).readAsBytesSync()).files) {
      if (f.name != 'corrections.json') {
        out.addFile(ArchiveFile.bytes(f.name, f.readBytes()!));
      }
    }
    out.addFile(
      ArchiveFile.string(
        'corrections.json',
        jsonEncode({
          'schema_version': 1,
          'corrections': corrections.values.toList(),
        }),
      ),
    );
    final tmp = io.File('$path.tmp')
      ..writeAsBytesSync(ZipEncoder().encode(out));
    tmp.renameSync(path);
  }
}

class ReaderApp extends StatefulWidget {
  const ReaderApp({super.key, this.initial, this.initialLocale});

  final Book? initial;
  final Locale?
  initialLocale; // saved manual language choice (null = Automatic)

  @override
  State<ReaderApp> createState() => _ReaderAppState();
}

class _ReaderAppState extends State<ReaderApp> {
  final _messenger = GlobalKey<ScaffoldMessengerState>();
  late Book? book = widget.initial;
  late Locale? uiLocale = widget.initialLocale;

  void _setLocale(Locale? l) {
    setState(() => uiLocale = l);
    saveUiLanguage(l);
  }

  Future<void> _open() async {
    try {
      final picked = await FilePicker.pickFiles(
        dialogTitle: AppLocalizations.of(_messenger.currentContext!)!.openBook,
        type: FileType.custom,
        allowedExtensions: ['chessbook'],
      );
      final path = picked.firstOrNull?.path;
      if (path != null) setState(() => book = Book.load(path));
    } catch (e) {
      _messenger.currentState?.showSnackBar(
        SnackBar(
          content: Text(
            AppLocalizations.of(_messenger.currentContext!)!.openFailed('$e'),
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Chess PDF Enriched',
    debugShowCheckedModeBanner: false,
    scaffoldMessengerKey: _messenger,
    // material_ui brings its own standard texts (flutter_localizations' delegates target the old Material and would not be found)
    localizationsDelegates: [
      AppLocalizations.delegate,
      ...GlobalMaterialLocalizations.delegates,
    ],
    supportedLocales: AppLocalizations.supportedLocales,
    locale: uiLocale,
    localeListResolutionCallback: (locales, _) =>
        resolveLocale(null, locales ?? const []),
    theme: ThemeData(
      colorScheme: ColorScheme.fromSeed(seedColor: Colors.brown),
    ),
    home: book == null
        ? Scaffold(
            appBar: AppBar(
              actions: [LanguageMenu(current: uiLocale, onChanged: _setLocale)],
            ),
            body: Center(
              child: FilledButton.icon(
                onPressed: _open,
                icon: const Icon(Icons.folder_open),
                label: Builder(
                  builder: (context) =>
                      Text(AppLocalizations.of(context)!.openBookButton),
                ),
              ),
            ),
          )
        : ReaderPage(
            key: ValueKey(book),
            book: book!,
            onOpen: _open,
            uiLocale: uiLocale,
            onLanguage: _setLocale,
          ),
  );
}

class ReaderPage extends StatefulWidget {
  const ReaderPage({
    super.key,
    required this.book,
    required this.onOpen,
    required this.uiLocale,
    required this.onLanguage,
  });

  final Book book;
  final VoidCallback onOpen;
  final Locale? uiLocale; // manual language choice (null = Automatic)
  final ValueChanged<Locale?> onLanguage;

  @override
  State<ReaderPage> createState() => _ReaderPageState();
}

class _ReaderPageState extends State<ReaderPage> {
  late int page = widget.book.pages.keys.reduce((a, b) => a < b ? a : b);
  String fen = kInitialFEN;
  Side orientation = Side.white;
  bool facsimile =
      true; // show the original page image (needs the scans in the book)
  // zoom: 'page' = whole page visible, 'width' = page width fills the pane, otherwise a percentage of the real page size
  String fit = 'width';
  double percent = 100;
  double _lastK = 1, _k100 = 1; // scale actually drawn / scale of 100 %, kept to step the zoom from where it is
  static const _presets = [25.0, 50.0, 75.0, 100.0, 125.0, 150.0, 200.0, 300.0];
  String? selected,
      moveLabel,
      lastUci; // moveLabel: the move as printed with its number ('3. Cf3')
  bool?
  whiteToMove; // whose turn it is in the position shown (null when unknown)
  late final _pageCtl = TextEditingController(text: '$page');
  Map<String, dynamic>? selectedDiagram;
  final _taps = <TapGestureRecognizer>[];

  @override
  void initState() {
    super.initState();
    HardwareKeyboard.instance.addHandler(_onKey);
    _loadZoom();
    _loadPage();
  }

  /// Each book, known by its file path, is reopened on the page it was left at.
  String get _pageKey => 'page:${widget.book.path}';

  Future<void> _loadPage() async {
    try {
      final p = (await SharedPreferences.getInstance()).get(_pageKey);
      // (the book may have been generated again with other pages)
      if (mounted && p is int && widget.book.pages.containsKey(p)) {
        setState(() => page = p);
        _pageCtl.text = '$p';
      }
    } catch (_) {}
  }

  Future<void> _savePage() async {
    try {
      await (await SharedPreferences.getInstance()).setInt(_pageKey, page);
    } catch (_) {}
  }

  /// The zoom chosen is kept for the next book and the next launch: 'page', 'width' or a percentage.
  Future<void> _loadZoom() async {
    try {
      final v = (await SharedPreferences.getInstance()).get('zoom');
      if (mounted && v is String) _applyZoom(v);
    } catch (_) {} // a storage failure only costs the memory of the choice
  }

  void _applyZoom(String v) {
    final p = double.tryParse(v);
    if (p == null && v != 'page' && v != 'width') return;
    setState(() {
      fit = p == null ? v : '';
      if (p != null) percent = p;
    });
  }

  Future<void> _setZoom(String v) async {
    _applyZoom(v);
    try {
      await (await SharedPreferences.getInstance()).setString('zoom', v);
    } catch (_) {}
  }

  // the two buttons that may offer several moves: the arrow keys open their menu
  final _nextKey = GlobalKey<PopupMenuButtonState<String>>();
  final _downKey = GlobalKey<PopupMenuButtonState<String>>();

  /// Arrow keys = the previous / next / up / down buttons (same menu when there are several moves). Global handler: it works
  /// wherever the focus is, except in a text field (the arrows move the cursor) or under a dialog or menu.
  bool _onKey(KeyEvent e) {
    final k = e.logicalKey;
    if (e is KeyUpEvent ||
        ![LogicalKeyboardKey.arrowLeft, LogicalKeyboardKey.arrowRight, LogicalKeyboardKey.arrowUp, LogicalKeyboardKey.arrowDown].contains(k) ||
        ModalRoute.of(context)?.isCurrent == false ||
        FocusManager.instance.primaryFocus?.context?.findAncestorStateOfType<EditableTextState>() != null) {
      return false;
    }
    final t = widget.book.tree;
    final id = selectedDiagram == null ? selected : null;
    if (id == null || !t.hasTree) return false;
    // several moves: the button's menu (arrows choose, Enter plays, Escape closes)
    final menu = k == LogicalKeyboardKey.arrowRight
        ? _nextKey.currentState
        : k == LogicalKeyboardKey.arrowDown
        ? _downKey.currentState
        : null;
    if (menu != null) {
      if (e is KeyDownEvent) {
        menu.showButtonMenu();
        // the menu focuses no item by itself: focus the first one (the main move), so Enter plays it
        // (two frames later: the menu takes the focus only once it is built)
        final frames = WidgetsBinding.instance;
        frames.addPostFrameCallback((_) => frames.addPostFrameCallback((_) => FocusManager.instance.primaryFocus?.nextFocus()));
      }
      return true;
    }
    final String? target;
    if (k == LogicalKeyboardKey.arrowLeft) {
      target = t.previous(id);
    } else if (k == LogicalKeyboardKey.arrowRight) {
      target = t.next(id).firstOrNull;
    } else if (k == LogicalKeyboardKey.arrowUp) {
      target = t.up(id);
    } else {
      target = t.down(id).firstOrNull;
    }
    if (target != null && target != id) _goTo(target);
    return true;
  }

  @override
  void dispose() {
    HardwareKeyboard.instance.removeHandler(_onKey);
    _pageCtl.dispose();
    for (final t in _taps) {
      t.dispose();
    }
    super.dispose();
  }

  /// The move as printed with its number. FEN after a white move: black to move, fullmove = n ('3. Cf3');
  /// after a black move: fullmove = n + 1 ('2... d5').
  String _labelOf(Map<String, dynamic> m) {
    final f = (m['fen'] as String).split(' ');
    final n = int.parse(f[5]);
    return f[1] == 'b' ? '$n. ${m['raw']}' : '${n - 1}... ${m['raw']}';
  }

  void _pick(Map<String, dynamic> m) => setState(() {
    selected = m['id'] as String;
    selectedDiagram = null;
    lastUci = m['uci'] as String?;
    fen = (m['fen'] as String?) ?? fen;
    moveLabel = _labelOf(m);
    whiteToMove = fen.split(' ')[1] == 'w';
  });

  /// Selects a move of any page, switching to its page first.
  void _goTo(String id) {
    final start = MoveTree.isStart(id);
    final move = start ? widget.book.tree.next(id).first : id;
    final p = widget.book.pageOf(move);
    if (p != page) {
      setState(() => page = p);
      _pageCtl.text = '$p';
      _savePage();
    }
    if (!start) return _pick(widget.book.moveById[id]!);
    setState(() {
      selected = id;
      selectedDiagram = null;
      lastUci = moveLabel = null;
      fen = widget.book.moveById[move]!['before'] as String;
      whiteToMove = fen.split(' ')[1] == 'w';
    });
  }

  /// One navigation button: disabled with no target, direct with one, a menu of printed moves with several (main move first).
  Widget _navButton(IconData icon, String tip, List<String> targets, [Key? menuKey]) {
    if (targets.length <= 1) {
      return IconButton(
        icon: Icon(icon),
        tooltip: tip,
        onPressed: targets.isEmpty ? null : () => _goTo(targets.first),
      );
    }
    return PopupMenuButton<String>(
      key: menuKey,
      icon: Icon(icon),
      tooltip: tip,
      onSelected: _goTo,
      itemBuilder: (_) => [
        for (final id in targets)
          PopupMenuItem(
            value: id,
            child: Text(
              _labelOf(widget.book.moveById[id]!) + (id == targets.first ? ' *' : ''),
            ),
          ),
      ],
    );
  }

  Widget _navRow(AppLocalizations l) {
    final t = widget.book.tree;
    final id = selectedDiagram == null ? selected : null;
    List<String> one(String? x) => x == null || x == id ? [] : [x];
    final firstOfDiagram = selectedDiagram == null || !t.hasTree
        ? null
        : t.firstOfDiagram(selectedDiagram!);
    final on = t.hasTree && id != null;
    return Wrap(
      alignment: WrapAlignment.center,
      children: [
        _navButton(Icons.first_page, l.navFirst, on ? one(t.first(id)) : one(firstOfDiagram)),
        _navButton(Icons.chevron_left, l.navPrevious, on ? one(t.previous(id)) : []),
        _navButton(Icons.chevron_right, l.navNext, on ? t.next(id) : [], _nextKey),
        _navButton(Icons.last_page, l.navLast, on ? one(t.last(id)) : []),
        _navButton(Icons.arrow_upward, l.navUp, on ? one(t.up(id)) : []),
        _navButton(Icons.arrow_downward, l.navDown, on ? t.down(id) : [], _downKey),
      ],
    );
  }

  void _pickDiagram(Map<String, dynamic> d) => setState(() {
    selected = d['id'] as String;
    selectedDiagram = d;
    lastUci = null;
    fen = widget.book.fenOf(d)!;
    // the side to move is only known when the diagram was matched with a game position (the book prints it as a dot beside the board)
    whiteToMove = d['side_known'] == true ? fen.split(' ')[1] == 'w' : null;
    moveLabel = null;
  });

  Move? get lastMove => lastUci == null ? null : Move.parse(lastUci!);

  void _zoomBy(int d) {
    final now = _lastK / _k100 * 100;
    final next = d > 0
        ? _presets.firstWhere((p) => p > now + 0.5, orElse: () => _presets.last)
        : _presets.lastWhere(
            (p) => p < now - 0.5,
            orElse: () => _presets.first,
          );
    _setZoom('$next');
  }

  String _zoomLabel(AppLocalizations l) => fit == 'page'
      ? l.zoomFitPage
      : fit == 'width'
      ? l.zoomFitWidth
      : '${percent.round()} %';

  /// Text above the board: the diagram (with its state) or the move chosen, built here so a language change redraws it.
  String _selectionLabel(AppLocalizations l) {
    final d = selectedDiagram;
    if (d == null) return moveLabel ?? l.clickMove;
    return l.diagramTitle('${d['id']}') +
        (d['flipped'] == true ? l.diagramFlipped : '') +
        (widget.book.isCorrected(d) ? l.diagramCorrected : '') +
        (widget.book.needsReview(d) ? l.diagramNeedsReview : '');
  }

  List<int> get _numbers => widget.book.pages.keys.toList()..sort();

  void _goto(int p) {
    if (!widget.book.pages.containsKey(p)) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            AppLocalizations.of(context)!
                .pageAbsent(p, _numbers.first, _numbers.last),
          ),
        ),
      );
      _pageCtl.text = '$page';
      return;
    }
    setState(() {
      page = p;
      fen = kInitialFEN;
      selected = moveLabel = lastUci = null;
      whiteToMove = null;
      selectedDiagram = null;
    });
    _pageCtl.text = '$p';
    _savePage();
  }

  void _step(int delta) {
    final n = _numbers;
    final i = n.indexOf(page) + delta;
    if (i >= 0 && i < n.length) _goto(n[i]);
  }

  Future<void> _editDiagram(Map<String, dynamic> d) async {
    final current = widget.book.fenOf(d);
    if (current == null) return;
    final edited = await showDialog<String>(
      context: context,
      builder: (_) => DiagramEditor(
        placement: current.split(' ').first,
        image: widget.book.file(d['image'] as String?),
      ),
    );
    if (edited == null || edited == current.split(' ').first) return;
    try {
      widget.book.saveDiagramFen(
        d['id'] as String,
        d['fen'] as String,
        '$edited ${(d['fen'] as String).split(' ').skip(1).join(' ')}',
      );
      setState(() => _pickDiagram(d));
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(AppLocalizations.of(context)!.saveFailed('$e')),
          ),
        );
      }
    }
  }

  final _fonts = <String, double>{};

  /// Colour and weight the book prints this block with (text-layer pages record them), else the reader's defaults.
  (Color, FontWeight?) _blockStyle(Map<String, dynamic> block) {
    final st = block['style'] as Map<String, dynamic>?;
    if (st == null) return (Colors.black87, null);
    final hex = (st['color'] as String).substring(1);
    return (
      Color(0xFF000000 | int.parse(hex, radix: 16)),
      st['bold'] == true ? FontWeight.bold : null,
    );
  }

  /// Largest font size (page px) at which the block, wrapped to its width, fits its height. Measured with the same spans
  /// as the display, bold moves included (they are wider than plain text).
  double _fitOne(
    BuildContext ctx,
    Map<String, dynamic> block,
    Map<String, Map<String, dynamic>> moves,
  ) => _fonts.putIfAbsent('${widget.book.title}/$page/${block['id']}', () {
    final b = (block['bbox'] as List).cast<num>();
    // Generic no-overlap rule: a block may not extend past the top of any block or figure that starts below its own top
    // and shares part of its width (OCR boxes often run a few px into their neighbour, p3: paragraph over the '1-0' line).
    // An obstacle that starts inside the upper 60 % of the box is a figure the text wraps around: ignored.
    var maxH = b[3].toDouble();
    final page_ = widget.book.pages[page]!;
    for (final o in [
      ...(page_['blocks'] as List),
      ...(page_['diagrams'] as List),
    ].cast<Map<String, dynamic>>()) {
      final c = (o['bbox'] as List).cast<num>();
      final sideBySide = c[0] < b[0] + b[2] && c[0] + c[2] > b[0];
      final below = c[1] > b[1] + b[3] * 0.6 && c[1] < b[1] + b[3];
      if (o['id'] != block['id'] && sideBySide && below) {
        maxH = min(maxH, c[1] - b[1] - 2.0);
      }
    }
    // the OCR box itself tolerates 2 %; a limit set by a neighbour does not (it is where the overlap would start), with 2 % margin
    final limit = maxH < b[3] ? maxH * 0.98 : b[3] * 1.02;
    // ctx must be BELOW the Scaffold/Material: that is where the displayed Text gets its theme font and spacing
    final base = DefaultTextStyle.of(ctx).style;
    final scaler = MediaQuery.textScalerOf(ctx);
    var f = 80.0;
    while (f > 8) {
      // same effective style as the displayed Text.rich (theme font and letter spacing, text scale), or the measure is too narrow
      final tp = TextPainter(
        text: TextSpan(
          children: _spans(block, moves, null),
          style: base.merge(
            TextStyle(
              fontSize: f,
              height: 1.25,
              letterSpacing: 0,
              fontWeight: _blockStyle(block).$2,
            ),
          ),
        ),
        textDirection: TextDirection.ltr,
        textScaler: scaler,
      )..layout(maxWidth: b[2].toDouble() * 0.98); // 2 % margin: a line that just fits when measured must not wrap when drawn
      if (tp.height <= limit) break;
      f -= 0.5;
    }
    return f;
  });

  /// Paragraphs (150+ characters) of a page share ONE size, the smallest that fits any of them, so the text looks uniform like
  /// the book's and cannot overflow (each is drawn at most at its own fit). Titles and short blocks keep their own size.
  double _fit(
    BuildContext ctx,
    Map<String, dynamic> block,
    Map<String, Map<String, dynamic>> moves,
  ) {
    final own = _fitOne(ctx, block, moves);
    if ((block['text'] as String).length < 150) return own;
    var body = own;
    for (final o
        in (widget.book.pages[page]!['blocks'] as List)
            .cast<Map<String, dynamic>>()) {
      if ((o['text'] as String).length >= 150) {
        body = min(body, _fitOne(ctx, o, moves));
      }
    }
    return body;
  }

  /// Spans of a block: plain text with its moves in bold, clickable when [taps] is given (None when only measuring).
  List<InlineSpan> _spans(
    Map<String, dynamic> block,
    Map<String, Map<String, dynamic>> moves,
    List<TapGestureRecognizer>? taps,
  ) {
    final text = block['text'] as String;
    final spans = <InlineSpan>[];
    var pos = 0;
    for (final id in (block['moves'] as List).cast<String>()) {
      final m = moves[id]!;
      final s = (m['span'] as List).cast<int>();
      if (s[0] < pos) continue;
      spans.add(TextSpan(text: text.substring(pos, s[0])));
      final ok = m['ok'] as bool;
      TapGestureRecognizer? tap;
      if (taps != null) {
        tap = TapGestureRecognizer()..onTap = ok ? () => _pick(m) : null;
        taps.add(tap);
      }
      spans.add(
        TextSpan(
          text: text.substring(s[0], s[1]),
          recognizer: tap,
          style: TextStyle(
            fontWeight: FontWeight.bold,
            color: !ok
                ? Colors.red
                : (id == selected ? Colors.white : Colors.brown.shade800),
            backgroundColor: id == selected ? Colors.brown : null,
          ),
        ),
      );
      pos = s[1];
    }
    spans.add(TextSpan(text: text.substring(pos)));
    return spans;
  }

  /// Text of a block, positioned where the block sits on the original page (page px scaled by [k]).
  Widget _block(
    BuildContext ctx,
    Map<String, dynamic> block,
    Map<String, Map<String, dynamic>> moves,
    double k,
  ) {
    final b = (block['bbox'] as List).cast<num>();
    return Positioned(
      left: b[0] * k,
      top: b[1] * k,
      width: b[2] * k,
      // text-layer lines have a box fitted to their own text: centring inside it keeps centred lines centred when our font is narrower
      child: Text.rich(
        TextSpan(children: _spans(block, moves, _taps)),
        textAlign: block['style'] != null ? TextAlign.center : TextAlign.start,
        style: TextStyle(
          fontSize: _fit(ctx, block, moves) * k,
          height: 1.25,
          letterSpacing: 0,
          color: _blockStyle(block).$1,
          fontWeight: _blockStyle(block).$2,
        ),
      ),
    );
  }

  /// Clickable zones of a move on the original page image (page px scaled by [k]); the selected move is highlighted.
  List<Widget> _overlays(Map<String, dynamic> m, double k) {
    final rects = (m['rects'] as List?)?.cast<List>() ?? const [];
    final ok = m['ok'] as bool;
    return [
      for (final r in rects)
        Positioned(
          // the located boxes hug the characters: widen them sideways (a fifth of the line height each side) so they match the visible move
          left: ((r[0] as num) - (r[3] as num) * 0.22) * k,
          top: (r[1] as num) * k,
          width: ((r[2] as num) + (r[3] as num) * 0.44) * k,
          height: (r[3] as num) * k,
          child: InkWell(
            onTap: ok ? () => _pick(m) : null,
            hoverColor: Colors.amber.withValues(alpha: .25),
            child: DecoratedBox(
              decoration: BoxDecoration(
                color: m['id'] == selected
                    ? Colors.amber.withValues(alpha: .5)
                    : null,
                border: ok ? null : Border.all(color: Colors.red, width: 1.5),
              ),
            ),
          ),
        ),
    ];
  }

  Widget _figure(Map<String, dynamic> d, double k, bool drawImage) {
    final b = (d['bbox'] as List).cast<num>();
    final bytes = widget.book.file(d['image'] as String?);
    return Positioned(
      left: b[0] * k,
      top: b[1] * k,
      width: b[2] * k,
      height: b[3] * k,
      child: InkWell(
        onTap: d['fen'] == null ? null : () => _pickDiagram(d),
        onSecondaryTap: d['fen'] == null ? null : () => _editDiagram(d),
        child: Container(
          decoration: BoxDecoration(
            border: Border.all(
              color: d['id'] == selected ? Colors.brown : Colors.transparent,
              width: 3,
            ),
          ),
          child: bytes == null || !drawImage
              ? null
              : Image.memory(bytes, fit: BoxFit.fill),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = AppLocalizations.of(context)!;
    for (final t in _taps) {
      t.dispose();
    }
    _taps.clear();
    final data = widget.book.pages[page]!;
    final moves = {
      for (final m in (data['moves'] as List))
        (m as Map<String, dynamic>)['id'] as String: m,
    };
    final nOk = moves.values.where((m) => m['ok'] as bool).length;
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.book.title),
        actions: [
          IconButton(
            icon: const Icon(Icons.folder_open),
            tooltip: l.openBook,
            onPressed: widget.onOpen,
          ),
          LanguageMenu(current: widget.uiLocale, onChanged: widget.onLanguage),
          IconButton(
            icon: const Icon(Icons.chevron_left),
            tooltip: l.previousPage,
            onPressed: page > _numbers.first ? () => _step(-1) : null,
          ),
          SizedBox(
            width: 56,
            child: TextField(
              controller: _pageCtl,
              textAlign: TextAlign.center,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(isDense: true),
              onSubmitted: (v) => _goto(int.tryParse(v.trim()) ?? page),
            ),
          ),
          Text(' / ${_numbers.last}'),
          IconButton(
            icon: const Icon(Icons.chevron_right),
            tooltip: l.nextPage,
            onPressed: page < _numbers.last ? () => _step(1) : null,
          ),
          const SizedBox(width: 8),
          IconButton(
            icon: Icon(facsimile ? Icons.article : Icons.image),
            tooltip: facsimile ? l.showReconstructedText : l.showOriginalPage,
            onPressed: () => setState(() => facsimile = !facsimile),
          ),
          IconButton(
            icon: const Icon(Icons.zoom_out),
            tooltip: l.zoomOut,
            onPressed: () => _zoomBy(-1),
          ),
          PopupMenuButton<String>(
            tooltip: l.zoomLevel,
            onSelected: _setZoom,
            itemBuilder: (_) => [
              PopupMenuItem(value: 'page', child: Text(l.zoomFitPage)),
              PopupMenuItem(value: 'width', child: Text(l.zoomFitWidth)),
              const PopupMenuDivider(),
              for (final p in _presets)
                PopupMenuItem(value: '$p', child: Text('${p.round()} %')),
            ],
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Center(child: Text(_zoomLabel(l))),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.zoom_in),
            tooltip: l.zoomIn,
            onPressed: () => _zoomBy(1),
          ),
          const SizedBox(width: 16),
        ],
      ),
      body: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(
            child: LayoutBuilder(
              builder: (context, c) {
                final pw = (data['width'] as num).toDouble(),
                    ph = (data['height'] as num).toDouble();
                _k100 = 96 / widget.book.dpi;
                final fitWidth = (c.maxWidth - 32) / pw;
                final fitPage = ((c.maxHeight - 72) / ph).clamp(
                  0.05,
                  fitWidth,
                ); // 72 = padding + the line above the page
                final k = fit == 'page'
                    ? fitPage
                    : fit == 'width'
                    ? fitWidth
                    : percent / 100 * _k100;
                _lastK = k;
                final w = pw * k;
                final background = widget.book.file(
                  data['background'] as String?,
                );
                // facsimile: the ORIGINAL page image, with clickable zones on the moves and diagrams (when the book embeds the scans)
                final scan = facsimile
                    ? widget.book.file(
                        'scans/p${page.toString().padLeft(4, '0')}.png',
                      )
                    : null;
                final pageView = SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        l.movesSummary(moves.length, moves.length - nOk),
                        style: Theme.of(context).textTheme.labelMedium,
                      ),
                      const SizedBox(height: 8),
                      Container(
                        width: w,
                        height: (data['height'] as num) * k,
                        decoration: BoxDecoration(
                          color: Colors.white,
                          border: Border.all(color: Colors.black26),
                        ),
                        child: Stack(
                          children: [
                            if (scan != null)
                              Positioned.fill(
                                child: Image.memory(scan, fit: BoxFit.fill),
                              )
                            else if (background !=
                                null) // text-layer pages: the page without its text (shapes, colours, images) under the text
                              Positioned.fill(
                                child: Image.memory(
                                  background,
                                  fit: BoxFit.fill,
                                ),
                              ),
                            for (final d
                                in (data['diagrams'] as List)
                                    .cast<Map<String, dynamic>>())
                              _figure(d, k, scan == null && background == null),
                            if (scan != null)
                              for (final m in moves.values) ..._overlays(m, k)
                            else
                              for (final b
                                  in (data['blocks'] as List)
                                      .cast<Map<String, dynamic>>())
                                _block(context, b, moves, k),
                          ],
                        ),
                      ),
                    ],
                  ),
                );
                // zoomed in: the page is wider than the pane, so it also scrolls sideways
                return w + 32 <= c.maxWidth
                    ? pageView
                    : SingleChildScrollView(
                        scrollDirection: Axis.horizontal,
                        child: SizedBox(
                          width: w + 32,
                          height: c.maxHeight,
                          child: pageView,
                        ),
                      );
              },
            ),
          ),
          LayoutBuilder(
            builder: (context, _) {
              // board fits the window: at most 400 px, at most the height left under the app bar minus the caption
              final side =
                  (MediaQuery.sizeOf(context).height - kToolbarHeight - 90)
                      .clamp(120.0, 400.0);
              return Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    StaticChessboard(
                      size: side,
                      orientation: orientation,
                      fen: fen,
                      lastMove: lastMove,
                      settings: const StaticChessboardSettings(
                        enableCoordinates: true,
                      ), // a-h and 1-8 along the edges (off by default for a static board)
                      shapes: {
                        if (lastMove is NormalMove)
                          Arrow(
                            color: const Color(0xB3E8A317),
                            orig: (lastMove as NormalMove).from,
                            dest: (lastMove as NormalMove).to,
                          ),
                      },
                    ),
                    const SizedBox(height: 8),
                    Text(
                      _selectionLabel(l),
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    if (whiteToMove != null)
                      Text(
                        whiteToMove! ? l.sideWhite : l.sideBlack,
                        style: Theme.of(context).textTheme.bodyMedium,
                      ),
                    _navRow(l),
                    TextButton.icon(
                      onPressed: () =>
                          setState(() => orientation = orientation.opposite),
                      icon: const Icon(Icons.swap_vert),
                      label: Text(l.flipBoard),
                    ),
                    if (selectedDiagram != null)
                      TextButton.icon(
                        onPressed: () => _editDiagram(selectedDiagram!),
                        icon: const Icon(Icons.edit),
                        label: Text(l.correctDiagram),
                      ),
                  ],
                ),
              );
            },
          ),
        ],
      ),
    );
  }
}

/// Position editor for a diagram: drag a piece from the palette onto a square, drag a piece off the board to delete it.
class DiagramEditor extends StatefulWidget {
  const DiagramEditor({super.key, required this.placement, this.image});

  final String placement; // piece placement part of a FEN
  final Uint8List? image;

  @override
  State<DiagramEditor> createState() => _DiagramEditorState();
}

class _DiagramEditorState extends State<DiagramEditor> {
  late Map<Square, Piece> pieces = Map.of(readFen(widget.placement));
  Side orientation =
      Side.white; // view only: the saved FEN does not depend on it

  static const _palette = [
    Role.king,
    Role.queen,
    Role.rook,
    Role.bishop,
    Role.knight,
    Role.pawn,
  ];

  Widget _paletteRow(Side side) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      for (final r in _palette)
        Draggable<Piece>(
          data: Piece(color: side, role: r),
          feedback: PieceWidget(
            piece: Piece(color: side, role: r),
            size: 48,
            pieceAssets: PieceSet.cburnettAssets,
          ),
          child: PieceWidget(
            piece: Piece(color: side, role: r),
            size: 48,
            pieceAssets: PieceSet.cburnettAssets,
          ),
        ),
    ],
  );

  @override
  Widget build(BuildContext context) {
    // board + palette + buttons must fit the window height (title, palette, flip button, hint and actions take ~420 px)
    final l = AppLocalizations.of(context)!;
    final side = (MediaQuery.sizeOf(context).height - 420).clamp(220.0, 384.0);
    return AlertDialog(
      title: Text(l.correctDiagramTitle),
      content: SingleChildScrollView(
        child: Row(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (widget.image != null) Image.memory(widget.image!, width: 260),
            const SizedBox(width: 16),
            Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                ChessboardEditor(
                  size: side,
                  orientation: orientation,
                  pieces: pieces,
                  onDroppedPiece: (origin, dest, piece) => setState(() {
                    if (origin != null) pieces.remove(origin);
                    pieces[dest] = piece;
                  }),
                  onDiscardedPiece: (sq) => setState(() => pieces.remove(sq)),
                ),
                const SizedBox(height: 8),
                _paletteRow(Side.white),
                _paletteRow(Side.black),
                const SizedBox(height: 4),
                TextButton.icon(
                  onPressed: () =>
                      setState(() => orientation = orientation.opposite),
                  icon: const Icon(Icons.swap_vert),
                  label: Text(l.flipBoard),
                ),
                Text(l.dragHint),
              ],
            ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: Text(l.cancel),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, writeFen(pieces)),
          child: Text(l.save),
        ),
      ],
    );
  }
}
