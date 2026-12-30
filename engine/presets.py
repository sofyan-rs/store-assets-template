"""Picture sizes and layout numbers for each store slot.

A portrait page is always 1080 units wide, whatever its pixel size; a landscape one is as wide as its picture. The
numbers below are in those units. A target in store-assets.json can override any of them.
"""

# size: picture in pixels. head: y of the header. h1, sub: text sizes. top, w: y and width of the device.
# corners: screen corner radius as a part of the screen's width. camera: "island", "hole" or "".
PORTRAIT = dict(head=112, h1=136, sub=42, top=740, w=780, margin=72, corners=.14, camera="", wide=False, max=10)

PRESETS = {
    "play-phone": PORTRAIT | dict(size=(1080, 1920), camera="hole", max=8),
    "iphone-6.9": PORTRAIT | dict(size=(1320, 2868), head=150, h1=148, sub=45, top=770, w=800, corners=.154, camera="island"),
    "iphone-6.3": PORTRAIT | dict(size=(1206, 2622), head=150, h1=148, sub=45, top=770, w=800, corners=.154, camera="island"),
    "duo-outer": PORTRAIT | dict(size=(1398, 2034), head=84, h1=124, sub=38, top=600, w=800,
                                 corners=(.02, .136, .136, .02), hinge=True),
    "duo-inner": PORTRAIT | dict(size=(2007, 2853), head=92, h1=128, sub=39, top=670, w=1000, corners=.053, wide=True),
    "ipad-13": PORTRAIT | dict(size=(2064, 2752), head=76, h1=116, sub=36, top=570, w=860, corners=.029, wide=True),
    # Landscape: the text stands left of the device.
    "play-tablet": dict(size=(2560, 1440), landscape=True, head=330, h1=112, sub=34, top=205, w=1590, x=900, margin=150,
                        text_w=640, corners=.02, camera="", wide=True, max=8),
    "feature-graphic": dict(size=(1024, 500), landscape=True, head=84, h1=60, sub=19, top=56, w=236, x=620, margin=56,
                            text_w=430, corners=.14, camera="hole", wide=False, max=1),
}
