# URLRider

**A Line Rider clone with a neural network trainer that plays in your URL bar.**

As it improves (and as you edit the track) the game rewrites the URL in the address bar, so you can copy the trained weights and your custom course straight from the link. 

<p align="center">
  <img src="assets/qr_urlrider_evo_v32L.png" alt="URLRider Evo QR Code (Version 32-L)" width="340" />
</p>

![URLRider Evo running in Chrome](assets/evo_final_evolved.png)

---

## Play It

1. **Copy the full URL** from `dist/urlrider_evo.txt` (or scan `assets/qr_urlrider_evo_v32L.png` / `assets/qr_urlrider_evo_v37M.png` and copy the decoded link):
   ```bash
   # Linux (X11)
   xclip -selection clipboard < dist/urlrider_evo.txt
   # macOS
   pbcopy < dist/urlrider_evo.txt
   ```
2. **Paste it into your browser's address bar** and press Enter.
3. Watch **40 neural-network riders** evolve live, draw your own ramps/tunnels, and **copy the updated address-bar URL** at any time to save or share your trained AI and custom track.

*(Browsers block webpages from navigating directly to `data:` URLs for security, so paste the link into the address bar or save it as a bookmark.)*

---

## Controls

| Input | Action |
|---|---|
| **Left-drag / Touch** | Draw new track segments |
| **Right-click / Right-drag** | Erase nearby track segments |
| **Middle-drag** | Pan camera (great while paused) |
| **Mouse wheel** | Zoom in / out (`0.4×` - `2.0×`) |
| **`Z`** | Undo last drawn segment |
| **`F`** | Toggle **1× / 6×** fast-forward training speed |
| **`N`** | Skip to next generation immediately |
| **`R`** | Reset neural weights to Gen 1 (keeps your drawn track) |
| **`C`** | Clear track back to default obstacle course and reset |
| **`Space`** | Pause / resume |

Top-left HUD displays `Generation, Best Distance, Alive Riders, Speed`. Top-right visualizes the leading rider's live `4 -> 2` neural network.

---

## How It Works

### Live Self-Updating URL (`#hash`)
Every time a generation finishes-or when you draw, erase, or undo a track segment-the game rewrites its own URL fragment via `history.replaceState` (with a `location.hash` fallback):

```text
#<gen>,<best>,<w0>,<w1>,...,<w9>[,<x0>,<y0>,<dx0>,<dy0>,...]
```

* On the default track, the live checkpoint adds only ~40 characters to the URL (generation, best score, and all 10 quantized champion weights).
* As soon as you edit the track, your custom segments are automatically appended to the `#hash`.
* Pasting that updated URL into a new tab restores your exact generation, score, custom track, and trained champion (seeding 39 mutated offspring around it so training resumes immediately).

### 40-Agent Neuroevolution Swarm
* **Population:** 40 independent riders per generation, each driven by a **4 -> 2 neural network** (10 trainable weights: 4 inputs × 2 outputs + 2 biases; 400 active weights total).
* **Sensors & Actions:** Reads `[vx, vy, lip_sensor, ceiling_sensor]` (two lookahead probes shown on the gold leader) and outputs `[drive, jump]`.
* **Evolution:** Top 4 elites survive unchanged; the other 36 are mutated offspring from the top 8. Passive, always-right, and spam-jump baselines all fail at Gap 1 (`~370-450 px`), while the evolving swarm clears all 3 gaps and both low tunnels (`2,100+ px`) within 3-6 generations.
* **Smooth Engine:** Vsync-locked `requestAnimationFrame` with a 16 ms fixed-timestep accumulator, zero-GC physics loops, one-sided collision projection (`k < 0`), rounded track caps, damped forward-lookahead camera, and a parabolic trail.

### Mixed-Mode QR Compression (`Zopfli + BigInt Numeric Mode`)
Standard `data:` QR codes put Base64 in QR Byte mode (**10.67 bits/byte**, +33.3% overhead). `build_evo.py` and `qr_opt.py` use ISO/IEC 18004 mixed-mode segmentation instead:
1. **`DATA:TEXT/HTML`** in **QR Alphanumeric mode** (`5.5 bits/char`).
2. **Zopfli `deflate-raw`** payload stored as a single decimal **`BigInt`** in **QR Numeric mode** (`10 bits` per `3 digits` = **`8.027 bits/byte`**, just **0.34% overhead** over raw binary).
3. Compact universal `DecompressionStream('deflate-raw')` loader in **QR Byte mode**.

---

## Included Variants

| File | Description | URL Length | Zopfli Payload | QR Size (ECC-L) |
|---|---|---:|---:|---|
| `dist/urlrider_evo.txt` | **40-AI neuroevolution + QoL + self-updating URL** | 4,393 chars | 1,745 B | **V32-L (145×145)** |
| `dist/urlriderlite_qr_v18.txt` | Minimal single-rider (Zopfli `BigInt` Numeric QR) | 1,441 chars | 522 B | **V18-L (89×89)** |
| `dist/urlriderlite_min_ascii.txt` | Minimal single-rider (RegPack pure ASCII URL) | **777 chars** | - | V19-L (93×93) |
| `dist/urlriderlite_min_raw.txt` | Minimal single-rider (unpacked raw ASCII) | 791 chars | - | V19-L (93×93) |
| `dist/urlriderlite_min_chars.txt` | Minimal single-rider (UTF-16 2:1 shortest bar chars) | **498 chars** | - | V25-L (117×117) |
| `dist/urlriderlite.txt` | Original baseline (`deflate-raw` + Base64) | 1,269 chars | 723 B | V25-L (117×117) |

---

## Build From Source

```bash
pip install -r requirements.txt

# Rebuild URLRider Evo (writes dist/urlrider_evo.txt + assets/qr_urlrider_evo_v*.png)
python3 build_evo.py

# Encode any data:text/html URL into a minimal mixed-mode QR code
python3 qr_opt.py dist/urlriderlite_min_raw.txt -o assets/qr_v18L_smallest.png --ecc L --box 10
```

## Repository Layout

```text
.
├── README.md
├── requirements.txt
├── build_evo.py                  # Builds URLRider Evo URL + mixed-mode QR PNGs
├── qr_opt.py                     # General mixed-mode Zopfli + BigInt QR encoder
├── url2qr.py                     # Original single/multi-QR utility
├── dist/                         # Ready-to-paste data: URLs
│   ├── urlrider_evo.txt          # Self-evolving 40-AI living URL
│   ├── urlriderlite_qr_v18.txt   # Smallest-QR single-rider URL
│   ├── urlriderlite_min_ascii.txt
│   ├── urlriderlite_min_raw.txt
│   ├── urlriderlite_min_chars.txt
│   └── urlriderlite.txt
└── assets/                       # Verified QR PNGs + preview screenshot
    ├── qr_urlrider_evo_v32L.png  # Primary self-evolving AI QR (V32-L)
    ├── qr_urlrider_evo_v37M.png  # High-ECC self-evolving AI QR (V37-M, 15% ECC)
    ├── qr_v18L_smallest.png      # Minimal single-rider QR (V18-L)
    ├── qr_v21M_robust.png        # Minimal single-rider QR (V21-M, 15% ECC)
    └── evo_final_evolved.png
```
