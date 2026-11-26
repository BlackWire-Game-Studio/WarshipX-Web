"""Build Naim's pages and pictures.

Usage: python tools/make_naim_pages.py <path to the screenshots folder>

The screenshots folder holds the PNGs named in PROJECTS (taken in the running game). Writes the pictures to naim-img/
(1600 px wide JPEGs) and Naim's templates into index.html between the NAIM:START and NAIM:END markers. Uses Pillow when
it is installed, otherwise Windows' own imaging (PowerShell). To add work, add an entry to PROJECTS; /naim/<slug> pages
are routed by assets/app.js without a new route.
"""
import hashlib
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "naim-img"
WIDTH, QUALITY = 1600, 84

PROJECTS = [
    {
        "slug": "main-menu", "title": "Main Menu & Captain", "tag": "Front end",
        # the cover (the cards and the page's header): Davy, the moon and the sea, cut from the menu without its words
        "cover": ("MainMenu/01_main_menu.png", (840, 0, 1080, 608)),
        "card": "The game's front end: a pirate deck under the moon behind the menu, your captain's look, the ships, settings and credits.",
        "lead": "The first thing a player sees: Davy on a ship's deck at night, with the menu to set sail, name the captain and change his look, see every ship that is built, and set graphics, sound and controls.",
        "note": "In the running game",
        "groups": [
            {"name": "The menu", "sub": "A night scene on the deck: the moon, clouds and the sea to the horizon", "pics": [
                ("MainMenu/01_main_menu.png", "main-menu", "The main menu"),
                ("MainMenu/02_play_solo.png", "set-sail", "Set sail: alone, host, join or the server list"),
                ("MainMenu/46_loading_screen.png", "loading", "The loading screen"),
                ("MainMenu/44_credits.png", "credits", "Credits"),
            ]},
            {"name": "Your captain", "sub": "Davy's look: role, clothing, headwear, colours, hair, eyes and skin, saved on this PC", "pics": [
                ("MainMenu/08_character_menu.png", "captain", "Your captain: name and look"),
                ("CharacterCustomization/10_default_pirate.png", "pirate", "Role: the pirate"),
                ("CharacterCustomization/11_role_civilian.png", "civilian", "Role: civilian"),
                ("CharacterCustomization/12_role_royal_navy.png", "royal-navy", "Role: Royal Navy"),
                ("CharacterCustomization/13_role_outlaw.png", "outlaw", "Role: outlaw"),
                ("CharacterCustomization/14_clothing_tide_duelist.png", "tide-duelist", "Clothing: the Tide Duelist"),
                ("CharacterCustomization/15_tide_duelist_back.png", "tide-duelist-back", "The Tide Duelist from behind"),
                ("CharacterCustomization/16_headwear_headband_face.png", "headband", "Headwear: the headband, close up"),
                ("CharacterCustomization/17_headwear_bare_head.png", "bare-head", "Headwear: bare head"),
                ("CharacterCustomization/19_colours_crimson.png", "crimson", "Clothing colours: crimson and black"),
                ("CharacterCustomization/20_hair_copper_face.png", "copper-hair", "Hair colour: copper"),
                ("CharacterCustomization/21_eyes_ocean_blue.png", "ocean-blue-eyes", "Eye colour: ocean blue"),
                ("CharacterCustomization/22_skin_bronzed.png", "bronzed", "Skin tone: bronzed"),
                ("CharacterCustomization/23_rotated_drag.png", "turned", "Turned round by dragging"),
                ("CharacterCustomization/25_saved.png", "saved", "The look saved"),
            ]},
            {"name": "Ships", "sub": "Every ship that is built, in 3D, at anchor in a harbour at night", "pics": [
                ("Ships/harbour/01_raft.png", "raft", "The raft"),
                ("Ships/harbour/02_dugout.png", "dugout", "The dugout canoe"),
                ("Ships/harbour/03_shallop.png", "shallop", "The shallop: a 12 m armed trading sloop, four guns"),
                ("Ships/harbour/04_sloop.png", "sloop", "The Jamaica sloop: 20 m, eight guns"),
                ("Ships/harbour/05_brigantine.png", "brigantine", "The brigantine: 25 m, two masts, twelve guns"),
            ]},
            {"name": "Settings", "sub": "Graphics, audio, gameplay and controls", "pics": [
                ("Settings/33_settings_graphics.png", "graphics", "Graphics"),
                ("Settings/34_settings_audio.png", "audio", "Audio"),
                ("Settings/35_settings_gameplay.png", "gameplay", "Gameplay"),
                ("Settings/37_settings_controls.png", "controls", "Controls"),
            ]},
        ],
    },
    {
        "slug": "lobby-island", "title": "Lobby Island", "tag": "Starting harbour",
        # the cover: the island from the air, cut clear of the purse chip, the chart and the weapon card
        "cover": ("Lobby/jd_sand/s01_island_from_the_south_east.png", (330, 90, 1360, 765)),
        "card": "The safe harbour every captain starts in: an inn with trade, dice and a looking glass, a barred storehouse, and a free raft at the jetty.",
        "lead": "Where every captain starts: a small palm island on the open world's own beach sand, with one inn, The Drowned Galleon, where you trade, throw dice and change your clothes, a storehouse that stays barred, and a jetty where a bell calls a free starter raft to sail out into the open world.",
        "note": "In the running game",
        "groups": [
            {"name": "The island", "sub": "Palms, white sand and a calm lagoon", "pics": [
                ("Lobby/jd_sand/s01_island_from_the_south_east.png", "island", "The island from the south-east"),
                ("Lobby/jd_sand/s02_yard_and_inn.png", "yard", "The yard and the inn, The Drowned Galleon, where every captain starts"),
                ("Lobby/jd_sand/s10_beach_from_the_water.png", "beach-from-the-water", "The beach from the water"),
                ("Lobby/jd_sand/s09_beach_along_the_shore.png", "beach", "The beach along the shore"),
                ("Lobby/jd_sand/s12_footprints_in_the_sand.png", "footprints", "Footprints in the sand"),
                ("Lobby/final/i5_harbour_flag.png", "harbour-flag", "The harbour flag"),
                ("Lobby/final/f1_jetty.png", "jetty", "The jetty"),
            ]},
            {"name": "The sand", "sub": "The open world's beach sand: dry wind ripples, wet sand at the water, shells and seaweed at the tide line", "pics": [
                ("Lobby/jd_sand/s04_dry_sand_from_1_5_m.png", "dry-sand", "Dry sand and its wind ripples, from 1.5 m"),
                ("Lobby/jd_sand/s05_tide_line_from_2_m.png", "tide-line", "The tide line: shells and seaweed, from 2 m"),
                ("Lobby/jd_sand/s08_waters_edge.png", "waters-edge", "Wet sand at the water's edge"),
            ]},
            {"name": "The inn", "sub": "The Drowned Galleon: its arcade, its hall and the innkeeper's stores", "pics": [
                ("Lobby/final/b2_inn_front.png", "inn-front", "The inn's arcade and its name board"),
                ("Lobby/final/b6_arcade.png", "arcade", "Under the arcade: stone paving and lanterns"),
                ("Lobby/jd_sand/s14_hall_from_the_door.png", "hall-from-the-door", "The hall from the door"),
                ("Lobby/jd_sand/s17_walked_into_the_hall.png", "into-the-hall", "Walking into the hall"),
                ("Lobby/final/c6_hall_from_the_west_end.png", "hall", "The hall from its west end"),
                ("Lobby/final/c2_hall_to_the_counter.png", "counter", "The innkeeper's counter and stores"),
                ("Lobby/final/c4_dice_table_close.png", "dice-table", "The dice table"),
            ]},
            {"name": "What the inn offers", "sub": "Trade, dice, the looking glass and the harbour's notices", "pics": [
                ("Lobby/final/t12_shop_after_buying.png", "trade", "Trading at the counter"),
                ("Lobby/final/t24_hazard_thrown.png", "hazard", "Hazard at the dice table"),
                ("Lobby/final/t31_glass_open.png", "looking-glass", "The looking glass: change your clothes"),
                ("Lobby/final/t41_notice_open.png", "notices", "The harbour's notice board"),
            ]},
            {"name": "Your captain in the light", "sub": "A soft fill on your own captain: never a black shape against the bright sand or in the hall", "pics": [
                ("Lobby/character_fill/f04_sunlit_fill_on.png", "captain-sunlit", "In full sun before the inn"),
                ("Lobby/character_fill/f02_backlit_on_sand_fill_on.png", "captain-backlit", "Against the sun on the sand"),
                ("Lobby/character_fill/f06_hall_fill_on.png", "captain-hall", "In the lantern-lit hall"),
            ]},
            {"name": "The King's Storehouse", "sub": "The island's other building, barred from the inside", "pics": [
                ("Lobby/final/e3_warehouse_board.png", "storehouse", "The King's Storehouse, barred"),
                ("Lobby/final/t51_storehouse_answer.png", "storehouse-door", "Barred from the inside: nobody answers"),
            ]},
            {"name": "Setting sail", "sub": "The free starter raft, out past the harbour mouth to the open world", "pics": [
                ("Lobby/final/t62_aboard.png", "aboard", "Aboard the starter raft at the jetty"),
                ("Lobby/final/v01_leaving_the_harbour.png", "leaving", "Leaving the harbour"),
                ("Lobby/final/v03_arrived_in_the_open_world.png", "open-world", "Out to sea: arriving in the open world"),
            ]},
        ],
    },
    {
        "slug": "captains-ledger", "title": "The Captain's Ledger", "tag": "Economy & clans",
        "cover": ("Ledger/web/s02_dugout_refitted.png", (100, 60, 1720, 968)),
        "card": "One book for a captain's affairs ashore: boats, the Crown's navy, banking, trading face to face, the smugglers, the harbour roll from Castaway to Pirate King, and your company.",
        "lead": "Every harbour place keeps a page of the captain's ledger, a 1500s account book with silk ribbons, wax seals and hand-drawn capitals; press L to open it anywhere.",
        "note": "In the running game",
        "groups": [
            {"name": "The ledger's pages", "sub": "Boats, the navy, the bank, trading, the smugglers and the harbour roll", "pics": [
                ("Ledger/web/l00_ledger_anywhere_harbour_roll.png", "harbour-roll", "Opened anywhere with L: the harbour roll"),
                ("Ledger/web/s02_dugout_refitted.png", "slipway", "Carrow's Slipway: buy, refit and sell boats"),
                ("Ledger/web/s04_longboat_sold_back.png", "sold-back", "A boat sold back to the shipwright"),
                ("Ledger/web/s03_dugout_afloat_at_the_jetty.png", "afloat", "The Kestrel put in the water at the jetty"),
                ("Ledger/web/a02_enlisted_and_paid.png", "admiralty", "The Admiralty: the navy's ranks and wages"),
                ("Ledger/web/n00_clap_in_irons_prompt.png", "clap-in-irons", "A wanted captain clapped in irons"),
                ("Ledger/web/n02_bribe_offered.png", "bribe-offered", "The arrest, as the officer sees it: a purse offered"),
                ("Ledger/web/p01_purse_offered.png", "bribe-paid", "Held by the navy: a bribe paid from the account"),
                ("Ledger/web/b01_counting_house_open.png", "bank", "Vanderhaegen and Sons, the bank"),
                ("Ledger/web/b03_letter_of_credit_right.png", "bill-of-exchange", "A bill of exchange to another captain"),
                ("Ledger/web/x01_trade_sealed.png", "trade-sealed", "Trading face to face: both offers sealed"),
                ("Ledger/web/x02_trade_done.png", "trade-done", "The trade shaken on"),
                ("Ledger/web/k02_black_market_wanted.png", "smugglers", "The Shuttered Lantern: the smugglers"),
                ("Ledger/web/r01_pirate_king.png", "pirate-king", "The harbour roll: Castaway to Pirate King"),
            ]},
            {"name": "Your company (clan)", "sub": "Founding a company, its articles, treasury, wars and chest", "pics": [
                ("Ledger/web/c00_company_none.png", "company", "Founding a company"),
                ("Ledger/web/c02_articles_and_ranks_right.png", "articles", "The articles: names and ranks"),
                ("Ledger/web/c03_treasury_and_share_right.png", "treasury", "The treasury and the company's share"),
                ("Ledger/web/c04_at_war_right.png", "war", "Letters of war"),
                ("Ledger/web/c06_chest_right.png", "company-chest-page", "The company chest"),
            ]},
            {"name": "Where the ledger is kept", "sub": "The places in the harbour that keep a page of it", "pics": [
                ("Ledger/web/w1_shipwright_yard.png", "shipwright-yard", "The shipwright's yard"),
                ("Ledger/web/w2_admiralty_desk.png", "admiralty-desk", "The Admiralty's desk under the Crown's banners"),
                ("Ledger/web/w3_black_market.png", "smugglers-lean-to", "The smugglers' lean-to"),
                ("Ledger/web/w4_counting_house.png", "bank-table", "The bank's table in the inn"),
                ("Ledger/web/w5_company_chest.png", "company-chest", "The company chest"),
            ]},
        ],
    },
]

FOOTER = '<footer class="mx-auto w-full max-w-5xl px-4 sm:px-6 pb-10 text-xs text-sea-500">WarshipX &middot; BlackWire Game Studio</footer>'
sizes = {}


def e(s):
    return html.escape(s, quote=True)


def jpeg_size(path):
    """Width and height from a JPEG's frame header."""
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + length
    raise ValueError(f"no frame header in {path}")


def convert(jobs):
    """jobs: (source PNG, target JPEG, crop box (x, y, w, h) or None). Each picture at most WIDTH wide."""
    try:
        from PIL import Image
    except ImportError:
        Image = None
    if Image:
        for src, dst, crop in jobs:
            im = Image.open(src).convert("RGB")
            if crop:
                x, y, w, h = crop
                im = im.crop((x, y, x + w, y + h))
            if im.width > WIDTH:
                im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
            im.save(dst, quality=QUALITY, optimize=True, progressive=True)
        return
    if sys.platform != "win32":
        sys.exit("needs Pillow (pip install Pillow)")
    # Windows' own imaging, one PowerShell for every picture
    lines = ["Add-Type -AssemblyName System.Drawing",
             "$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }",
             "$params = New-Object System.Drawing.Imaging.EncoderParameters 1",
             f"$params.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), ([long]{QUALITY})",
             "function Save-Jpeg($src, $dst, $cx, $cy, $cw, $ch) {",
             "  $img = [System.Drawing.Image]::FromFile($src)",
             "  if ($cw -le 0) { $cx = 0; $cy = 0; $cw = $img.Width; $ch = $img.Height }",
             f"  $w = [Math]::Min({WIDTH}, $cw); $h = [int][Math]::Round($ch * $w / $cw)",
             "  $bmp = New-Object System.Drawing.Bitmap $w, $h",
             "  $g = [System.Drawing.Graphics]::FromImage($bmp)",
             "  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic",
             "  $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality",
             "  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality",
             "  $attr = New-Object System.Drawing.Imaging.ImageAttributes",
             "  $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)",
             "  $g.DrawImage($img, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), $cx, $cy, $cw, $ch, [System.Drawing.GraphicsUnit]::Pixel, $attr)",
             "  $bmp.Save($dst, $codec, $params)",
             "  $g.Dispose(); $bmp.Dispose(); $img.Dispose()",
             "}"]
    for src, dst, crop in jobs:
        x, y, w, h = crop or (0, 0, 0, 0)
        lines.append("Save-Jpeg '%s' '%s' %d %d %d %d" % (str(src).replace("'", "''"), str(dst).replace("'", "''"), x, y, w, h))
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "\n".join(lines)], check=True)


def url(p, pic):
    return f"/naim-img/{p['slug']}/{pic}.jpg"


def shot(p, pic, cap):
    w, h = sizes[(p["slug"], pic)]
    u = url(p, pic)
    # a picture that is not 16:9 (a crop to one page of the ledger) is shown whole in its frame, not cut to fill it
    fit = "object-cover" if abs(w / h - 16 / 9) < 0.03 else "object-contain"
    return (
        f'<a href="{u}" class="shot group relative block overflow-hidden rounded-xl border border-white/10 bg-ink-900 aspect-[16/9]">'
        f'<img src="{u}" alt="{e(p["title"] + ": " + cap)}" loading="lazy" width="{w}" height="{h}" class="absolute inset-0 h-full w-full {fit}">'
        '<span class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 to-transparent px-3 pb-2 pt-8 text-xs font-medium text-white sm:text-sm">'
        f"{e(cap)}</span></a>"
    )


def index_page():
    cards = []
    for p in PROJECTS:
        w, h = sizes[(p["slug"], "cover")]
        n = sum(len(g["pics"]) for g in p["groups"])
        cards.append(f'''          <li>
            <a href="/naim/{p["slug"]}" class="person-card group flex h-full flex-col overflow-hidden rounded-3xl">
              <div class="relative aspect-[16/9] overflow-hidden bg-ink-900">
                <img src="{url(p, "cover")}" alt="" width="{w}" height="{h}" class="h-full w-full object-cover transition duration-500 group-hover:scale-105">
                <div class="absolute inset-0 bg-gradient-to-t from-ink-950/70 to-transparent"></div>
                <span class="absolute left-4 top-4 inline-flex items-center gap-2 rounded-full border border-white/10 bg-ink-950/60 px-3 py-1 text-xs font-medium text-sea-100 backdrop-blur"><span class="h-1.5 w-1.5 rounded-full bg-gold-400"></span>{e(p["tag"])}</span>
              </div>
              <div class="flex flex-1 flex-col p-6 sm:p-7">
                <h2 class="font-display text-2xl sm:text-3xl font-bold text-sea-100">{e(p["title"])}</h2>
                <p class="mt-2 text-sea-300">{e(p["card"])}</p>
                <span class="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-gold-300">{n} pictures <span aria-hidden="true" class="transition-transform group-hover:translate-x-1">&rarr;</span></span>
              </div>
            </a>
          </li>''')
    return f'''  <template id="view-naim" data-title="Naim's Work">
    <div class="glow pointer-events-none fixed inset-0 -z-10"></div>
    <div class="flex min-h-screen flex-col">
      <header class="mx-auto w-full max-w-5xl px-4 sm:px-6 pt-6 sm:pt-10">
        <a href="/" class="pill-link">&larr; All work</a>
        <h1 class="mt-6 font-display text-4xl sm:text-6xl font-extrabold tracking-tight text-sea-100">Naim's work</h1>
        <p class="mt-3 max-w-xl text-base sm:text-lg text-sea-300">Projects Naim is building for WarshipX.</p>
      </header>
      <main class="mx-auto w-full max-w-5xl flex-1 px-4 sm:px-6 py-10 sm:py-14">
        <ul class="grid gap-5 sm:gap-6 md:grid-cols-2" role="list">
{chr(10).join(cards)}
        </ul>
      </main>
      {FOOTER}
    </div>
  </template>'''


def project_page(p):
    sections = []
    for g in p["groups"]:
        sub = f'<p class="mt-1 text-sm text-sea-400">{e(g["sub"])}</p>' if g.get("sub") else ""
        grid = '<div class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">' + "\n".join(shot(p, s, c) for _, s, c in g["pics"]) + "</div>"
        sections.append(f'''      <section class="mt-10 first:mt-0">
        <h2 class="font-display text-2xl font-bold text-white sm:text-3xl">{e(g["name"])}</h2>
        {sub}
        {grid}
      </section>''')
    return f'''  <template id="view-naim-{p["slug"]}" data-title="{e(p["title"])} - Naim's Work">
    <header class="relative isolate overflow-hidden">
      <img src="{url(p, "cover")}" alt="" class="absolute inset-0 -z-20 h-full w-full object-cover opacity-40">
      <div class="absolute inset-0 -z-10 bg-gradient-to-b from-ink-950/50 via-ink-950/70 to-ink-950"></div>
      <div class="mx-auto max-w-5xl px-4 sm:px-6 pt-6 pb-10 sm:pt-10 sm:pb-14">
        <a href="/naim" class="pill-link">&larr; Naim's work</a>
        <h1 class="mt-6 font-display text-5xl font-extrabold tracking-tight text-white sm:text-7xl">{e(p["title"])}</h1>
        <p class="mt-3 max-w-2xl text-base text-sea-200 sm:text-lg">{e(p["lead"])}</p>
        <p class="mt-3 text-sm text-sea-300">{e(p["note"])}. Tap a picture to open it full size.</p>
      </div>
    </header>
    <main class="mx-auto w-full max-w-5xl px-4 sm:px-6 pb-14">
{chr(10).join(sections)}
    </main>
    {FOOTER}
  </template>'''


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    shots = Path(sys.argv[1])
    jobs = []
    for p in PROJECTS:
        for g in p["groups"]:
            for src, name, _ in g["pics"]:
                if not (shots / src).is_file():
                    sys.exit(f"missing: {shots / src}")
                jobs.append((shots / src, OUT / p["slug"] / f"{name}.jpg", None))
        src, box = p["cover"]
        if not (shots / src).is_file():
            sys.exit(f"missing: {shots / src}")
        jobs.append((shots / src, OUT / p["slug"] / "cover.jpg", box))
    if OUT.exists():
        shutil.rmtree(OUT)    # only Naim's own folder
    for p in PROJECTS:
        (OUT / p["slug"]).mkdir(parents=True)
    convert(jobs)
    for p in PROJECTS:
        for g in p["groups"]:
            for _, name, _ in g["pics"]:
                sizes[(p["slug"], name)] = jpeg_size(OUT / p["slug"] / f"{name}.jpg")
        sizes[(p["slug"], "cover")] = jpeg_size(OUT / p["slug"] / "cover.jpg")
    f = SITE / "index.html"
    shell = f.read_text(encoding="utf-8")
    start, end = "<!-- NAIM:START -->", "<!-- NAIM:END -->"
    if shell.count(start) != 1 or shell.count(end) != 1:
        sys.exit("index.html needs exactly one NAIM:START and one NAIM:END marker")
    head, rest = shell.split(start)
    tail = rest.split(end)[1]
    body = "\n\n".join([index_page()] + [project_page(p) for p in PROJECTS])
    page = head + start + "\n" + body + "\n  " + end + tail
    # browsers keep the scripts for an hour: a new version number makes them fetch the one that belongs to this page
    for a in ("app.js", "theme.js", "site.css"):
        text = (SITE / "assets" / a).read_text(encoding="utf-8")
        v = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
        page, k = re.subn(rf'"/assets/{re.escape(a)}(?:\?v=[0-9a-f]+)?"', f'"/assets/{a}?v={v}"', page)
        if k != 1:
            sys.exit(f"index.html should load /assets/{a} once, found {k}")
    f.write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(jobs)} pictures, {len(PROJECTS)} projects")


if __name__ == "__main__":
    main()
