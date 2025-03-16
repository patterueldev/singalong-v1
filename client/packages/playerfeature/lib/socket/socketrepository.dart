part of '../playerfeature.dart';

abstract class PlayerSocketRepository {
  Future<void> registerIdlePlayer(String playerId, String deviceId);
  void checkIfAssignedToRoom(String playerId);
  void requestPlayerData();
  void requestPlayerMessage();
  StreamController<String> get roomAssignedStreamController;
  StreamController<int> get seekDurationFromControlStreamController;
  StreamController<CurrentSong?> get currentSongStreamController;
  StreamController<bool> get togglePlayPauseStreamController;
  StreamController<double> get volumeStreamController;
  StreamController<String> get playerMessageStreamController;
  void durationUpdate({required int durationInMilliseconds});
  void skipSong({required bool completed});
}
