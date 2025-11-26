import struct

IMAGE_PATH = "C:/Users/sarah/Downloads/CW Disk Image/CW Image.dd" 

with open(IMAGE_PATH, "rb") as f:
    mbr = f.read(512)

print(f"{'Partition':<10}{'Type':<10}{'Start Sector':<15}{'Total Sectors':<15}{'Size (Bytes)':<15}")
print("-" * 65)

for i in range(4):
    entry = mbr[446 + i*16 : 446 + (i+1)*16]
    status, start_chs, partition_type, end_chs, start_sector, num_sectors = struct.unpack("<B3sB3sII", entry)

    size_bytes = num_sectors * 512

    print(f"{i+1:<10}{hex(partition_type):<10}{start_sector:<15}{num_sectors:<15}{size_bytes:<15}")

