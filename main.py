import os, struct, zlib

W = H = 1024

def ell(x, y, cx, cy, rx, ry):
    return ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1

def rect(x, y, x0, y0, x1, y1):
    return x0 <= x <= x1 and y0 <= y <= y1

def tri(x, y, a, b, c):
    d = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
    u = ((b[1]-c[1])*(x-c[0]) + (c[0]-b[0])*(y-c[1])) / d
    v = ((c[1]-a[1])*(x-c[0]) + (a[0]-c[0])*(y-c[1])) / d
    return u >= 0 and v >= 0 and u+v <= 1

def pixel(x, y):
    c = (238, 226, 199)  # warm wall
    if y > 700:
        c = (154, 102, 63)  # table
    if rect(x, y, 60, 80, 420, 430):
        c = (173, 205, 219)  # window
    if rect(x, y, 60, 80, 420, 110) or rect(x, y, 60, 400, 420, 430) or rect(x, y, 225, 80, 255, 430):
        c = (255, 250, 238)
    if ell(x, y, 150, 170, 55, 55):
        c = (250, 205, 82)  # sun
    # coffee spill and tipped mug, right side
    if ell(x, y, 790, 815, 190, 42) or ell(x, y, 640, 845, 90, 24):
        c = (92, 52, 30)
    if rect(x, y, 700, 720, 905, 800):
        c = (38, 132, 154)  # mug on its side
    if ell(x, y, 705, 760, 28, 42):
        c = (240, 248, 250)  # mug mouth
    if ell(x, y, 705, 760, 16, 28):
        c = (92, 52, 30)
    if ell(x, y, 925, 725, 52, 34) and not ell(x, y, 925, 725, 34, 19):
        c = (38, 132, 154)  # handle
    # cat body, sitting upright left of the mug, paws neatly together
    if ell(x, y, 430, 650, 185, 215):
        c = (240, 145, 55)
    if ell(x, y, 430, 690, 105, 150):
        c = (255, 226, 185)
    if ell(x, y, 250, 800, 120, 42):
        c = (240, 145, 55)  # tail curled round
    if ell(x, y, 380, 845, 48, 30) or ell(x, y, 485, 845, 48, 30):
        c = (255, 226, 185)  # tidy front paws, nowhere near the mug
    # head and ears
    if tri(x, y, (300, 330), (345, 170), (430, 300)) or tri(x, y, (560, 330), (515, 170), (430, 300)):
        c = (240, 145, 55)
    if tri(x, y, (325, 300), (350, 215), (400, 285)) or tri(x, y, (535, 300), (510, 215), (460, 285)):
        c = (247, 178, 178)
    if ell(x, y, 430, 400, 175, 150):
        c = (240, 145, 55)
    # wide innocent eyes looking up and away
    if ell(x, y, 365, 385, 34, 42) or ell(x, y, 495, 385, 34, 42):
        c = (255, 255, 255)
    if ell(x, y, 355, 368, 15, 22) or ell(x, y, 485, 368, 15, 22):
        c = (35, 35, 40)
    if ell(x, y, 350, 360, 5, 7) or ell(x, y, 480, 360, 5, 7):
        c = (255, 255, 255)
    if tri(x, y, (412, 448), (448, 448), (430, 468)):
        c = (214, 96, 110)  # nose
    if ell(x, y, 430, 492, 26, 13) and y > 486:
        c = (120, 60, 45)  # small o mouth
    # halo, because clearly innocent
    if ell(x, y, 430, 140, 120, 26) and not ell(x, y, 430, 140, 96, 15):
        c = (250, 205, 82)
    return c

def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind+data) & 0xffffffff)

def main():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            raw.extend(pixel(x, y))
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    png += chunk(b'IEND', b'')
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'image.png'), 'wb') as f:
        f.write(png)

if __name__ == '__main__':
    main()
