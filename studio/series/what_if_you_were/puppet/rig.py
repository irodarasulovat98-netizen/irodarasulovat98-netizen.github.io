"""Cut the owner's chosen hero image (design 4) into puppet layers.
Left half is mirrored so the robot is complete and symmetric.
Writes layers/*.png + rig.json (pivots in layer space)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'hero_front.png')
OUT = os.path.join(HERE, 'layers')
CX = 303          # symmetry axis (smile centre)

def main():
    os.makedirs(OUT, exist_ok=True)
    a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.int16)
    # background = border-connected light pixels
    bg = (a.min(axis=2) > 200) & (a.max(axis=2) - a.min(axis=2) < 25)
    lab, _ = ndimage.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    bgm = np.isin(lab, list(border))
    # floor shadow is bluish-grey and border connected only through bg: drop it below the feet
    alpha = (~bgm).astype(np.uint8) * 255
    alpha[795:] = 0
    alpha = ndimage.binary_opening(alpha > 0, iterations=1).astype(np.uint8) * 255
    rgba = np.dstack([a.astype(np.uint8), alpha])
    left = rgba[:, :CX]
    full = np.concatenate([left, left[:, ::-1]], axis=1)       # 606 wide
    H, W = full.shape[:2]
    img = Image.fromarray(full, 'RGBA')

    def poly_mask(pts):
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        return np.asarray(m) > 0

    yy, xx = np.mgrid[:H, :W]
    head = (yy < 436) | ((yy < 456) & (xx > 214) & (xx < W - 214))
    armL = poly_mask([(150, 436), (219, 436), (220, 522), (206, 566), (198, 622), (184, 705), (96, 705), (100, 560), (120, 480)]) & ~head
    # floor shadow out of the body layer
    full[..., 3] = np.where((yy > 768) & ((xx < 198) | (xx > W - 198) | ((xx > 291) & (xx < W - 291))), 0, full[..., 3])
    armR = armL[:, ::-1]
    body = ~(head | armL | armR)

    def save(name, m):
        arr = full.copy()
        arr[..., 3] = np.where(m, arr[..., 3], 0)
        Image.fromarray(arr, 'RGBA').save(os.path.join(OUT, name + '.png'))
    save('head', head); save('armL', armL); save('armR', armR); save('body', body)

    # face-free head: paint the screen where eyes / smile / blush are
    hd = np.asarray(Image.open(os.path.join(OUT, 'head.png'))).copy()
    scr = hd[250:400, 180:430, :3].reshape(-1, 3)
    dark = scr[scr.sum(1) < 60]
    base = np.median(dark, axis=0).astype(np.uint8)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for cx in (230, W - 230):
        d.ellipse([cx - 40, 262, cx + 40, 352], fill=255)       # eyes + glow
        d.ellipse([cx - 42, 336, cx + 38, 380], fill=255)       # blush
    d.ellipse([CX - 30, 335, CX + 30, 375], fill=255)            # smile
    import cv2
    mm = (np.asarray(m) > 0).astype(np.uint8) * 255
    mm = cv2.dilate(mm, np.ones((5, 5), np.uint8))
    rgb = np.ascontiguousarray(hd[..., :3])
    hd[..., :3] = cv2.inpaint(rgb, mm, 9, cv2.INPAINT_TELEA)
    Image.fromarray(hd, 'RGBA').save(os.path.join(OUT, 'head_blank.png'))
    rig = {'size': [W, H], 'neck': [CX, 455], 'shoulderL': [192, 496], 'shoulderR': [W - 192, 496],
           'eyes': [[230, 308], [W - 230, 308]], 'eyeR': [30, 36], 'smile': [CX, 352], 'blush': [[205, 358], [W - 205, 358]],
           'screen_base': base.tolist(), 'feet_y': 792}
    json.dump(rig, open(os.path.join(HERE, 'rig.json'), 'w'), indent=1)
    print('ok', W, H, base)

if __name__ == '__main__':
    main()
