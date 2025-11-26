import shutil

original = "C:/Users/sarah/Downloads/CW Disk Image/CW Image.dd"
fixed = "CW Image.fixed"

shutil.copyfile(original, fixed)

with open(fixed, "r+b") as f:
    mbr = bytearray(f.read(512))    


    mbr[446:462] = bytes([
        0x00, 0,0,0, 0x07, 0,0,0,         
        * (2048).to_bytes(4, "little"),    
        * (204800).to_bytes(4, "little")   
    ])

    mbr[462:478] = bytes([
        0x00, 0,0,0, 0x07, 0,0,0,
        * (206848).to_bytes(4, "little"),
        * (41734144).to_bytes(4, "little")
    ])

    mbr[478:494] = bytes(16)

    mbr[494:510] = bytes(16)

    f.seek(0)
    f.write(mbr)

print("Partition table fixed successfully in CW Image.fixed")
