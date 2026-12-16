import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;


// ── Config ─────────────────────────────────────────────────────────────────────
const String kApiBase = 'https://defacing-proximity-aggregate.ngrok-free.dev'; // Android emulator → localhost
// For real device on same WiFi, use your PC's IP: 'http://192.168.x.x:8000'

const String kTestToken = 'test_token';

// ── Colors ─────────────────────────────────────────────────────────────────────
const kAccent      = Color(0xFFF97316);
const kAccent2     = Color(0xFFFB923C);
const kGreen       = Color(0xFF22C55E);
const kRed         = Color(0xFFEF4444);

// Dark theme
const kDarkBg      = Color(0xFF0C0C0F);
const kDarkBg2     = Color(0xFF141418);
const kDarkBg3     = Color(0xFF1C1C22);
const kDarkBorder  = Color(0xFF2A2A35);
const kDarkText    = Color(0xFFE8E6E0);
const kDarkText2   = Color(0xFF8A8880);

// Light theme
const kLightBg     = Color(0xFFF8F7F4);
const kLightBg2    = Color(0xFFFFFFFF);
const kLightBg3    = Color(0xFFF0EFE9);
const kLightBorder = Color(0xFFE2E0D8);
const kLightText   = Color(0xFF1A1916);
const kLightText2  = Color(0xFF6B6860);

// ── API Helper ─────────────────────────────────────────────────────────────────
Future<Map<String, dynamic>> apiFetch(
  String path, {
  String method = 'GET',
  Map<String, dynamic>? body,
}) async {
  final uri = Uri.parse('$kApiBase$path');
  final headers = {'Content-Type': 'application/json'};

  http.Response res;
  if (method == 'POST') {
    res = await http.post(uri, headers: headers, body: jsonEncode(body));
  } else if (method == 'DELETE') {
    res = await http.delete(uri, headers: headers);
  } else {
    res = await http.get(uri, headers: headers);
  }

  final data = jsonDecode(res.body);
  if (res.statusCode >= 400) {
    throw Exception(data['detail'] ?? 'Something went wrong');
  }
  return data as Map<String, dynamic>;
}

// ── App Entry ──────────────────────────────────────────────────────────────────
void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);
  runApp(const VidGuruApp());
}

class VidGuruApp extends StatefulWidget {
  const VidGuruApp({super.key});
  @override
  State<VidGuruApp> createState() => _VidGuruAppState();
}

class _VidGuruAppState extends State<VidGuruApp> {
  bool _dark = true;

  void toggleTheme() => setState(() => _dark = !_dark);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VidGuru',
      debugShowCheckedModeBanner: false,
      theme: _buildTheme(false),
      darkTheme: _buildTheme(true),
      themeMode: _dark ? ThemeMode.dark : ThemeMode.light,
      home: HomeRouter(dark: _dark, toggleTheme: toggleTheme),
    );
  }

  ThemeData _buildTheme(bool dark) {
    final bg    = dark ? kDarkBg    : kLightBg;
    final bg2   = dark ? kDarkBg2   : kLightBg2;
    final text  = dark ? kDarkText  : kLightText;

    return ThemeData(
      brightness: dark ? Brightness.dark : Brightness.light,
      scaffoldBackgroundColor: bg,
      colorScheme: ColorScheme(
        brightness:      dark ? Brightness.dark : Brightness.light,
        primary:         kAccent,
        onPrimary:       Colors.white,
        secondary:       kAccent2,
        onSecondary:     Colors.white,
        error:           kRed,
        onError:         Colors.white,
        surface:         bg2,
        onSurface:       text,
      ),
      fontFamily: 'Roboto',
      useMaterial3: true,
      splashFactory: NoSplash.splashFactory,
      highlightColor: Colors.transparent,
    );
  }
}

// ── Home Router ────────────────────────────────────────────────────────────────
class HomeRouter extends StatefulWidget {
  final bool dark;
  final VoidCallback toggleTheme;
  const HomeRouter({super.key, required this.dark, required this.toggleTheme});
  @override
  State<HomeRouter> createState() => _HomeRouterState();
}

class _HomeRouterState extends State<HomeRouter> {
  String _page = 'landing';
  Map<String, dynamic>? _activeVideo;

  void setPage(String p) => setState(() => _page = p);

  @override
  Widget build(BuildContext context) {
    switch (_page) {
      case 'dashboard':
        return DashboardScreen(
          dark: widget.dark, toggleTheme: widget.toggleTheme,
          setPage: setPage, setActiveVideo: (v) => setState(() => _activeVideo = v),
        );
      case 'process':
        return ProcessScreen(
          dark: widget.dark, setPage: setPage,
          setActiveVideo: (v) => setState(() => _activeVideo = v),
        );
      case 'tutor':
        return TutorScreen(
          dark: widget.dark, video: _activeVideo!, setPage: setPage,
        );
      case 'exercises':
        return ExercisesScreen(
          dark: widget.dark, video: _activeVideo!, setPage: setPage,
        );
      default:
        return LandingScreen(
          dark: widget.dark, toggleTheme: widget.toggleTheme, setPage: setPage,
        );
    }
  }
}

// ── Theme Helpers ──────────────────────────────────────────────────────────────
Color bg(bool dark)      => dark ? kDarkBg      : kLightBg;
Color bg2(bool dark)     => dark ? kDarkBg2     : kLightBg2;
Color bg3(bool dark)     => dark ? kDarkBg3     : kLightBg3;
Color border(bool dark)  => dark ? kDarkBorder  : kLightBorder;
Color text(bool dark)    => dark ? kDarkText     : kLightText;
Color text2(bool dark)   => dark ? kDarkText2    : kLightText2;

// ── Shared Widgets ─────────────────────────────────────────────────────────────

class VidGuruAppBar extends StatelessWidget implements PreferredSizeWidget {
  final bool dark;
  final VoidCallback? toggleTheme;
  final String? title;
  final VoidCallback? onBack;
  final List<Widget>? actions;

  const VidGuruAppBar({
    super.key, required this.dark,
    this.toggleTheme, this.title,
    this.onBack, this.actions,
  });

  @override
  Size get preferredSize => const Size.fromHeight(56);

  @override
  Widget build(BuildContext context) {
    return AppBar(
      backgroundColor: bg2(dark),
      elevation: 0,
      surfaceTintColor: Colors.transparent,
      leading: onBack != null
          ? IconButton(
              icon: Icon(Icons.arrow_back, color: text2(dark), size: 20),
              onPressed: onBack,
            )
          : Padding(
              padding: const EdgeInsets.only(left: 16),
              child: Row(children: [
                Container(
                  width: 30, height: 30,
                  decoration: BoxDecoration(
                    color: kAccent, borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Icon(Icons.psychology, color: Colors.white, size: 18),
                ),
              ]),
            ),
      leadingWidth: onBack != null ? 56 : 56,
      title: onBack == null
          ? Text('VidGuru',
              style: TextStyle(
                fontFamily: 'Roboto', fontWeight: FontWeight.w800,
                fontSize: 18, color: text(dark),
              ))
          : title != null
              ? Text(title!,
                  style: TextStyle(
                    fontSize: 15, fontWeight: FontWeight.w600, color: text(dark),
                  ),
                  overflow: TextOverflow.ellipsis,
                )
              : null,
      actions: [
        if (toggleTheme != null)
          IconButton(
            icon: Icon(
              dark ? Icons.light_mode_outlined : Icons.dark_mode_outlined,
              color: text2(dark), size: 20,
            ),
            onPressed: toggleTheme,
          ),
        ...?actions,
        const SizedBox(width: 8),
      ],
      bottom: PreferredSize(
        preferredSize: const Size.fromHeight(1),
        child: Container(height: 1, color: border(dark)),
      ),
    );
  }
}

class PrimaryButton extends StatelessWidget {
  final String label;
  final VoidCallback? onTap;
  final bool loading;
  final IconData? icon;
  final double? width;

  const PrimaryButton({
    super.key, required this.label,
    this.onTap, this.loading = false,
    this.icon, this.width,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: width,
      height: 48,
      child: ElevatedButton(
        onPressed: loading ? null : onTap,
        style: ElevatedButton.styleFrom(
          backgroundColor: kAccent,
          foregroundColor: Colors.white,
          disabledBackgroundColor: kAccent.withOpacity(0.5),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
          elevation: 0,
        ),
        child: loading
            ? const SizedBox(
                width: 18, height: 18,
                child: CircularProgressIndicator(
                  color: Colors.white, strokeWidth: 2,
                ),
              )
            : Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (icon != null) ...[Icon(icon, size: 18), const SizedBox(width: 8)],
                  Text(label, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                ],
              ),
      ),
    );
  }
}

class GhostButton extends StatelessWidget {
  final String label;
  final VoidCallback? onTap;
  final IconData? icon;
  final bool dark;

  const GhostButton({
    super.key, required this.label, required this.dark,
    this.onTap, this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 44,
      child: OutlinedButton(
        onPressed: onTap,
        style: OutlinedButton.styleFrom(
          foregroundColor: text2(dark),
          side: BorderSide(color: border(dark), width: 1.5),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (icon != null) ...[Icon(icon, size: 16), const SizedBox(width: 6)],
            Text(label, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
          ],
        ),
      ),
    );
  }
}

class VidCard extends StatelessWidget {
  final bool dark;
  final Widget child;
  final EdgeInsets? padding;
  final Color? borderColor;
  final VoidCallback? onTap;

  const VidCard({
    super.key, required this.dark, required this.child,
    this.padding, this.borderColor, this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: padding ?? const EdgeInsets.all(18),
        decoration: BoxDecoration(
          color: bg2(dark),
          border: Border.all(color: borderColor ?? border(dark), width: 1.5),
          borderRadius: BorderRadius.circular(14),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(dark ? 0.3 : 0.06),
              blurRadius: 16, offset: const Offset(0, 4),
            ),
          ],
        ),
        child: child,
      ),
    );
  }
}

class TagChip extends StatelessWidget {
  final String label;
  final bool dark;

  const TagChip({super.key, required this.label, required this.dark});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: bg3(dark),
        border: Border.all(color: border(dark)),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(label,
        style: TextStyle(fontSize: 11, fontWeight: FontWeight.w500, color: text2(dark)),
      ),
    );
  }
}

// ── Landing Screen ─────────────────────────────────────────────────────────────
class LandingScreen extends StatelessWidget {
  final bool dark;
  final VoidCallback toggleTheme;
  final Function(String) setPage;

  const LandingScreen({
    super.key, required this.dark,
    required this.toggleTheme, required this.setPage,
  });

  @override
  Widget build(BuildContext context) {
    final features = [
      {'icon': '👁️', 'title': 'Sees the Video',      'desc': 'Vision AI reads every frame — code, terminals, diagrams.'},
      {'icon': '🧠', 'title': 'One-on-One Tutor',    'desc': 'Explains first, then answers, then checks understanding.'},
      {'icon': '⚡', 'title': 'Built for Engineers', 'desc': 'ROS2, Linux, algorithms — understands technical content.'},
      {'icon': '🌍', 'title': 'Any Language',         'desc': 'Hindi, Tamil, Telugu — learns from videos in any language.'},
    ];

    return Scaffold(
      backgroundColor: bg(dark),
      appBar: VidGuruAppBar(dark: dark, toggleTheme: toggleTheme),
      body: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: 20),
        child: Column(
          children: [
            const SizedBox(height: 48),

            // Badge
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
              decoration: BoxDecoration(
                color: bg3(dark),
                border: Border.all(color: border(dark)),
                borderRadius: BorderRadius.circular(999),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.star, color: kAccent, size: 12),
                  const SizedBox(width: 6),
                  Text('AI TUTOR FOR ENGINEERING STUDENTS',
                    style: TextStyle(
                      fontSize: 10, fontWeight: FontWeight.w700,
                      color: kAccent, letterSpacing: 0.8,
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 24),

            // Hero text
            RichText(
              textAlign: TextAlign.center,
              text: TextSpan(
                style: TextStyle(
                  fontFamily: 'Roboto', fontSize: 36,
                  fontWeight: FontWeight.w800, height: 1.1,
                  color: text(dark),
                ),
                children: [
                  const TextSpan(text: 'Learn from YouTube\n'),
                  const TextSpan(
                    text: 'like never before',
                    style: TextStyle(color: kAccent),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 16),

            Text(
              'Paste any technical YouTube video. VidGuru reads the transcript, sees the code on screen, and becomes your personal tutor.',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 15, color: text2(dark), height: 1.6),
            ),

            const SizedBox(height: 32),

            // CTA buttons
            Row(children: [
              Expanded(
                child: PrimaryButton(
                  label: 'Start Learning Free',
                  icon: Icons.play_arrow,
                  onTap: () => setPage('dashboard'),
                ),
              ),
            ]),

            const SizedBox(height: 40),

            // Demo chat card
            VidCard(
              dark: dark,
              padding: const EdgeInsets.all(16),
              child: Column(children: [
                // Tutor message
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      width: 34, height: 34,
                      decoration: BoxDecoration(
                        color: kAccent, borderRadius: BorderRadius.circular(10),
                      ),
                      child: const Center(child: Text('🤖', style: TextStyle(fontSize: 16))),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: bg3(dark),
                          borderRadius: const BorderRadius.only(
                            topRight: Radius.circular(14),
                            bottomLeft: Radius.circular(14),
                            bottomRight: Radius.circular(14),
                          ),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('ROS2 workspaces are directories where you organize your packages. At ',
                              style: TextStyle(fontSize: 13, color: text(dark), height: 1.5),
                            ),
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                              decoration: BoxDecoration(
                                color: kAccent.withOpacity(0.15),
                                borderRadius: BorderRadius.circular(4),
                              ),
                              child: const Text('1:20',
                                style: TextStyle(
                                  fontFamily: 'monospace', fontSize: 12, color: kAccent,
                                ),
                              ),
                            ),
                            Text(' the instructor runs colcon build...',
                              style: TextStyle(fontSize: 13, color: text(dark), height: 1.5),
                            ),
                            const SizedBox(height: 8),
                            Text('Can you tell me — what happens if you run colcon build before adding any package?',
                              style: TextStyle(fontSize: 13, color: text2(dark), fontStyle: FontStyle.italic, height: 1.5),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),

                const SizedBox(height: 12),

                // User message
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    Flexible(
                      child: Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: kAccent,
                          borderRadius: const BorderRadius.only(
                            topLeft: Radius.circular(14),
                            bottomLeft: Radius.circular(14),
                            bottomRight: Radius.circular(4),
                          ),
                        ),
                        child: const Text(
                          'It builds with no packages — just creates install/ and build/ folders?',
                          style: TextStyle(fontSize: 13, color: Colors.white, height: 1.5),
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Container(
                      width: 34, height: 34,
                      decoration: BoxDecoration(
                        color: bg3(dark),
                        border: Border.all(color: border(dark)),
                        borderRadius: BorderRadius.circular(10),
                      ),
                      child: const Center(child: Text('👤', style: TextStyle(fontSize: 16))),
                    ),
                  ],
                ),
              ]),
            ),

            const SizedBox(height: 40),

            // Features grid
            Text('Why VidGuru is different',
              style: TextStyle(
                fontFamily: 'Roboto', fontWeight: FontWeight.w700,
                fontSize: 20, color: text(dark),
              ),
            ),

            const SizedBox(height: 16),

            GridView.count(
              crossAxisCount: 2,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
              childAspectRatio: 1.1,
              children: features.map((f) => VidCard(
                dark: dark,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(f['icon']!, style: const TextStyle(fontSize: 24)),
                    const SizedBox(height: 8),
                    Text(f['title']!,
                      style: TextStyle(
                        fontFamily: 'Roboto', fontWeight: FontWeight.w600,
                        fontSize: 13, color: text(dark),
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(f['desc']!,
                      style: TextStyle(fontSize: 12, color: text2(dark), height: 1.4),
                    ),
                  ],
                ),
              )).toList(),
            ),

            const SizedBox(height: 48),
          ],
        ),
      ),
    );
  }
}

// ── Dashboard Screen ───────────────────────────────────────────────────────────
class DashboardScreen extends StatefulWidget {
  final bool dark;
  final VoidCallback toggleTheme;
  final Function(String) setPage;
  final Function(Map<String, dynamic>) setActiveVideo;

  const DashboardScreen({
    super.key, required this.dark, required this.toggleTheme,
    required this.setPage, required this.setActiveVideo,
  });

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  // Mock data — replace with real API call later
  final List<Map<String, dynamic>> videos = [
    {
      'video_id': '3GbrKQ7G2P0',
      'title': 'Create and Set Up a ROS2 Workspace',
      'duration': 498,
      'frame_count': 27,
      'video_type': 'lecture_slides',
      'chunks_stored': 84,
    },
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bg(widget.dark),
      appBar: VidGuruAppBar(
        dark: widget.dark,
        toggleTheme: widget.toggleTheme,
        actions: [],
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('My Videos',
                      style: TextStyle(
                        fontFamily: 'Roboto', fontWeight: FontWeight.w800,
                        fontSize: 24, color: text(widget.dark),
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text('${videos.length} video${videos.length != 1 ? 's' : ''} processed',
                      style: TextStyle(fontSize: 13, color: text2(widget.dark)),
                    ),
                  ],
                ),
                PrimaryButton(
                  label: 'Add Video',
                  icon: Icons.add,
                  onTap: () => widget.setPage('process'),
                ),
              ],
            ),

            const SizedBox(height: 24),

            if (videos.isEmpty)
              Expanded(
                child: Center(
                  child: VidCard(
                    dark: widget.dark,
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Text('🎬', style: TextStyle(fontSize: 40)),
                        const SizedBox(height: 12),
                        Text('No videos yet',
                          style: TextStyle(
                            fontFamily: 'Roboto', fontWeight: FontWeight.w600,
                            fontSize: 16, color: text(widget.dark),
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text('Paste a YouTube URL to start learning',
                          style: TextStyle(fontSize: 13, color: text2(widget.dark)),
                        ),
                        const SizedBox(height: 20),
                        PrimaryButton(
                          label: 'Add your first video',
                          icon: Icons.add,
                          onTap: () => widget.setPage('process'),
                        ),
                      ],
                    ),
                  ),
                ),
              )
            else
              Expanded(
                child: ListView.separated(
                  itemCount: videos.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 14),
                  itemBuilder: (_, i) {
                    final v = videos[i];
                    final mins = (v['duration'] as int) ~/ 60;
                    return VidCard(
                      dark: widget.dark,
                      onTap: () {
                        widget.setActiveVideo(v);
                        widget.setPage('tutor');
                      },
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Container(
                                width: 46, height: 46,
                                decoration: BoxDecoration(
                                  color: bg3(widget.dark),
                                  borderRadius: BorderRadius.circular(12),
                                ),
                                child: const Icon(Icons.videocam_outlined, color: kAccent, size: 22),
                              ),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(v['title'],
                                      style: TextStyle(
                                        fontWeight: FontWeight.w600, fontSize: 14,
                                        color: text(widget.dark), height: 1.3,
                                      ),
                                    ),
                                    const SizedBox(height: 8),
                                    Wrap(
                                      spacing: 6, runSpacing: 6,
                                      children: [
                                        TagChip(label: '⏱ ${mins}m', dark: widget.dark),
                                        TagChip(label: '👁 ${v['frame_count']} frames', dark: widget.dark),
                                        TagChip(label: '🧠 ${v['chunks_stored']} chunks', dark: widget.dark),
                                      ],
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 14),
                          Row(children: [
                            Expanded(
                              child: PrimaryButton(
                                label: 'Ask Tutor',
                                icon: Icons.psychology,
                                onTap: () {
                                  widget.setActiveVideo(v);
                                  widget.setPage('tutor');
                                },
                              ),
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: GhostButton(
                                label: 'Practice',
                                icon: Icons.menu_book_outlined,
                                dark: widget.dark,
                                onTap: () {
                                  widget.setActiveVideo(v);
                                  widget.setPage('exercises');
                                },
                              ),
                            ),
                          ]),
                        ],
                      ),
                    );
                  },
                ),
              ),
          ],
        ),
      ),
    );
  }
}

// ── Process Screen ─────────────────────────────────────────────────────────────
class ProcessScreen extends StatefulWidget {
  final bool dark;
  final Function(String) setPage;
  final Function(Map<String, dynamic>) setActiveVideo;

  const ProcessScreen({
    super.key, required this.dark,
    required this.setPage, required this.setActiveVideo,
  });

  @override
  State<ProcessScreen> createState() => _ProcessScreenState();
}

class _ProcessScreenState extends State<ProcessScreen> {
  final _urlController = TextEditingController();
  bool _loading = false;
  int _step = 0;
  Map<String, dynamic>? _result;
  String _error = '';

  final _steps = [
    {'icon': '📝', 'label': 'Extracting transcript...'},
    {'icon': '🎬', 'label': 'Detecting scenes...'},
    {'icon': '👁️', 'label': 'Analysing frames with vision AI...'},
    {'icon': '🧠', 'label': 'Embedding into memory...'},
  ];

  Future<void> _process() async {
    if (_urlController.text.trim().isEmpty) return;
    setState(() { _loading = true; _step = 1; _error = ''; _result = null; });

    // Step progress simulation
    for (int i = 2; i <= 4; i++) {
      await Future.delayed(const Duration(seconds: 8));
      if (mounted) setState(() => _step = i);
    }

    try {
      final data = await apiFetch('/video/process',
        method: 'POST',
        body: {'url': _urlController.text.trim()},
      );
      if (mounted) setState(() { _step = 5; _result = data; _loading = false; });
    } catch (e) {
      if (mounted) setState(() { _error = e.toString(); _step = 0; _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bg(widget.dark),
      appBar: VidGuruAppBar(
        dark: widget.dark,
        onBack: () => widget.setPage('dashboard'),
        title: 'Add a Video',
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Add a Video',
              style: TextStyle(
                fontFamily: 'Roboto', fontWeight: FontWeight.w800,
                fontSize: 24, color: text(widget.dark),
              ),
            ),
            const SizedBox(height: 4),
            Text('Paste any technical YouTube URL to start learning from it',
              style: TextStyle(fontSize: 14, color: text2(widget.dark)),
            ),

            const SizedBox(height: 24),

            VidCard(
              dark: widget.dark,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('YouTube URL',
                    style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: text2(widget.dark)),
                  ),
                  const SizedBox(height: 8),
                  TextField(
                    controller: _urlController,
                    enabled: !_loading,
                    style: TextStyle(fontSize: 14, color: text(widget.dark)),
                    decoration: InputDecoration(
                      hintText: 'https://youtube.com/watch?v=...',
                      hintStyle: TextStyle(color: text2(widget.dark), fontSize: 14),
                      filled: true,
                      fillColor: bg3(widget.dark),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(14),
                        borderSide: BorderSide(color: border(widget.dark), width: 1.5),
                      ),
                      enabledBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(14),
                        borderSide: BorderSide(color: border(widget.dark), width: 1.5),
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(14),
                        borderSide: const BorderSide(color: kAccent, width: 1.5),
                      ),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
                    ),
                    onSubmitted: (_) => _process(),
                  ),
                  const SizedBox(height: 14),
                  PrimaryButton(
                    label: _loading ? 'Processing...' : 'Process Video',
                    icon: _loading ? null : Icons.play_arrow,
                    loading: _loading,
                    onTap: _process,
                    width: double.infinity,
                  ),
                ],
              ),
            ),

            // Steps
            if (_step > 0 && _step < 5) ...[
              const SizedBox(height: 20),
              VidCard(
                dark: widget.dark,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('PROCESSING',
                      style: TextStyle(
                        fontSize: 11, fontWeight: FontWeight.w700,
                        color: text2(widget.dark), letterSpacing: 1,
                      ),
                    ),
                    const SizedBox(height: 14),
                    ..._steps.asMap().entries.map((e) {
                      final i       = e.key;
                      final s       = e.value;
                      final done    = i + 1 < _step;
                      final active  = i + 1 == _step;
                      final pending = i + 1 > _step;

                      return Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: Row(children: [
                          AnimatedContainer(
                            duration: const Duration(milliseconds: 300),
                            width: 28, height: 28,
                            decoration: BoxDecoration(
                              color: done ? kGreen : active ? kAccent : bg3(widget.dark),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Center(
                              child: done
                                  ? const Icon(Icons.check, color: Colors.white, size: 14)
                                  : Text(s['icon']!, style: const TextStyle(fontSize: 14)),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Text(s['label']!,
                              style: TextStyle(
                                fontSize: 14,
                                fontWeight: active ? FontWeight.w500 : FontWeight.w400,
                                color: pending ? text2(widget.dark).withOpacity(0.4) : text(widget.dark),
                              ),
                            ),
                          ),
                          if (active)
                            const SizedBox(
                              width: 16, height: 16,
                              child: CircularProgressIndicator(
                                color: kAccent, strokeWidth: 2,
                              ),
                            ),
                        ]),
                      );
                    }),
                    const SizedBox(height: 4),
                    Text('⏱️ Vision AI takes 1-3 minutes — hang tight',
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 12, color: text2(widget.dark)),
                    ),
                  ],
                ),
              ),
            ],

            // Done
            if (_step == 5 && _result != null) ...[
              const SizedBox(height: 20),
              VidCard(
                dark: widget.dark,
                borderColor: kGreen.withOpacity(0.4),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(children: [
                      Container(
                        width: 30, height: 30,
                        decoration: BoxDecoration(
                          color: kGreen, borderRadius: BorderRadius.circular(8),
                        ),
                        child: const Icon(Icons.check, color: Colors.white, size: 16),
                      ),
                      const SizedBox(width: 10),
                      Text('Video Ready!',
                        style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15, color: text(widget.dark)),
                      ),
                    ]),
                    const SizedBox(height: 12),
                    Text(_result!['title'] ?? '',
                      style: TextStyle(fontWeight: FontWeight.w500, fontSize: 14, color: text(widget.dark)),
                    ),
                    const SizedBox(height: 10),
                    Wrap(
                      spacing: 6, runSpacing: 6,
                      children: [
                        TagChip(label: '⏱ ${(_result!['duration'] as int) ~/ 60}m', dark: widget.dark),
                        TagChip(label: '👁 ${_result!['frame_count']} frames', dark: widget.dark),
                        TagChip(label: '🧠 ${_result!['chunks_stored']} chunks', dark: widget.dark),
                      ],
                    ),
                    const SizedBox(height: 16),
                    PrimaryButton(
                      label: 'Start Learning',
                      icon: Icons.psychology,
                      width: double.infinity,
                      onTap: () {
                        widget.setActiveVideo(_result!);
                        widget.setPage('tutor');
                      },
                    ),
                  ],
                ),
              ),
            ],

            // Error
            if (_error.isNotEmpty) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: kRed.withOpacity(0.1),
                  border: Border.all(color: kRed.withOpacity(0.3)),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Text(_error,
                  style: const TextStyle(color: kRed, fontSize: 13),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

// ── Tutor Screen ───────────────────────────────────────────────────────────────
class TutorScreen extends StatefulWidget {
  final bool dark;
  final Map<String, dynamic> video;
  final Function(String) setPage;

  const TutorScreen({
    super.key, required this.dark,
    required this.video, required this.setPage,
  });

  @override
  State<TutorScreen> createState() => _TutorScreenState();
}

class _TutorScreenState extends State<TutorScreen> {
  final _controller  = TextEditingController();
  final _scrollCtrl  = ScrollController();
  final List<Map<String, dynamic>> _messages = [];
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    _messages.add({
      'role': 'assistant',
      'content': 'I\'ve finished processing **"${widget.video['title']}"**. I\'ve read the full transcript and analysed every key frame — code, terminal output, diagrams, everything.\n\nWhat would you like to understand from this video?',
    });
  }

  Future<void> _send() async {
    final q = _controller.text.trim();
    if (q.isEmpty || _loading) return;
    _controller.clear();

    setState(() {
      _messages.add({'role': 'user', 'content': q});
      _loading = true;
    });
    _scrollToBottom();

    try {
      final data = await apiFetch('/chat',
        method: 'POST',
        body: {
          'video_id':    widget.video['video_id'],
          'question':    q,
          'video_title': widget.video['title'],
        },
      );
      setState(() {
        _messages.add({
          'role':    'assistant',
          'content': data['answer'],
          'sources': data['sources'],
        });
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _messages.add({'role': 'assistant', 'content': 'Sorry, something went wrong: $e'});
        _loading = false;
      });
    }
    _scrollToBottom();
  }

  void _scrollToBottom() {
    Future.delayed(const Duration(milliseconds: 100), () {
      if (_scrollCtrl.hasClients) {
        _scrollCtrl.animateTo(
          _scrollCtrl.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  Widget _buildMessage(Map<String, dynamic> msg) {
    final isUser = msg['role'] == 'user';
    final sources = msg['sources'] as List<dynamic>?;

    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
        children: [
          if (!isUser) ...[
            Container(
              width: 32, height: 32,
              decoration: BoxDecoration(
                color: kAccent, borderRadius: BorderRadius.circular(9),
              ),
              child: const Center(child: Text('🤖', style: TextStyle(fontSize: 16))),
            ),
            const SizedBox(width: 10),
          ],

          Flexible(
            child: Column(
              crossAxisAlignment: isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
                  decoration: BoxDecoration(
                    color: isUser ? kAccent : bg2(widget.dark),
                    border: isUser ? null : Border.all(color: border(widget.dark), width: 1.5),
                    borderRadius: BorderRadius.only(
                      topLeft:     Radius.circular(isUser ? 14 : 4),
                      topRight:    Radius.circular(isUser ? 4 : 14),
                      bottomLeft:  const Radius.circular(14),
                      bottomRight: const Radius.circular(14),
                    ),
                  ),
                  child: _buildMessageContent(msg['content'] as String, isUser),
                ),

                // Timestamp sources
                if (sources != null && sources.isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 6, runSpacing: 6,
                    children: sources.map((s) => Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(
                        color: kAccent.withOpacity(0.12),
                        border: Border.all(color: kAccent.withOpacity(0.25)),
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(Icons.access_time, size: 11, color: kAccent),
                          const SizedBox(width: 4),
                          Text(s['timestamp_str'],
                            style: const TextStyle(fontSize: 11, color: kAccent, fontWeight: FontWeight.w500),
                          ),
                        ],
                      ),
                    )).toList(),
                  ),
                ],
              ],
            ),
          ),

          if (isUser) ...[
            const SizedBox(width: 10),
            Container(
              width: 32, height: 32,
              decoration: BoxDecoration(
                color: bg3(widget.dark),
                border: Border.all(color: border(widget.dark)),
                borderRadius: BorderRadius.circular(9),
              ),
              child: const Center(child: Text('👤', style: TextStyle(fontSize: 16))),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildMessageContent(String content, bool isUser) {
    // Simple markdown-like rendering
    final parts = content.split(RegExp(r'```[\s\S]*?```|`[^`]+`|\*\*[^*]+\*\*'));
    final matches = RegExp(r'```[\s\S]*?```|`[^`]+`|\*\*[^*]+\*\*').allMatches(content);

    final spans = <InlineSpan>[];
    int lastEnd = 0;

    for (final match in matches) {
      if (match.start > lastEnd) {
        spans.add(TextSpan(
          text: content.substring(lastEnd, match.start),
          style: TextStyle(
            color: isUser ? Colors.white : text(widget.dark),
            fontSize: 14, height: 1.6,
          ),
        ));
      }

      final m = match.group(0)!;
      if (m.startsWith('```')) {
        // Code block — render as separate widget, skip inline
        spans.add(TextSpan(text: '\n[code block]\n',
          style: TextStyle(color: text2(widget.dark), fontSize: 12)));
      } else if (m.startsWith('`')) {
        spans.add(TextSpan(
          text: m.substring(1, m.length - 1),
          style: TextStyle(
            fontFamily: 'monospace', fontSize: 12,
            color: isUser ? Colors.white : kAccent,
            backgroundColor: isUser ? Colors.white.withOpacity(0.15) : kAccent.withOpacity(0.12),
          ),
        ));
      } else if (m.startsWith('**')) {
        spans.add(TextSpan(
          text: m.substring(2, m.length - 2),
          style: TextStyle(
            fontWeight: FontWeight.w700,
            color: isUser ? Colors.white : text(widget.dark),
            fontSize: 14, height: 1.6,
          ),
        ));
      }
      lastEnd = match.end;
    }

    if (lastEnd < content.length) {
      spans.add(TextSpan(
        text: content.substring(lastEnd),
        style: TextStyle(
          color: isUser ? Colors.white : text(widget.dark),
          fontSize: 14, height: 1.6,
        ),
      ));
    }

    // Handle code blocks separately for proper rendering
    if (content.contains('```')) {
      final blocks = content.split(RegExp(r'```\w*\n?'));
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: blocks.asMap().entries.map((e) {
          if (e.key % 2 == 0) {
            return Text(e.value,
              style: TextStyle(
                color: isUser ? Colors.white : text(widget.dark),
                fontSize: 14, height: 1.6,
              ),
            );
          } else {
            return Container(
              width: double.infinity,
              margin: const EdgeInsets.symmetric(vertical: 8),
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: bg3(widget.dark),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(e.value.trim(),
                style: TextStyle(
                  fontFamily: 'monospace', fontSize: 12,
                  color: text(widget.dark), height: 1.6,
                ),
              ),
            );
          }
        }).toList(),
      );
    }

    return RichText(text: TextSpan(children: spans));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bg(widget.dark),
      appBar: VidGuruAppBar(
        dark: widget.dark,
        onBack: () => widget.setPage('dashboard'),
        title: widget.video['title'],
        actions: [
          TextButton(
            onPressed: () => widget.setPage('exercises'),
            child: const Text('Practice', style: TextStyle(color: kAccent, fontSize: 13)),
          ),
        ],
      ),
      body: Column(children: [
        // Messages
        Expanded(
          child: ListView.builder(
            controller: _scrollCtrl,
            padding: const EdgeInsets.all(16),
            itemCount: _messages.length + (_loading ? 1 : 0),
            itemBuilder: (_, i) {
              if (i == _messages.length) {
                // Typing indicator
                return Row(
                  children: [
                    Container(
                      width: 32, height: 32,
                      decoration: BoxDecoration(
                        color: kAccent, borderRadius: BorderRadius.circular(9),
                      ),
                      child: const Center(child: Text('🤖', style: TextStyle(fontSize: 16))),
                    ),
                    const SizedBox(width: 10),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
                      decoration: BoxDecoration(
                        color: bg2(widget.dark),
                        border: Border.all(color: border(widget.dark), width: 1.5),
                        borderRadius: const BorderRadius.only(
                          topRight: Radius.circular(14),
                          bottomLeft: Radius.circular(14),
                          bottomRight: Radius.circular(14),
                        ),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: List.generate(3, (j) => Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 3),
                          child: _TypingDot(delay: j * 200),
                        )),
                      ),
                    ),
                  ],
                );
              }
              return _buildMessage(_messages[i]);
            },
          ),
        ),

        // Input
        Container(
          padding: const EdgeInsets.fromLTRB(12, 10, 12, 16),
          decoration: BoxDecoration(
            color: bg2(widget.dark),
            border: Border(top: BorderSide(color: border(widget.dark), width: 1.5)),
          ),
          child: Row(children: [
            Expanded(
              child: TextField(
                controller: _controller,
                style: TextStyle(fontSize: 14, color: text(widget.dark)),
                maxLines: null,
                textInputAction: TextInputAction.send,
                onSubmitted: (_) => _send(),
                decoration: InputDecoration(
                  hintText: 'Ask anything about the video...',
                  hintStyle: TextStyle(color: text2(widget.dark), fontSize: 14),
                  filled: true,
                  fillColor: bg3(widget.dark),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: BorderSide(color: border(widget.dark), width: 1.5),
                  ),
                  enabledBorder: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: BorderSide(color: border(widget.dark), width: 1.5),
                  ),
                  focusedBorder: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: const BorderSide(color: kAccent, width: 1.5),
                  ),
                  contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
                ),
              ),
            ),
            const SizedBox(width: 10),
            GestureDetector(
              onTap: _send,
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 150),
                width: 46, height: 46,
                decoration: BoxDecoration(
                  color: _loading ? kAccent.withOpacity(0.5) : kAccent,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(Icons.send_rounded, color: Colors.white, size: 20),
              ),
            ),
          ]),
        ),
      ]),
    );
  }
}

// Typing dot animation
class _TypingDot extends StatefulWidget {
  final int delay;
  const _TypingDot({required this.delay});
  @override
  State<_TypingDot> createState() => _TypingDotState();
}

class _TypingDotState extends State<_TypingDot> with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;
  late Animation<double> _anim;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 600))
      ..repeat(reverse: true);
    _anim = Tween(begin: 0.3, end: 1.0).animate(
      CurvedAnimation(parent: _ctrl, curve: Curves.easeInOut),
    );
    Future.delayed(Duration(milliseconds: widget.delay), () {
      if (mounted) _ctrl.forward();
    });
  }

  @override
  void dispose() { _ctrl.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) {
    return FadeTransition(
      opacity: _anim,
      child: Container(
        width: 7, height: 7,
        decoration: const BoxDecoration(color: kAccent, shape: BoxShape.circle),
      ),
    );
  }
}

// ── Exercises Screen ───────────────────────────────────────────────────────────
class ExercisesScreen extends StatefulWidget {
  final bool dark;
  final Map<String, dynamic> video;
  final Function(String) setPage;

  const ExercisesScreen({
    super.key, required this.dark,
    required this.video, required this.setPage,
  });

  @override
  State<ExercisesScreen> createState() => _ExercisesScreenState();
}

class _ExercisesScreenState extends State<ExercisesScreen> {
  String _difficulty = 'medium';
  String _exercises  = '';
  bool _loading      = false;
  String _error      = '';

  Future<void> _generate() async {
    setState(() { _loading = true; _error = ''; });
    try {
      final data = await apiFetch(
        '/video/${widget.video['video_id']}/exercises?difficulty=$_difficulty',
      );
      setState(() { _exercises = data['exercises']; _loading = false; });
    } catch (e) {
      setState(() { _error = e.toString(); _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bg(widget.dark),
      appBar: VidGuruAppBar(
        dark: widget.dark,
        onBack: () => widget.setPage('tutor'),
        title: 'Practice Exercises',
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Practice Exercises',
              style: TextStyle(
                fontFamily: 'Roboto', fontWeight: FontWeight.w800,
                fontSize: 24, color: text(widget.dark),
              ),
            ),
            const SizedBox(height: 4),
            Text(widget.video['title'],
              style: TextStyle(fontSize: 13, color: text2(widget.dark)),
            ),

            const SizedBox(height: 24),

            VidCard(
              dark: widget.dark,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Difficulty',
                    style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: text2(widget.dark)),
                  ),
                  const SizedBox(height: 10),
                  Row(children: ['easy', 'medium', 'hard'].map((l) {
                    final selected = _difficulty == l;
                    return Expanded(
                      child: Padding(
                        padding: EdgeInsets.only(right: l != 'hard' ? 8 : 0),
                        child: GestureDetector(
                          onTap: () => setState(() => _difficulty = l),
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 150),
                            height: 40,
                            decoration: BoxDecoration(
                              color: selected ? kAccent : bg3(widget.dark),
                              border: Border.all(
                                color: selected ? kAccent : border(widget.dark),
                                width: 1.5,
                              ),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Center(
                              child: Text(
                                l[0].toUpperCase() + l.substring(1),
                                style: TextStyle(
                                  fontSize: 13, fontWeight: FontWeight.w500,
                                  color: selected ? Colors.white : text2(widget.dark),
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                    );
                  }).toList()),
                  const SizedBox(height: 14),
                  PrimaryButton(
                    label: _loading ? 'Generating...' : 'Generate Exercises',
                    icon: _loading ? null : Icons.menu_book_outlined,
                    loading: _loading,
                    onTap: _generate,
                    width: double.infinity,
                  ),
                ],
              ),
            ),

            if (_error.isNotEmpty) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: kRed.withOpacity(0.1),
                  border: Border.all(color: kRed.withOpacity(0.3)),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Text(_error, style: const TextStyle(color: kRed, fontSize: 13)),
              ),
            ],

            if (_exercises.isNotEmpty) ...[
              const SizedBox(height: 20),
              VidCard(
                dark: widget.dark,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: _exercises.split('\n').map((line) {
                    if (line.startsWith('EXERCISE')) {
                      return Padding(
                        padding: const EdgeInsets.only(top: 16, bottom: 4),
                        child: Text(line,
                          style: const TextStyle(
                            fontFamily: 'Roboto', fontWeight: FontWeight.w700,
                            fontSize: 15, color: kAccent,
                          ),
                        ),
                      );
                    } else if (line.startsWith('HINT:')) {
                      return Padding(
                        padding: const EdgeInsets.only(top: 6),
                        child: Text(line,
                          style: TextStyle(
                            fontSize: 13, color: text2(widget.dark),
                            fontStyle: FontStyle.italic,
                          ),
                        ),
                      );
                    }
                    return Text(line,
                      style: TextStyle(fontSize: 14, color: text(widget.dark), height: 1.6),
                    );
                  }).toList(),
                ),
              ),
            ],

            const SizedBox(height: 40),
          ],
        ),
      ),
    );
  }
}
