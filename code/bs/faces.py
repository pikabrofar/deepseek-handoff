# classic Roblox faces, 512x512 RGBA, drawn on the head front
from PIL import Image, ImageDraw
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
K = (15, 15, 15, 255)
def face(name, eyes="oval", mouth="smile", brows=None, tears=False, blush=False):
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if eyes == "oval":
        for x in (170, 342): d.ellipse((x-26, 150, x+26, 250), fill=K); d.ellipse((x-12, 165, x+4, 190), fill=(255,255,255,255))
    elif eyes == "big":
        for x in (165, 347): d.ellipse((x-50, 130, x+50, 260), fill=(255,255,255,255), outline=K, width=10); d.ellipse((x-22, 170, x+22, 222), fill=K)
    elif eyes == "closed":
        for x in (170, 342): d.arc((x-45, 170, x+45, 240), 200, 340, fill=K, width=14)
    elif eyes == "happy":
        for x in (170, 342): d.arc((x-45, 175, x+45, 255), 200, 340, fill=K, width=16)
    if brows == "up":
        for x, s in ((170, 1), (342, -1)): d.line((x-45, 115 + 20*s, x+45, 115 - 20*s), fill=K, width=14)
    elif brows == "angry":
        for x, s in ((170, -1), (342, 1)): d.line((x-45, 115 + 18*s, x+45, 115 - 18*s), fill=K, width=16)
    elif brows == "sad":
        for x, s in ((170, 1), (342, -1)): d.line((x-45, 110 + 22*s, x+45, 110 - 22*s), fill=K, width=12)
    if mouth == "smile": d.arc((150, 230, 362, 390), 20, 160, fill=K, width=18)
    elif mouth == "grin":
        d.chord((150, 250, 362, 420), 0, 180, fill=K); d.chord((185, 260, 327, 320), 0, 180, fill=(255,255,255,255))
    elif mouth == "o": d.ellipse((216, 300, 296, 410), fill=K)
    elif mouth == "wavy":
        pts = [(160 + i*8, 345 + (14 if (i//4) % 2 else -14)) for i in range(25)]; d.line(pts, fill=K, width=14, joint="curve")
    elif mouth == "frown": d.arc((170, 320, 342, 440), 200, 340, fill=K, width=18)
    elif mouth == "flat": d.line((200, 350, 312, 350), fill=K, width=16)
    if tears:
        for x in (150, 362): d.ellipse((x-14, 250, x+14, 320), fill=(90, 170, 255, 255))
    if blush:
        for x in (110, 402): d.ellipse((x-40, 270, x+40, 310), fill=(255, 120, 140, 160))
    im.save(os.path.join(D, f"face_{name}.png"))
face("smile"); face("happy", eyes="happy", mouth="grin", blush=True); face("shock", eyes="big", mouth="o", brows="up")
face("scared", eyes="big", mouth="wavy", brows="up"); face("sad", mouth="frown", brows="sad", tears=True)
face("determined", mouth="flat", brows="angry"); face("sleep", eyes="closed", mouth="smile", blush=True)
# doll face for the Mender: painted lashes, rosebud lips, rosy cheeks (eyes are separate glowing spheres)
im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for x in (176, 336):
    d.ellipse((x-62, 150, x+62, 262), fill=(20, 20, 30, 255))                 # dark eye socket behind the glow
    for k in range(5): d.line((x-50+k*25, 150, x-60+k*28, 118), fill=(20, 20, 20, 255), width=7)
d.ellipse((90, 270, 190, 330), fill=(240, 120, 140, 150)); d.ellipse((322, 270, 422, 330), fill=(240, 120, 140, 150))
d.chord((222, 330, 290, 380), 0, 180, fill=(190, 30, 50, 255)); d.chord((222, 310, 290, 360), 180, 360, fill=(190, 30, 50, 255))
im.save(os.path.join(D, "face_doll.png"))
# handprint for the bus windows
im = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255, 255, 240, 200)
d.ellipse((78, 120, 178, 220), fill=c)
for i, (x, l) in enumerate(((70, 60), (100, 85), (130, 90), (160, 80))): d.rounded_rectangle((x-2, 130-l, x+20, 140), 10, fill=c)
d.rounded_rectangle((170, 140, 225, 165), 10, fill=c)
im.save(os.path.join(D, "hand.png"))
print(sorted(os.listdir(D)))
