# Changelog

## 💾 Automatic character backups

- Your character only lives in the game's folder, where one bad game update can wipe it.
  Grindstone now copies the save (players, playerstats, eco, serverstore) to a
  `character_backups` folder next to it when the panel starts and every 2 hours while it runs
- Keeps the last 20 plus one a day for 30 days. Copies stay on your PC and are never uploaded
- If the save suddenly holds far less XP than the last backup (a reset or wiped character), it
  says so and keeps that earlier backup for good
- **Tools tab › Character backups**: see the backups with their total level, **Back up now**, and
  **Restore** (only with the game closed; the save that's there is backed up first)

## 🔑 Auto login waits for a server that's still starting

- When the game is still connecting to its singleplayer server (it can take a minute or two after
  the game opens), auto login now waits for it - up to 2.5 minutes - instead of calling it a
  failed login after 30 seconds and then getting stuck on "not at an idle login screen"
- A server that never answers isn't counted towards the "3 failed logins" pause (nothing is wrong
  with the account): it keeps trying and says plainly that the game can't reach its server, and
  what to do

## 📊 Recent progress card, smarter Autopilot bench, leaner backpack

- **Recent progress** card on the panel (12 h / 24 h / 7 days) and on the phone page: time
  running, XP and levels gained per skill, and what went wrong - the same problem counted once
  ("2x agility: died...") instead of a log to read through
- **Autopilot benches a failing skill longer each time**: 1 h, then 3 h, 6 h and 12 h while it
  keeps failing (it used to come back every hour forever); one good run clears it. The log says
  how long, and the card shows which skills are resting
- **Leaner backpack between tasks**: with spawning on, leftover food and the bows, arrows,
  scimitars and armour the bot spawns itself are dropped when the next task doesn't use them (a
  mining load was 22 ore instead of 27). Coins and anything it doesn't know by name always stay
- The "Keeping N tool(s)/item(s)" line now names them

## 🧭 "Most suitable for my level" is the default

- Woodcutting, Fishing, Mining, Combat, Ranged and Thieving now pick what suits your level out of
  the box: Start goes to the training spot for your level and moves up as you level. Untick the
  "best for my level" box on the Settings tab to choose by hand
- New **Best monsters for my level** box for Combat and Ranged; Thieving picks who to pickpocket
  the same way (a single Thieving run used to stay on men and women forever)
- Settings saved before this update are switched over once (it says so in the log); what you
  untick afterwards stays unticked
- Firemaking's "better logs" hint no longer shows when logs are spawned (those are already the
  best your level can light)

## 🎯 "Better for your level" hints

- When a hand-picked choice trains slower than the best one for your level (copper at Mining 58,
  oaks at Woodcutting 65, harpoon at Fishing 96, chickens at Combat 50, men at Thieving 45, oak
  logs at Firemaking 62...), it says so in *Good to know* before Start and once in the log when
  the run starts - with what's better and the box to tick. Never stops a run
- **Mining picks by XP an hour now**, from the server's own formula: a new ore is slow right after
  you unlock it, so it's copper/tin until 29, then iron (about 1.7x copper's XP at 58), then coal
  from 81. "Best ore for my Mining level" used to jump to coal at 30 and mithril at 55, both
  slower than iron

## 🔧 Autopilot fixes (summoning, hunter, agility, ranged)

- **Summoning**: the bot can now scroll the pouch list to reach pouches below the part you can
  see (Bronze minotaur and up). Restart the game from the Grindstone icon once to update the add-on
- **Hunter**: spare snares and bones are dropped before a check has no room ("You don't have
  enough inventory space" used to end the run), and a tile that won't take a trap no longer
  stops it
- **Agility**: the Gnome course until Agility 71. Barbarian Outpost lets you in at 35, but its
  log, rope and ledge only stop failing at 71, and the ledge falls hurt (it was dying)
- **Ranged**: arrows are topped up after each kill when under 300, instead of running out
  mid-fight and stopping

## ✨ A livelier panel

- Buttons lift and glow softly on hover and press in when clicked
- **Start shows a spinner** and what it's doing ("Starting...", "Teleporting...") until the bot is
  running, then a green pop; if it can't start, the button shakes and says why
- A pulsing light on the "running" badge, counts that flash green as they go up, XP bars that
  fill smoothly, a sliding underline on the tabs and a fade-in when you switch
- A soft shimmer instead of a black box while the bot view connects
- Small pop-up messages for Started / Paused / Stopped / Saved and errors
- The phone page gets the same (press effects, spinners, pop-ups, shimmer)
- All of it switches off if your PC or phone is set to reduce motion

## ⚡ Faster dropping

- Full backpacks are dropped with **shift-click** when the game makes "Drop" the left-click
  option while Shift is held - checked from the game's own menu before every click, so it never
  clicks the wrong thing. Clients without it keep using the right-click menu. About twice as
  fast for karambwan, sharks and every other drop-the-load task

## 🎣 Monkfish and karambwan

- **Karambwan fishing** (Fishing 65, Karamja): the fastest Fishing XP - about 3.5x sharks at
  high levels - and it cooks at Cooking 30 for 190 XP each. The vessel and karambwanji bait are
  spawned
- **Monkfish** (Fishing 62, Piscatoris): about twice the XP of sharks
- Karambwanji bait doesn't stack on this server: each load fills the free slots with bait, every
  catch turns one into a karambwan, and the full backpack is dropped (or cooked) when it runs out
- Not cooking the catch: the axe and tinderbox (only for fire logs) are dropped to free room
- Both are on the fishing route (the "by level" switch and Autopilot use them), and you can pick
  them on the Settings tab: Start teleports to their ★ place

## <img src="lumberjack/assets/phone.svg" height="26" alt=""> Grindstone on your phone

The big one: **check on your bot from anywhere**. Set it up in 5 minutes with
[docs/PHONE.md](docs/PHONE.md).

- **Watch the game live** on your phone - Data saver, Normal or Smooth, with the data it uses
  shown as you watch. It stops by itself when you lock the phone
- **Start, Pause and Stop** from the phone (Stop asks first - no ending a run by a pocket tap)
- **A phone layout** with what the bot is doing, totals, per-hour rates, XP and levels gained,
  and the activity log. Phones get it automatically; *Full panel* is one tap away
- **Notifications** through the free ntfy app: the bot stopping by itself, problems that need
  you (a frozen game, a step given up, auto login paused, a minimized window), level-ups, and an
  optional progress summary every 1-8 hours. Only status text is sent - never your login
- **Private by design**: reached through Tailscale, so only your own devices can see it - nothing
  is opened to the internet
- The live log now works over https (Tailscale's address) too

### Also new

- **Minimize the game and the bot keeps going.** A minimized game stops drawing, which used to
  pause the bot; now, while a bot runs, Grindstone keeps the window up off-screen instead. Click
  it on the taskbar to bring it back; when the run ends it's minimized again
- The game's own picture is used even when the game client's picture is bigger than the game
  (e.g. 1024x768): how the 765x503 game sits in it is learned while the window is on screen and
  remembered. That's what lets a minimized or covered game keep going
- While waiting for a minimized game, the log says why the game's own picture can't be used
- No more black patches in the bot's view: the game's add-on copies each picture just after the
  game finishes drawing it (restart the game once to get it), and a half-drawn picture is read again
- A minimized game during a bank trip or travel between tasks is waited for instead of ending the run
- No more `ConnectionResetError [WinError 10054]` tracebacks in the console when a browser tab
  or phone drops its connection, and the panel no longer shows log lines twice after reconnecting

- All the menus in one spot: the task picker is now the **Task** tab, next to Settings, Plan,
  Places and Tools - right under Start / Pause / Stop, which show the chosen task (*Change* jumps
  to the Task tab). In a narrow window the controls and menus come first, above the bot's view
- The Controls checklist folds away: *Will sort itself out* and *Good to know* are closed until
  you click them (the panel remembers), so the task settings below are in reach without
  scrolling. Anything that stops you starting is always shown

### Fixes

- Logged out: pressing Start (or a plan/Autopilot step) makes auto login try straight away - also
  after a pause from failed logins - and the bot waits until it's in the game before starting.
  When auto login can't log in (off, no password saved, paused, or the login screen isn't ready),
  the log says why, and the phone gets a notification

- Fish+cook: a fenced-off tree is skipped, and when no tree can be chopped the fire's logs are
  spawned instead (no more "Cooked 0 of 22"). Where that happened, the next loads spawn their
  logs straight away instead of walking at the fence again
- Fish+cook: fish dropped to make room for logs no longer count as cooked ("Cooked 22 of 22
  (2 raw dropped to make room for logs)")
- Losing the game while travelling waits for it instead of ending the run

## More skills, longer routes

- New skills: Herblore, Runecrafting, Agility, Hunter, Slayer and Farming - Autopilot trains them too
- Tools › Skill check: every skill for 2 minutes, then a report of what earned XP
- Reads the game's chat: problems ("You need a Mining level of 15...") show in the log, and a run
  that keeps getting the same refusal stops with it instead of spamming
- Autopilot runs until you press Stop (only Controls' *Stop after* limits it); the panel says why
  a plan or Autopilot as a whole ended
- Longer routes: combat to hill giants, ice warriors, ankou and fire giants; thieving paladins
  and heroes; maples and yews; the Mining guild; harpoon fishing (swordfish, then sharks)
- ★ places are placed on real spawn clusters from the server's data, and a run that finds
  nothing at a ★ place checks it in the game and moves it to its targets
- Fresh accounts: food is topped up before fighting and the starter kit is dropped for room
- Steadier game: the add-on no longer reads the game's caches from outside its own thread
  (the cause of freeze-then-crash in combat); auto login clicks "Click here to play"

## First public release

- 13 skills: woodcutting, fishing (+ cooking), mining, combat, ranged, magic, thieving,
  firemaking, cooking, prayer, fletching, crafting, smithing
- Plans with training routes, lowest-level-first, time limits, resume and self-update
- Built-in ★ training places with an in-game check that corrects them
- Recovery from crashes, stalls, deaths and random events; game restart after a crash
- Reads the game's own data and interfaces through an in-client add-on
- Automatic updates on start-up and an Update button in the panel
