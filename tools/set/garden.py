"""What is outside the window: a garden in the morning, far out of focus."""
import cv2, numpy as np
from pathlib import Path
rng = np.random.default_rng(5); W, H = 1400, 1400; y = np.linspace(0, 1, H)[:, None, None]
im = np.tile((np.float32([.98, .93, .86]) * (1 - y) + np.float32([.86, .95, .98]) * y).astype(np.float32), (1, W, 1)) * .95   # sky, warmer low down
def leaves(n, x0, x1, y0, y1, r0, r1, cols):
    for _ in range(n):
        c = np.float32(cols[rng.integers(len(cols))]) * rng.uniform(.6, 1.3); r = rng.uniform(r0, r1) * W
        cv2.ellipse(im, (int(rng.uniform(x0, x1) * W), int(rng.uniform(y0, y1) * H)), (int(r), int(r * rng.uniform(.45, .8))), rng.uniform(0, 180), 0, 360, tuple(float(v) for v in c), -1, cv2.LINE_AA)
far = [(.44, .52, .46), (.50, .58, .50), (.40, .48, .42)]; mid = [(.17, .27, .21), (.21, .33, .25), (.14, .22, .17), (.25, .38, .30)]; near = [(.07, .13, .09), (.09, .17, .11), (.05, .10, .07)]
leaves(700, -.05, 1.05, .10, .66, .02, .06, far); leaves(260, -.05, 1.05, -.02, .5, .015, .05, [(.36, .50, .42), (.30, .44, .34)])
for cx, cy, s in ((.16, .36, .17), (.40, .44, .13), (.60, .34, .18), (.88, .42, .15)):   # trees
    cv2.line(im, (int(cx * W), int(cy * H)), (int(cx * W), int(.8 * H)), (.10, .13, .16), 26); leaves(190, cx - s, cx + s, cy - s, cy + s * .9, .012, .035, mid + near[:1])
cv2.rectangle(im, (0, int(.70 * H)), (W, H), (.30, .50, .42), -1); leaves(260, -.05, 1.05, .70, 1.02, .02, .06, [(.26, .46, .38), (.32, .54, .46), (.20, .38, .30)]); leaves(150, -.05, 1.05, .60, .76, .015, .04, near + mid)
leaves(60, -.05, 1.05, .9, 1.05, .03, .07, near)
for _ in range(120):  # sun coming through the leaves
    cv2.circle(im, (int(rng.uniform(0, 1) * W), int((.12 + rng.beta(2, 3) * .62) * H)), int(rng.uniform(2, 5)), tuple(float(v) for v in np.float32([.70, .92, 1.0]) * rng.uniform(4, 16)), -1, cv2.LINE_AA)
k = 61; d = np.zeros((k, k), np.float32); cv2.circle(d, (k // 2, k // 2), k // 2 - 1, 1, -1, cv2.LINE_AA); d /= d.sum(); im = cv2.filter2D(im, -1, d, borderType=cv2.BORDER_REFLECT); im = cv2.GaussianBlur(im, (0, 0), 3)
im = im / (1 + .30 * im); cv2.imwrite(str(Path(__file__).parent / 'out' / 'garden.jpg'), np.clip(im ** (1 / 1.5) * 255, 0, 255).astype(np.uint8), [1, 92])
