"""
DCT-domain watermark encoder.

Hides a 10-character code (+1 parity bit) in the luminance (Y) channel:
one bit per 8x8 block, written into five mid-frequency DCT coefficients
(positive = 1, negative = 0) so it survives JPEG compression.

    python encoder.py GOWT20015Y            -> dct_watermarked.png + PSNR
"""
import sys

import cv2
import numpy as np
from scipy.fftpack import dct, idct

# Mid-frequency coefficients: robust to compression, invisible to the eye.
POSITIONS = [(3, 4), (4, 3), (3, 5), (5, 3), (4, 4)]


def text_to_binary(text):
    """Code -> bit string, plus one even-parity bit."""
    binary = ''.join(format(ord(char), '08b') for char in text)
    checksum = sum(int(b) for b in binary) % 2
    return binary + str(checksum)


def apply_dct(block):
    return dct(dct(block.T, norm='ortho').T, norm='ortho')


def apply_idct(block):
    return idct(idct(block.T, norm='ortho').T, norm='ortho')


def embed_in_block(block, bit, strength=40):
    """Force the sign of the mid-frequency coefficients to carry one bit."""
    dct_block = apply_dct(block)
    for pos in POSITIONS:
        dct_block[pos] = abs(dct_block[pos]) + strength if bit == 1 else -abs(dct_block[pos]) - strength
    return apply_idct(dct_block)


def make_cover_image(size=800):
    """Grey 'secure document' cover with a light grid and caption."""
    img = np.ones((size, size, 3), dtype=np.uint8) * 128
    for i in range(0, size, 40):
        cv2.line(img, (i, 0), (i, size), (130, 130, 130), 1)
        cv2.line(img, (0, i), (size, i), (130, 130, 130), 1)
    cv2.putText(img, "SECURE DOCUMENT", (220, 400), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (140, 140, 140), 2)
    return img


def embed(img, code, strength=40):
    """Return a copy of img (BGR) carrying `code` in its Y-channel DCT blocks."""
    watermark = text_to_binary(code)
    img_yuv = cv2.cvtColor(img, cv2.COLOR_BGR2YUV)
    y = img_yuv[:, :, 0].astype(np.float64)
    h, w = (y.shape[0] // 8) * 8, (y.shape[1] // 8) * 8
    y = y[:h, :w]

    bit_idx = 0
    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            if bit_idx >= len(watermark):
                break
            y[i:i + 8, j:j + 8] = embed_in_block(y[i:i + 8, j:j + 8].copy(), int(watermark[bit_idx]), strength)
            bit_idx += 1
        if bit_idx >= len(watermark):
            break

    img_yuv[:h, :w, 0] = np.clip(y, 0, 255).astype(np.uint8)
    return cv2.cvtColor(img_yuv, cv2.COLOR_YUV2BGR)


def psnr(a, b):
    mse = np.mean((a.astype(float) - b.astype(float)) ** 2)
    return 100.0 if mse == 0 else 20 * np.log10(255.0 / np.sqrt(mse))


if __name__ == "__main__":
    code = (sys.argv[1] if len(sys.argv) > 1 else "GOWT20015Y").upper()
    if len(code) != 10:
        sys.exit("Code must be exactly 10 characters.")
    cover = make_cover_image()
    marked = embed(cover, code)
    cv2.imwrite("dct_watermarked.png", marked)
    print(f"Encoded {code} -> dct_watermarked.png  (PSNR {psnr(cover, marked):.2f} dB)")
