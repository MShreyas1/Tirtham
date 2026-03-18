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
- [Expo Go](https://expo.dev/go) app installed on your Android device (available on Google Play Store)
- Your phone and computer must be on the **same Wi-Fi network**

For the scraper (optional):
- Python 3.9+
- pip

## Running the App

### 1. Clone the repo

```bash
git clone https://github.com/MShreyas1/Tirtham.git
cd Tirtham
```

### 2. Install dependencies

```bash
cd app
npm install --legacy-peer-deps
```

### 3. Start the development server

```bash
npm start
```

This launches the Expo development server and displays a QR code in your terminal.

### 4. Open on your Android device

1. Open the **Expo Go** app on your phone
2. Scan the QR code shown in the terminal
3. The app will bundle and load on your device

### Alternative: Run on Android Emulator

If you have Android Studio with an emulator configured:

```bash
npm run android
```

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
| `npm start` | Start Expo dev server |
| `npm run android` | Start and open on Android emulator |
| `npm run web` | Open in web browser (for quick previewing) |
| `npx tsc --noEmit` | Type-check without emitting files |
