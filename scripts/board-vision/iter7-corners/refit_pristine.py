#!/usr/bin/env python3
"""Iter7 pristine15 corner refits, inner-field convention as iter6.
Rectangles read visually from field edges / point bases / checker tangents
on grid overlays, verified with point-center tick overlays in overlays/.
Not fit to downstream model output. Auto corners were visible in one
comparison overlay, same caveat as iter6 refits. No em dashes.
"""
REFITS = {
 "n4vUXc_UE6k": (365, 190, 1145, 972),
 "QpmQhMLfMMA": (690, 115, 1610, 1045),
 "GmqfY2a1qjU": (330, 50, 1000, 670),
 "bPJNa7LZCIc": (495, 10, 1148, 632),
}
CONFIDENCE = {
 "n4vUXc_UE6k": "high",
 "QpmQhMLfMMA": "high",
 "GmqfY2a1qjU": "high, top checker columns offset from triangle centers in image",
 "bPJNa7LZCIc": "medium, top edge near frame top, older soft stream",
}
def corners(src):
 x0,y0,x1,y1 = REFITS[src]
 return [[x0,y0],[x1,y0],[x1,y1],[x0,y1]]
