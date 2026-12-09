// UYM-F1 decoded body validation; no stream parser.
using System;
using System.Buffers.Binary;
public static class UymF1 {
    public static ushort Crc16(ReadOnlySpan<byte> data) {
        ushort crc=0xffff;
        foreach(byte b in data) {
            crc=(ushort)(crc ^ (b<<8));
            for(int i=0;i<8;i++) crc=unchecked((ushort)((crc&0x8000)!=0 ? (crc<<1)^0x1021 : crc<<1));
        }
        return crc;
    }
    public static bool Validate(ReadOnlySpan<byte> body) {
        if(body.Length<8 || body.Length>72 || body[0]!=1) return false;
        return BinaryPrimitives.ReadUInt16LittleEndian(body.Slice(4,2))==body.Length-8
            && Crc16(body.Slice(0,body.Length-2))==BinaryPrimitives.ReadUInt16BigEndian(body.Slice(body.Length-2));
    }
}
