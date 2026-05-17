#!/bin/bash
set -Eeuo pipefail

root=$(pwd)
api="$root/server"
clientroot="$root/client"
fluttercontrollerapp="$root/client/apps/controller"
flutteradminapp="$root/client/apps/admin"

# Function to handle errors
handle_error() {
  echo "Error occurred in script at line: $1" >&2
  exit 1
}

die() {
  echo "Error: $1" >&2
  exit 1
}

require_command() {
  local cmd=$1
  local message=$2
  command -v "$cmd" >/dev/null 2>&1 || die "$message"
}

ensure_fvm_sdk() {
  [ -f "$clientroot/.fvmrc" ] || die "fvm is installed but '$clientroot/.fvmrc' is missing."

  if ! (cd "$clientroot" && fvm flutter --version >/dev/null 2>&1) || ! (cd "$clientroot" && fvm dart --version >/dev/null 2>&1); then
    echo "Setting up Flutter SDK via FVM using $clientroot/.fvmrc..."
    (cd "$clientroot" && fvm install) || die "Failed to install Flutter SDK via fvm. Check $clientroot/.fvmrc and your network."
  fi

  (cd "$clientroot" && fvm flutter --version >/dev/null 2>&1) || die "fvm is installed but cannot run 'fvm flutter' after setup."
  (cd "$clientroot" && fvm dart --version >/dev/null 2>&1) || die "fvm is installed but cannot run 'fvm dart' after setup."
}

ensure_fvm_melos() {
  if (cd "$clientroot" && fvm dart run melos --version >/dev/null 2>&1); then
    return
  fi

  echo "Melos not ready in client workspace. Running 'fvm dart pub get'..."
  (cd "$clientroot" && fvm dart pub get) || die "Failed to run 'fvm dart pub get' in $clientroot."
  (cd "$clientroot" && fvm dart run melos --version >/dev/null 2>&1) || die "Melos is unavailable via 'fvm dart run melos' in $clientroot."
}

# Trap errors and call handle_error function
trap 'handle_error $LINENO' ERR

# Resolve Flutter/Dart/Melos toolchain in priority order:
# 1) Direct PATH tools (flutter, dart, melos)
# 2) FVM wrappers
FLUTTER_CMD=()
DART_CMD=()
MELOS_CMD=()

resolve_toolchain() {
  if command -v flutter >/dev/null 2>&1 \
    && command -v dart >/dev/null 2>&1 \
    && command -v melos >/dev/null 2>&1; then
    FLUTTER_CMD=(flutter)
    DART_CMD=(dart)
    MELOS_CMD=(melos)
    return
  fi

  if command -v fvm >/dev/null 2>&1; then
    ensure_fvm_sdk
    ensure_fvm_melos
    FLUTTER_CMD=(fvm flutter)
    DART_CMD=(fvm dart)
    MELOS_CMD=(fvm dart run melos)
    return
  fi

  die "Flutter/Dart/Melos toolchain not found. Install flutter, dart, and melos on PATH, or install/configure fvm."
}

check_prerequisites() {
  if [ -z "${JAVA_HOME:-}" ]; then
    if command -v /usr/libexec/java_home >/dev/null 2>&1; then
      JAVA_HOME="$(/usr/libexec/java_home 2>/dev/null || true)"
    fi

    if [ -z "${JAVA_HOME:-}" ]; then
      JAVA_HOME="$(find "$HOME/.gradle/jdks" -maxdepth 4 -type d -name Home 2>/dev/null | head -n 1 || true)"
    fi
  fi

  [ -n "${JAVA_HOME:-}" ] || die "JAVA_HOME is not set and could not be auto-detected."
  [ -x "$JAVA_HOME/bin/java" ] || die "JAVA_HOME is set to '$JAVA_HOME', but '$JAVA_HOME/bin/java' is not executable."
  export JAVA_HOME

  require_command docker "Docker CLI ('docker') is not available on PATH."
  docker compose version >/dev/null 2>&1 || die "Docker Compose is not available. Install Docker Compose v2 ('docker compose')."
}

# Parse parameters
only=""
for arg in "$@"; do
  case $arg in
    --only=*)
      only="${arg#*=}"
      shift
      ;;
    *)
      ;;
  esac
done

# Function to build the api
build_api() {
  cd "$api"
  ./gradlew ktlintFormat
  ./gradlew build
  echo "Gradle build completed successfully."
  cd "$root"
}

# Function to build the client
build_controller() {
  cd "$fluttercontrollerapp"
  "${FLUTTER_CMD[@]}" build web --target=lib/main_web.dart
  echo "Flutter client build completed successfully."
  cd "$root"
}

# Function to build the admin
build_admin() {
  cd "$flutteradminapp"
  "${FLUTTER_CMD[@]}" build web --target=lib/main_web.dart
  echo "Flutter admin build completed successfully."
  cd "$root"
}

check_prerequisites
resolve_toolchain

# Build components based on the --only parameter
if [ -z "$only" ]; then
  build_api
  build_controller
  build_admin
else
  IFS=',' read -ra components <<< "$only"
  for component in "${components[@]}"; do
    case $component in
      server)
        build_api
        ;;
      client)
        build_controller
        ;;
      admin)
        build_admin
        ;;
      nginx)
        echo "Nginx does not require a build."
        ;;
      cloudflared)
        echo "Cloudflared does not require a build."
        ;;
      *)
        echo "Unknown component: $component"
        exit 1
        ;;
    esac
  done
fi

# Docker operations based on the --only parameter
if [ -z "$only" ]; then
  # Bring down any running containers
  docker compose down --remove-orphans
  echo "Docker containers stopped successfully."

  # Clean up any dangling images
  docker image prune -f
  echo "Docker images cleaned up successfully."

  # Bring up all containers in detached mode
  docker compose up -d --build
  echo "Docker containers started successfully."
else
  # Bring up specific services in detached mode
  IFS=',' read -ra services <<< "$only"
  docker compose up -d --build "${services[@]}"
  echo "Docker services started successfully."
fi