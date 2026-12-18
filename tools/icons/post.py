"""Brilho neon (bloom) + recorte + export WebP; e folha de prova sobre o fundo do app."""
import cv2, numpy as np, os, sys, glob
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw'; OUT = D + '/out'; os.makedirs(OUT, exist_ok=True)
SIZE = 160

def bloom(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)  # BGRA uint8
    rgb = im[..., :3].astype(np.float32) / 255; a = im[..., 3:].astype(np.float32) / 255
    pre = rgb * a  # premultiplicado
    lum = pre.max(axis=2, keepdims=True)
    hot = pre * np.clip((lum - 0.62) / 0.3, 0, 1)
    small = cv2.resize(hot, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(small, (0, 0), 3.2) * 1.6 + cv2.GaussianBlur(small, (0, 0), 7) * 1.1
    g = cv2.resize(g, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)
    ga = np.clip(g.max(axis=2, keepdims=True), 0, 1)
    out_pre = pre + g * (1 - a)
    out_a = np.clip(a + ga * (1 - a), 0, 1)
    rgb2 = np.where(out_a > 1e-4, out_pre / np.maximum(out_a, 1e-4), 0)
    res = np.dstack([np.clip(rgb2, 0, 1) * 255, out_a * 255]).astype(np.uint8)
    ys, xs = np.where(res[..., 3] > 10)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 * 1.04
    x0, y0 = int(round(cx - half)), int(round(cy - half)); n = int(round(half * 2))
    pad = np.zeros((n, n, 4), np.uint8)
    sx0, sy0 = max(x0, 0), max(y0, 0); sx1, sy1 = min(x0 + n, res.shape[1]), min(y0 + n, res.shape[0])
    pad[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = res[sy0:sy1, sx0:sx1]
    return cv2.resize(pad, (SIZE, SIZE), interpolation=cv2.INTER_AREA)

def sheet(names, path):
    bg = np.zeros((len(names) // 6 * 190 + 190, 6 * 190, 3), np.uint8); bg[:] = (40, 14, 10)  # BGR #0a0e28
    for i, n in enumerate(names):
        im = cv2.imread(f'{OUT}/{n}.webp', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        y, x = i // 6 * 190 + 10, i % 6 * 190 + 15
        reg = bg[y:y + SIZE, x:x + SIZE].astype(np.float32) / 255
        reg = im[..., :3] * im[..., 3:] + reg * (1 - im[..., 3:])
        bg[y:y + SIZE, x:x + SIZE] = (reg * 255).astype(np.uint8)
        cv2.putText(bg, n, (x, y + SIZE + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 200, 200), 1, cv2.LINE_AA)
    cv2.imwrite(path, bg)

if __name__ == '__main__':
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(RAW + '/*.png'))
    for n in names:
        cv2.imwrite(f'{OUT}/{n}.webp', bloom(f'{RAW}/{n}.png'), [cv2.IMWRITE_WEBP_QUALITY, 92])
    sheet(names, D + '/sheet.png'); print(len(names), 'ícones')
