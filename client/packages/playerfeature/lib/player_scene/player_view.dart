part of '../playerfeature.dart';

class PlayerView extends StatelessWidget {
  const PlayerView({super.key});

  @override
  Widget build(BuildContext context) => Consumer<PlayerViewModel>(
        builder: (_, viewModel, __) => Scaffold(
          backgroundColor: Colors.transparent,
          body: SafeArea(
            child: Stack(
              children: [
                _buildBody(context, viewModel),
                Container(
                  padding:
                      const EdgeInsets.symmetric(vertical: 16, horizontal: 20),
                  child: Column(
                    children: [
                      // vertical layout arrangement
                      Expanded(
                        flex: 1,
                        child: Row(
                          children: [
                            Expanded(
                              child: Container(
                                alignment: Alignment.topLeft,
                                padding:
                                    const EdgeInsets.only(top: 16, bottom: 16),
                                child: ValueListenableBuilder(
                                  valueListenable: viewModel.isConnected,
                                  builder: (_, isConnected, __) => isConnected
                                      ? const ReservedWidget()
                                      : const SizedBox.shrink(),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),

                      // horizontal layout arrangement
                      Expanded(
                        flex: 9,
                        child: Row(
                          children: [
                            // connectivity panel and video player
                            // left panel
                            Expanded(
                              flex: 1,
                              child: ValueListenableBuilder(
                                  valueListenable: viewModel.roomIdNotifier,
                                  builder: (_, roomId, __) {
                                    return roomId != null
                                        ? ConnectivityPanelWidget(
                                            host:
                                                viewModel.configuration.apiHost,
                                            roomId: roomId,
                                          )
                                        : const SizedBox.shrink();
                                  }),
                            ),
                            Expanded(
                              flex: 8,
                              child: Container(),
                            ),
                            // right panel
                            Expanded(
                              flex: 1,
                              child: Container(),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      );

  Widget _buildBody(BuildContext context, PlayerViewModel viewModel) => Column(
        children: [
          Expanded(
            child: ValueListenableBuilder(
              valueListenable: viewModel.playerViewStateNotifier,
              builder: (_, state, child) {
                debugPrint('PlayerViewState status: ${state.status}');
                if (state.status == PlayerViewStatus.loading) {
                  return _buildLoading();
                }
                if (state.status == PlayerViewStatus.idleConnected) {
                  return _buildIdleConnected(context);
                }
                if (state is PlayerViewPlaying) {
                  return _buildPlaying(state);
                }
                if (state is PlayerViewScore) {
                  return _buildScore(state);
                }
                if (state is PlayerViewFailure) {
                  return _buildErrorWithRetry(state.errorMessage, viewModel);
                }
                return _buildIdleDisconnected(viewModel);
              },
            ),
          ),
        ],
      );

  Widget _buildIdleDisconnected(PlayerViewModel viewModel) => Center(
        child: ElevatedButton(
          onPressed: () => viewModel.setup(),
          child: Text('Start Session!'),
        ),
      );

  Widget _buildLoading() => const Center(
        child: CircularProgressIndicator(),
      );

  // could be a video player with "idle" video
  Widget _buildIdleConnected(BuildContext context) => Container(
        child: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(
                'Select a song to play',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 32),
              Consumer<PlayerViewModel>(
                builder: (_, viewModel, __) => ElevatedButton(
                  onPressed: () => viewModel.resetPlayerUsername(),
                  child: const Text('Reset Player'),
                ),
              ),
            ],
          ),
        ),
      );

  Widget _buildPlaying(PlayerViewPlaying state) => Stack(
        children: [
          state.videoPlayerController.value.isInitialized
              ? VideoPlayer(state.videoPlayerController)
              : CircularProgressIndicator(),
          // progress bar/seek bar
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: ValueListenableBuilder(
              valueListenable: state.currentSeekValueNotifier,
              builder: (_, value, __) {
                // Clamp value to prevent exceeding max bound (rounding edge case)
                final clampedValue = value.clamp(0.0, state.maxSeekValue);
                return Opacity(
                  opacity: 0.5,
                  child: Slider(
                    value: clampedValue,
                    min: 0,
                    max: state.maxSeekValue,
                    onChanged: (newValue) {
                      state.currentSeekValueNotifier.value = newValue;
                    },
                    onChangeEnd: (newValue) {
                      state.videoPlayerController
                          .seekTo(Duration(seconds: newValue.toInt()));
                    },
                  ),
                );
              },
            ),
          ),
        ],
      );

  Widget _buildScore(PlayerViewScore state) => Center(
        child: Stack(
          children: [
            state.audioPlayerController != null
                ? VideoPlayer(state.audioPlayerController!)
                : SizedBox.shrink(),
            state.videoPlayerController != null
                ? VideoPlayer(state.videoPlayerController!)
                : SizedBox.shrink(),
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text("Great Singing!!!"),
                  // Text(
                  //   state.score.toString(),
                  //   style: const TextStyle(
                  //     color: Colors.white,
                  //     fontSize: 60,
                  //     fontWeight: FontWeight.bold,
                  //   ),
                  // ),
                  // const SizedBox(height: 16),
                  // Text(
                  //   state.message,
                  //   style: TextStyle(color: Colors.white, fontSize: 24),
                  // ),
                ],
              ),
            ),
          ],
        ),
      );

  Widget _buildErrorWithRetry(String error, PlayerViewModel viewModel) =>
      Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text('Error: $error', style: TextStyle(color: Colors.white)),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: () => viewModel.resetPlayerUsername(),
              child: Text('Retry with Reset'),
            ),
          ],
        ),
      );
}
