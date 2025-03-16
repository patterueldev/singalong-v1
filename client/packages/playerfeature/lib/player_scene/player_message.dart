part of '../playerfeature.dart';

class PlayerMessageWidget extends StatefulWidget {
  final String message;
  final Function() onMessageEnd;
  const PlayerMessageWidget({
    super.key,
    required this.message,
    required this.onMessageEnd,
  });

  @override
  State<PlayerMessageWidget> createState() => _PlayerMessageWidgetState();
}

class _PlayerMessageWidgetState extends State<PlayerMessageWidget> {
  final ScrollController _scrollController = ScrollController();
  Timer? _scrollTimer;

  final Duration scrollInterval = const Duration(milliseconds: 50);
  double get scrollAmount => 20.0;
  final Duration animationDuration = const Duration(milliseconds: 500);

  @override
  void initState() {
    super.initState();

    WidgetsBinding.instance.addPostFrameCallback((timeStamp) {
      _scrollTimer = Timer.periodic(scrollInterval, (timer) {
        if (_scrollController.hasClients) {
          final maxScrollExtent = _scrollController.position.maxScrollExtent;
          final currentScrollPosition = _scrollController.position.pixels;
          final newScrollPosition = currentScrollPosition + scrollAmount;

          if (newScrollPosition >= maxScrollExtent) {
            Future.delayed(const Duration(seconds: 10), () {
              widget.onMessageEnd();
            });
          } else {
            _scrollController.animateTo(
              newScrollPosition,
              duration: animationDuration,
              curve: Curves.linear,
            );
          }
        }
      });
    });
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(
        builder: (context, constraints) => SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          controller: _scrollController,
          child: ConstrainedBox(
            constraints: BoxConstraints(minWidth: constraints.maxWidth),
            child: Row(
              children: [
                Text(
                  widget.message,
                  textAlign: TextAlign.left,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 30,
                  ),
                )
              ],
            ),
          ),
        ),
      );

  @override
  void dispose() {
    _scrollTimer?.cancel();
    super.dispose();
  }
}
