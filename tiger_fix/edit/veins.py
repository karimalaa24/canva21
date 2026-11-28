"""Lift the golden grain (عروق) of the Tiger wood: pixels brighter than their local surroundings get brighter and warmer
gold; dark resin stays dark. Applied only inside the given wood mask."""
import cv2, numpy as np
def gold_veins(img, mask, gain=22.0, gold=16.0, rad=6.0, thr=0.05, span=0.22):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
    r = L / (cv2.GaussianBlur(L, (0, 0), rad) + 1e-3)
    v = np.clip((r - 1.0 - thr) / span, 0, 1) * (mask > 0)
    v = cv2.GaussianBlur(v, (0, 0), 0.7)
    lab[..., 0] = np.clip(L + v * gain, 0, 255); lab[..., 1] += v * gold * 0.25; lab[..., 2] += v * gold
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
