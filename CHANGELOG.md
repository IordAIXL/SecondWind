# Changelog

## 3.2.0 (2026-12-10)

- Can art redrawn from photos of the real cans, so each brand looks much closer to what's on the shelf: logo placement, colors, layout and flavor art.
  - Ryse: flavor name up top, square logo, spaced-out RYSE, FUEL ENERGY.
  - C4: flavor-colored can with a giant black C4, SPORT + FITNESS pill.
  - Ghost: flavor-colored can with GHOST running up the side and the little ghost up top.
  - Alani Nu: script logo running up the can, fruit art, white bottom band.
  - Celsius: white can with the big C mark, fruit slice and the flavor in color.
  - Bang: silver can with the round b logo and the slanted top band.
  - Reign: black can with the crown and emblem, REIGN across the middle.
  - Rockstar: black can with the big gold star, name wrapped around the top, gold bottom band.
  - Zoa: fading flavor colors with ZOA running down the can.
  - Bucked Up: black can with a color-fade deer and big flavor lettering.
  - 3D: plain flavor-colored can with a huge sideways 3D.
  - Red Bull: now the 12 oz can, with the blue and silver panels.
- Flavors from the photos added: C4 Hawaiian Punch Fruit Juicy Red and Ghost Blue Raspberry.
- Flavor art is simple fruit (orange slice, cherries, berries, watermelon and more). Mascot characters from licensed flavors are not drawn.

## 3.1.1 (2026-11-22)

- The project is now called SecondWind on GitHub. All links point to the new home: https://iordaixl.github.io/SecondWind/ (short link: https://iordaixl.github.io/SecondWind/get/).
- New Claude Code install: `/plugin marketplace add IordAIXL/SecondWind`. The plugin is still `second-wind@energizer`, so older installs keep updating.
- Browser button and desktop helper now check the new address for updates. Older copies still find updates too, because GitHub forwards the old address.
- The X link card shows the new address.

## 3.1.0 (2026-11-22)

- Share-ready links: posting the site on X (or anywhere) now shows a big picture card with the cans and "Download free".
- New short link `/get/` with one big Download button that fits your setup (browser button on Chrome, Edge and Firefox; the copy-paste prompt on phones; "Pick your AI" on Safari).
- "Download free" and "Share on X" buttons at the top of the main page.

## 3.0.0 (2026-11-21)

A big release, so it gets a new major number.

- New: Second Wind as a real Windows app, made for the Microsoft Store (`windows-app/`). Store apps are signed by Microsoft, so Smart App Control and SmartScreen don't block them like they block the PowerShell helper.
  - Same features as the desktop helper: floating can you can drag anywhere, drink picker (Ctrl+Alt+D), your usual (Ctrl+Alt+U), favorites, Send right away, pastes into the chat app you were using.
  - "Start with Windows" uses the Store's own startup switch (also in Settings > Apps > Startup).
  - Updates come from the Store, so there's no update code in the app.
  - Opening the app again while it's running shows the drink picker. The first time you open it, the picker shows up in the middle of the screen.
  - Built and packaged (MSIX bundle, x64 + ARM64) on GitHub's Windows machines by `.github/workflows/windows-app.yml`, with a quick self-test.
- The PowerShell desktop helper stays available for PCs without Smart App Control.

## 2.0.2 (2026-11-21)

- Desktop helper: can now be started with right-click SecondWind.ps1 > "Run with PowerShell" (it hides its own console window), for PCs where the .bat file is hidden or removed.
- Clearer start steps: Windows may show "Start Second Wind.bat" as just "Start Second Wind" with a gear icon.

## 2.0.1 (2026-11-21)

- Browser button zip now has manifest.json right at the top, so the folder Windows makes when you unzip is the one to pick in "Load unpacked". Before, picking the outer folder gave "Manifest file is missing".
- Install and update steps now say to pick the folder with manifest.json inside.

## 2.0.0 (2026-11-21)

A big release, so it gets a new major number (released briefly as 1.10.0, same contents).

- New Windows desktop helper (`desktop/`, download `docs/downloads/second-wind-desktop.zip`). Works with the ChatGPT, Claude, Copilot and other desktop apps. Nothing to install: it runs on the Windows PowerShell every PC already has.
  - A floating can you can drag anywhere on screen. It remembers its spot and never steals focus from your chat app.
  - Click the can or press Ctrl+Alt+D to pick a drink; Ctrl+Alt+U hands over your usual instantly. The drink is pasted into the chat box you were using (your clipboard is put back afterwards).
  - Tray menu with your usual, your favorites, Send right away, Start with Windows and Quit.
- Favorites and a one-click "usual" everywhere. Star any flavor (or a made-up one); the first star is your usual.
  - Browser button: favorites row at the top of the picker, a "My usual" button, and a "One-click usual" switch so clicking the can hands it over right away (right-click or the little arrow opens the menu).
  - Desktop helper: right-click a can to star it or make it your usual.
- Drag the browser can button anywhere. It remembers its spot on each site; "Snap back" puts it next to the chat box again.
- The browser button and desktop helper now use each brand's mode and work style in the drink message (from 1.9.0).
- Updates without hunting for them:
  - Browser button checks GitHub twice a day. When there's a new version the can gets a green dot, the picker shows a banner, and the toolbar popup gives 3 steps plus a one-click reload.
  - Desktop helper updates itself from GitHub (on by default, "Install updates automatically" in the tray menu), keeps your favorites and count, and restarts.
  - README and download page explain how to turn on auto-update for the Claude Code plugin.
- Claude Desktop skill: `docs/downloads/second-wind-skill.zip`, upload it in Claude under Settings, Capabilities, Skills.
- Download page: new "Desktop apps" tab with the Windows download, the skill and install steps.

## 1.9.0 (2026-11-21)

- Every drink now has its own purpose and work style. The AI announces the mode, shows it in the "dialed in" block, and works that way until you switch drinks.
- Modes: Red Bull Sprint, Monster Bug Hunt, Celsius Clean Up, Ryse Unblock, Ghost Distraction Purge, Bang Brainstorm, Reign Take Charge, C4 Heavy Burst (short all-out bursts), Alani Nu Polish, Prime Ship It, Rockstar Deep Focus, 3D Big Picture, Bucked Up Grind, Zoa Steady Reset, Coffee Plan, Tea Review, Mystery Can Wild Card.
- Modes live in one place, `purpose` in data/brands.json. The Claude Code skill, every copy-paste prompt, the download page and the browser button data (extension/data.js) all read it.

## 1.8.0 (2026-11-21)

- Fixed: typing `/secondwind` in Claude Code loaded an empty command, so Claude improvised instead of following Second Wind. The cause was a permissions line in the command file. Only the long name `/second-wind:secondwind` worked.
- The command is now a Claude Code skill (the current format). `/secondwind` works directly after install.
- The counter is saved with Claude's Read and Write tools only, so there are no permission pop-ups for a shell command.
- Install steps on the README and download page now include reloading plugins, the long-name fallback, and how to update an older install.

## 1.7.0 (2026-11-21)

- New browser button (a Chrome, Edge and Firefox extension in `extension/`). It puts a can button right above the chat box on ChatGPT, Claude, Gemini, Grok, Copilot, Perplexity, DeepSeek, Mistral, Meta AI, Poe and Google AI Studio.
- Click the can to open a picker with every brand and flavor can. Pick one (or make up a flavor, or hit Surprise me) and a drink message with the "dialed in" block goes into the chat box. No prompt setup needed on the AI's side.
- Optional "Send right away", a lifetime can counter, the button shows your last can, and "Hide here" for any site.
- Download page: new "Browser button" tab in Pick your AI with a one-click download and install steps. The zip lives at `docs/downloads/second-wind-extension.zip`.
- `tools/build.py` now also builds the extension and its zip.

## 1.6.0 (2026-11-21)

- New "Pick your AI" chooser on the download page. Tap Claude Code, ChatGPT, Codex, Grok, Gemini or Other AI to see only the steps for that one.
- One-click button copies the full prompt for each AI, so nobody has to dig through GitHub.
- The page remembers your pick, and links like #get-chatgpt open straight to that AI.
- Phone fixes: the step lists wrap cleanly and the hero cans no longer cause sideways scrolling.

## 1.5.0 (2026-11-21)

- Flavor audit: every brand's flavor list was checked against current lineups online (179 flavors now). Discontinued flavors are gone and new ones are in, each with its own can colors.
  - Red Bull: added Apple, Iced and Pink Editions; dropped Blueberry and Dragon Fruit.
  - Monster: added Ultra Peachy Keen, Ultra Strawberry Dreams, Ultra Blue Hawaiian; dropped Ultra Blue and Khaotic.
  - Celsius: added 9 current flavors (Mango Lemonade, Fuji Apple Pear, Dragon Fruit Lime, Astro, Oasis, Playa and Cosmic Vibe, and more).
  - Ryse: current Fuel lineup (Cream Soda, Frosted Lemonade, White Mystery Airheads, Root Beer Float, Firecracker Popsicle, Cotton Candy, Sour Punch Blue Raspberry).
  - Ghost: added Warheads Sour Green Apple, Sour Strips Rainbow, Sour Pink Lemonade, 7UP, A&W Root Beer; FaZe Pop is now 'Merica Pop.
  - Bang: current lineup incl. Delish Strawberry Kiss, Candy Apple Crisp, Wyldin' Watermelon, Lime Pop Drop, American Berry.
  - Reign: 17 current flavors incl. Sour Gummy Worm, Peach Fizz, Watermelon Sour Gummy; dropped Red Dragon.
  - C4: current Performance lineup (Jolly Rancher, Popsicle and more).
  - Alani Nu: added Dream Float, Watermelon Wave, Orange Kiss, Blue, Pink and Lime Slush, Strawberry Sunrise.
  - Prime: added Original, Cherry Limeade, Dripsicle; dropped Grape.
  - Rockstar, 3D, Bucked Up and Zoa updated to their current lineups.
- New download page: a hero with cans, a "How it works" section, search that jumps to the matching flavor, one-click copy for every command, and flavor-aware commands.
- README rewritten: cover image of every can, cleaner install steps, and a full menu table that is generated from the data.

## 1.4.2 (2026-11-21)

- Better lettering on every can. Text is now drawn from real display fonts and baked into the art, so it looks the same on every phone and computer.
- Redid Ryse again: bold RYSE logo, big slanted FUEL, slanted flavor ribbon.
- Redid Ghost again: big GHOST wordmark, large ghost logo, flavor in a white sticker.
- New lettering on Reign: sharp REIGN letters, a crown with gems, condensed flavor text.

## 1.3.0 (2026-11-21)

- Can audit against the real brands. Redid four cans that didn't look right:
  - Ryse: full flavor-colored can, big slanted FUEL lettering, logo at the top.
  - Ghost: flavor-colored can with the ghost badge, GHOST wordmark and big ENERGY lettering.
  - Reign: flavor-colored can (was black), crown on top, big REIGN lettering.
  - Bucked Up: flavor-colored can with a deer head and a black name band (was camo).

## 1.2.0 (2026-11-21)

- More realistic cans: shiny aluminum shading and highlights, curved can bodies, real tops with rims and pull tabs, tapered bottoms and a soft floor shadow.
- Every can now shows its real size (16 FL OZ, 12 FL OZ, 8.4 FL OZ or 11 FL OZ).
- Closer brand detail: torn claw marks on Monster, charging bulls on Red Bull.

## 1.1.0 (2026-11-21)

- New can art for every brand, styled after each real can: colors, layout and look.
- Real can sizes: big 16 oz cans for Monster, Bang, Ghost and friends; skinny 12 oz cans for Celsius, Alani Nu, Zoa, Prime and Tea; a small slim can for Red Bull; a short cold brew can for Coffee.
- Real flavor lineups for every brand (142 flavors in all).
- Every flavor has its own can in that flavor's colors (docs/cans/<brand>/<flavor>.svg).
- Download page: tap the colored dots under a can to see each flavor.
- Can art now lives in tools/cans.py, one function per brand, so any can is easy to swap.

## 1.0.0 (2026-11-21)

- First release.
- Claude Code plugin with `/secondwind`, `/secondwind <brand> <flavor>`, `/secondwind menu` and `/secondwind stats`.
- 16 brands plus a Mystery Can for anything made up. Fun surprised reaction for unknown flavors.
- Lifetime drink counter with milestone celebrations.
- "Dialed in" focus block after every drink: goal, done, left, dropping, next step.
- Original SVG can art for every brand.
- Prompts for ChatGPT, Codex (AGENTS.md), Grok, Gemini and any other AI.
- Download page at docs/index.html.
