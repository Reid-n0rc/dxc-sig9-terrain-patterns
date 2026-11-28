import laspy, glob, sys
for f in sorted(glob.glob(r"C:\Users\kc0id\Downloads\*.laz")):
    try:
        with laspy.open(f) as rd:
            h = rd.header
            print(f.split("\\")[-1])
            print("  points:", h.point_count, " ver:", h.version, " fmt:", h.point_format.id)
            print("  x:", h.mins[0], "-", h.maxs[0])
            print("  y:", h.mins[1], "-", h.maxs[1])
            print("  z:", h.mins[2], "-", h.maxs[2])
            crs = None
            try: crs = h.parse_crs()
            except Exception as e: crs = f"(crs parse err {e})"
            print("  crs:", str(crs)[:200].replace("\n"," "))
    except Exception as e:
        print(f, "ERR:", e)
