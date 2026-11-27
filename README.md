<div align="center">
  <img src="logo.png" alt="NTOU 3D Campus Navigation System Logo" width="200" />
</div>

<h1 align="center">NTOU 3D Campus Navigation System</h1>

The NTOU 3D Campus Navigation System is a web-based mapping application built for the National Taiwan Ocean University. It renders the campus environment in 3D using MapLibre GL JS and OpenFreeMap, based on OpenStreetMap data. The user interface features an industrial, terminal-inspired design language with monospaced typography, sharp-cornered translucent popups, and dark mode support.

Use this link to enter the website: **[ntoumap.com](https://ntoumap.com)**

## Features

- **3D Visualization:** Extruded building geometries for accurate spatial representation.
- **Pathfinding Navigation:** Automated footpath routing between user-selected coordinates, rendered as vectors with compact `[START]` and `[DEST]` target badges.
- **Fuzzy Search & Professor Locator:** Query campus locations via English names, Chinese names, internal codes, or grid numbers, or search professors by name to locate their building and office room.
- **Terminal CLI Settings & Dark Mode:** Floating settings menu (`> SYS.SETTINGS`) supporting bilingual switching (ZH / EN), Dark Mode, and quick access to the report window.
- **Live Weather Rain Overlay:** Polls OpenWeatherMap for NTOU campus conditions (Keelung) and renders a non-blocking CSS rain animation scaled by rainfall intensity.
- **Encrypted Campus Data:** `data.json.enc` and `professors.json.enc` are encrypted with AES-256-GCM and decrypted in-memory via the browser's native Web Crypto API (`decrypt_helper.js`).
- **User Reporting System:** Integrated Supabase backend to handle error reporting and database modification requests.

## Architecture

| Component | Technology | Description |
| :--- | :--- | :--- |
| Core Map Engine | MapLibre GL JS | Manages vector map layers, tiles, user interactions, and 3D rendering. |
| Base Maps | OpenFreeMap | Provides vector tiles and base map styles. |
| Route Engine | FOSSGIS | OpenStreetMap-based routing API. |
| Weather Overlay | OpenWeatherMap API | Fetches live rainfall data for NTOU campus coordinates (`Weather.js`). |
| Metadata Storage | Encrypted JSON (`.enc`) | AES-256-GCM encrypted `data.json.enc` and `professors.json.enc`, decrypted in browser memory. |
| Backend API | Supabase | Handles POST requests for the built-in report submission system. |
| Hosting | Cloudflare Workers | Serves static assets via `wrangler.jsonc` and `src/index.ts`. |

## Installation and Setup

This application runs entirely in the browser, but requires a local development server to fetch the `.enc` / `.json` data files due to CORS policies.

### Prerequisites

- Git
- Node.js (for serving files locally via `npx` or deploying with Wrangler) or Python 3

### Local Development

1. Clone the repository to your local machine.
   ```bash
   git clone https://github.com/theMRsixthCOW/ntou_map.git
   cd ntou_map
   ```

2. *(Optional)* If you need to view or edit the raw `data.json` and `professors.json` files locally:
   ```bash
   python decrypt_tool.py
   ```
   Before committing changes back to GitHub, re-encrypt them:
   ```bash
   python encrypt_tool.py
   ```

3. Start a local server using Node.js or Python:
   ```bash
   # Using Node.js
   npx serve . -p 3000

   # Or using Python 3
   python -m http.server 3000
   ```

4. Access the application by navigating to `http://localhost:3000` in your web browser.

### Cloudflare Workers Deployment

The project includes `wrangler.jsonc` and `src/index.ts` configured to serve static assets on Cloudflare Workers:

```bash
npx wrangler deploy
```

### Supabase Setup (Reporting System)

To enable the user reporting system, you must configure a Supabase project:

1. Create a new project on [Supabase](https://supabase.com/).
2. Under **Table Editor**, create a new table named **`report`** with your desired columns (e.g., `type`, `message`, `time`).
3. Under **Project Settings -> API**, copy your **Project URL** and the **`anon / public` API key** (this is a long JWT string starting with `eyJ`).
4. Paste these into the `SUPABASE_CONFIG` object at the top of `eye_window.js`.
5. Finally, navigate to **Authentication -> Policies** (or Database -> Policies), find the `report` table, and click **Create policy**. Choose the **"Enable insert access for anonymous users"** template (ensuring the target role is set to `anon`) and save it. This is mandatory; otherwise, Supabase will block submissions with a `401 Unauthorized` Row-Level Security error.

## Usage Guide

Explore the interactive 3D campus directly by navigating to **[ntoumap.com](https://ntoumap.com)**.

### 1. Navigating the Map
Click and drag to pan across the campus. Scroll to adjust the zoom level. The 3D buildings will render dynamically based on your viewport. Click on any building geometry to pull up its corresponding data label, or open the gear icon in the corner (`> SYS.SETTINGS`) to toggle **Dark Mode** and **Language (ZH / EN)**.

<div align="center">
  <img src="icons/usage_main.png" alt="Map Navigation Interface" width="100%" />
</div>

### 2. Finding a Route and Locating Professors
Use the search fields in the top console to input a starting location and a destination. The system's fuzzy search will automatically suggest matches from the database.

The application uses encrypted professor data (`professors.json.enc`) to allow you to search directly for a professor by name (e.g., "馬尚彬"). The map will instantly highlight the building where their office is located and display the exact room number (e.g., "ECG 804").

<div align="center">
  <img src="icons/usage_search.png" alt="Professor Search Results" width="100%" />
</div>

Once a starting location and destination (e.g., the professor's office or another building) are confirmed, the routing engine calculates a precise footpath, rendering it as a solid blue path on the map and outputting the travel distance.

<div align="center">
  <img src="icons/usage_route.png" alt="Search and Routing Interface" width="100%" />
</div>

### 3. Submitting a Report
If you encounter missing data or structural inaccuracies, open the settings menu and click **Report** (`報錯`) to open the submission window. Select your issue category, input the details, and finalize the submission.

<div align="center">
  <img src="report.png" alt="Reporting Window Interface" width="100%" />
</div>

## Data Sources and References

- Base mapping and extrusion logic relies on OpenStreetMap data.
- System rendering powered by [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/) and [OpenFreeMap](https://openfreemap.org/).
- Routing powered by [FOSSGIS Routing Server](https://routing.openstreetmap.de/).
- Live rainfall status powered by [OpenWeatherMap](https://openweathermap.org/).
- Building aliases and grid designations cross-referenced with the official NTOU physical campus map.


（我有加小彩蛋 哈哈O(∩_∩)O