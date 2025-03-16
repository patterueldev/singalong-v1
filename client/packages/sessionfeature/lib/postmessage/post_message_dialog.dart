part of '../sessionfeature.dart';

class PostMessageDialog extends StatefulWidget {
  const PostMessageDialog({Key? key}) : super(key: key);

  @override
  State<PostMessageDialog> createState() => _PostMessageDialogState();
}

class _PostMessageDialogState extends State<PostMessageDialog> {
  final _messageController = TextEditingController();
  final FocusNode _textFocusNode = FocusNode();

  @override
  void initState() {
    super.initState();

    WidgetsBinding.instance.addPostFrameCallback((_) {
      _textFocusNode.requestFocus();
    });
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: Text('Post Message'),
        content: TextField(
          controller: _messageController,
          focusNode: _textFocusNode,
          decoration: const InputDecoration(
            labelText: 'Message',
          ),
        ),
        actions: [
          ElevatedButton(
            onPressed: () {
              final message = _messageController.text;
              if (message.isNotEmpty) {
                context.read<PostMessageViewModel>().postMessage(message);
                Navigator.of(context).pop();
              }
            },
            child: const Text('Post'),
          ),
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('Cancel'),
          ),
        ],
      );
}
