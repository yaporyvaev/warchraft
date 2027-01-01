"""Paint courtyards and road shoulders using existing terrain tile slots only."""
def paint(before):
    assert before[17:57]==b'IsnwNsnrItbkIbsqIrbkIiceWsnwIdkiNsnwWsng'
    out=bytearray(before)
    for y in range(-3968,2689,128):
        for x in range(-5632,5633,128):
            dx=abs(abs(x)-4544)
            i=85+7*((y+6144)//128*129+(x+8192)//128)+4
            tile=before[i]&15
            if -3968<=y<=-2688 and dx<=832:
                # A warm stone ring under the west king, ice inlaid on the east.
                d=dx+abs(y+3200)
                tile=8 if d>=960 else 6
                if x<0 and 320<=d<=704:tile=3 if d<=448 else 0
                if x>0 and (d<=320 or 576<=d<=704):tile=5
                if x>0 and d<=192:tile=7
            elif -2560<=y<=-1152 and dx<=704:
                tile=(6 if x<0 else 8) if dx>=448 else (0 if x<0 else 5)
            elif -896<=y<=2688 and 320<=dx<=448:
                tile=6 if x<0 else 8
            else:continue
            out[i]=(before[i]&240)|tile
    return bytes(out)


if __name__=='__main__':
    from map import archive,close,read,root
    archive(root/'ExTD v0.1.w3x')
    base=read('war3map.w3e')
    close()
    path=root/'source/war3map.w3e'
    assert path.read_bytes() in (base,paint(base))
    path.write_bytes(paint(base))
