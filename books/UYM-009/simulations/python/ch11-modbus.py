"""UYM-009 ch11: bounded educational Modbus RTU/TCP codec; no device I/O."""
import struct
import math


def crc16(data):
    r = 0xffff
    for b in data:
        r ^= b
        for _ in range(8):
            r = (r >> 1) ^ (0xa001 if r & 1 else 0)
    return r


def read03(address, count):
    if not (0 <= address <= 65535 and 1 <= count <= 125 and address + count <= 65536):
        raise ValueError('register range')
    return struct.pack('>BHH', 3, address, count)


def rtu(unit, pdu):
    if not (0 <= unit <= 247 and 1 <= len(pdu) <= 253):
        raise ValueError('RTU fields')
    body = bytes([unit]) + pdu
    return body + crc16(body).to_bytes(2, 'little')


def decode_rtu(frame):
    if not (4 <= len(frame) <= 256 and frame[0] <= 247 and crc16(frame) == 0):
        raise ValueError('RTU frame')
    return frame[0], frame[1:-2]


def tcp(tid, unit, pdu):
    if not (0 <= tid <= 65535 and 0 <= unit <= 255 and 1 <= len(pdu) <= 253):
        raise ValueError('TCP fields')
    return struct.pack('>HHHB', tid, 0, 1 + len(pdu), unit) + pdu


class TcpParser:
    """Fail closed on malformed MBAP. Caller closes connection on ValueError."""
    def __init__(self):
        self.buf = bytearray()
        self.size = None
        self.failed = False

    def feed(self, chunk):
        if self.failed:
            raise ValueError('closed parser')
        out = []
        for b in chunk:
            self.buf.append(b)
            if len(self.buf) == 6:
                _, pid, length = struct.unpack('>HHH', self.buf)
                if pid != 0 or not 2 <= length <= 254:
                    self.failed = True
                    self.buf.clear()
                    raise ValueError('MBAP')
                self.size = 6 + length
            if self.size is not None and len(self.buf) == self.size:
                tid, _, _, unit = struct.unpack('>HHHB', self.buf[:7])
                out.append((tid, unit, bytes(self.buf[7:])))
                self.buf.clear()
                self.size = None
        return out


def decode03(pdu, count):
    if not 1 <= count <= 125:
        raise ValueError('count')
    if len(pdu) == 2 and pdu[0] == 0x83:
        return ('exception', pdu[1])
    if len(pdu) != 2 + 2*count or pdu[:2] != bytes([3, 2*count]):
        raise ValueError('response mismatch')
    return struct.unpack('>' + 'H'*count, pdu[2:])


def gaps(baud):
    if baud <= 0: raise ValueError('baud')
    return (1.5*11/baud, 3.5*11/baud) if baud <= 19200 else (.00075, .00175)


def cycle(baud, count, extra=0):
    if not 1 <= count <= 125 or extra < 0: raise ValueError('budget')
    return (13+2*count)*11/baud + 2*gaps(baud)[1] + extra


def reject(fn, *args):
    try: fn(*args)
    except ValueError: return
    raise AssertionError('invalid input accepted')


def main():
    assert crc16(b'123456789') == 0x4b37
    req = read03(0, 2)
    frame = rtu(1, req)
    assert frame.hex() == '010300000002c40b'
    assert decode_rtu(frame) == (1, req)
    tcp_req = tcp(1, 1, req)
    assert tcp_req.hex() == '000100000006010300000002'
    assert decode03(bytes.fromhex('03041234fffe'),2) == (0x1234,0xfffe)
    assert decode03(bytes.fromhex('8302'),2) == ('exception',2)
    count = 0
    for n in range(1,126):
        pdu = bytes([3,2*n])+b''.join(i.to_bytes(2,'big') for i in range(n))
        assert decode03(pdu,n) == tuple(range(n))
        a = tcp(n,1,pdu)
        for split in range(len(a)+1):
            p = TcpParser()
            assert p.feed(a[:split])+p.feed(a[split:]) == [(n,1,pdu)]
            count += 1
        assert decode_rtu(rtu(1,pdu)) == (1,pdu)
    for i in range(len(frame)*8):
        b = bytearray(frame); b[i//8] ^= 1<<(i%8)
        reject(decode_rtu,b)
    assert TcpParser().feed(tcp_req+tcp_req) == [(1,1,req)]*2
    for pid,length in ((1,6),(0,0),(0,1),(0,255),(0,65535)):
        p = TcpParser(); reject(p.feed,struct.pack('>HHH',1,pid,length)); reject(p.feed,tcp_req)
    for address,n in ((65535,2),(0,0),(0,126),(-1,1)):
        reject(read03,address,n)
    for pdu in (b'',bytes.fromhex('03021234'),bytes.fromhex('04041234fffe'),bytes.fromhex('830201')):
        reject(decode03,pdu,2)
    assert math.isclose(gaps(19200)[1], 38.5/19200)
    assert gaps(115200)==(.00075,.00175)
    assert math.isclose(cycle(19200,4), 308/19200)
    print(f'FC03 lengths=125; TCP split cases={count}; RTU single-bit corruptions=64')
    print('Poll cycle ms (19200/115200, 4 registers):',*[round(cycle(b,4)*1000,6) for b in (19200,115200)])

if __name__ == '__main__':
    main()
