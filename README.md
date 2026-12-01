# PharmaChainVision

**Invisible, machine-readable codes for anti-counterfeit medicine packaging — hidden with digital signal processing, read back with a camera.**

A 10-character batch code is hidden inside an ordinary-looking printed image. A phone or webcam reads it back; a counterfeit copy that lacks the hidden signal fails. I built and compared three encoding schemes and benchmarked how each one survives real-world image degradation.

![Python](https://img.shields.io/badge/Python-3.11-3776AB) ![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8) ![DSP](https://img.shields.io/badge/DSP-2D%20DCT-orange) ![Benchmark](https://img.shields.io/badge/benchmark-reproducible-success)

---

## Three approaches, one measured story

| # | Approach | Idea | Strength | Weakness |
|---|---|---|---|---|
| 1 | **LSB + 9× redundancy** ([`lsb_redundant/`](lsb_redundant)) | Each bit written into the least-significant bit of 9 consecutive values; decoded by majority vote | Perfect on lossless files, corrects up to 4 bit errors per group | Any JPEG, noise or blur destroys it |
| 2 | **2D-DCT watermark** ([`dct_watermark/`](dct_watermark)) | One bit per 8×8 luminance block, carried by the **sign of 5 mid-frequency DCT coefficients** | Survives JPEG down to quality 50, noise and blur; invisible (48 dB PSNR) | Breaks at very heavy compression (quality 30) |
| 3 | **Colour-channel glyphs** ([`color_reveal/`](color_reveal)) | Segment-style characters drawn with a +3 level shift in single R/G/B channels; revealed by per-channel thresholding and template matching | Human-verifiable reveal; structured `5 + 4 + 1` code with a check character | Designed for controlled print/scan |

### Measured robustness

`python benchmarks/robustness.py` — 20 random codes per cell, fixed seed ([full results](benchmarks/RESULTS.md)):

| Attack | DCT exact match | LSB exact match |
|---|---|---|
| None (lossless PNG) | **100%** | **100%** |
| JPEG quality 90 | **100%** | 0% |
| JPEG quality 70 | **100%** | 0% |
| JPEG quality 50 | **100%** | 0% |
| JPEG quality 30 | 0% | 0% |
| Gaussian noise σ = 2 / σ = 5 | **100% / 100%** | 0% / 0% |
| Gaussian blur 3×3 | **100%** | 0% |
| Rescale 0.75× and back | **100%** | 100% * |

Mean watermark PSNR: **48.08 dB** (above ~40 dB is visually lossless).
\* The LSB test canvas is flat grey, which flatters LSB under resampling.

**Takeaway:** spatial-domain LSB hiding is fragile; moving the payload into mid-frequency DCT coefficients — the same transform JPEG itself uses — makes it survive compression, sensor noise and blur.

---

## How the DCT watermark works

![DCT watermark demo](docs/dct_watermark_demo.png)

1. Code → 80 bits (ASCII) + 1 parity bit.
2. Convert to YUV and work on luminance (Y), split into 8×8 blocks.
3. For each bit, take the block's 2D DCT and force coefficients `(3,4) (4,3) (3,5) (5,3) (4,4)` positive (bit 1) or negative (bit 0) with a margin of 40.
4. Inverse DCT, recombine and save.
5. **Decode:** same blocks → DCT → majority vote over the signs of the 5 coefficients → bits → text.

Live readers for a webcam ([`camera_decoder_live.py`](dct_watermark/camera_decoder_live.py)) and a USB-connected phone camera ([`phone_camera_decoder.py`](dct_watermark/phone_camera_decoder.py)) add region-of-interest capture, denoising and CLAHE contrast enhancement.

## How the colour-channel reveal works

![Colour reveal demo](docs/color_reveal_demo.png)

The printed image looks like flat grey. Thresholding each channel reveals the hidden glyphs; [`extract_code.py`](color_reveal/extract_code.py) segments the characters and matches them against generated templates (`A–Z`, `0–9`):

```
Position 0 (RED): 'D' (confidence: 98.2%)   ...   Position 9 (GREEN): 'V' (confidence: 100.0%)
EXTRACTED CODE: DKWM20015V   ✓ VALID FORMAT (5 chars RED + 4 digits BLUE + 1 char GREEN)
```

---

## Run it

```bash
pip install -r requirements.txt

# DCT watermark
cd dct_watermark
python encoder.py GOWT20015Y          # -> dct_watermarked.png, prints PSNR
python decoder.py dct_watermarked.png  # -> EXTRACTED CODE: GOWT20015Y
python camera_decoder_live.py          # live webcam reader

# LSB with redundancy
cd ../lsb_redundant
python encoder.py                      # writes ROBUST_*.png samples

# Colour-channel glyphs
cd ../color_reveal
python generate_templates.py && python encode_hidden_code.py && python extract_code.py

# Benchmark
cd .. && python benchmarks/robustness.py
```

## Repository layout

```
dct_watermark/   encoder, file decoder, live webcam + phone-camera decoders
lsb_redundant/   9x-redundant LSB encoder, majority-vote decoder, sample image
color_reveal/    glyph encoder, channel reveal, template generator, extractor (+ experiments/)
benchmarks/      reproducible robustness benchmark + RESULTS.md
docs/            figures used in this README
```

## Skills shown

2D DCT and frequency-domain watermarking · steganography · error correction by redundancy and majority voting · colour-space processing (YUV, LAB, CLAHE) · template matching · camera capture with OpenCV · writing a reproducible benchmark to compare designs.

---
*Gowthamsurya S · B.Tech ECE, VIT Vellore · [LinkedIn](https://linkedin.com/in/gowthamsuryasconnect)*
