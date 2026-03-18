# Tirtham

A community-based temple visitation app where devotees can discover temples across India, share their experiences, and read reviews from fellow visitors.

## Project Structure

```
Tirtham/
├── app/          # React Native (Expo) mobile app
└── DBScrape/     # Python scraper for temple data from Wikipedia
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | React Native + Expo SDK 55 |
| Navigation | Expo Router (file-based) |
| UI | React Native Paper (Material Design 3) |
| Language | TypeScript |
| Scraper | Python 3 |

## Prerequisites

- [Node.js](https://nodejs.org/) v18 or later
- [JDK 17](https://formulae.brew.sh/formula/openjdk@17) (required for Android native builds)
- [Android Studio](https://developer.android.com/studio) with an Android emulator configured
- Android SDK (installed via Android Studio)

For the scraper (optional):
- Python 3.9+
- pip

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/MShreyas1/Tirtham.git
cd Tirtham
```

### 2. Install JDK 17 (if not already installed)

```bash
brew install openjdk@17
```

### 3. Install dependencies

```bash
cd app
npm install --legacy-peer-deps
```

### 4. Set environment variables

Add these to your `~/.zshrc` (or `~/.bashrc`):

```bash
export JAVA_HOME=/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home
export ANDROID_HOME=~/Library/Android/sdk
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

Then reload: `source ~/.zshrc`

## Running the App

### Option 1: Android Emulator (recommended)

1. Open **Android Studio** → Device Manager → Start an emulator
2. Run:

```bash
cd app
npm run android
```

This generates the native `android/` directory, builds the APK, installs it on the emulator, and launches the app. The first build takes a few minutes — subsequent builds are much faster.

### Option 2: Web Browser (quick preview)

No emulator needed — previews the app directly in your browser:

```bash
cd app
npx expo start --web
```

### Option 3: Physical Android Device

1. Install [Expo Go](https://expo.dev/go) on your phone (Google Play Store)
2. Make sure your phone and computer are on the **same Wi-Fi network**
3. Run:

```bash
cd app
npx expo start
```

4. Scan the QR code with Expo Go

## Running the Scraper

```bash
cd DBScrape
pip install -r requirements.txt
python main.py
```

This scrapes temple data from Wikipedia and saves structured profiles to `data/profiles/`.

## App Screens

- **Explore** — Browse and search temples by name, city, state, or deity
- **Community** — Feed of recent reviews from other visitors
- **Saved** — Bookmarked temples for future visits
- **Profile** — Your stats, visit history, and settings
- **Temple Detail** — Full info, photos, and reviews for a temple
- **Write Review** — Rate your experience (overall, crowd level, cleanliness, accessibility)

## Useful Commands

| Command | Description |
|---------|-------------|
| `npm run android` | Build and run on Android emulator |
| `npx expo start --web` | Preview in web browser |
| `npx expo start` | Start dev server (for Expo Go) |
| `npx tsc --noEmit` | Type-check without emitting files |

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Gradle requires JVM 17 | Install JDK 17: `brew install openjdk@17` and set `JAVA_HOME` |
| No Android device found | Start an emulator in Android Studio before running `npm run android` |
| Port 8081 already in use | Kill the process: `lsof -ti:8081 \| xargs kill` |
| Expo Go version mismatch | Use `npm run android` (native build) instead of Expo Go |
