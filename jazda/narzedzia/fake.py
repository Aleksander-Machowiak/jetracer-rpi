import socket, struct, time, math
O = struct.Struct("<4sIdB3f4f3f3f"); H = struct.Struct("<4sIffffH")
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
t0 = time.time(); n = 0
while time.time() - t0 < 30:
    n += 1
    s.sendto(O.pack(b"T2O1", n, 0.0, 3, 1.0, 2.0, 0.0, 0.0, 0.0, 0.70710678, 0.70710678, 0.5, 0.0, 0.0, 0.0, 0.0, 0.3), ("10.0.0.1", 5006))
    if n % 7 == 0:
        r = [float("inf")] * 180; r[90] = 0.42
        s.sendto(H.pack(b"T2S1", n, -0.785, 0.00872665, 0.13, 1.0, 180) + struct.pack("<180f", *r), ("10.0.0.1", 5007))
    time.sleep(0.005)
print("wyslano", n)
