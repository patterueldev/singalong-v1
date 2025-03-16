part of '../sessionfeature.dart';

abstract class PostMessageViewModel extends ChangeNotifier {
  void postMessage(String message);
}

class DefaultPostMessageViewModel extends PostMessageViewModel {
  final RoomRepository roomRepository;

  DefaultPostMessageViewModel({required this.roomRepository});

  @override
  void postMessage(String message) {
    roomRepository.postMessage(message);
    // dismiss immediately
    // preferably, user would be prompted to confirm
  }
}
