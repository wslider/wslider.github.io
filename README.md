```markdown
# William Slider — Portfolio

**Live site:** [https://wslider.github.io](https://wslider.github.io)

Personal portfolio of William Slider (Louisville, KY) — data analyst and full-stack web developer focused on clear data storytelling and engaging front-end experiences.

## Features

### Core Portfolio
- **Home** — Hero, featured data-analysis projects, featured web projects, and photography gallery
- **About** — Background, timeline (Code:You pathways, teaching background), and interests
- **Resume** — Education, experience, skills, and project highlights
- **Interests** — Hiking, urban hiking, science fiction, mysteries (UAP / Bigfoot), languages (Malayalam), visual art, and more
- **Contact** — Social links (GitHub, LinkedIn, X, Pixels)
- **Blog** — Placeholder for upcoming writing on web development and data work

### Dynamic & Interactive Elements
- **Photography Gallery** — Random image viewer + live search over `data/gallery.json`. Images support captions and optional external links.
- **Time-aware UI** — Local time greeting + footer that updates automatically
- **GitHub Projects Feed** — `js/projects.js` pulls a curated list of repositories, sorts by recent activity, and displays the top results
- **Responsive navigation** — Hamburger menu with accessible toggle states
- **Theme handling** — Stylesheet swap utility (currently locked to a consistent night theme)

### Protected Features (Cloudflare + D1)

These pages use **HTMX** + Cloudflare Pages Functions that talk to a **D1 database**. Access is gated by a passcode stored as the environment variable `SYSTEM_PASSCODE`. The passcode is never hard-coded and is injected client-side via `localStorage` + an HTMX config hook.

#### System Tracker (`/system.html`)
Daily personal tracking system.

**How It Works:**
1. Enter the passcode.
2. Fill out the day form (date, day type, theme, energy 1–10, step count, highlight, wins).
3. Submit → `POST /api/system` performs an upsert (`INSERT … ON CONFLICT(date) DO UPDATE`).
4. Recent days list loads automatically (`GET /api/system`) and refreshes as you type the passcode.
5. Results render as clean HTML for easy copy into a daily note.

#### Prayer Requests (`/prayer.html`)

**How It Works:**
1. Enter the passcode.
2. Create, edit, delete, or mark a request as answered (with optional answer note).
3. All actions go through `POST /api/prayers`.
4. The list (`GET /api/prayers`) updates in place via HTMX and shows answered vs. pending status with timestamps.

Both APIs return HTML fragments so the front end stays simple and progressive.

## Project Structure

```
.
├── css/                  # Stylesheets (main + theme variants)
├── data/                 # Static JSON (gallery.json, etc.)
├── functions/api/        # Cloudflare Pages Functions
│   ├── system.js         # Daily system tracker endpoints
│   └── prayers.js        # Prayer request CRUD endpoints
├── js/                   # Modular front-end logic
│   ├── script.js         # Main init (theme, time, gallery, nav)
│   ├── gallery.js        # Random + search image display
│   ├── projects.js       # GitHub repo feed
│   └── utils.js          # Shared helpers
├── media/                # Images, project screenshots, SVGs
├── python/               # Helper scripts (e.g. data prep)
├── about.html
├── blog.html
├── contact.html
├── index.html
├── interests.html
├── prayer.html
├── resume.html
└── system.html
```

## Tech Stack

| Layer              | Technologies                                      |
|--------------------|---------------------------------------------------|
| Front end          | HTML, CSS, vanilla JavaScript (ES modules), HTMX  |
| Data (static)      | JSON                                              |
| Serverless / API   | Cloudflare Pages Functions                        |
| Database           | Cloudflare D1 (SQLite)                            |
| Hosting            | GitHub Pages (static) + Cloudflare Pages (full)   |
| Data work          | Python, Pandas, Matplotlib, Seaborn, Jupyter      |

## Featured Work Highlighted on the Site

**Data Analysis & Visualization**
- [Anomalous Sightings Archive](https://github.com/wslider/anomalous-sightings-archive) — UAP + Bigfoot dataset analysis
- [Star Hound Tracker](https://github.com/wslider/star-hound-tracker) — Local-first job application tracker with status charts

**Web Projects**
- [Malayalam Explorer](https://github.com/wslider/malayalam-explorer-website) — Language-learning app with flashcards, audio, localStorage progress, and an interactive Kerala map
- [Detour 365](https://github.com/wslider/detour365) — Bible study + podcast hub (Verse of the Day, YouTube/RSS integration)
- Side Quests — Vue.js micro-adventure generator and tracker

## Local Development

The static site can be opened directly or served with any simple HTTP server.

The protected features (`/system` and `/prayer`) require a Cloudflare Pages environment with:
- A D1 database binding named `DB`
- The environment variable `SYSTEM_PASSCODE` set

## Notes

- Passcodes are intentionally not stored in the repository.
- The System Tracker and Prayer pages are personal tools; the public portfolio remains fully usable without them.
- AI assistance was used for specific utilities (e.g. sorting GitHub repositories by date in `projects.js`).

---

Built and maintained by William Slider.
```