from pathlib import Path
import hashlib
import struct
import sys
import zlib

def publish(mode, root):
    assert mode in ("A", "B")
    w, h = 758, 1024
    pixels = bytearray([255]) * (w * h)
    def rect(x1, y1, x2, y2, color=0):
        for y in range(y1, y2):
            pixels[y*w+x1:y*w+x2] = bytes([color]) * (x2-x1)
    rect(25,25,733,45)
    rect(25,979,733,999)
    rect(100,200,658,824,224)
    # A and B show a large 1 or 2 to make a refresh obvious.
    segments=[(252,283,506,325),(478,320,520,495),(478,505,520,680),
              (252,676,506,718),(238,505,280,680),(238,320,280,495),
              (252,479,506,521)]
    for idx in ((1,2) if mode == "A" else (0,1,6,4,3)):
        rect(*segments[idx])
    # Registration marks and a small dither strip for e-ink verification.
    for i in range(16):
        rect(139 + i*30, 754, 164+i*30, 782, i*17)
    data = b"".join(bytes([0])+pixels[y*w:(y+1)*w] for y in range(h))
    def chunk(tag, body):
        return (struct.pack(">I",len(body))+tag+body+
                struct.pack(">I",zlib.crc32(tag+body)))
    png=(bytes((137,80,78,71,13,10,26,10))+
         chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+
         chunk(b"IDAT",zlib.compress(data,6))+chunk(b"IEND",b""))
    root.mkdir(parents=True, exist_ok=True)
    assert len(png)>2000
    (root/"frame.png").write_bytes(png)
    digest=hashlib.sha256(png).hexdigest()
    (root/"version").write_text(f"{mode} {digest}\n",encoding="ascii")
    (root/"index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Kindle frame delivery test</title><main>'
        f'<h1>Kindle frame delivery test: {mode}</h1>'
        '<p>Synthetic image. No personal data.</p>'
        '<p><a href="frame.png">PNG</a> · <a href="version">Version</a></p>'
        '<img src="frame.png" width="758" height="1024" '
        'style="max-width:100%;height:auto" alt="Kindle calibration frame">'
        '</main></html>', encoding="utf-8")
    print(mode,digest,len(png))

if __name__ == "__main__":
    publish(sys.argv[1],Path(sys.argv[2]))
