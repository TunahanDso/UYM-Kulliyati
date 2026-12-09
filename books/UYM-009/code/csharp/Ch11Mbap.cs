// Educational six-byte MBAP prefix check; socket lifecycle belongs to caller.
using System;
using System.Buffers.Binary;
public static class Mbap {
    public static bool TryLength(ReadOnlySpan<byte> prefix, out int aduLength) {
        aduLength=0;
        if(prefix.Length<6) return false;
        ushort pid=BinaryPrimitives.ReadUInt16BigEndian(prefix.Slice(2,2));
        ushort n=BinaryPrimitives.ReadUInt16BigEndian(prefix.Slice(4,2));
        if(pid!=0 || n<2 || n>254) return false;
        aduLength=6+n;
        return true;
    }
}
