"""Simple checks of the photo. They only give a hint and never stop the answer."""
import cv2
import numpy as np


def notes(photo):
    found = []
    h, w = photo.shape[:2]
    if min(h, w) < 200:
        found.append("small")
    if max(h, w) / min(h, w) > 2.2:
        found.append("long")
    s = 512 / max(h, w)
    small = cv2.resize(photo, (max(8, round(w * s)), max(8, round(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    grey = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    light = float(grey.mean())
    if light < 55:
        found.append("dark")
    elif light > 215 or float((grey > 250).mean()) > .35:
        found.append("bright")
    if s <= 1 and cv2.Laplacian(grey, cv2.CV_64F).var() < 35:
        found.append("blurry")
    hue, sat, val = cv2.split(cv2.cvtColor(small, cv2.COLOR_RGB2HSV))
    plant = ((hue >= 12) & (hue <= 90) & (sat > 45) & (val > 35)).mean()      # yellow, brown and green
    if plant < .08:
        found.append("no_leaf")
    return found
